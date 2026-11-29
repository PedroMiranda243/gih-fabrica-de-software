"""Acesso ao banco.

Toda consulta usa SQLAlchemy com parâmetros — nunca concatenação de entrada do
usuário (RNF13).
"""
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import config

# `hide_parameters`: sem ele, o erro do banco traz os valores da consulta — hash de
# senha, contato, texto de mensagem —, e o `log.exception` os gravaria no log. O
# `DETAIL` do PostgreSQL, que repete a linha recusada, sai em `app/registro.py` (#311).
engine = create_engine(
    config.database_url, pool_pre_ping=True, future=True, hide_parameters=True
)
Sessao = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def restricao_violada(erro: IntegrityError) -> str | None:
    """O nome da restrição que o banco recusou, dito pelo próprio banco.

    Tratar toda violação como "nome em uso" manda a pessoa corrigir o campo errado
    (#227, #318).
    """
    return getattr(getattr(erro.orig, "diag", None), "constraint_name", None)


class Base(DeclarativeBase):
    """Base das entidades. O modelo de dados entra na história H07."""


@contextmanager
def sessao() -> Iterator[Session]:
    """Sessão com commit ao final e rollback em caso de erro.

    A ingestão depende disso: ou o período inteiro entra, ou nada entra (UC03, E2).
    """
    s = Sessao()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()
