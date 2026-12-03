"""Confere se o sistema está pronto para a demonstração — história H117.

Antes do ensaio e de cada gravação, é preciso saber se os serviços estão no ar, se a
versão é a certa e se a base tem o que as cenas mostram. Descobrir no meio da gravação
que o assistente está fora do ar ou que falta um plano custa a gravação inteira.

**Não muda dados de negócio.** O roteiro só consulta, com a conta do Gestor da
demonstração. A entrada e a saída dessa conta ficam na auditoria. Se a senha for
recusada, ele para na hora: tentar de novo poderia bloquear a entrada de todos.

Uso, da raiz do repositório, com a GPU e o assistente no ar. A conta é a `demo.gestora`, ou
a que estiver em `GIH_DEMO_LOGIN`:

    GIH_DEMO_SENHA=... api/.venv/Scripts/python scripts/conferir_demonstracao.py \
        --versao 1.0.0 --aquecer

O `--aquecer` faz uma pergunta ao assistente antes de conferir. O modelo só vai para a
memória na primeira pergunta, e sai dela depois de alguns minutos parado. As perguntas não
são gravadas. Logo depois de ligar o sistema, ele espera até um minuto pelos serviços.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conferir_acesso_remoto import Conferencias, docker, titulo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WEB = "http://localhost:5173"
API = "http://localhost:8000"
SERVICOS = ("postgres", "api", "web", "ollama")
ESPERA_S = 60
PERGUNTA = "Qual foi o faturamento total da rede na última semana?"
COLUNAS = ("PYTHON", "CPP_SERIAL", "OPENMP", "GPU")

# O que as cenas mostram. O benchmark mais recente é o de 2.000, que é o do vídeo, e os
# outros dois tamanhos montam o gráfico de escalabilidade.
PERIODOS_MINIMOS = 8
PLANOS_MINIMOS = 2
MENSAGENS_MINIMAS = 6
TAMANHOS_DO_BENCHMARK = {500, 2_000, 10_000}
TAMANHO_DO_VIDEO = 2_000


def esperar_o_sistema() -> None:
    """Espera a API e a interface responderem. Se passar do limite, as conferências dizem."""
    limite = time.monotonic() + ESPERA_S
    for base in (API, WEB):
        while time.monotonic() < limite:
            try:
                if httpx.get(f"{base}/api/health", timeout=5).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(2)


def servicos(c: Conferencias, versao: str | None) -> None:
    titulo("1. Os serviços e a versão")
    esperar_o_sistema()
    no_ar = {
        s["Service"]: s.get("State")
        for s in (json.loads(linha) for linha in docker("ps", "--format", "json").stdout.splitlines()
                  if linha.strip().startswith("{"))
    }
    for nome in SERVICOS:
        c.confere(f"o serviço `{nome}` está no ar", no_ar.get(nome) == "running",
                  no_ar.get(nome, "parado"))
    for base, quem in ((API, "pela API"), (WEB, "pela interface")):
        try:
            saude = httpx.get(f"{base}/api/health", timeout=10).json()
        except (httpx.HTTPError, ValueError) as e:
            c.confere(f"o sistema responde {quem}", False, type(e).__name__)
            continue
        c.confere(f"{quem}, o sistema e o banco respondem",
                  (saude.get("status"), saude.get("banco")) == ("ok", "ok"), saude)
        if versao:
            c.confere(f"{quem}, a versão é a {versao}", saude.get("versao") == versao,
                      saude.get("versao"))


def entrar() -> httpx.Client:
    login = os.environ.get("GIH_DEMO_LOGIN") or "demo.gestora"
    senha = os.environ.get("GIH_DEMO_SENHA")
    if not senha:
        raise SystemExit("Informe GIH_DEMO_SENHA, a senha do Gestor da demonstração.")
    cliente = httpx.Client(base_url=WEB, timeout=60)
    entrada = cliente.post("/api/sessao", json={"login": login, "senha": senha})
    if entrada.status_code != 201:
        cliente.close()
        # Uma tentativa só: cinco erros bloqueiam a entrada desta máquina.
        raise SystemExit(
            f"A conta da demonstração não entrou ({entrada.status_code}). "
            "Confira a senha antes de rodar de novo."
        )
    return cliente


def ler(cliente: httpx.Client, caminho: str) -> dict:
    r = cliente.get(caminho)
    if r.status_code != 200:
        raise SystemExit(f"{caminho} respondeu {r.status_code}.")
    return r.json()


def painel_e_modelo(c: Conferencias, cliente: httpx.Client) -> None:
    titulo("2. O painel e o modelo")
    periodos = ler(cliente, "/api/painel/recortes")["periodos"]
    c.confere(f"há pelo menos {PERIODOS_MINIMOS} semanas na base",
              len(periodos) >= PERIODOS_MINIMOS, len(periodos))
    em_risco = ler(cliente, "/api/parceiros?segmento=EM_RISCO&tamanho=1")["total"]
    c.confere("há parceiros em risco para mostrar", em_risco > 0, em_risco)

    modelo = ler(cliente, "/api/modelo")
    c.confere("há previsões em uso", modelo["versao_em_uso"] is not None)
    c.confere("as previsões são da semana mais recente", not modelo["desatualizado"])
    c.confere("o treino pode ser iniciado", modelo["pode_treinar"], modelo["motivo_bloqueio"])
    print(f"       em uso: {modelo['versao_em_uso']} (origem: {modelo['origem']})")


def campanha(c: Conferencias, cliente: httpx.Client) -> None:
    titulo("3. A campanha")
    estado = ler(cliente, "/api/campanha")
    c.confere("a campanha pode ser calculada", estado["pode_executar"], estado["motivo_bloqueio"])
    modos = {m["modo"]: m for m in estado["modos"]}
    for modo, dados in modos.items():
        c.confere(f"o modo {modo} está disponível", dados["disponivel"], dados["motivo"])
    c.confere("o modo automático é a GPU", estado["modo_automatico"] == "GPU",
              estado["modo_automatico"])
    ativas = [a["nome"] for a in estado["acoes"] if a["ativa"]]
    c.confere("o catálogo tem ações ativas", bool(ativas))
    execucoes = ler(cliente, "/api/otimizacoes?tamanho=50")["itens"]
    planos = [e for e in execucoes if e["situacao"] == "CONCLUIDA" and e["viavel"]]
    c.confere(f"há pelo menos {PLANOS_MINIMOS} planos para comparar",
              len(planos) >= PLANOS_MINIMOS, len(planos))
    if len(planos) >= PLANOS_MINIMOS:
        # Com o mesmo plano dos dois lados, a tela de comparação só mostra "igual".
        c.confere("os dois planos mais recentes são diferentes",
                  planos[0]["uplift_total"] != planos[1]["uplift_total"])
    print(f"       {estado['elegiveis']} parceiros elegíveis e {len(ativas)} ações ativas")


def benchmark(c: Conferencias, cliente: httpx.Client) -> None:
    titulo("4. O benchmark")
    estado = ler(cliente, "/api/benchmark")
    colunas = {x["coluna"]: x for x in estado["colunas"]}
    for nome in COLUNAS:
        coluna = colunas.get(nome, {})
        c.confere(f"o modo {nome} está disponível", bool(coluna.get("disponivel")),
                  coluna.get("motivo", "não existe"))
    feitos = [e for e in ler(cliente, "/api/benchmarks?tamanho=50")["itens"]
              if e["situacao"] == "CONCLUIDA"
              and {x["coluna"] for x in e["colunas"] if x["situacao"] == "MEDIDA"} == set(COLUNAS)]
    tamanhos = {e["parametros"]["parceiros"] for e in feitos}
    c.confere("os três tamanhos têm uma medição com os quatro modos",
              tamanhos >= TAMANHOS_DO_BENCHMARK, sorted(tamanhos))
    if not feitos:
        return
    ultimo = feitos[0]
    c.confere(f"a medição mais recente é a de {TAMANHO_DO_VIDEO} parceiros",
              ultimo["parametros"]["parceiros"] == TAMANHO_DO_VIDEO,
              ultimo["parametros"]["parceiros"])
    divergentes = [x["coluna"] for x in ultimo["colunas"] if x["divergente"]]
    c.confere("nela, nenhum modo passa da tolerância do ganho", not divergentes, divergentes)
    c.confere("nela, nenhum outro cálculo rodou junto", ultimo["disputada"] is False,
              ultimo["disputada"])


def mensagens_e_assistente(c: Conferencias, cliente: httpx.Client, aquecer: bool) -> None:
    titulo("5. As mensagens e o assistente")
    pendentes = ler(cliente, "/api/mensagens?tamanho=1")["total"]
    c.confere(f"há pelo menos {MENSAGENS_MINIMAS} mensagens para aprovar",
              pendentes >= MENSAGENS_MINIMAS, pendentes)
    estado = ler(cliente, "/api/assistente")["assistente"]
    c.confere("o assistente está disponível", estado["disponivel"], estado["motivo"])

    if aquecer:
        print("       fazendo uma pergunta, para carregar o modelo ...")
        comeco = time.monotonic()
        r = cliente.post("/api/assistente/perguntas", json={"texto": PERGUNTA}, timeout=300)
        situacao = r.json().get("situacao") if r.status_code == 200 else r.status_code
        c.confere("o assistente responde a uma pergunta sobre os dados",
                  situacao == "RESPONDIDA", situacao)
        print(f"       a resposta levou {time.monotonic() - comeco:.1f} s")

    # Depois de alguns minutos parado, o modelo sai da memória, e a primeira resposta
    # demora bem mais. Para gravar, ele precisa estar carregado.
    carregados = docker("exec", "-T", "ollama", "ollama", "ps")
    linhas = carregados.stdout.splitlines()[1:]
    do_modelo = next((x for x in linhas if x.split()[:1] == [estado["modelo"]]), "")
    c.confere("o modelo do assistente está carregado", bool(do_modelo),
              "faça uma pergunta ao assistente antes de gravar")
    if do_modelo:
        c.confere("e roda inteiro na GPU", "100% GPU" in do_modelo, do_modelo.strip())


def principal() -> int:
    p = argparse.ArgumentParser(description="Confere se o sistema está pronto para a demonstração.")
    p.add_argument("--versao", help="a versão que precisa estar no ar, como 1.0.0")
    p.add_argument("--aquecer", action="store_true",
                   help="faz uma pergunta ao assistente, para carregar o modelo")
    args = p.parse_args()

    c = Conferencias()
    servicos(c, args.versao)
    cliente = entrar()
    try:
        painel_e_modelo(c, cliente)
        campanha(c, cliente)
        benchmark(c, cliente)
        mensagens_e_assistente(c, cliente, args.aquecer)
    finally:
        cliente.delete("/api/sessao")
        cliente.close()

    print(f"\nResultado: {c.passaram} de {c.passaram + c.falharam} conferências passaram.")
    return 1 if c.falharam else 0


if __name__ == "__main__":
    raise SystemExit(principal())
