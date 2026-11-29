"""Mede o código e junta o resultado das ferramentas da revisão (H114).

A revisão em si é leitura, e está em `docs/17-revisao-do-codigo.md`. Este script
traz os números que ela usa, sempre do commit atual:

- **o tamanho** de cada módulo, os maiores arquivos e as funções longas;
- **as análises que a CI roda**, uma por uma. Qualquer aviso aqui é falha;
- **os indicadores**, como a complexidade. Um indicador aponta onde olhar, e
  **não é defeito**: a guarda numérica é complexa porque cada ramo veio de um
  erro medido. Por isso, ele não muda o resultado;
- **as auditorias externas**, se a pasta com as saídas delas for informada. As
  ferramentas rodam fora do projeto, uma vez, e não viram dependência. O
  `docs/17` traz os comandos.

Nenhum segredo entra no registro: do gitleaks, ficam só a regra, o arquivo e o
commit. Se ele achar algo, o script avisa e não grava nada.

Uso, da raiz do projeto:

    api/.venv/Scripts/python scripts/revisar_codigo.py \\
        --auditorias PASTA --saida docs/entrega/evidencias/sprint11
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Os módulos, pelo caminho e pelo tipo de arquivo. O que é teste fica à parte.
MODULOS = [
    ("api/app", r"^api/app/.*\.py$"),
    ("api/migrations", r"^api/migrations/.*\.py$"),
    ("api/tests", r"^api/tests/.*\.py$"),
    ("api/e2e", r"^api/e2e/.*\.py$"),
    ("web/src, telas e componentes", r"^web/src/(?!testes/)(?!.*\.test\.jsx?$).*\.jsx?$"),
    ("web/src, estilos", r"^web/src/.*\.css$"),
    ("web/src, testes", r"^web/src/(testes/.*\.jsx?|.*\.test\.jsx?)$"),
    ("nucleo, C++ e CUDA", r"^nucleo/cpp/.*\.(cpp|hpp|cu|cuh)$"),
    ("nucleo, Python", r"^nucleo/gih_nucleo/.*\.py$"),
    ("nucleo/tests", r"^nucleo/tests/.*\.py$"),
    ("modelo/gih_modelo", r"^modelo/gih_modelo/.*\.py$"),
    ("modelo/tests", r"^modelo/tests/.*\.py$"),
    ("scripts", r"^scripts/.*\.py$"),
    ("docs/entrega", r"^docs/entrega/(?!evidencias/).*\.(js|py)$"),
]
PRODUTO_PYTHON = ("api/app/", "nucleo/gih_nucleo/", "modelo/gih_modelo/")
FUNCAO_LONGA = 80
COMPLEXIDADE = 10

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def rodar(comando: list[str], pasta: Path = RAIZ) -> subprocess.CompletedProcess:
    return subprocess.run(
        comando, cwd=pasta, capture_output=True, text=True, encoding="utf-8", errors="replace",
        shell=sys.platform == "win32" and comando[0] == "npm",
    )


def git(*argumentos: str) -> str:
    r = rodar(["git", "-c", "core.quotepath=false", *argumentos])
    if r.returncode:
        raise SystemExit(f"O git falhou: {r.stderr.strip()}")
    return r.stdout


def linhas_de(arquivo: str) -> int:
    return (RAIZ / arquivo).read_text(encoding="utf-8").count("\n")


# ------------------------------------------------------------------- o tamanho
def tamanho(arquivos: list[str]) -> dict:
    linhas = {a: linhas_de(a) for a in arquivos if any(re.match(r, a) for _, r in MODULOS)}
    modulos = []
    for nome, regra in MODULOS:
        do_modulo = [a for a in linhas if re.match(regra, a)]
        if not do_modulo:
            raise SystemExit(f"Nenhum arquivo em {nome}: a regra deste módulo está velha.")
        modulos.append({"nome": nome, "arquivos": len(do_modulo),
                        "linhas": sum(linhas[a] for a in do_modulo)})
    maiores = sorted(linhas.items(), key=lambda par: (-par[1], par[0]))[:10]
    return {
        "modulos": modulos,
        "maiores_arquivos": [{"arquivo": a, "linhas": n} for a, n in maiores],
        "funcoes_longas": funcoes_longas(arquivos),
    }


def funcoes_longas(arquivos: list[str]) -> list[dict]:
    """As funções do produto em Python com mais linhas, contando a docstring."""
    achadas = []
    for a in arquivos:
        if not (a.startswith(PRODUTO_PYTHON) and a.endswith(".py")):
            continue
        for no in ast.walk(ast.parse((RAIZ / a).read_text(encoding="utf-8"))):
            if isinstance(no, ast.FunctionDef | ast.AsyncFunctionDef):
                n = no.end_lineno - no.lineno + 1
                if n >= FUNCAO_LONGA:
                    achadas.append({"arquivo": a, "funcao": no.name, "linhas": n})
    return sorted(achadas, key=lambda f: (-f["linhas"], f["arquivo"], f["funcao"]))


# -------------------------------------------------- as análises que a CI exige
def analises() -> list[dict]:
    ruff = [sys.executable, "-m", "ruff", "check", "--no-cache"]
    itens = [
        ("ruff na API, nos testes e nos roteiros", [*ruff, "."], RAIZ / "api"),
        ("ruff no núcleo", [*ruff, "."], RAIZ / "nucleo"),
        ("ruff no modelo", [*ruff, "."], RAIZ / "modelo"),
        ("erros nos scripts (ruff, regras F)",
         [*ruff, "--isolated", "--select", "F", "scripts"], RAIZ),
        ("oxlint na interface, com os avisos reprovando",
         ["npm", "run", "lint", "--silent"], RAIZ / "web"),
    ]
    resultado = []
    for nome, comando, pasta in itens:
        r = rodar(comando, pasta)
        fim = [x for x in (r.stdout + r.stderr).strip().splitlines() if x.strip()]
        resultado.append({
            "nome": nome,
            "passou": r.returncode == 0,
            # Só a falha leva a saída: a do sucesso muda com a versão da ferramenta.
            "saida": [] if r.returncode == 0 else fim[-5:],
        })
    return resultado


# ---------------------------------------------------------------- indicadores
def indicadores(arquivos: list[str]) -> dict:
    r = rodar([
        sys.executable, "-m", "ruff", "check", "--no-cache", "--isolated", "--select", "C901",
        "--config", f"lint.mccabe.max-complexity={COMPLEXIDADE}", "--output-format", "json",
        *(p.rstrip("/") for p in PRODUTO_PYTHON),
    ])
    if r.returncode not in (0, 1):
        raise SystemExit(f"O ruff falhou: {r.stderr.strip()}")
    complexas = []
    for item in json.loads(r.stdout):
        m = re.match(r"`(.+)` is too complex \((\d+) >", item["message"])
        if not m:
            raise SystemExit(f"Não entendi a mensagem do ruff: {item['message']}")
        arquivo = Path(item["filename"]).resolve().relative_to(RAIZ).as_posix()
        complexas.append({"arquivo": arquivo, "funcao": m[1], "complexidade": int(m[2])})
    produto = [a for a in arquivos
               if (a.startswith(PRODUTO_PYTHON) and a.endswith(".py"))
               or re.match(MODULOS[4][1], a) or re.match(MODULOS[7][1], a)]
    pendentes = [
        f"{a}:{i}" for a in produto
        for i, linha in enumerate((RAIZ / a).read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"\b(TODO|FIXME|XXX|HACK)\b", linha)
    ]
    no_console = [
        f"{a}:{i}" for a in produto if a.startswith("web/")
        for i, linha in enumerate((RAIZ / a).read_text(encoding="utf-8").splitlines(), 1)
        if re.search(r"\bconsole\.(log|debug|info|warn|error)\(", linha)
    ]
    return {
        "funcoes_complexas": sorted(
            complexas, key=lambda f: (-f["complexidade"], f["arquivo"], f["funcao"])),
        "marcas_de_pendencia": pendentes,
        "mensagens_no_console_do_navegador": no_console,
    }


# ------------------------------------------------------- auditorias externas
def ler_json(arquivo: Path):
    if not arquivo.exists():
        raise SystemExit(f"Falta {arquivo.name} na pasta das auditorias.")
    return json.loads(arquivo.read_text(encoding="utf-8"))


def segredos(pasta: Path) -> dict:
    achados = ler_json(pasta / "gitleaks-publico.json")
    controle = ler_json(pasta / "gitleaks-controle.json")
    log = (pasta / "gitleaks-publico.log").read_text(encoding="utf-8", errors="replace")
    commits = re.search(r"(\d+) commits scanned", log)
    if not commits:
        raise SystemExit("O log do gitleaks não diz quantos commits foram examinados.")
    if achados:
        # Nem o resumo vai para o arquivo: o repositório é público.
        for a in achados:
            print(f"  {a['RuleID']} em {a['File']}, no commit {a['Commit'][:7]}")
        raise SystemExit("PARE: o gitleaks achou um possível segredo. Nada foi gravado.")
    if not controle:
        raise SystemExit("O gitleaks não achou o segredo falso do controle: o resultado não vale.")
    return {"commits": int(commits[1]), "achados": 0, "controle": len(controle)}


def python_instalado(pasta: Path) -> dict:
    """Os avisos do pip-audit, uma vez cada: a ferramenta repete o mesmo aviso por fonte."""
    dados = ler_json(pasta / "pip-audit-api.json")["dependencies"]
    com_aviso = []
    for pacote in dados:
        avisos = set()
        for v in pacote.get("vulns", []):
            nomes = [v["id"], *v.get("aliases", [])]
            avisos.add(next((n for n in nomes if n.startswith("CVE-")), v["id"]))
        if avisos:
            com_aviso.append({"pacote": pacote["name"], "versao": pacote["version"],
                              "avisos": sorted(avisos)})
    return {
        "pacotes": len(dados),
        "fora_da_base": sorted(p["name"] for p in dados if p.get("skip_reason")),
        "com_aviso": com_aviso,
    }


def npm(pasta: Path, nome: str) -> dict:
    dados = ler_json(pasta / nome)
    if "error" in dados:
        raise SystemExit(f"O npm audit falhou em {nome}.")
    contagem = dados["metadata"]["vulnerabilities"]
    return {"dependencias": dados["metadata"]["dependencies"]["total"],
            "avisos": contagem["total"],
            "por_gravidade": {g: n for g, n in contagem.items() if g != "total" and n}}


def sem_uso(pasta: Path) -> dict:
    vulture = [x.replace("\\", "/") for x in
               (pasta / "vulture-80.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    if any(not re.match(r"^\S+:\d+: unused ", x) for x in vulture):
        raise SystemExit("O vulture-80.txt não é a lista do vulture: a execução pode ter falhado.")
    knip = [x.strip() for x in
            (pasta / "knip.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    return {
        "vulture_no_produto": sum(x.startswith(PRODUTO_PYTHON) for x in vulture),
        "vulture_fora_do_produto": sum(not x.startswith(PRODUTO_PYTHON) for x in vulture),
        "knip": knip,
    }


def auditorias(pasta: Path) -> dict:
    return {
        "ferramentas": ler_json(pasta / "ferramentas.json"),
        "segredos": segredos(pasta),
        "python": python_instalado(pasta),
        "npm_interface": npm(pasta, "npm-web.json"),
        "npm_gerador": npm(pasta, "npm-gerador.json"),
        "sem_uso": sem_uso(pasta),
    }


# --------------------------------------------------------------------- o texto
def texto(d: dict) -> str:
    li = [
        "Revisão do código: os números — gerado por scripts/revisar_codigo.py",
        f"Commit {d['commit'][:7]}; gerado em {d['gerado_em'].replace('T', ' ')}",
        "",
        "Tamanho",
    ]
    for m in d["tamanho"]["modulos"]:
        li.append(f"  {m['nome']:<32}{m['arquivos']:>5} arquivos{m['linhas']:>8} linhas")
    li += ["", "Análises que a CI exige"]
    for a in d["analises"]:
        li.append(f"  {'ok   ' if a['passou'] else 'FALHA'} {a['nome']}")
        li += [f"          {x}" for x in a["saida"]]
    i = d["indicadores"]
    li += [
        "",
        "Indicadores (apontam onde olhar; não são defeitos)",
        f"  funções do produto com {FUNCAO_LONGA} linhas ou mais (Python): "
        f"{len(d['tamanho']['funcoes_longas'])}",
        f"  funções do produto com complexidade acima de {COMPLEXIDADE} (Python): "
        f"{len(i['funcoes_complexas'])}",
        f"  marcas de pendência no código (TODO, FIXME e parecidas): "
        f"{len(i['marcas_de_pendencia'])}",
        f"  mensagens no console do navegador: {len(i['mensagens_no_console_do_navegador'])}",
    ]
    if a := d.get("auditorias"):
        py = a["python"]
        li += ["", "Auditorias externas"]
        li += [f"  {f['nome']} {f['versao']} ({f['licenca']}): {f['uso']}" for f in a["ferramentas"]]
        li += [
            f"  segredos: {a['segredos']['achados']} em {a['segredos']['commits']} commits do "
            f"histórico público (controle: {a['segredos']['controle']} segredos falsos achados)",
            f"  Python da imagem da API: {py['pacotes']} pacotes, {len(py['com_aviso'])} com aviso",
        ]
        li += [f"      {p['pacote']} {p['versao']}: {len(p['avisos'])}" for p in py["com_aviso"]]
        for nome, chave in (("interface", "npm_interface"), ("gerador do PDF", "npm_gerador")):
            n = a[chave]
            li.append(f"  npm, {nome}: {n['avisos']} avisos em {n['dependencias']} dependências")
        s = a["sem_uso"]
        li += [
            f"  vulture (80%): {s['vulture_no_produto']} no produto e "
            f"{s['vulture_fora_do_produto']} nos testes e roteiros",
            f"  knip: {'; '.join(s['knip']) or 'nada'}",
        ]
    passaram = sum(a["passou"] for a in d["analises"])
    li += ["", f"Resultado: {passaram} de {len(d['analises'])} análises da CI sem nenhum aviso."]
    return "\n".join(li) + "\n"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--auditorias", help="pasta com as saídas das auditorias externas")
    p.add_argument("--saida", required=True, help="pasta das evidências da entrega")
    a = p.parse_args()

    arquivos = git("ls-files").splitlines()
    medidos = [x for x in arquivos if any(re.match(r, x) for _, r in MODULOS)]
    if git("status", "--porcelain", "--untracked-files=no", "--", *medidos).strip():
        raise SystemExit("Há mudanças não commitadas no código: o registro precisa ser de um commit.")

    dados = {
        "gerado_em": datetime.now().isoformat(timespec="minutes"),
        "commit": git("rev-parse", "HEAD").strip(),
        "tamanho": tamanho(arquivos),
        "analises": analises(),
        "indicadores": indicadores(arquivos),
    }
    if a.auditorias:
        dados["auditorias"] = auditorias(Path(a.auditorias))

    destino = RAIZ / a.saida
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "revisao.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    registro = texto(dados)
    (destino / "revisao.txt").write_text(registro, encoding="utf-8", newline="\n")
    print(registro.splitlines()[-1])
    return 0 if all(x["passou"] for x in dados["analises"]) else 1


if __name__ == "__main__":
    sys.exit(main())
