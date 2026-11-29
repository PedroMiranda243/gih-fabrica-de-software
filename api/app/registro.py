"""O log da API: o formato das linhas, e o que não pode entrar nelas.

**O formato** (RNF19, #316). Sem configuração, o Python usa a saída de emergência
dele, que escreve só a mensagem: o identificador de correlação achava o erro, mas
não dizia quando ele foi. O logger `gih` ganha data, fuso, nível e nome. O do
servidor (uvicorn) já tem o formato dele, e continua igual.

**Os dados** (#311). O `hide_parameters` de `app/db.py` tira do erro os valores da
consulta, mas não basta. Quando uma restrição recusa uma linha, o PostgreSQL a
repete **inteira** no `DETAIL` da mensagem — num usuário, com o hash da senha. Aqui
esse trecho sai da pilha antes de ela ser escrita.
"""
from __future__ import annotations

import logging
import re

FORMATO = "%(asctime)s %(levelname)s %(name)s: %(message)s"
FORMATO_DA_DATA = "%Y-%m-%dT%H:%M:%S%z"

# O DETAIL pode ter várias linhas, porque um texto gravado pode ter quebras. Ele vai
# até o próximo trecho que o PostgreSQL, o SQLAlchemy ou o Python acrescentam.
_DETALHE = re.compile(
    r"DETAIL:.*?"
    r"(?=\n(?:HINT|CONTEXT|STATEMENT):"
    r"|\n\[SQL|\n\(Background on this error"
    r"|\n\nThe above exception|\n\nDuring handling|\Z)",
    re.DOTALL,
)
_OMITIDO = "DETAIL:  (omitido: pode repetir os dados da linha)"


def sem_dados_do_banco(texto: str) -> str:
    """A pilha sem o `DETAIL` do PostgreSQL. A restrição recusada e a consulta ficam."""
    return _DETALHE.sub(_OMITIDO, texto)


class SemDadosDoBanco(logging.Filter):
    """Escreve a pilha já sem o `DETAIL`, para qualquer saída do log.

    Um filtro, e não um formatador: o uvicorn registra de novo, com o formatador
    dele, todo erro que a API responde com 500. O formatador padrão só monta a
    pilha se `exc_text` ainda estiver vazio; preenchido aqui, vale para todos.
    """

    def filter(self, registro: logging.LogRecord) -> bool:
        if registro.exc_info and not registro.exc_text:
            pilha = logging.Formatter().formatException(registro.exc_info)
            registro.exc_text = sem_dados_do_banco(pilha)
        return True


def configurar() -> None:
    """Prepara os dois loggers por onde passa um erro da API. Chamar de novo não repete nada."""
    for nome in ("gih", "uvicorn.error"):
        logger = logging.getLogger(nome)
        if not any(isinstance(f, SemDadosDoBanco) for f in logger.filters):
            logger.addFilter(SemDadosDoBanco())

    gih = logging.getLogger("gih")
    if not gih.handlers:
        saida = logging.StreamHandler()
        saida.setFormatter(logging.Formatter(FORMATO, datefmt=FORMATO_DA_DATA))
        gih.addHandler(saida)
