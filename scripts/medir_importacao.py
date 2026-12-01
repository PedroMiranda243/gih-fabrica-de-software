"""Importa a carga máxima pela API e confere cada registro — RNF04, história H116.

O RNF04 pede 10.000 parceiros e 52 períodos **importados e consultáveis**. O
`medir_painel.py` mede as consultas, mas a massa dele vai direto para o banco. Falta
provar que essa carga passa pela importação: o leitor, as regras, o cadastro dos
parceiros novos, a gravação e o cálculo dos segmentos.

**Como é feito:**

1. A origem é o banco `gih_medicao`, com a massa do `medir_painel.py`.
2. Cada semana vira o relatório em texto que uma pessoa colaria, com os números no
   formato brasileiro.
3. As semanas são importadas em ordem, uma a uma, por `POST /api/importacoes`, com
   sessão e perfil, num banco vazio.
4. No fim, **cada registro é comparado com o da origem**: a semana, o nome, o faturamento
   e os pedidos. Contar linhas não basta, porque um valor lido errado manteria a contagem.
   O roteiro também confere os segmentos e pede ao painel a semana mais recente e a série.

Os tempos são só um registro: nenhum requisito limita o tempo da importação.

**Bancos próprios.** Só lê o `gih_medicao` e recria o `gih_importacao` a cada execução. O
banco de trabalho não é tocado.

Uso, depois do `medir_painel.py` com a carga máxima:

    api/.venv/Scripts/python scripts/medir_painel.py --parceiros 10000 --periodos 52 \
        --relatorio docs/medicoes/painel-10000-52.md
    api/.venv/Scripts/python scripts/medir_importacao.py
"""
from __future__ import annotations

import argparse
import os
import statistics
import sys
import time
from datetime import date, datetime
from decimal import Decimal
from itertools import groupby
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from medir_painel import RAIZ, _url_base, _url_medicao, criar_gestor  # noqa: E402
from revisar_regras import _recriar_banco  # noqa: E402

# A semana, o nome, o faturamento e os pedidos: o que uma linha do relatório traz.
Registro = tuple[date, date, str, Decimal, int]

REGISTROS = """
    SELECT p.data_inicio, p.data_fim, pa.nome, m.faturamento, m.pedidos
    FROM metrica m
    JOIN periodo p ON p.id = m.periodo_id
    JOIN parceiro pa ON pa.id = m.parceiro_id
    ORDER BY p.data_inicio, pa.nome COLLATE "C"
"""


def _mil(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _em_reais(valor: Decimal) -> str:
    return f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))


def _decimal(valor: float) -> str:
    return f"{valor:.1f}".replace(".", ",")


def ler_registros(url: str) -> list[Registro]:
    from sqlalchemy import create_engine, text

    motor = create_engine(url)
    try:
        with motor.connect() as c:
            return [tuple(linha) for linha in c.execute(text(REGISTROS))]
    finally:
        motor.dispose()


def relatorio_da_semana(registros: list[Registro]) -> str:
    linhas = [f"{nome};{_em_reais(valor)};{pedidos}" for _, _, nome, valor, pedidos in registros]
    return "\n".join(["Parceiro;Faturamento;Pedidos", *linhas]) + "\n"


def importar(cliente, inicio: date, fim: date, registros: list[Registro]) -> tuple[float, int]:
    texto = relatorio_da_semana(registros)
    comeco = time.perf_counter()
    r = cliente.post("/api/importacoes", json={
        "periodo_inicio": inicio.isoformat(), "periodo_fim": fim.isoformat(), "texto": texto})
    demorou = time.perf_counter() - comeco
    if r.status_code != 201:
        raise SystemExit(f"A semana de {inicio} respondeu {r.status_code}: {r.text[:300]}")
    corpo = r.json()
    if (corpo["total_gravado"], corpo["total_rejeitado"]) != (len(registros), 0):
        raise SystemExit(
            f"A semana de {inicio} tinha {len(registros)} linhas: {corpo['total_gravado']} foram "
            f"gravadas e {corpo['total_rejeitado']}, recusadas.")
    return demorou, len(texto)


def conferir(cliente, origem: list[Registro], url: str) -> list[tuple[str, str, str]]:
    """O que se confere, o esperado e o que voltou. O esperado sai só da origem."""
    from sqlalchemy import create_engine, text

    importado = ler_registros(url)
    diferentes = sum(a != b for a, b in zip(origem, importado, strict=False))
    semanas = sorted({r[0] for r in origem})
    ultima = [r for r in origem if r[0] == semanas[-1]]
    motor = create_engine(url)
    try:
        with motor.connect() as c:
            parceiros = c.scalar(text("SELECT count(*) FROM parceiro"))
            com_segmento = c.scalar(
                text("SELECT count(DISTINCT periodo_id) FROM historico_segmento"))
    finally:
        motor.dispose()
    indicadores = cliente.get("/api/painel/indicadores").json()
    serie = cliente.get("/api/painel/series").json()
    ranking = cliente.get("/api/painel/ranking?tamanho=1").json()
    return [
        ("registros importados", _mil(len(origem)), _mil(len(importado))),
        ("registros diferentes da origem (semana, nome, faturamento ou pedidos)", "0",
         _mil(diferentes)),
        ("parceiros cadastrados pela importação", _mil(len({r[2] for r in origem})),
         _mil(parceiros)),
        ("semanas com os segmentos calculados", str(len(semanas)), str(com_segmento)),
        ("faturamento da semana mais recente, no painel",
         _em_reais(sum((r[3] for r in ultima), Decimal(0))),
         _em_reais(Decimal(indicadores["faturamento"]))),
        ("semanas na série do painel", str(len(semanas)), str(len(serie["pontos"]))),
        ("parceiros no ranking da semana mais recente", _mil(len(ultima)),
         _mil(ranking["total"])),
    ]


def montar(tempos: list[tuple[date, int, float, int]], conferencias, ambiente) -> str:
    segundos = [t for _, _, t, _ in tempos]
    certas = sum(a == b for _, a, b in conferencias)
    p95 = sorted(segundos)[max(0, round(len(segundos) * 0.95) - 1)]
    marcos = sorted({0, *range(9, len(tempos), 10), len(tempos) - 1})
    maior = max(caracteres for *_, caracteres in tempos)
    return "\n".join([
        "# Medição da importação na carga máxima — RNF04",
        "",
        "> Gerado por `scripts/medir_importacao.py`. **Não edite à mão**: número escrito à mão "
        "não é evidência. Para atualizar, rode o comando abaixo de novo.",
        "",
        "O RNF04 pede 10.000 parceiros e 52 períodos importados e consultáveis. Aqui, cada "
        "semana vira um relatório em texto e passa pela **importação de verdade**, pela API. "
        "Depois, cada registro gravado é comparado com o da origem. O tempo das consultas nessa "
        "carga está em [`painel-10000-52.md`](painel-10000-52.md).",
        "",
        f"**Resultado: {certas} de {len(conferencias)} conferências passaram.**",
        "",
        "## Ambiente",
        "",
        "| Item | Valor |",
        "|---|---|",
        *[f"| {chave} | {valor} |" for chave, valor in ambiente.items()],
        "",
        "## Como reproduzir",
        "",
        "```bash",
        "api/.venv/Scripts/python scripts/medir_painel.py --parceiros 10000 --periodos 52 "
        "--semente 42 --relatorio docs/medicoes/painel-10000-52.md",
        "api/.venv/Scripts/python scripts/medir_importacao.py",
        "```",
        "",
        "## O que foi conferido",
        "",
        "O esperado sai só dos dados de origem.",
        "",
        "| O que se confere | Esperado | Voltou | |",
        "|---|--:|--:|---|",
        *[f"| {o_que} | {a} | {b} | {'ok' if a == b else 'FALHA'} |"
          for o_que, a, b in conferencias],
        "",
        "## O tempo de cada importação",
        "",
        "Nenhum requisito limita esse tempo: ele fica aqui só como registro. Ele inclui ler o "
        "relatório, cadastrar os parceiros novos, gravar e calcular os segmentos da semana, "
        "tudo numa transação.",
        "",
        f"As {len(tempos)} importações levaram {_decimal(sum(segundos) / 60)} minutos. A mediana "
        f"foi de {_decimal(statistics.median(segundos))} s, o p95, de {_decimal(p95)} s, e a mais "
        f"demorada levou {_decimal(max(segundos))} s. O maior relatório teve {_mil(maior)} caracteres, e o limite é "
        "de 500.000.",
        "",
        "| Semana | Início | Linhas | Caracteres | Tempo |",
        "|--:|---|--:|--:|--:|",
        *[f"| {n + 1} | {tempos[n][0]:%d/%m/%Y} | {_mil(tempos[n][1])} | {_mil(tempos[n][3])} | "
          f"{_decimal(tempos[n][2])} s |" for n in marcos],
    ]) + "\n"


def principal() -> int:
    p = argparse.ArgumentParser(description="Importa a carga máxima pela API (RNF04).")
    p.add_argument("--origem", default="gih_medicao", help="o banco com a massa, só para leitura")
    p.add_argument("--banco", default="gih_importacao", help="o banco que recebe as importações")
    p.add_argument("--relatorio",
                   default=str(RAIZ / "docs" / "medicoes" / "importacao-10000-52.md"))
    args = p.parse_args()
    de_trabalho = urlsplit(_url_base()).path.lstrip("/")
    if args.banco in (de_trabalho, args.origem):
        raise SystemExit("O banco da importação é recriado: ele não pode ser o de trabalho nem "
                         "o da origem.")
    url = _url_medicao(args.banco)

    print(f"lendo a massa de {args.origem} ...")
    origem = ler_registros(_url_medicao(args.origem))
    if not origem:
        raise SystemExit(f"O {args.origem} está vazio. Rode antes o medir_painel.py.")
    print(f"  {_mil(len(origem))} registros")
    print(f"recriando o banco {args.banco} ...")
    _recriar_banco(url)
    # Antes de qualquer import de `app`: a engine nasce no import, lendo a configuração.
    os.environ["DATABASE_URL"] = url

    from fastapi.testclient import TestClient
    from sqlalchemy import func, select

    from app.db import Sessao
    from app.main import app

    login, senha = criar_gestor()
    tempos: list[tuple[date, int, float, int]] = []
    with TestClient(app) as cliente:
        entrada = cliente.post("/api/sessao", json={"login": login, "senha": senha})
        if entrada.status_code != 201:
            raise SystemExit(f"A autenticação respondeu {entrada.status_code}.")
        for (inicio, fim), grupo in groupby(origem, key=lambda r: (r[0], r[1])):
            registros = list(grupo)
            demorou, caracteres = importar(cliente, inicio, fim, registros)
            tempos.append((inicio, len(registros), demorou, caracteres))
            print(f"  semana {len(tempos):2d}, de {inicio:%d/%m/%Y}: {_mil(len(registros))} "
                  f"linhas em {demorou:.1f} s")
        print("conferindo cada registro ...")
        conferencias = conferir(cliente, origem, url)
        cliente.delete("/api/sessao")

    with Sessao() as s:
        versao_pg = s.scalar(select(func.version())).split(",")[0]
    ambiente = {
        "Data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "Versão do sistema": app.version,
        "Origem": f"`{args.origem}`, só para leitura",
        "Banco": f"`{args.banco}` — **separado do banco de trabalho**, recriado a cada execução",
        "PostgreSQL": versao_pg,
        "Python": sys.version.split()[0],
        "Aplicação": "em processo, pelo `TestClient`: as rotas, a sessão e o perfil de verdade",
    }
    destino = Path(args.relatorio)
    destino.write_text(montar(tempos, conferencias, ambiente), encoding="utf-8", newline="\n")

    print()
    for o_que, esperado, voltou in conferencias:
        print(f"  {'ok   ' if esperado == voltou else 'FALHA'} {o_que}: {voltou}"
              + ("" if esperado == voltou else f" (esperado: {esperado})"))
    certas = sum(a == b for _, a, b in conferencias)
    print(f"\nResultado: {certas} de {len(conferencias)} conferências passaram.")
    print(f"relatório em {os.path.relpath(destino, RAIZ)}")
    return 0 if certas == len(conferencias) else 1


if __name__ == "__main__":
    raise SystemExit(principal())
