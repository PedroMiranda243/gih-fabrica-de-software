"""Registra como o repositório está organizado no GitHub (H115).

Lê a situação pela API do GitHub e grava o `repositorio.json` da entrega. **O
registro mostra o que existe, e não o que se queria**: se a `main` não exige os
testes para mesclar, ou se nenhum PR tem aprovação, é isso que aparece. O script
só lê: não muda nada no repositório.

**As issues de cada marco são contadas na lista de issues.** O contador que a
API devolve no marco soma os Pull Requests às issues, e o da Sprint 09 não
batia com a lista.

Precisa do `gh` autenticado, com permissão de administrador para ler a proteção
da `main`. Uso, da raiz do projeto:

    python scripts/registrar_repositorio.py --saida docs/entrega/evidencias/sprint11
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REPOSITORIO = "PedroMiranda243/gih-fabrica-de-software"

# O que se espera achar na raiz ou em .github/, conferido na main do remoto.
ARQUIVOS = [
    "README.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE", "CLAUDE.md", ".gitignore",
    ".gitattributes", ".env.example", ".github/CODEOWNERS", ".github/pull_request_template.md",
    ".github/workflows/ci.yml",
]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def rodar(*comando: str) -> str:
    r = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", cwd=RAIZ)
    if r.returncode:
        raise SystemExit(f"Falhou: {' '.join(comando[:4])}\n{r.stderr.strip()}")
    return r.stdout


def api(caminho: str, paginas: bool = False):
    """A resposta da API. Com `paginas`, as listas de todas as páginas numa só."""
    endereco = f"repos/{REPOSITORIO}{caminho}"
    if not paginas:
        return json.loads(rodar("gh", "api", endereco))
    return [item for pagina in json.loads(rodar("gh", "api", "--paginate", "--slurp", endereco))
            for item in pagina]


def protecao(ramo: str) -> dict:
    """As regras da `main`, inclusive as que não são exigidas."""
    p = api(f"/branches/{ramo}/protection")
    revisao = p.get("required_pull_request_reviews") or {}
    testes = p.get("required_status_checks") or {}
    return {
        "exige_pull_request": bool(revisao),
        "aprovacoes_pedidas": revisao.get("required_approving_review_count", 0),
        "exige_dono_da_pasta": revisao.get("require_code_owner_reviews", False),
        "testes_exigidos": sorted(testes.get("contexts", [])),
        "vale_para_administradores": p["enforce_admins"]["enabled"],
        "permite_reescrever_o_historico": p["allow_force_pushes"]["enabled"],
        "permite_apagar": p["allow_deletions"]["enabled"],
    }


def marcos(issues: list[dict]) -> list[dict]:
    por_marco: dict[int, Counter] = {}
    for i in issues:
        if i["milestone"]:
            por_marco.setdefault(i["milestone"]["number"], Counter())[i["state"]] += 1
    return [
        {
            "titulo": m["title"],
            "situacao": "aberto" if m["state"] == "open" else "fechado",
            "prazo": (m["due_on"] or "")[:10] or None,
            "issues_abertas": por_marco.get(m["number"], Counter())["OPEN"],
            "issues_fechadas": por_marco.get(m["number"], Counter())["CLOSED"],
        }
        for m in api("/milestones?state=all&per_page=100", paginas=True)
    ]


def pull_requests() -> dict:
    prs = json.loads(rodar(
        "gh", "pr", "list", "-R", REPOSITORIO, "--state", "merged", "--limit", "1000",
        "--json", "number,author,reviews,reviewRequests",
    ))
    def de_colega(pr: dict) -> list[str]:
        return [r["state"] for r in pr["reviews"] if r["author"]["login"] != pr["author"]["login"]]
    return {
        "mesclados": len(prs),
        "com_revisao_pedida": sum(bool(p["reviewRequests"] or de_colega(p)) for p in prs),
        "com_aprovacao_de_colega": sum("APPROVED" in de_colega(p) for p in prs),
    }


def dia_local(quando: str | None) -> str:
    """A data no fuso desta máquina: a API responde em UTC, e à noite já é o dia seguinte lá."""
    if not quando:
        return ""
    return datetime.fromisoformat(quando.replace("Z", "+00:00")).astimezone().date().isoformat()


def registro() -> dict:
    repo = api("")
    principal = repo["default_branch"]
    issues = json.loads(rodar(
        "gh", "issue", "list", "-R", REPOSITORIO, "--state", "all", "--limit", "1000",
        "--json", "number,title,state,milestone",
    ))
    ponta = api(f"/commits/{principal}")["sha"]
    execucoes = [e for e in api(f"/actions/runs?head_sha={ponta}")["workflow_runs"]
                 if e["head_branch"] == principal]
    na_main = {a["path"] for a in api(f"/git/trees/{ponta}?recursive=1")["tree"]}
    return {
        "gerado_em": datetime.now().isoformat(timespec="minutes"),
        "endereco": repo["html_url"],
        "descricao": repo["description"],
        "visibilidade": repo["visibility"],
        "ramo_principal": principal,
        "ponta": ponta,
        "topicos": sorted(repo["topics"]),
        "apaga_o_ramo_ao_mesclar": repo["delete_branch_on_merge"],
        "protecao": protecao(principal),
        "ci_da_ponta": [{"nome": e["name"], "resultado": e["conclusion"] or e["status"]}
                        for e in execucoes],
        "arquivos": {a: a in na_main for a in ARQUIVOS},
        "ramos": sorted(b["name"] for b in api("/branches?per_page=100", paginas=True)),
        "pull_requests": pull_requests(),
        "marcos": marcos(issues),
        "issues": {
            "fechadas": sum(i["state"] == "CLOSED" for i in issues),
            "abertas": [
                {"numero": i["number"], "titulo": i["title"],
                 "marco": (i["milestone"] or {}).get("title")}
                for i in sorted(issues, key=lambda i: i["number"]) if i["state"] == "OPEN"
            ],
        },
        "tags": [t["name"] for t in api("/tags?per_page=100", paginas=True)],
        "releases": [
            {"tag": r["tag_name"], "nome": r["name"], "pre_lancamento": r["prerelease"],
             "publicado_em": dia_local(r["published_at"])}
            for r in api("/releases?per_page=100", paginas=True) if not r["draft"]
        ],
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--saida", required=True, help="pasta das evidências da entrega")
    a = p.parse_args()

    dados = registro()
    destino = RAIZ / a.saida
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "repositorio.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    abertos = sum(m["situacao"] == "aberto" for m in dados["marcos"])
    print(
        f"Resultado: {len(dados['ramos'])} ramo(s), {len(dados['marcos'])} marcos "
        f"({abertos} abertos), {len(dados['topicos'])} tópicos, "
        f"{len(dados['issues']['abertas'])} issues abertas, "
        f"{dados['pull_requests']['mesclados']} PRs mesclados."
    )


if __name__ == "__main__":
    main()
