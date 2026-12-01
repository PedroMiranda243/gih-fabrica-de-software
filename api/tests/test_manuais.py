"""Os manuais conferem com o sistema — histórias H111 e H112.

Um manual envelhece sem avisar: a tela muda de endereço, uma mensagem é
reescrita, uma variável nova entra no `config.py`, e o texto continua dizendo o
que dizia. Quem segue o manual é quem descobre. Estes testes leem o
`docs/15` e o `docs/16` e os comparam com a aplicação, como o
`test_rastreabilidade.py` faz com a matriz:

- **Manual do Usuário:** os endereços são os do `App.jsx`; quem abre cada tela é
  quem a API deixa; os nomes do menu são os do menu; e toda mensagem citada
  existe no código.
- **Manual Técnico:** as variáveis, o padrão delas e o repasse pelo Compose; as
  dependências e as imagens, com a versão; as tabelas; os serviços; os comandos;
  os grupos da API; e os arquivos citados.
- **Os dois:** os capítulos que o enunciado pede, as imagens e nenhum limiar
  configurável escrito como se fosse fixo.

Os links e as âncoras são conferidos em todos os documentos vivos.

Nada aqui toca o banco: é leitura de arquivo e do que a aplicação registra.
"""
from __future__ import annotations

import ast
import json
import os
import re
from functools import cache
from pathlib import Path
from urllib.parse import unquote

import pytest

from app import cli, servico_otimizacao
from app.config import Config
from app.dependencias import telas_de
from app.documentacao_api import VERSAO
from app.leitor_relatorio import interpretar
from app.main import app
from app.modelos import Base, Perfil
from app.rotulos import rotulo

RAIZ = Path(__file__).resolve().parents[2]
DOCS = RAIZ / "docs"
USUARIO = DOCS / "15-manual-do-usuario.md"
TECNICO = DOCS / "16-manual-tecnico.md"
MANUAIS = [USUARIO, TECNICO]
WEB = RAIZ / "web" / "src"

CAPITULOS = {
    # Cada item do enunciado da Sprint 11 tem o seu capítulo.
    USUARIO: [
        "Apresentação e objetivo",
        "Público-alvo e perfis",
        "Acesso e autenticação",
        "Como ler a tela",
        "Telas e funcionalidades",
        "Passo a passo",
        "Cadastros, consultas e relatórios",
        "Mensagens, validações e situações comuns",
        "Glossário",
    ],
    TECNICO: [
        "Visão geral da arquitetura",
        "Tecnologias, linguagens e bibliotecas",
        "Módulos e componentes",
        "Banco de dados",
        "Requisitos de ambiente",
        "Instalação e configuração",
        "Execução do sistema",
        "Variáveis de ambiente e serviços",
        "APIs e integrações",
        "IA, processamento e otimização",
        "Manutenção e continuidade",
        "Limitações conhecidas",
    ],
}

IMAGEM = re.compile(r'^!\[([^\]]*)\]\(([^)\s]+)(?: "([^"]*)")?\)\s*$', re.M)
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
CERCA = re.compile(r"^```.*?^```\s*$", re.M | re.S)
CRASE = re.compile(r"`([^`]+)`")


# ------------------------------------------------------------------ leitura
@cache
def _ler(arquivo: Path) -> str:
    return arquivo.read_text(encoding="utf-8")


def _sem_codigo(texto: str) -> str:
    """O texto sem os blocos de código: um `# comentário` de comando não é título."""
    return CERCA.sub("", texto)


def _secao(arquivo: Path, titulo: str) -> str:
    """O que está embaixo de um título, até o próximo do mesmo nível ou acima."""
    texto = _sem_codigo(_ler(arquivo))
    achado = re.search(rf"^(#+) {re.escape(titulo)}\s*$", texto, re.M)
    assert achado, f"{arquivo.name} não tem a seção {titulo!r}."
    resto = texto[achado.end():]
    fim = re.search(rf"^#{{1,{len(achado.group(1))}}} ", resto, re.M)
    return resto[: fim.start()] if fim else resto


def _linhas(texto: str) -> list[list[str]]:
    """As linhas das tabelas, sem os cabeçalhos, como listas de células."""
    linhas = texto.splitlines()
    celulas = []
    for i, linha in enumerate(linhas):
        if not linha.startswith("|") or re.match(r"^\|[\s:|-]+\|$", linha):
            continue
        # O cabeçalho é a linha logo antes da que só tem traços.
        if i + 1 < len(linhas) and re.match(r"^\|[\s:|-]+\|$", linhas[i + 1]):
            continue
        celulas.append([c.strip() for c in linha.strip().strip("|").split(" | ")])
    assert celulas, "A seção não tem nenhuma tabela."
    return celulas


def _nome(celula: str) -> str | None:
    """O nome entre crases que é a célula inteira, ou nada (as linhas de grupo)."""
    achado = re.fullmatch(r"`([^`]+)`", celula)
    return achado.group(1) if achado else None


def _nomes(texto: str) -> list[str]:
    return [nome for linha in _linhas(texto) if (nome := _nome(linha[0]))]


def _sem_repetir(nomes: list[str]) -> set[str]:
    repetidos = sorted({n for n in nomes if nomes.count(n) > 1})
    assert not repetidos, f"Aparecem mais de uma vez: {repetidos}"
    return set(nomes)


def _ancora(titulo: str) -> str:
    """A âncora que o GitHub dá a um título."""
    texto = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", titulo).replace("`", "").replace("*", "")
    texto = "".join(c for c in texto.strip().lower() if c.isalnum() or c in " -_")
    return texto.replace(" ", "-")


@cache
def _ancoras(arquivo: Path) -> frozenset[str]:
    vistas: dict[str, int] = {}
    ancoras = set()
    for titulo in re.findall(r"^#{1,6} +(.+?)\s*$", _sem_codigo(_ler(arquivo)), re.M):
        base = _ancora(titulo)
        n = vistas.get(base, 0)
        vistas[base] = n + 1
        ancoras.add(f"{base}-{n}" if n else base)
    return frozenset(ancoras)


# ----------------------------------------------------------------- os dois
@pytest.mark.parametrize("manual", MANUAIS, ids=lambda m: m.name)
def test_o_manual_tem_os_capitulos_do_enunciado_nesta_ordem(manual: Path):
    capitulos = re.findall(r"^## (.+?)\s*$", _sem_codigo(_ler(manual)), re.M)
    assert capitulos == CAPITULOS[manual]


@pytest.mark.parametrize("manual", MANUAIS, ids=lambda m: m.name)
def test_o_manual_diz_a_versao_do_sistema_que_descreve(manual: Path):
    cabecalho = _ler(manual).split("\n## ", 1)[0]
    assert f"para o sistema na versão {VERSAO}\n" in cabecalho


def test_a_interface_e_a_api_tem_a_mesma_versao():
    pacote = json.loads(_ler(RAIZ / "web" / "package.json"))
    trava = json.loads(_ler(RAIZ / "web" / "package-lock.json"))

    assert pacote["version"] == VERSAO
    assert [trava["version"], trava["packages"][""]["version"]] == [VERSAO] * 2


@pytest.mark.parametrize("manual", MANUAIS, ids=lambda m: m.name)
def test_toda_imagem_existe_e_tem_texto_alternativo_e_legenda(manual: Path):
    imagens = IMAGEM.findall(_ler(manual))
    assert imagens, f"{manual.name} não tem nenhuma imagem."
    assert len(imagens) == _ler(manual).count("!["), "Há uma imagem fora do formato do manual."
    problemas = [
        caminho
        for alternativo, caminho, legenda in imagens
        if not (manual.parent / caminho).is_file() or not alternativo.strip() or not legenda.strip()
    ]
    assert not problemas, problemas
    _sem_repetir([caminho for _, caminho, _ in imagens])


def test_nenhuma_captura_sobra_na_pasta_dos_manuais():
    """Uma captura que nenhum manual usa é uma tela que ninguém mais atualiza."""
    usadas = {
        (manual.parent / caminho).resolve()
        for manual in MANUAIS
        for _, caminho, _ in IMAGEM.findall(_ler(manual))
    }
    pasta = DOCS / "manual" / "telas"
    sobram = sorted(a.name for a in pasta.iterdir() if a.is_file() and a.resolve() not in usadas)
    assert not sobram, sobram


@pytest.mark.parametrize("manual", MANUAIS, ids=lambda m: m.name)
def test_o_tamanho_do_top_nunca_aparece_como_se_fosse_fixo(manual: Path):
    """Ele é configurável (RF21): escrito, o manual mente na primeira mudança."""
    assert not re.findall(r"\bTop \d+", _ler(manual))


def test_os_numeros_da_configuracao_inicial_sao_os_do_codigo():
    """O manual os chama de "configuração inicial" ou "padrão"; mudou o padrão, muda o texto."""
    padrao = {nome: campo.default for nome, campo in Config.model_fields.items()}
    usuario = " ".join(_ler(USUARIO).split())
    bloqueio = (
        f"{padrao['login_falhas_para_bloquear']} erros em {padrao['login_janela_minutos']} minutos"
    )
    assert bloqueio in usuario
    assert f"{padrao['sessao_duracao_horas']} horas" in usuario
    assert f"{servico_otimizacao.LIMITE_S} segundos" in " ".join(_ler(TECNICO).split())


# ------------------------------------------------------- os links, de todos
# As evidências e os PDFs entregues são congelados: o que eles apontavam não muda mais.
FORA = {"node_modules", ".venv", "venv", ".git", "evidencias", "dist", ".pytest_cache"}


def _documentos() -> list[Path]:
    achados = []
    for pasta, subpastas, arquivos in os.walk(RAIZ):
        subpastas[:] = [s for s in subpastas if s not in FORA]
        achados += [Path(pasta) / a for a in arquivos if a.endswith(".md")]
    return sorted(achados)


def test_todo_link_dos_documentos_vivos_leva_a_um_lugar_que_existe():
    documentos = _documentos()
    assert len(documentos) > 20
    quebrados = []
    for documento in documentos:
        texto = re.sub(r"`[^`\n]*`", "", _sem_codigo(_ler(documento)))
        for href in LINK.findall(texto):
            if re.match(r"^(https?:|mailto:)", href):
                continue
            caminho, _, ancora = unquote(href).partition("#")
            alvo = (documento.parent / caminho).resolve() if caminho else documento
            # Um .md lido como texto tem âncoras; de um arquivo qualquer, basta existir.
            if not alvo.exists() or (
                ancora and alvo.suffix == ".md" and ancora not in _ancoras(alvo)
            ):
                quebrados.append(f"{documento.relative_to(RAIZ).as_posix()}: {href}")
    assert not quebrados, quebrados


# -------------------------------------------------------- Manual do Usuário
def _exige() -> dict[str, list[str]]:
    """A tabela `EXIGE` da interface: cada permissão e as áreas que a sustentam."""
    fonte = _ler(WEB / "navegacao" / "telas.js")
    bloco = fonte[fonte.index("export const EXIGE = {"):fonte.index("export const MENU")]
    exige = {
        nome: re.findall(r'"(\w+)"', areas)
        for nome, areas in re.findall(r"^\s+(\w+): \[([^\]]*)\]", bloco, re.M)
    }
    assert exige
    return exige


def _enderecos() -> dict[str, frozenset[Perfil] | None]:
    """Cada endereço do `App.jsx` e quem o abre; `None` é sem login.

    Quem abre vem da API: `telas_de` lê o `exigir` de cada rota, como a sessão faz.
    """
    exige = _exige()
    areas = {perfil: set(telas_de(app.routes, perfil)) for perfil in Perfil}

    def quem_abre(permissao: str) -> frozenset[Perfil]:
        return frozenset(p for p in Perfil if areas[p] & set(exige[permissao]))

    enderecos: dict[str, frozenset[Perfil] | None] = {}
    for linha in _ler(WEB / "App.jsx").splitlines():
        if "<Route index" in linha:
            enderecos["/"] = quem_abre("painel")
            continue
        rota = re.search(r'<Route path="([^"]+)"', linha)
        if not rota:
            continue
        caminho = rota.group(1)
        permissao = re.search(r"EXIGE\.(\w+)", linha)
        if caminho == "/entrar":
            enderecos[caminho] = None
        elif permissao:
            enderecos[f"/{caminho}"] = quem_abre(permissao.group(1))
        else:
            enderecos[caminho if caminho == "*" else f"/{caminho}"] = frozenset(Perfil)
    assert len(enderecos) > 20
    return enderecos


PERFIL = {rotulo(p.value): p for p in Perfil}


def _quem(celula: str) -> frozenset[Perfil] | None:
    if celula == "Sem login":
        return None
    if celula == "Todos":
        return frozenset(Perfil)
    return frozenset(PERFIL[nome] for nome in re.split(r", | e ", celula))


def _tabela_das_telas() -> list[list[str]]:
    # A tabela vem antes do primeiro subtítulo do capítulo.
    return _linhas(_secao(USUARIO, "Telas e funcionalidades").split("\n### ")[0])


def test_as_telas_do_manual_sao_os_enderecos_da_interface_com_quem_os_abre():
    tabela = _tabela_das_telas()
    no_manual = {_nome(endereco): _quem(quem) for _, _, endereco, quem in tabela}
    assert len(no_manual) == len(tabela), "Há endereço repetido na tabela."
    assert no_manual == _enderecos()


def test_os_nomes_do_menu_no_manual_sao_os_do_menu():
    fonte = _ler(WEB / "navegacao" / "telas.js")
    do_menu = set(re.findall(r'\{ rotulo: "([^"]+)", dica: "[^"]*", para: "([^"]+)"', fonte))
    assert len(do_menu) == fonte.count("{ rotulo:")
    no_manual = {
        (achado.group(1), _nome(endereco))
        for _, como, endereco, _ in _tabela_das_telas()
        if (achado := re.fullmatch(r"Menu \*\*(.+?)\*\*", como))
    }
    assert no_manual == do_menu


# Linhas com defeito, para o leitor montar cada motivo de recusa: ele os
# compõe na hora ("Faturamento" + "não numérico"), e nenhum existe pronto no código.
RELATORIO_COM_DEFEITOS = """Parceiro;Faturamento;Pedidos
Padaria Exemplo;12.500,40;96
;1.000,00;10
Mercado Exemplo;12 mil;10
Farmácia Exemplo;12,500;10
Petshop Exemplo;1.000,00;12,5
Padaria Exemplo;900,00;9
"""


def _limpo(texto: str) -> str:
    """Sem a formatação do JSX nem a diferença de aspas e de espaços."""
    texto = texto.replace('{" "}', " ").replace("&nbsp;", " ").replace('\\"', '"')
    return " ".join(texto.replace("“", '"').replace("”", '"').split())


# A documentação da API e o terminal não aparecem na tela: uma frase que só existe
# neles não é uma mensagem que a pessoa vai ver.
FORA_DA_TELA = {"documentacao_api.py", "cli.py"}


@cache
def _textos_do_sistema() -> str:
    """Tudo que a interface e a API podem mostrar na tela, sem os testes."""
    textos = []
    for arquivo in sorted(WEB.rglob("*.js*")):
        if ".test." not in arquivo.name and "testes" not in arquivo.parts:
            textos.append(_limpo(_ler(arquivo)))
    for arquivo in sorted((RAIZ / "api" / "app").rglob("*.py")):
        if arquivo.name in FORA_DA_TELA:
            continue
        # Pela árvore, e não pelo texto: uma frase em duas linhas é uma string só, e
        # assim um comentário ou uma docstring com a frase antiga não conta.
        arvore = ast.parse(_ler(arquivo))
        docstrings = {
            id(no.body[0].value)
            for no in ast.walk(arvore)
            if isinstance(no, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef)
            and no.body
            and isinstance(no.body[0], ast.Expr)
        }
        textos += [
            _limpo(no.value)
            for no in ast.walk(arvore)
            if isinstance(no, ast.Constant)
            and isinstance(no.value, str)
            and id(no) not in docstrings
        ]
    leitura = interpretar(RELATORIO_COM_DEFEITOS)
    textos += [_limpo(recusada.motivo) for recusada in leitura.rejeitados]
    return "\n".join(textos)


def _mensagens_citadas() -> list[str]:
    secao = _secao(USUARIO, "Mensagens, validações e situações comuns")
    return [
        achado.group(1)
        for linha in _linhas(secao)
        if (achado := re.fullmatch(r'"(.+)"', linha[0]))
    ]


def test_toda_mensagem_do_manual_existe_no_sistema():
    """As reticências valem pelo que muda; cada trecho entre elas tem de existir."""
    citadas = _mensagens_citadas()
    assert len(citadas) == len(_linhas(_secao(USUARIO, "Mensagens, validações e situações comuns")))
    _sem_repetir(citadas)
    textos = _textos_do_sistema()
    faltam = [
        (mensagem, trecho)
        for mensagem in citadas
        for trecho in (_limpo(p) for p in mensagem.split("…"))
        if trecho and trecho not in textos
    ]
    assert not faltam, faltam


def test_o_relatorio_com_defeitos_recusa_cada_linha_que_devia():
    """Sem isto, um leitor que parasse de recusar deixaria o teste acima sem motivo nenhum."""
    assert len(interpretar(RELATORIO_COM_DEFEITOS).rejeitados) == 5


# ----------------------------------------------------------- Manual Técnico
def _do_exemplo() -> set[str]:
    """As variáveis do `.env.example`, inclusive as que ficam comentadas."""
    linhas = _ler(RAIZ / ".env.example").splitlines()
    return {m.group(1) for linha in linhas if (m := re.match(r"^(?:# )?([A-Z][A-Z0-9_]+)=", linha))}


def test_as_variaveis_do_manual_sao_as_do_sistema_com_o_repasse_do_compose():
    compose = _ler(RAIZ / "docker-compose.yml")
    so_da_api = {nome.upper() for nome in Config.model_fields} - _do_exemplo()
    esperado = {
        "Variáveis do `.env.example`": _do_exemplo(),
        "Variáveis que só a API conhece": so_da_api,
    }
    for titulo, variaveis in esperado.items():
        linhas = _linhas(_secao(TECNICO, titulo))
        assert _sem_repetir([_nome(linha[0]) for linha in linhas]) == variaveis, titulo
        # O Compose usa a variável quando a lê do `.env`: `${NOME}` ou `${NOME:-padrão}`.
        errados = [
            linha[0]
            for linha in linhas
            if (linha[2] == "Sim") != bool(re.search(rf"\$\{{{_nome(linha[0])}[:}}]", compose))
        ]
        assert not errados, {"coluna Compose errada": errados}


def test_o_padrao_de_cada_variavel_e_o_do_codigo():
    padrao = {nome.upper(): campo.default for nome, campo in Config.model_fields.items()}
    do_exemplo = dict(
        re.findall(r"^([A-Z][A-Z0-9_]+)=(.*)$", _ler(RAIZ / ".env.example"), re.M)
    )
    errados = []
    for linha in _linhas(_secao(TECNICO, "Variáveis de ambiente e serviços")):
        nome, celula = _nome(linha[0]), linha[1]
        if nome not in padrao and nome not in do_exemplo:
            continue  # a tabela dos serviços
        escrito = _nome(celula)
        if escrito is None:
            continue  # "Vazia" e as que dependem de onde a API roda são explicadas em texto
        valores = {do_exemplo.get(nome)}
        if nome in padrao:
            # `False` no Python é `false` no .env.
            valores |= {str(padrao[nome]), str(padrao[nome]).lower()}
        if escrito not in valores:
            errados.append((nome, escrito, sorted(v for v in valores if v)))
    assert not errados, errados


def test_os_servicos_do_manual_sao_os_do_compose_com_a_porta():
    compose = _ler(RAIZ / "docker-compose.yml")
    bloco = compose[compose.index("\nservices:"):compose.index("\nconfigs:")]
    servicos = re.findall(r"^  ([a-z][\w-]*):\s*$", bloco, re.M)
    linhas = _linhas(_secao(TECNICO, "Os serviços"))
    assert _sem_repetir([_nome(linha[0]) for linha in linhas]) == set(servicos)
    for linha in linhas:
        nome = _nome(linha[0])
        do_servico = re.split(r"^  [a-z][\w-]*:\s*$", bloco, flags=re.M)[servicos.index(nome) + 1]
        porta = re.search(r'- "(127\.0\.0\.1):(?:\$\{\w+:-)?(\d+)', do_servico)
        assert linha[2] == (f"`{porta.group(1)}:{porta.group(2)}`" if porta else "Nenhuma"), nome
        perfil = re.search(r'profiles: \["(\w+)"\]', do_servico)
        assert linha[1] == (f"Perfil `{perfil.group(1)}`" if perfil else "Sempre"), nome


def _dependencias() -> dict[str, str]:
    """As dependências diretas, com a versão fixa de cada uma."""
    versoes = {}
    for arquivo in ("api/requirements.txt", "api/requirements-dev.txt", "modelo/requirements.txt"):
        for nome, versao in re.findall(
            r"^([A-Za-z0-9_.-]+)(?:\[\w+\])?==(\S+)", _ler(RAIZ / arquivo), re.M
        ):
            versoes[nome] = versao
    pacote = json.loads(_ler(RAIZ / "web" / "package.json"))
    trava = json.loads(_ler(RAIZ / "web" / "package-lock.json"))["packages"]
    for nome in {**pacote["dependencies"], **pacote["devDependencies"]}:
        versoes[nome] = trava[f"node_modules/{nome}"]["version"]
    return versoes


def _imagens_do_docker() -> dict[str, str]:
    """As imagens que o Docker baixa: as dos `Dockerfile` e as do Compose."""
    fontes = [*RAIZ.glob("*/Dockerfile"), *RAIZ.glob("docker-compose*.yml")]
    imagens = {}
    for fonte in fontes:
        linhas = re.findall(r"^(?:FROM|\s+image:) ([\w./-]+):(\S+)", _ler(fonte), re.M)
        for nome, etiqueta in linhas:
            assert imagens.setdefault(nome, etiqueta) == etiqueta, f"{nome} com duas versões"
    return imagens


def test_as_dependencias_e_as_imagens_do_manual_sao_as_do_sistema_com_a_versao():
    linhas = _linhas(_secao(TECNICO, "Dependências diretas, com versão e licença"))
    no_manual = {}
    for linha in linhas:
        if (nome := _nome(linha[0])) is None:
            continue  # o grupo, ou o modelo de linguagem, que não é pacote nem imagem
        assert nome not in no_manual, f"{nome} aparece duas vezes"
        no_manual[nome] = linha[1]
        assert linha[2].strip("* "), f"{nome} está sem licença"
    assert no_manual == {**_dependencias(), **_imagens_do_docker()}


def test_as_tabelas_do_manual_sao_as_do_banco():
    capitulo = _secao(TECNICO, "Banco de dados")
    assert _sem_repetir(_nomes(capitulo)) == set(Base.metadata.tables)


def test_os_comandos_do_manual_sao_os_da_linha_de_comando():
    secao = _secao(TECNICO, "Comandos de administração")
    assert _sem_repetir(_nomes(secao)) == set(cli.COMANDOS)
    codigo = _ler(RAIZ / "api" / "app" / "cli.py")
    opcoes = set(re.findall(r"`(--[\w-]+)`", _ler(TECNICO)))
    do_cli = {o for o in opcoes if f'"{o}"' in codigo}
    assert {"--login", "--nome", "--perfil", "--reprocessar", "--periodo-id"} <= do_cli
    assert {o for o in re.findall(r"`(--[\w-]+)`", secao)} <= do_cli


def test_os_grupos_da_api_no_manual_sao_os_da_especificacao():
    grupos = {
        etiqueta
        for operacoes in app.openapi()["paths"].values()
        for operacao in operacoes.values()
        for etiqueta in operacao["tags"]
    }
    assert _sem_repetir(_nomes(_secao(TECNICO, "A API REST"))) == grupos


def test_os_arquivos_citados_no_manual_tecnico_existem():
    """Um caminho renomeado manda quem mantém o sistema para um arquivo que não existe."""
    caminhos = {
        trecho
        for trecho in CRASE.findall(_sem_codigo(_ler(TECNICO)))
        if re.fullmatch(r"(?:api|web|modelo|nucleo|remoto|scripts|docs)/[\w./-]*", trecho)
        and not trecho.endswith("/.env")
    }
    assert len(caminhos) > 30
    faltam = sorted(c for c in caminhos if not (RAIZ / c).exists())
    assert not faltam, faltam
    # Na tabela de pastas da interface, os caminhos partem de web/src/.
    pastas = [n for n in _nomes(_secao(TECNICO, "Dentro da interface")) if n.endswith("/")]
    assert pastas
    assert not [p for p in pastas if not (WEB / p).is_dir()]
