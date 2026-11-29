"""O log: o formato das linhas (RNF19, #316) e o que não pode entrar nelas (#311)."""
from __future__ import annotations

import io
import logging
import re

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError

from app import registro
from app.db import engine

# Fictício, e só deste teste: faz o papel do hash que não pode aparecer.
SEGREDO = "HASH-FICTICIO-DO-TESTE"


def _escrever(nome_do_logger: str, erro: BaseException, formatador: logging.Formatter) -> str:
    """O que uma saída do log escreve para aquele erro, pelo logger de verdade."""
    saida = io.StringIO()
    tratador = logging.StreamHandler(saida)
    tratador.setFormatter(formatador)
    logger = logging.getLogger(nome_do_logger)
    logger.addHandler(tratador)
    try:
        logger.error("[abc123] falhou", exc_info=erro)
    finally:
        logger.removeHandler(tratador)
    return saida.getvalue()


@pytest.fixture
def linha_recusada() -> IntegrityError:
    """Um erro de verdade do PostgreSQL, com a linha recusada no DETAIL."""
    with pytest.raises(IntegrityError) as e, engine.begin() as c:
        c.execute(
            text(
                "INSERT INTO usuario (login, nome, senha_hash, perfil, ativo) "
                "VALUES (:login, NULL, :hash, 'GESTOR', true)"
            ),
            {"login": "ficticio", "hash": SEGREDO},
        )
    return e.value


# ==================================================================== os dados
def test_os_valores_da_consulta_nao_entram_no_erro():
    """`hide_parameters`: aqui o PostgreSQL não repete o valor, e o SQLAlchemy também não."""
    with pytest.raises(DBAPIError) as e, engine.connect() as c:
        c.execute(text("SELECT coluna_que_nao_existe WHERE :valor = 'x'"), {"valor": SEGREDO})

    assert SEGREDO not in str(e.value)


def test_o_postgres_repete_a_linha_recusada(linha_recusada):
    """A razão do filtro. Se isto deixar de valer, o filtro pode sair."""
    assert "Failing row contains" in str(linha_recusada)
    assert SEGREDO in str(linha_recusada)


@pytest.mark.parametrize("nome", ["gih", "uvicorn.error"])
def test_a_linha_recusada_nao_vai_para_o_log(nome, linha_recusada):
    """Nos dois loggers: o uvicorn registra de novo todo erro que a API responde com 500."""
    escrito = _escrever(nome, linha_recusada, logging.Formatter("%(message)s"))

    assert SEGREDO not in escrito
    assert "Failing row" not in escrito
    # O que serve para investigar continua lá.
    assert "[abc123] falhou" in escrito
    assert "Traceback" in escrito
    assert "NotNullViolation" in escrito and 'column "nome"' in escrito
    assert "INSERT INTO usuario" in escrito


def test_vale_tambem_para_o_erro_que_causou_outro(linha_recusada):
    """A pilha de um `raise … from` traz os dois erros, e o DETAIL aparece duas vezes."""
    try:
        raise RuntimeError("a gravação falhou") from linha_recusada
    except RuntimeError as erro:
        escrito = _escrever("gih", erro, logging.Formatter("%(message)s"))

    assert SEGREDO not in escrito
    assert "a gravação falhou" in escrito
    assert "direct cause" in escrito


@pytest.mark.parametrize(
    "depois",
    [
        "",
        "\nHINT:  confira o valor",
        "\nCONTEXT:  função x",
        "\n[SQL: INSERT INTO usuario]",
        "\n\nThe above exception was the direct cause of the following exception:",
        "\n\nDuring handling of the above exception, another exception occurred:",
    ],
)
def test_o_detail_de_varias_linhas_sai_inteiro_e_o_resto_fica(depois):
    """Um texto gravado pode ter quebras de linha, e o DETAIL as repete."""
    antes = "psycopg.errors.CheckViolation: new row violates check constraint\n"
    limpo = registro.sem_dados_do_banco(f"{antes}DETAIL:  (1, Olá,\n\n{SEGREDO}\n, x).{depois}")

    assert limpo == f"{antes}{registro._OMITIDO}{depois}"


def test_o_texto_sem_detail_nao_muda():
    texto = "Traceback (most recent call last):\n  ...\nValueError: valor inválido"

    assert registro.sem_dados_do_banco(texto) == texto


def test_criar_o_administrador_nao_mostra_o_hash_se_o_banco_recusar(
    monkeypatch, capsys, linha_recusada
):
    from app import cli

    def recusar(*_args, **_opcoes):
        raise linha_recusada

    monkeypatch.setattr(cli, "gerar_hash", recusar)

    assert cli.criar_admin() == 1
    saida = capsys.readouterr().err
    assert "Falhou:" in saida
    assert SEGREDO not in saida


# ================================================================== o formato
def test_a_linha_do_log_tem_data_fuso_nivel_e_nome():
    [tratador] = [
        t for t in logging.getLogger("gih").handlers
        if type(t) is logging.StreamHandler and t.formatter._fmt == registro.FORMATO
    ]
    linha = tratador.format(
        logging.LogRecord("gih", logging.ERROR, "x.py", 1, "[%s] falhou", ("abc123",), None)
    )

    assert re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{4} ERROR gih: \[abc123\] falhou", linha
    )


def test_configurar_de_novo_nao_duplica_as_linhas():
    """A recarga do servidor de desenvolvimento, ou dois imports, escreveriam tudo em dobro."""
    gih = logging.getLogger("gih")
    antes = (list(gih.handlers), list(gih.filters))

    registro.configurar()

    assert (gih.handlers, gih.filters) == antes
    servidor = logging.getLogger("uvicorn.error").filters
    assert sum(isinstance(f, registro.SemDadosDoBanco) for f in servidor) == 1
