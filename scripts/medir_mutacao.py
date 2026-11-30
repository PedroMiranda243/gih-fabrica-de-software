"""Mede o efeito da taxa de mutação no plano do otimizador (ADR-011, H49).

O genético usa **uma mutação por filho**, em média. Este script refaz a comparação
que levou a essa escolha: as mesmas buscas com quase nenhuma, uma, duas e quatro
mutações por filho, e o resto igual. O que se compara é o **ganho do plano**, contra
o melhor dos dois planos gulosos. Aqui, o tempo não importa.

**As buscas rodam no C++**, com OpenMP. O plano é o mesmo do Python em qualquer
modo e com qualquer número de threads (ADR-011), e em Python seriam horas.

**As campanhas são sintéticas, sem banco**: a de `gih_nucleo.cenario`, a mesma da
tela de benchmark, e três variações com as restrições de `medir_otimizador.py`.
Elas servem para comparar as taxas entre si. O ganho do otimizador nas campanhas que
a API monta é o de `docs/medicoes/otimizador.md`.

**Quase nenhuma, e não zero.** O núcleo não aceita uma taxa menor que uma parte por
milhão por gene: pedir zero dá uma mutação a cada 500 filhos, com 2.000 parceiros.
Com isso, sobra praticamente só o cruzamento, e dá para ver quanto ele faz sozinho.

Uso, da raiz do repositório:

    docker build -t gih-nucleo nucleo
    docker run --rm -v "$PWD:/repo" -w /repo gih-nucleo python scripts/medir_mutacao.py
"""
from __future__ import annotations

import argparse
import math
import statistics
import sys
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "nucleo"))

from gih_nucleo import Instancia, avaliar, cenario, nativo, serial  # noqa: E402
from gih_nucleo.guloso import GANHO, RAZAO, guloso  # noqa: E402

MUTACOES = (0, 1, 2, 4)
ROTULO = {0: "Quase nenhuma", 1: "**1, a usada**", 2: "2", 4: "4"}
PARCEIROS = (500, 2000)
REDES = (42, 7, 2026)  # as de `medir_otimizador.py`
SEMENTES = (1, 2, 3, 4, 5)


def _com(inst: Instancia, orcamento: int, maximo_acoes: int, cauda: float = 0.0) -> Instancia:
    """A mesma rede com outras restrições e sem cota de categoria."""
    return replace(
        inst,
        orcamento=orcamento,
        maximo_acoes=maximo_acoes,
        minimo_categoria=(0,) * cenario.CATEGORIAS,
        maximo_categoria=(maximo_acoes,) * cenario.CATEGORIAS,
        minimo_cauda=math.ceil(maximo_acoes * cauda),
    )


# As três primeiras têm as restrições de `medir_otimizador.py`, em centavos; a
# cota de categoria, que lá sai da maior categoria da base, só existe na última.
CAMPANHAS = (
    ("orçamento aperta", lambda inst: _com(inst, 300_000, 60)),
    ("máximo de ações aperta", lambda inst: _com(inst, 5_000_000, 30)),
    ("com cota da cauda longa", lambda inst: _com(inst, 1_200_000, 45, 0.3)),
    ("a do benchmark, com todas as cotas", lambda inst: inst),
)


def medir(parceiros: int, ajustar, executavel: str) -> dict[int, list[float]]:
    """A melhora de cada busca sobre o melhor guloso, em fração, por taxa.

    Cada posição da lista é a mesma rede com a mesma semente em todas as taxas.
    """
    melhoras: dict[int, list[float]] = {m: [] for m in MUTACOES}
    for rede in REDES:
        inst = ajustar(cenario.sintetico(parceiros, 5, rede))
        melhor_guloso = max(avaliar(inst, guloso(inst, c)).ganho for c in (RAZAO, GANHO))
        for semente in SEMENTES:
            for mutacoes in MUTACOES:
                r = nativo.otimizar(
                    inst,
                    semente=semente,
                    mutacoes_por_filho=mutacoes,
                    modo="openmp",
                    threads=nativo.nucleos_fisicos(),
                    executavel=executavel,
                )
                melhoras[mutacoes].append(r.avaliacao.ganho / melhor_guloso - 1)
    return melhoras


# ------------------------------------------------------------ o relatório
def _mil(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%".replace(".", ",")


def _celula(valores: list[float]) -> str:
    return f"+{_pct(statistics.median(valores))} ({_pct(min(valores))} a {_pct(max(valores))})"


def _tabela(cabecalho: list[str], linhas: list[list[str]]) -> list[str]:
    alinhamento = ["---"] + ["--:"] * (len(cabecalho) - 1)
    return [f"| {' | '.join(linha)} |" for linha in (cabecalho, alinhamento, *linhas)]


def montar_relatorio(
    resultados: list[tuple[str, int, dict[int, list[float]]]], compilador: str
) -> str:
    por_celula = len(REDES) * len(SEMENTES)
    taxas = [ROTULO[m] for m in MUTACOES]

    disputas = []
    for outra in (m for m in MUTACOES if m != 1):
        pares = [
            par
            for _, _, melhoras in resultados
            for par in zip(melhoras[1], melhoras[outra], strict=True)
        ]
        disputas.append([
            ROTULO[outra],
            str(sum(uma > dela for uma, dela in pares)),
            str(sum(uma == dela for uma, dela in pares)),
            str(sum(uma < dela for uma, dela in pares)),
        ])

    return "\n".join([
        "# Medição da taxa de mutação — H49",
        "",
        "> Gerado por `scripts/medir_mutacao.py`. **Não edite à mão**: número escrito à mão não é "
        "evidência. Para atualizar, rode o comando abaixo de novo.",
        "",
        "O genético usa **uma mutação por filho**, em média (ADR-011). Aqui, as mesmas buscas rodam "
        "com outras taxas e o resto igual. O que se compara é o ganho do plano, contra o **melhor "
        "dos dois planos gulosos**. Eles estão na população inicial, e o genético nunca fica abaixo "
        "deles.",
        "",
        "## Ambiente",
        "",
        "| Item | Valor |",
        "|---|---|",
        f"| Data | {datetime.now(timezone.utc):%d/%m/%Y %H:%M}, em UTC |",
        "| Campanhas | sintéticas, de `gih_nucleo.cenario`, com 5 ações e redes geradas com as "
        f"sementes {', '.join(map(str, REDES))} |",
        f"| Sementes de busca | {', '.join(map(str, SEMENTES))} |",
        f"| Genético | população {serial.POPULACAO}, {serial.GERACOES} gerações, "
        f"{serial.PARTIDAS} partidas |",
        f"| Núcleo | C++ com OpenMP, {compilador}. O plano é o mesmo em qualquer modo (ADR-011) |",
        "",
        "## Como reproduzir",
        "",
        "```bash",
        "docker build -t gih-nucleo nucleo",
        'docker run --rm -v "$PWD:/repo" -w /repo gih-nucleo python scripts/medir_mutacao.py',
        "```",
        "",
        "Com as mesmas sementes, os resultados são sempre os mesmos. Só a data muda, e o compilador, "
        "se a imagem mudar.",
        "",
        "## O ganho sobre o melhor plano guloso",
        "",
        f"Cada célula resume {por_celula} buscas ({len(REDES)} redes × {len(SEMENTES)} sementes): a "
        "mediana e, entre parênteses, a faixa do menor ao maior.",
        "",
        *_tabela(["Campanha", "Parceiros", *taxas], [
            [nome, _mil(n), *(_celula(melhoras[m]) for m in MUTACOES)]
            for nome, n, melhoras in resultados
        ]),
        "",
        "**As que não saíram do plano guloso.** Das mesmas buscas, quantas terminaram com o ganho "
        "do melhor guloso:",
        "",
        *_tabela(["Campanha", "Parceiros", *taxas], [
            [
                nome,
                _mil(n),
                *(f"{sum(x == 0 for x in melhoras[m])} de {por_celula}" for m in MUTACOES),
            ]
            for nome, n, melhoras in resultados
        ]),
        "",
        "## Uma mutação contra as outras taxas",
        "",
        f"As {len(resultados) * por_celula} buscas com uma mutação, cada uma contra a busca igual "
        "(a mesma campanha, a mesma rede e a mesma semente) com outra taxa:",
        "",
        *_tabela(["Uma mutação contra", "Ganho maior", "Ganho igual", "Ganho menor"], disputas),
        "",
        "- **Quase nenhuma** é o menor valor que o núcleo aceita, uma parte por milhão por gene. "
        "Sobra praticamente só o cruzamento, e a coluna mostra quanto ele faz sozinho.",
        "- **O ganho igual** não quer dizer que o plano seja o ótimo: as duas buscas podem ter "
        "parado no mesmo plano guloso.",
        "",
    ])


def main() -> None:
    p = argparse.ArgumentParser(description="Mede o efeito da taxa de mutação (H49).")
    p.add_argument("--executavel", help="padrão: o de `nativo.localizar()`")
    p.add_argument("--relatorio", default=str(RAIZ / "docs" / "medicoes" / "mutacao.md"))
    args = p.parse_args()

    executavel = args.executavel or nativo.localizar()
    capacidades = nativo.capacidades(executavel)
    if "openmp" not in capacidades.modos:
        raise SystemExit("Este executável foi compilado sem OpenMP: a medição levaria muito tempo.")

    resultados = []
    for parceiros in PARCEIROS:
        for nome, ajustar in CAMPANHAS:
            print(f"{_mil(parceiros)} parceiros, {nome}", flush=True)
            resultados.append((nome, parceiros, medir(parceiros, ajustar, executavel)))

    destino = Path(args.relatorio)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        montar_relatorio(resultados, capacidades.compilador), encoding="utf-8", newline="\n"
    )
    print(f"Relatório em {destino}")


if __name__ == "__main__":
    main()
