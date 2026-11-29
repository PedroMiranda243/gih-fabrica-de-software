"""O que o sistema aceita e recusa na entrada: texto, nomes, números e datas.

São os casos que a revisão do código da Sprint 11 achou (#313, #314, #318). Antes
dela, o pedido errado respondia erro 500, ou era gravado.
"""
from __future__ import annotations

import logging
from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app import servico_auditoria
from app.db import Sessao, restricao_violada
from app.modelos import AcaoComercial, Categoria, Parceiro, Perfil, Usuario

ACAO = {"custo_unitario": "10", "efeito_crescimento": "0.1", "efeito_retencao": "0.1"}
USUARIO = {"login": "nova.conta", "senha": "uma frase bem comprida", "perfil": "GESTOR"}


@pytest.fixture
def gestor(cliente, criar_usuario, autenticar):
    criar_usuario(login="gestora", perfil=Perfil.GESTOR)
    autenticar("gestora")
    return cliente


@pytest.fixture
def admin(cliente, criar_usuario, autenticar):
    criar_usuario(login="adm", perfil=Perfil.ADMINISTRADOR)
    autenticar("adm")
    return cliente


def _mensagem(resposta, campo: str) -> str:
    return next(c["mensagem"] for c in resposta.json()["campos"] if c["campo"] == campo)


# ========================================================= #313 · caractere nulo
def test_caractere_nulo_no_login_e_recusado_no_campo(cliente):
    """O login é público: qualquer um podia provocar o erro 500."""
    r = cliente.post("/api/sessao", json={"login": "a\x00b", "senha": "qualquer"})

    assert r.status_code == 422
    assert _mensagem(r, "login") == "O texto tem um caractere que não é aceito. Digite de novo."


def test_caractere_nulo_no_cadastro_e_recusado_no_campo(gestor):
    r = gestor.post("/api/parceiros", json={"nome": "Loja\x00X"})

    assert r.status_code == 422
    assert "caractere que não é aceito" in _mensagem(r, "nome")


def test_todo_corpo_de_pedido_herda_da_entrada():
    """Rota nova com corpo em JSON precisa da base que recusa o caractere nulo."""
    from fastapi.routing import APIRoute
    from pydantic import BaseModel

    from app.esquemas import Entrada
    from app.main import app

    fora = set()
    for rota in app.routes:
        if not isinstance(rota, APIRoute) or rota.body_field is None:
            continue
        tipo = rota.body_field.type_
        # O corpo de formulário (o arquivo CSV) é montado pelo FastAPI: o conteúdo dele
        # passa pelo esquema do texto, que herda da Entrada.
        nosso = isinstance(tipo, type) and issubclass(tipo, BaseModel)
        if nosso and tipo.__module__ == "app.esquemas" and not issubclass(tipo, Entrada):
            fora.add(tipo.__name__)
    assert fora == set()


@pytest.mark.parametrize(
    ("caminho", "parametros"),
    [("/api/parceiros", {"busca": "a\x00b"}), ("/api/parceiros/99999999999", None)],
)
def test_valor_que_o_banco_recusa_e_erro_do_pedido(gestor, caplog, caminho, parametros):
    """422, com o mesmo identificador na resposta e no log, e a pilha só no log."""
    with caplog.at_level(logging.ERROR, logger="gih"):
        r = gestor.get(caminho, params=parametros)

    assert r.status_code == 422
    corpo = r.json()
    assert corpo["erro"] == "Algum valor enviado não é aceito. Confira e tente de novo."
    assert corpo["campos"] == []
    registro = next(x for x in caplog.records if corpo["correlacao"] in x.getMessage())
    assert registro.exc_info
    assert "psycopg" not in r.text and "SELECT" not in r.text


# ======================================================== #314 · nome em branco
@pytest.mark.parametrize(
    ("caminho", "corpo"),
    [
        ("/api/parceiros", {}),
        ("/api/categorias", {}),
        ("/api/acoes-comerciais", ACAO),
    ],
)
def test_nome_so_de_espacos_e_recusado(gestor, caminho, corpo):
    r = gestor.post(caminho, json={**corpo, "nome": "     "})

    assert r.status_code == 422
    assert _mensagem(r, "nome") == "Obrigatório: informe ao menos 2 caracteres."
    with Sessao() as s:
        assert s.query(Parceiro).count() == 0
        assert s.query(Categoria).count() == 0
        assert s.query(AcaoComercial).count() == 0


def test_usuario_com_nome_so_de_espacos_e_recusado(admin):
    r = admin.post("/api/usuarios", json={**USUARIO, "nome": "     "})

    assert r.status_code == 422
    assert _mensagem(r, "nome") == "Obrigatório: informe ao menos 2 caracteres."


def test_editar_para_um_nome_so_de_espacos_e_recusado(gestor, admin, autenticar):
    conta = admin.post("/api/usuarios", json={**USUARIO, "nome": "Conta Nova"}).json()
    assert admin.patch(f"/api/usuarios/{conta['id']}", json={"nome": "   "}).status_code == 422

    autenticar("gestora")
    parceiro = gestor.post("/api/parceiros", json={"nome": "Loja Boa"}).json()
    acao = gestor.post("/api/acoes-comerciais", json={**ACAO, "nome": "Cupom"}).json()
    assert gestor.patch(f"/api/parceiros/{parceiro['id']}", json={"nome": "   "}).status_code == 422
    assert (
        gestor.patch(f"/api/acoes-comerciais/{acao['id']}", json={"nome": "   "}).status_code
        == 422
    )


def test_os_espacos_das_pontas_saem_na_criacao_e_na_edicao(gestor, admin, autenticar):
    conta = admin.post("/api/usuarios", json={**USUARIO, "nome": "  Conta Nova  "}).json()
    admin.patch(f"/api/usuarios/{conta['id']}", json={"nome": "  Outro Nome  "})
    with Sessao() as s:
        assert s.get(Usuario, conta["id"]).nome == "Outro Nome"

    autenticar("gestora")
    parceiro = gestor.post("/api/parceiros", json={"nome": "  Loja Boa "}).json()
    assert parceiro["nome"] == "Loja Boa"
    r = gestor.patch(f"/api/parceiros/{parceiro['id']}", json={"nome": " Loja Nova  "})
    assert r.json()["nome"] == "Loja Nova"
    # O nome da ação perde também os espaços repetidos no meio.
    acao = gestor.post("/api/acoes-comerciais", json={**ACAO, "nome": " Cupom   de  desconto "})
    assert acao.json()["nome"] == "Cupom de desconto"


def test_o_tamanho_maximo_vale_depois_de_tirar_os_espacos(gestor):
    """Um nome no limite, colado com espaços nas pontas, continua valendo."""
    r = gestor.post("/api/parceiros", json={"nome": "  " + "x" * 160 + "  "})

    assert r.status_code == 201
    assert gestor.post("/api/parceiros", json={"nome": "y" * 161}).status_code == 422


# ============================================================ #318 · as datas
DATAS_EXTREMAS = [
    {"ate": "9999-12-31"},
    {"de": "0001-01-01", "ate": "9999-12-31"},
    {"de": "9999-12-31"},
    {"ate": "0001-01-01"},
]


@pytest.mark.parametrize("parametros", DATAS_EXTREMAS)
@pytest.mark.parametrize("caminho", ["/api/importacoes", "/api/mensagens", "/api/otimizacoes"])
def test_datas_extremas_nos_filtros_do_gestor(gestor, caminho, parametros):
    assert gestor.get(caminho, params=parametros).status_code == 200


@pytest.mark.parametrize("parametros", DATAS_EXTREMAS)
@pytest.mark.parametrize(
    "caminho", ["/api/auditoria", "/api/auditoria/exportacao.csv", "/api/relatorios/operacoes"]
)
def test_datas_extremas_nos_filtros_do_administrador(admin, caminho, parametros):
    assert admin.get(caminho, params=parametros).status_code == 200


def test_a_data_extrema_filtra_como_o_limite(admin):
    """Até o ano 9999 traz tudo; a partir dele, ou até o ano 1, não traz nada."""
    tudo = admin.get("/api/auditoria").json()["total"]
    assert tudo > 0
    assert admin.get("/api/auditoria", params={"ate": "9999-12-31"}).json()["total"] == tudo
    assert admin.get("/api/auditoria", params={"de": "0001-01-01"}).json()["total"] == tudo
    assert admin.get("/api/auditoria", params={"de": "9999-12-31"}).json()["total"] == 0
    assert admin.get("/api/auditoria", params={"ate": "0001-01-01"}).json()["total"] == 0


def test_o_fim_do_dia_e_a_meia_noite_do_seguinte():
    dia = date(2026, 11, 28)

    assert servico_auditoria.fim_do_dia(dia) == servico_auditoria.inicio_do_dia(
        dia + timedelta(days=1)
    )
    ultimo = servico_auditoria.ULTIMO_DIA
    assert servico_auditoria.fim_do_dia(ultimo) > servico_auditoria.inicio_do_dia(ultimo)
    assert servico_auditoria.fim_do_dia(date.max) == servico_auditoria.fim_do_dia(ultimo)


# ==================================================== #318 · busca e integridade
@pytest.mark.parametrize("caminho", ["/api/parceiros", "/api/parceiros/exportacao.csv"])
def test_a_busca_de_parceiros_tem_limite(gestor, caminho):
    assert gestor.get(caminho, params={"busca": "x" * 160}).status_code == 200
    assert gestor.get(caminho, params={"busca": "x" * 161}).status_code == 422


def _violar(*linhas) -> str | None:
    with Sessao() as s:
        s.add_all(linhas)
        with pytest.raises(IntegrityError) as e:
            s.flush()
        s.rollback()
    return restricao_violada(e.value)


def _acao(nome: str, custo: str = "10") -> AcaoComercial:
    return AcaoComercial(
        nome=nome,
        custo_unitario=Decimal(custo),
        efeito_crescimento=Decimal("0.1"),
        efeito_retencao=Decimal("0"),
    )


def test_o_banco_diz_qual_restricao_recusou():
    """Os nomes que as rotas comparam são os que o PostgreSQL usa de verdade."""
    from app.rotas.campanha import RESTRICAO_DO_NOME

    assert _violar(_acao("Cupom"), _acao("Cupom")) == RESTRICAO_DO_NOME
    assert _violar(Categoria(nome="Padaria"), Categoria(nome="Padaria")) == "categoria_nome_key"
    # Outra recusa não é "nome em uso".
    assert _violar(_acao("Frete", custo="0")) == "ck_acao_custo_positivo"


def test_nome_repetido_continua_sendo_dito_como_nome_repetido(gestor):
    gestor.post("/api/acoes-comerciais", json={**ACAO, "nome": "Cupom"})
    outra = gestor.post("/api/acoes-comerciais", json={**ACAO, "nome": "Frete"}).json()
    gestor.post("/api/categorias", json={"nome": "Padaria"})

    criar = gestor.post("/api/acoes-comerciais", json={**ACAO, "nome": "Cupom"})
    editar = gestor.patch(f"/api/acoes-comerciais/{outra['id']}", json={"nome": "Cupom"})
    categoria = gestor.post("/api/categorias", json={"nome": "Padaria"})

    assert [r.status_code for r in (criar, editar, categoria)] == [409, 409, 409]
    assert criar.json()["detail"]["erro"] == "Já existe uma ação com o nome Cupom."
    assert editar.json()["detail"]["erro"] == "Já existe uma ação com o nome Cupom."


def test_zero_na_trilha_e_zero_e_nao_vazio():
    from app.servico_otimizacao import _em_texto

    assert _em_texto(Decimal("0.00")) == "0.00"
    assert _em_texto(Decimal("12.50")) == "12.50"
    assert _em_texto(None) is None
