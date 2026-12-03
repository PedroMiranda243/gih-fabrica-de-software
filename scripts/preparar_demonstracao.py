"""Monta os dados da demonstração pela API — história H117.

A base recriada tem os parceiros, as semanas e o modelo treinado, mas não tem o que as
cenas mostram: as contas, os benchmarks, os planos e as mensagens. Este roteiro cria isso
pela API, com sessão e perfil, como uma pessoa faria pelas telas. **Os planos, os tempos e
os textos são calculados de verdade**, e só as contas são inventadas.

1. **As contas**, uma por perfil, com nomes que deixam claro que são da demonstração. A de
   Parceiro fica ligada ao parceiro de maior faturamento.
2. **Os benchmarks** com 500, 10.000 e 2.000 parceiros, nesta ordem, para o de 2.000 ser o
   mais recente. Eles vêm antes do assistente, porque os dois usam a GPU.
3. **Três planos**: um pequeno, para as mensagens, e dois bem diferentes, para a comparação.
4. **As mensagens** do plano pequeno, que ficam pendentes.

No fim, ele procura no último plano quem serve para a história do vídeo vertical: um
parceiro **fora do Top, em risco e com uma ação**. Se ninguém servir, ele avisa, e a
história muda. Os dados não mudam.

**Não apaga nada.** Rode uma vez, numa base recém-recriada: se já houver contas da
demonstração, benchmarks ou planos, ele para antes de criar qualquer coisa.

As senhas vêm do ambiente e nunca aparecem na saída. Uso, da raiz do repositório, com a GPU
e o assistente no ar:

    GIH_ADMIN_SENHA=... GIH_DEMO_SENHA=... \
        api/.venv/Scripts/python scripts/preparar_demonstracao.py
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import date, timedelta
from decimal import Decimal

import httpx

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WEB = "http://localhost:5173"
CONTAS = {
    "gestora": ("Gestora da Demonstração", "GESTOR"),
    "analista": ("Analista da Demonstração", "ANALISTA"),
    "parceiro": ("Parceiro da Demonstração", "PARCEIRO"),
    "adm": ("Administração da Demonstração", "ADMINISTRADOR"),
}
BENCHMARKS = (500, 10_000, 2_000)
ACOES, REPETICOES = 5, 3
# O pequeno gera as mensagens. Os outros dois mudam o orçamento e o máximo de ações: com o
# mesmo máximo, o plano pode sair igual.
PLANOS = (
    {"orcamento": "3000.00", "maximo_acoes": 8, "cota_cauda_longa": "0.3"},
    {"orcamento": "6000.00", "maximo_acoes": 25, "cota_cauda_longa": "0.3"},
    {"orcamento": "12000.00", "maximo_acoes": 45, "cota_cauda_longa": "0.3"},
)
# Na cota do último plano, quanto vai no mínimo para a categoria com mais parceiros.
MINIMO_DA_CATEGORIA = "0.1"


def entrar(login: str, senha: str) -> httpx.Client:
    cliente = httpx.Client(base_url=WEB, timeout=120)
    r = cliente.post("/api/sessao", json={"login": login, "senha": senha})
    if r.status_code != 201:
        cliente.close()
        # Uma tentativa só: cinco erros bloqueiam a entrada desta máquina.
        raise SystemExit(f"A conta {login} não entrou ({r.status_code}). Confira a senha.")
    return cliente


def pedir(cliente: httpx.Client, metodo: str, caminho: str, esperado: int = 200, **envio) -> dict:
    r = cliente.request(metodo, caminho, **envio)
    if r.status_code != esperado:
        raise SystemExit(f"{metodo} {caminho} respondeu {r.status_code}: {r.text[:300]}")
    return r.json()


def acompanhar(cliente: httpx.Client, caminho: str, limite_s: float) -> dict:
    """Espera a operação terminar, como a tela faz, e recusa a que não concluiu."""
    comeco = time.monotonic()
    while (corpo := pedir(cliente, "GET", caminho))["situacao"] == "EM_ANDAMENTO":
        if time.monotonic() - comeco > limite_s:
            raise SystemExit(f"{caminho} não terminou em {limite_s:.0f} s.")
        time.sleep(1)
    if corpo["situacao"] != "CONCLUIDA":
        raise SystemExit(f"{caminho} terminou em {corpo['situacao']}: {corpo.get('motivo')}")
    return corpo


def conferir_a_base(admin: httpx.Client, prefixo: str) -> None:
    usuarios = pedir(admin, "GET", f"/api/usuarios?busca={prefixo}.")
    usados = {f"{prefixo}.{x}" for x in CONTAS}
    if existentes := sorted(u["login"] for u in usuarios if u["login"] in usados):
        raise SystemExit(f"Já existem contas da demonstração: {', '.join(existentes)}.")
    for caminho, nome in (("/api/otimizacoes", "planos"), ("/api/benchmarks", "benchmarks")):
        if total := pedir(admin, "GET", f"{caminho}?tamanho=1")["total"]:
            raise SystemExit(f"A base já tem {total} {nome}. Use uma base recém-recriada.")


def criar_contas(admin: httpx.Client, prefixo: str, senha: str) -> httpx.Client:
    print("as contas")
    for sufixo, (nome, perfil) in CONTAS.items():
        if perfil == "PARCEIRO":
            continue  # Esta precisa do parceiro, que só o Gestor lista.
        pedir(admin, "POST", "/api/usuarios", 201, json={
            "login": f"{prefixo}.{sufixo}", "nome": nome, "senha": senha, "perfil": perfil})
        print(f"  {prefixo}.{sufixo} ({perfil})")
    gestora = entrar(f"{prefixo}.gestora", senha)
    maior = pedir(
        gestora, "GET", "/api/parceiros?tamanho=1&ordenar_por=faturamento&descendente=true",
    )["itens"][0]
    nome, perfil = CONTAS["parceiro"]
    pedir(admin, "POST", "/api/usuarios", 201, json={
        "login": f"{prefixo}.parceiro", "nome": nome, "senha": senha, "perfil": perfil,
        "parceiro_id": maior["id"]})
    print(f"  {prefixo}.parceiro (PARCEIRO, de {maior['nome']})")
    return gestora


def rodar_benchmarks(gestora: httpx.Client) -> None:
    print("os benchmarks, do menor ao maior e, por último, o do vídeo")
    for parceiros in BENCHMARKS:
        pedido = pedir(gestora, "POST", "/api/benchmarks", 202, json={
            "parceiros": parceiros, "acoes": ACOES, "repeticoes": REPETICOES})
        feito = acompanhar(gestora, f"/api/benchmarks/{pedido['id']}", 3600)
        tempos = []
        for c in feito["colunas"]:
            if c["situacao"] != "MEDIDA" or c["divergente"]:
                raise SystemExit(f"Com {parceiros} parceiros, {c['coluna']} não serve: "
                                 f"{c['situacao']}, divergente: {c['divergente']}.")
            tempos.append(f"{c['coluna']} {c['media_s']:.3f} s")
        if feito["disputada"]:
            raise SystemExit("Outro cálculo rodou junto do benchmark. Os tempos não servem.")
        print(f"  {parceiros} parceiros: {', '.join(tempos)}")


def calcular_planos(gestora: httpx.Client) -> list[dict]:
    print("os planos")
    estado = pedir(gestora, "GET", "/api/campanha")
    if not estado["pode_executar"]:
        raise SystemExit(f"A campanha não pode ser calculada: {estado['motivo_bloqueio']}")
    # O mesmo período que a tela sugere: a semana seguinte à das previsões.
    inicio = date.fromisoformat(estado["periodo_base"]["data_fim"]) + timedelta(days=1)
    datas = {"aplicacao_inicio": inicio.isoformat(),
             "aplicacao_fim": (inicio + timedelta(days=6)).isoformat()}
    maior = max(estado["categorias"], key=lambda x: x["elegiveis"], default=None)
    planos = []
    for n, parametros in enumerate(PLANOS):
        corpo = {**parametros, **datas}
        if n == len(PLANOS) - 1 and maior:
            corpo["cotas_categoria"] = [
                {"categoria_id": maior["id"], "minimo": MINIMO_DA_CATEGORIA}]
        pedido = pedir(gestora, "POST", "/api/otimizacoes", 202, json=corpo)
        plano = acompanhar(gestora, f"/api/otimizacoes/{pedido['id']}", 300)
        if not plano["viavel"]:
            raise SystemExit(f"O plano de R$ {parametros['orcamento']} não é viável: "
                             f"{plano['motivo']}")
        planos.append(plano)
        print(f"  plano {plano['id']}: {plano['acoes']} ações, custo de R$ "
              f"{plano['custo_total']} e ganho esperado de R$ {plano['uplift_total']} "
              f"({plano['modo']})")
    if planos[-1]["uplift_total"] == planos[-2]["uplift_total"]:
        raise SystemExit("Os dois últimos planos saíram iguais. Mude os parâmetros de PLANOS.")
    return planos


def gerar_mensagens(gestora: httpx.Client, plano: dict) -> None:
    print("as mensagens")
    pedido = pedir(gestora, "POST", "/api/mensagens/lotes", 202,
                   json={"tipo": "PLANO", "execucao_id": plano["id"]})
    lote = acompanhar(gestora, f"/api/mensagens/lotes/{pedido['id']}", 1800)
    print(f"  {lote['geradas']} mensagens pendentes, {lote['pelo_modelo']} delas escritas pelo "
          "modelo de linguagem")


def procurar_a_historia(gestora: httpx.Client, plano: dict) -> None:
    """Quem serve para o vídeo vertical: fora do Top, em risco e no plano."""
    print("a história do vídeo vertical")
    achados = []
    for item in plano["itens"]:
        if item["segmento"] != "EM_RISCO" or not item["cauda_longa"]:
            continue
        previsao = pedir(gestora, "GET", f"/api/parceiros/{item['parceiro_id']}/previsao")
        achados.append((previsao["probabilidade_queda"], item))
    if not achados:
        print("  ninguém está fora do Top, em risco e no plano: a história precisa mudar")
        return
    for chance, item in sorted(achados, key=lambda x: -x[0])[:5]:
        print(f"  {item['parceiro']}: {Decimal(str(chance)) * 100:.0f}% de chance de estar em "
              f"risco (estimativa), com a ação {item['acao']}, de R$ {item['custo']}")


def principal() -> int:
    p = argparse.ArgumentParser(description="Monta os dados da demonstração pela API (H117).")
    p.add_argument("--prefixo", default="demo", help="o começo do login das contas")
    args = p.parse_args()
    senha_admin, senha = os.environ.get("GIH_ADMIN_SENHA"), os.environ.get("GIH_DEMO_SENHA")
    if not senha_admin or not senha:
        raise SystemExit("Informe GIH_ADMIN_SENHA e GIH_DEMO_SENHA.")

    admin = entrar(os.environ.get("GIH_ADMIN_LOGIN", "admin"), senha_admin)
    try:
        conferir_a_base(admin, args.prefixo)
        gestora = criar_contas(admin, args.prefixo, senha)
    finally:
        admin.delete("/api/sessao")
        admin.close()
    try:
        rodar_benchmarks(gestora)
        planos = calcular_planos(gestora)
        gerar_mensagens(gestora, planos[0])
        procurar_a_historia(gestora, planos[-1])
    finally:
        gestora.delete("/api/sessao")
        gestora.close()
    print("\nPronto. Agora confira com o scripts/conferir_demonstracao.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
