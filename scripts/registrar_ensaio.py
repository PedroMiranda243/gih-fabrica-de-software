"""Guarda o registro do ensaio da equipe como ele está na issue — história H117.

O enunciado da Sprint 12 pede o registro do ensaio completo. Quem conta o que aconteceu é
quem participou: a ata e os registros individuais são comentários da issue, cada um feito
pela própria conta. Este script só os copia para a evidência.

**O texto não muda.** Cada registro vai com o autor, a data, o link e o texto inteiro, e
diz se foi editado depois. O script também separa o que pode enganar quem lê:

- **o modelo sem preencher não é registro**, mesmo que alguém o tenha publicado;
- **os campos vazios** ficam listados, e ninguém os completa;
- **dois registros com o mesmo texto**, de pessoas diferentes, ficam marcados. Eles não
  provam duas participações;
- **quem não escreveu aparece como "sem registro"**, e não como ausente. A falta do
  comentário não diz se a pessoa participou.

Sem a ata, ele grava o que encontrou e termina com erro.

Precisa do `gh` autenticado. Uso, da raiz do projeto, depois do ensaio:

    python scripts/registrar_ensaio.py --saida docs/entrega/evidencias/sprint12
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from registrar_revisoes import REPOSITORIO, _local

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ISSUE = 354
# Os dois modelos da issue: a primeira linha de cada um e os campos dele.
MODELOS = {
    "ata": ("Ata do ensaio", (
        "Data", "Início e fim", "Quem participou e a função de cada pessoa",
        "Commit do sistema usado", "Preparação do ambiente", "Banco e serviços conferidos",
        "Tempo total",
    )),
    "individual": ("Registro individual", (
        "Data do ensaio", "O que eu fiz", "Problemas que encontrei", "O que vou ajustar",
    )),
}
EQUIPE = {
    "ingrydaraujob": "Ingryd Vitoria de Araújo Barbosa",
    "joaopfranca04": "João Pedro Nunes de França",
    "mihaeldatoman": "Marcio Maycom",
    "PedroMiranda243": "Pedro Miranda",
    "ThiagojFalcao": "Thiago José Falcão de Freitas",
}


def linhas_de(texto: str) -> list[str]:
    """As linhas com algum texto, sem a marca do bloco de código e sem a formatação."""
    limpas = (re.sub(r"[*_`#>]", "", x).strip() for x in texto.splitlines())
    return [x for x in limpas if x]


def tipo_de(texto: str) -> str | None:
    linhas = linhas_de(texto)
    for tipo, (titulo, _) in MODELOS.items():
        if linhas and linhas[0].lower().rstrip(":") == titulo.lower():
            return tipo
    return None


def respostas(tipo: str, texto: str) -> dict[str, str]:
    """O que foi escrito em cada campo: na mesma linha ou nas seguintes, até o próximo campo."""
    campos = {c.lower(): c for c in MODELOS[tipo][1]}
    saida = dict.fromkeys(MODELOS[tipo][1], "")
    atual = None
    for linha in linhas_de(texto)[1:]:
        nome, dois_pontos, resto = linha.partition(":")
        if dois_pontos and nome.strip().lower() in campos:
            atual = campos[nome.strip().lower()]
            saida[atual] = resto.strip()
        elif linha.startswith("|"):
            atual = None  # As tabelas da ata são conferidas à parte.
        elif atual is not None:
            saida[atual] = f"{saida[atual]} {linha}".strip()
    return saida


def linhas_de_tabela(texto: str) -> int:
    """Quantas linhas das tabelas foram preenchidas, sem os títulos e os separadores."""
    titulos = {"Bloco", "Problema"}
    preenchidas = 0
    for linha in linhas_de(texto):
        if not linha.startswith("|"):
            continue
        celulas = [c.strip() for c in linha.strip("|").split("|")]
        separador = all(re.fullmatch(r":?-+:?", c) for c in celulas if c)
        if any(celulas) and not separador and celulas[0] not in titulos:
            preenchidas += 1
    return preenchidas


def comentarios(issue: int) -> tuple[str, list[dict]]:
    r = subprocess.run(
        ["gh", "issue", "view", str(issue), "-R", REPOSITORIO, "--json", "url,comments"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if r.returncode:
        raise SystemExit(f"O gh falhou: {r.stderr.strip()}")
    lido = json.loads(r.stdout)
    return lido["url"], lido["comments"]


def registro(issue: int, lidos: list[dict]) -> dict:
    registros, sem_preencher, outros = [], [], 0
    for c in sorted(lidos, key=lambda x: x["createdAt"]):
        autor, texto = c["author"]["login"], c["body"]
        tipo = tipo_de(texto)
        if tipo is None:
            outros += 1
            continue
        escrito = respostas(tipo, texto)
        tabelas = linhas_de_tabela(texto) if tipo == "ata" else 0
        if not any(escrito.values()) and not tabelas:
            sem_preencher.append({"autor": autor, "link": c["url"]})
            continue
        vazios = [campo for campo, valor in escrito.items() if not valor]
        if tipo == "ata" and not tabelas:
            vazios.append("As tabelas")
        registros.append({
            "tipo": tipo, "autor": autor, "nome": EQUIPE.get(autor, autor),
            "em": _local(c["createdAt"]).isoformat(timespec="minutes"),
            "editado": bool(c.get("includesCreatedEdit")), "link": c["url"],
            "campos_vazios": vazios, "texto": texto,
        })

    individuais = [r for r in registros if r["tipo"] == "individual"]
    for r in individuais:
        # Compara tudo, menos o espaço, as maiúsculas e a formatação.
        igual = [x["autor"] for x in individuais if x["autor"] != r["autor"]
                 and linhas_de(x["texto"].lower()) == linhas_de(r["texto"].lower())]
        if igual:
            r["mesmo_texto_de"] = igual
    escreveram = {r["autor"] for r in individuais}
    return {
        "issue": issue,
        "registros": registros,
        "modelos_sem_preencher": sem_preencher,
        "outros_comentarios": outros,
        "sem_registro_individual": [n for login, n in EQUIPE.items() if login not in escreveram],
    }


def em_texto(dados: dict, url: str) -> str:
    saida = [
        "Registro do ensaio da equipe — copiado do GitHub, sem mudar o texto",
        url,
        f"gerado em {datetime.now():%d/%m/%Y %H:%M} por scripts/registrar_ensaio.py",
    ]
    for r in dados["registros"]:
        titulo = "ATA" if r["tipo"] == "ata" else "REGISTRO INDIVIDUAL"
        quando = datetime.fromisoformat(r["em"])
        saida += ["", "=" * 78,
                  f"{titulo} — {r['nome']} (@{r['autor']}), em {quando:%d/%m/%Y às %H:%M}"
                  + (", editado depois" if r["editado"] else ""), r["link"]]
        if r["campos_vazios"]:
            saida.append(f"Campos vazios: {', '.join(r['campos_vazios'])}")
        if r.get("mesmo_texto_de"):
            saida.append(f"ATENÇÃO: o mesmo texto de {', '.join(r['mesmo_texto_de'])}")
        saida += ["-" * 78, r["texto"].strip()]
    saida += ["", "=" * 78, "Sem registro individual: "
              + (", ".join(dados["sem_registro_individual"]) or "ninguém")]
    if dados["modelos_sem_preencher"]:
        saida.append("Modelos publicados sem preencher, que não contam: "
                     + ", ".join(m["autor"] for m in dados["modelos_sem_preencher"]))
    saida.append(f"Outros comentários na issue: {dados['outros_comentarios']}")
    return "\n".join(saida) + "\n"


def principal() -> int:
    p = argparse.ArgumentParser(description="Copia o registro do ensaio da issue (H117).")
    p.add_argument("--saida", required=True, help="pasta das evidências da entrega")
    p.add_argument("--issue", type=int, default=ISSUE)
    args = p.parse_args()

    url, lidos = comentarios(args.issue)
    dados = registro(args.issue, lidos)
    pasta = Path(args.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "ensaio.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    relatorio = em_texto(dados, url)
    (pasta / "ensaio.txt").write_text(relatorio, encoding="utf-8", newline="\n")
    print(relatorio)

    if not any(r["tipo"] == "ata" for r in dados["registros"]):
        print("Ainda não há uma ata preenchida na issue.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
