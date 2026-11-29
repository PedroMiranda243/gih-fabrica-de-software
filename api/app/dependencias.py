"""Dependências do FastAPI: transação, usuário da sessão e autorização por perfil.

A regra 2.5 do CLAUDE.md e o RNF14 dizem a mesma coisa: **autorização é
verificada no servidor, em todos os endpoints**. Esconder botão não é controle
de acesso. Por isso a checagem de perfil mora aqui, como dependência declarada
na rota — e não espalhada em `if` dentro de cada função, onde esquecer um é
silencioso.

A cobertura sistemática disso — cada endpoint contra cada perfil — está em
`tests/test_autorizacao.py` (H17).
"""
from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Request, status
from fastapi.routing import APIRoute
from sqlalchemy.orm import Session

from app import auditoria, sessoes
from app.auditoria import Acao
from app.config import config
from app.db import sessao as transacao
from app.modelos import Perfil, SessaoAcesso, Usuario


def nao_autenticado() -> HTTPException:
    """O 401 de quem chega sem sessão válida — **uma exceção nova a cada vez**.

    Uma constante do módulo, relançada, parece igual e não é: o Python pendura o
    traceback na própria exceção, e a cada `raise` acrescenta os frames do
    pedido, com as variáveis deles. Com a exceção compartilhada, a memória
    crescia a cada 401 e guardava dados de todo pedido recusado (#310).
    """
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Sessão inválida ou expirada.",
    )


def banco() -> Iterator[Session]:
    """Uma transação por requisição: comita no fim, reverte se algo estourar."""
    with transacao() as s:
        yield s


Banco = Annotated[Session, Depends(banco)]


def sessao_atual(
    s: Banco,
    gih_sessao: Annotated[str | None, Cookie(alias=config.sessao_cookie)] = None,
) -> SessaoAcesso:
    sessao = sessoes.validar(s, gih_sessao)
    if sessao is None:
        raise nao_autenticado()
    return sessao


SessaoAtual = Annotated[SessaoAcesso, Depends(sessao_atual)]


def usuario_atual(sessao: SessaoAtual) -> Usuario:
    """O usuário dono da sessão.

    Reconfere `ativo` a cada requisição em vez de confiar no que valia no login:
    desativar alguém precisa ter efeito agora, não na próxima vez que ele
    entrar. A H15 já derruba as sessões ao desativar — isto é a segunda barreira,
    para o caso de alguém desativar um usuário por outro caminho.
    """
    usuario = sessao.usuario
    if usuario is None or not usuario.ativo:
        raise nao_autenticado()
    return usuario


UsuarioAtual = Annotated[Usuario, Depends(usuario_atual)]


def exigir(*perfis: Perfil):
    """Dependência que restringe a rota aos perfis informados.

    Uso: `@router.get(..., dependencies=[Depends(exigir(Perfil.ADMINISTRADOR))])`

    A negação entra na auditoria: tentativa de acesso fora do perfil é
    exatamente o tipo de evento que se procura depois (RF06).
    """
    permitidos = set(perfis)

    def verificar(request: Request, usuario: UsuarioAtual) -> Usuario:
        if usuario.perfil not in permitidos:
            auditoria.registrar(
                Acao.ACESSO_NEGADO,
                usuario_id=usuario.id,
                detalhes={
                    # Não `request.url`: ele usa o `Host`, que vem de quem pede (#341).
                    "caminho": request.scope["path"],
                    "metodo": request.method,
                    "perfil": str(usuario.perfil),
                },
                origem=auditoria.origem_de(request),
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Seu perfil não permite esta operação.",
            )
        return usuario

    # Os perfis ficam presos à própria dependência, e não numa tabela à parte:
    # é daqui que `telas_de` lê, e assim o menu não tem como divergir do que a
    # rota cobra.
    verificar.perfis = frozenset(permitidos)
    return verificar


# As áreas que a interface desenha, cada uma com a rota que a sustenta. **Os
# perfis de cada área não estão aqui**: vêm do `exigir` da própria rota. Mudar a
# permissão da rota muda o menu junto — a interface não reescreve a matriz de
# autorização, só pergunta a ela (regras 2.4 e 2.5).
TELAS: dict[str, tuple[str, str]] = {
    "painel": ("GET", "/api/painel/indicadores"),
    # Não é tela: é o bloco da previsão e da campanha dentro do painel (H83), que o
    # Administrador não vê.
    "painel_decisao": ("GET", "/api/painel/decisao"),
    "importar": ("POST", "/api/importacoes"),
    "historico_importacoes": ("GET", "/api/importacoes"),
    "parceiros": ("GET", "/api/parceiros"),
    "usuarios": ("GET", "/api/usuarios"),
    "auditoria": ("GET", "/api/auditoria"),
    "configuracao": ("GET", "/api/configuracao/segmentacao"),
    "modelo": ("GET", "/api/modelo"),
    "campanha": ("GET", "/api/campanha"),
    # Não é tela: é a capacidade de calcular o plano, que o Analista não tem
    # (UC08). A ajuda a usa para dizer a cada perfil o que ele faz (RF55).
    "calcular_campanha": ("POST", "/api/otimizacoes"),
    # O histórico das execuções (RF34), e abrir o plano de uma delas: o
    # Administrador tem a primeira e não a segunda, e a tela desenha a linha com
    # ou sem o link a partir daqui.
    "execucoes": ("GET", "/api/otimizacoes"),
    "execucao": ("GET", "/api/otimizacoes/{execucao_id}"),
    "benchmark": ("GET", "/api/benchmark"),
    "mensagens": ("GET", "/api/mensagens/geracao"),
    "aprovacao": ("GET", "/api/mensagens"),
    # Não é tela: é a capacidade de decidir, que a fila usa para mostrar os botões.
    "decidir_mensagens": ("POST", "/api/mensagens/{mensagem_id}/aprovacao"),
    # Os relatórios (UC15): os três da rede são do Gestor e do Analista, e o de
    # operações, do Administrador. O menu mostra a cada um o que ele abre.
    "relatorios": ("GET", "/api/relatorios/desempenho"),
    "relatorio_operacoes": ("GET", "/api/relatorios/operacoes"),
    "meu_desempenho": ("GET", "/api/meu-desempenho"),
    "assistente": ("GET", "/api/assistente"),
    # Não é tela: a ajuda (RF55) é de todos, mas os segmentos e os limiares da
    # rede não vão para o Parceiro (RF26). A tela só pede as regras a quem as tem.
    "ajuda_regras": ("GET", "/api/ajuda/regras"),
}


def perfis_da_rota(rota: APIRoute) -> frozenset[Perfil] | None:
    """Os perfis que a rota aceita; `None` quando basta estar autenticado.

    Rota com mais de um `exigir` — o do roteador e o da própria rota — só deixa
    passar quem está em todos, então os conjuntos se cruzam.
    """
    conjuntos = [
        d.dependency.perfis for d in rota.dependencies if hasattr(d.dependency, "perfis")
    ]
    return frozenset.intersection(*conjuntos) if conjuntos else None


def telas_de(rotas: Iterable, perfil: Perfil) -> list[str]:
    """As áreas que o perfil abre, na ordem de `TELAS`."""
    indice = {
        (metodo, rota.path): rota
        for rota in rotas
        if isinstance(rota, APIRoute)
        for metodo in rota.methods
    }
    telas = []
    for nome, chave in TELAS.items():
        rota = indice.get(chave)
        if rota is None:
            # Falhar alto: uma tela apontando para rota que sumiu desapareceria
            # do menu em silêncio, e ninguém saberia por quê.
            raise RuntimeError(f"A tela {nome!r} aponta para {chave}, que não existe mais.")
        perfis = perfis_da_rota(rota)
        if perfis is None or perfil in perfis:
            telas.append(nome)
    return telas
