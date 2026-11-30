"""Testes da troca de senha — história H19, requisito RF07."""
from __future__ import annotations

from datetime import timedelta

import pytest
from sqlalchemy import select, update

from app import bloqueio
from app.auditoria import Acao
from app.config import config
from app.db import Sessao
from app.modelos import Auditoria, SessaoAcesso, TentativaLogin
from app.seguranca import SenhaFraca, validar_forca
from app.sessoes import Motivo
from tests.conftest import SENHA_PADRAO

COOKIE = config.sessao_cookie
NOVA = "outra-senha-bem-comprida"


def test_troca_com_a_senha_atual_correta(cliente, criar_usuario, autenticar):
    criar_usuario(login="gestora")
    autenticar("gestora")

    r = cliente.post(
        "/api/sessao/senha", json={"senha_atual": SENHA_PADRAO, "senha_nova": NOVA}
    )

    assert r.status_code == 204
    cliente.delete("/api/sessao")
    assert cliente.post(
        "/api/sessao", json={"login": "gestora", "senha": NOVA}
    ).status_code == 201


def test_a_senha_antiga_deixa_de_valer(cliente, criar_usuario, autenticar):
    criar_usuario(login="gestora")
    autenticar("gestora")
    cliente.post("/api/sessao/senha", json={"senha_atual": SENHA_PADRAO, "senha_nova": NOVA})
    cliente.delete("/api/sessao")

    r = cliente.post("/api/sessao", json={"login": "gestora", "senha": SENHA_PADRAO})

    assert r.status_code == 401


def test_exige_a_senha_atual(cliente, criar_usuario, autenticar):
    """RF07 — sem isso, um cookie roubado vira conta roubada em um passo."""
    criar_usuario(login="gestora")
    autenticar("gestora")

    r = cliente.post(
        "/api/sessao/senha", json={"senha_atual": "chute-errado-1", "senha_nova": NOVA}
    )

    # Erro do campo, para a tela da conta mostrá-lo embaixo da senha atual (H92).
    assert r.status_code == 422
    [erro] = r.json()["campos"]
    assert (erro["campo"], erro["mensagem"]) == ("senha_atual", "A senha atual está incorreta.")
    assert "chute-errado-1" not in r.text


def test_recusa_senha_fraca_explicando_a_regra(cliente, criar_usuario, autenticar):
    criar_usuario(login="gestora")
    autenticar("gestora")

    r = cliente.post("/api/sessao/senha", json={"senha_atual": SENHA_PADRAO, "senha_nova": "curta"})

    assert r.status_code == 422
    [erro] = r.json()["campos"]
    assert erro["campo"] == "senha_nova"
    # A mensagem precisa dizer o que fazer. "Senha inválida" obriga o usuário a
    # adivinhar a regra tentativa por tentativa.
    assert str(config.senha_tamanho_minimo) in erro["mensagem"]


def test_troca_derruba_as_outras_sessoes_e_mantem_a_atual(cliente, criar_usuario, autenticar):
    """Se a troca foi por suspeita de acesso indevido, deixar as outras sessões
    abertas anula o motivo de ter trocado. A que trocou continua, senão o
    usuário se desconecta sozinho ao tentar se proteger."""
    criar_usuario(login="gestora")

    autenticar("gestora")
    outro_dispositivo = cliente.cookies.get(COOKIE)

    # Limpar a jar antes do segundo login é o que simula um **segundo
    # dispositivo**. Sem isso, o cookie da primeira sessão viajaria junto e ela
    # seria revogada pela renovação de identificador da H13 — o teste passaria
    # medindo a coisa errada.
    cliente.cookies.clear()
    autenticar("gestora")
    atual = cliente.cookies.get(COOKIE)
    assert atual != outro_dispositivo

    # As duas estão vivas antes da troca; esta é a linha que dá sentido ao resto.
    cliente.cookies.set(COOKIE, outro_dispositivo)
    assert cliente.get("/api/sessao/atual").status_code == 200

    cliente.cookies.set(COOKIE, atual)
    assert cliente.post(
        "/api/sessao/senha", json={"senha_atual": SENHA_PADRAO, "senha_nova": NOVA}
    ).status_code == 204

    assert cliente.get("/api/sessao/atual").status_code == 200

    cliente.cookies.set(COOKIE, outro_dispositivo)
    assert cliente.get("/api/sessao/atual").status_code == 401


# ------------------------------------------ a senha atual errada (RNF11, #308)
ERRADA = "chute-errado-do-teste"
LIMITE = config.login_falhas_para_bloquear


def _errar(cliente, vezes: int = 1) -> list[int]:
    return [
        cliente.post(
            "/api/sessao/senha", json={"senha_atual": ERRADA, "senha_nova": NOVA}
        ).status_code
        for _ in range(vezes)
    ]


def _trilha() -> list[Auditoria]:
    with Sessao() as s:
        return list(s.scalars(
            select(Auditoria)
            .where(Auditoria.acao == Acao.SENHA_ATUAL_INCORRETA)
            .order_by(Auditoria.id)
        ))


def test_a_senha_atual_errada_entra_na_trilha_sem_a_senha(cliente, criar_usuario, autenticar):
    usuario_id = criar_usuario(login="gestora")
    autenticar("gestora")

    assert _errar(cliente) == [422]

    [registro] = _trilha()
    assert registro.usuario_id == usuario_id
    assert registro.detalhes == {"sessao_encerrada": False}
    with Sessao() as s:
        tentativas = list(s.scalars(select(TentativaLogin)))
    gravado = [(t.login, t.origem) for t in tentativas] + [(registro.acao, registro.detalhes)]
    assert ERRADA not in str(gravado)


def test_os_erros_seguidos_encerram_so_aquela_sessao(cliente, criar_usuario, autenticar):
    """Quem usa uma sessão aberta não pode tentar a senha sem limite. A conta, as outras
    sessões e quem está na mesma origem continuam como estavam."""
    criar_usuario(login="gestora")
    criar_usuario(login="colega")
    autenticar("gestora")
    outro_dispositivo = cliente.cookies.get(COOKIE)
    cliente.cookies.clear()
    autenticar("gestora")
    atacada = cliente.cookies.get(COOKIE)

    assert _errar(cliente, LIMITE) == [422] * (LIMITE - 1) + [401]

    # O fim da sessão está gravado, e não só na resposta: o 401 desfaz a transação.
    assert cliente.get("/api/sessao/atual").status_code == 401
    assert [r.detalhes["sessao_encerrada"] for r in _trilha()] == [False] * (LIMITE - 1) + [True]
    with Sessao() as s:
        motivos = list(s.scalars(
            select(SessaoAcesso.motivo_revogacao).where(SessaoAcesso.revogada_em.is_not(None))
        ))
    assert motivos == [Motivo.SENHA_ATUAL_INCORRETA]

    cliente.cookies.clear()
    cliente.cookies.set(COOKIE, outro_dispositivo)
    assert cliente.get("/api/sessao/atual").status_code == 200
    assert atacada != outro_dispositivo

    # A mesma pessoa e uma colega, da mesma origem, entram normalmente.
    for login in ("gestora", "colega"):
        cliente.cookies.clear()
        r = cliente.post("/api/sessao", json={"login": login, "senha": SENHA_PADRAO})
        assert r.status_code == 201, r.text


def test_acertar_a_senha_atual_zera_a_contagem(cliente, criar_usuario, autenticar):
    criar_usuario(login="gestora")
    autenticar("gestora")

    assert _errar(cliente, LIMITE - 1) == [422] * (LIMITE - 1)
    # A senha nova é fraca, mas a atual está certa: é ela que zera.
    r = cliente.post("/api/sessao/senha", json={"senha_atual": SENHA_PADRAO, "senha_nova": "curta"})
    assert r.json()["campos"][0]["campo"] == "senha_nova"

    assert _errar(cliente, LIMITE - 1) == [422] * (LIMITE - 1)
    assert cliente.get("/api/sessao/atual").status_code == 200


def test_os_erros_de_antes_da_janela_nao_contam(cliente, criar_usuario, autenticar):
    criar_usuario(login="gestora")
    autenticar("gestora")
    _errar(cliente, LIMITE - 1)
    with Sessao() as s:
        s.execute(update(TentativaLogin).values(
            ocorrido_em=TentativaLogin.ocorrido_em
            - timedelta(minutes=config.login_janela_minutos + 1)
        ))
        s.commit()

    assert _errar(cliente) == [422]
    assert cliente.get("/api/sessao/atual").status_code == 200


def test_os_erros_da_troca_e_os_da_entrada_nao_se_somam(cliente, criar_usuario, autenticar):
    """Nos dois sentidos: cada contagem tem a sua chave."""
    criar_usuario(login="gestora")
    autenticar("gestora")
    origem = "testclient"

    _errar(cliente, LIMITE - 1)
    assert not bloqueio.esta_bloqueada(origem)

    for _ in range(LIMITE):
        bloqueio.registrar_tentativa("alguem", origem, sucesso=False)
    assert bloqueio.esta_bloqueada(origem)
    r = cliente.post("/api/sessao/senha", json={"senha_atual": SENHA_PADRAO, "senha_nova": NOVA})
    assert r.status_code == 204


def test_sem_sessao_nao_troca_senha(cliente):
    r = cliente.post("/api/sessao/senha", json={"senha_atual": "a", "senha_nova": NOVA})
    assert r.status_code == 401


# ------------------------------------------------------ regra de força, isolada
@pytest.mark.parametrize(
    "senha",
    [
        "curta",  # abaixo do mínimo
        "aaaaaaaaaaaaaaa",  # comprida, mas repetitiva
        "gestora-2026",  # contém o login
        "GESTORA-2026",  # contém o login, ignorando caixa
    ],
)
def test_senhas_recusadas(senha):
    with pytest.raises(SenhaFraca):
        validar_forca(senha, "gestora")


@pytest.mark.parametrize(
    "senha",
    [
        "cavalo-bateria-grampo",  # frase longa sem símbolo nenhum
        "P@ssw0rd-do-turno",
        "1234567890abcdef",
    ],
)
def test_senhas_aceitas(senha):
    """Comprimento vale mais que composição obrigatória.

    Exigir maiúscula, número e símbolo produz `Senha@123`, que um dicionário
    quebra antes de uma frase longa sem símbolo algum.
    """
    validar_forca(senha, "gestora")
