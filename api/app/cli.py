"""Comandos de manutenção da API.

Uso:
    python -m app.cli criar-admin        # só cria se não houver nenhum administrador
    python -m app.cli criar-usuario --login gestor.exemplo --nome "Gestor Exemplo" --perfil GESTOR
    python -m app.cli redefinir-senha --login admin
    python -m app.cli treinar-modelo
    python -m app.cli popular-demonstracao                 # a base de demonstração, numa base vazia

Em `criar-usuario` e `redefinir-senha` a senha é **digitada no terminal**, nunca
passada como argumento. Com o ambiente no ar:

    docker compose exec api python -m app.cli criar-usuario --login ... --nome ...

Existe por causa do ovo e da galinha: sem usuário no banco não há como entrar, e
criar usuário exige estar autenticado como Administrador (RF03).
"""
from __future__ import annotations

import argparse
import getpass
import importlib.util
import os
import secrets
import sys
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import func, select

from app import auditoria, servico_previsao, sessoes
from app.auditoria import Acao
from app.config import config
from app.db import Sessao
from app.erros import mensagem_de, nome_do_campo
from app.esquemas import LimiaresSegmentacao, NovoUsuario
from app.modelos import (
    AcaoComercial,
    Categoria,
    ConfiguracaoSegmentacao,
    Parceiro,
    Perfil,
    Periodo,
    SituacaoTreino,
    TreinoModelo,
    Usuario,
)
from app.registro import sem_dados_do_banco
from app.seguranca import SenhaFraca, gerar_hash, validar_forca
from app.servico_segmentacao import (
    Limiares,
    limiares_vigentes,
    reprocessar,
    reprocessar_tudo,
)


def criar_admin() -> int:
    """Cria o administrador inicial, se ainda não existir nenhum.

    Idempotente de propósito: o entrypoint chama a cada subida do container, e o
    RNF07 pede que o ambiente suba com um comando só, sem etapa manual.

    **Não há senha padrão.** O repositório é público (regra 2.1), e um
    `admin/admin` no código seria uma porta aberta em qualquer implantação que
    esquecesse de trocá-la. Sem `GIH_ADMIN_SENHA` no ambiente, sorteia uma e
    imprime — quem sobe o sistema lê no log e troca no primeiro acesso.
    """
    s = Sessao()
    try:
        ja_existe = s.scalar(
            select(func.count())
            .select_from(Usuario)
            .where(Usuario.perfil == Perfil.ADMINISTRADOR, Usuario.ativo.is_(True))
        )
        if ja_existe:
            print("Administrador já existe — nada a fazer.")
            return 0

        senha = config.admin_senha or secrets.token_urlsafe(12)
        sorteada = not config.admin_senha

        s.add(
            Usuario(
                login=config.admin_login,
                nome=config.admin_nome,
                senha_hash=gerar_hash(senha),
                perfil=Perfil.ADMINISTRADOR,
                ativo=True,
            )
        )
        s.commit()

        print(f"Administrador criado: {config.admin_login}")
        if sorteada:
            print(f"Senha sorteada: {senha}")
            print("Anote agora — ela não é gravada em lugar nenhum e não pode ser recuperada.")
        return 0
    except Exception as e:
        s.rollback()
        # O erro do banco pode repetir a linha recusada, com o hash da senha (#311).
        print(f"Falhou: {sem_dados_do_banco(str(e))}", file=sys.stderr)
        return 1
    finally:
        s.close()


def _ler_senha(login: str) -> str:
    """A senha nova, digitada por quem roda o comando.

    **Nunca por argumento de linha de comando.** Argumento fica no histórico do
    shell e aparece na lista de processos para qualquer usuário da máquina.
    Fora do terminal interativo (automação, CI), vem de `GIH_SENHA_NOVA`.
    """
    senha = os.environ.get("GIH_SENHA_NOVA")
    if senha:
        return senha
    if not sys.stdin.isatty():
        raise ValueError(
            "Sem terminal interativo para digitar a senha. Rode com "
            "`docker compose exec api ...` (sem -T) ou defina GIH_SENHA_NOVA."
        )
    primeira = getpass.getpass(f"Senha para {login}: ")
    if getpass.getpass("Repita a senha: ") != primeira:
        raise ValueError("As duas senhas não conferem.")
    return primeira


def criar_usuario(argumentos: list[str]) -> int:
    """Cria um usuário pelo terminal.

    Resolve o problema de quem acabou de clonar o projeto: a senha do
    administrador inicial é sorteada e só aparece no log da primeira subida, e
    importação e parceiros nem são do Administrador (UC03, UC04). Sem isto, subir
    o ambiente terminava numa tela de login sem ninguém que pudesse passar dela.

    Valida pelas **mesmas** regras da API — o esquema `NovoUsuario` e
    `validar_forca` — em vez de repetir a política aqui, onde ela divergiria.
    """
    p = argparse.ArgumentParser(prog="python -m app.cli criar-usuario")
    p.add_argument("--login", required=True)
    p.add_argument("--nome", required=True)
    # Parceiro fica de fora: exige vínculo com um parceiro, que é decisão de
    # tela de administração, não de terminal.
    p.add_argument(
        "--perfil",
        default=Perfil.GESTOR.value,
        choices=[Perfil.ADMINISTRADOR.value, Perfil.GESTOR.value, Perfil.ANALISTA.value],
    )
    a = p.parse_args(argumentos)

    try:
        senha = _ler_senha(a.login)
        dados = NovoUsuario(login=a.login, nome=a.nome, senha=senha, perfil=Perfil(a.perfil))
        validar_forca(dados.senha, dados.login)
    except ValidationError as e:
        # As mensagens da tela, uma por campo. O texto do Pydantic sairia em inglês e
        # repetiria o que foi digitado, inclusive parte da senha (#318).
        for erro in e.errors():
            print(f"Recusado: {nome_do_campo(erro['loc'])}: {mensagem_de(erro)}", file=sys.stderr)
        return 1
    except (ValueError, SenhaFraca) as e:
        print(f"Recusado: {e}", file=sys.stderr)
        return 1

    s = Sessao()
    try:
        if s.scalar(select(Usuario).where(Usuario.login == dados.login)):
            print(
                f"Já existe o login {dados.login!r}. Para trocar a senha dele, use "
                "`redefinir-senha`.",
                file=sys.stderr,
            )
            return 1

        usuario = Usuario(
            login=dados.login,
            nome=dados.nome,
            senha_hash=gerar_hash(dados.senha),
            perfil=dados.perfil,
            ativo=True,
        )
        s.add(usuario)
        s.commit()
    finally:
        s.close()

    # Criado pelo terminal continua sendo criado: a trilha precisa responder
    # "de onde veio este usuário" mesmo quando não foi pela tela.
    auditoria.registrar(
        Acao.USUARIO_CRIADO,
        detalhes={"alvo": usuario.id, "login": dados.login, "perfil": str(dados.perfil)},
        origem="cli",
    )
    print(f"Usuário criado: {dados.login} ({dados.perfil})")
    return 0


def redefinir_senha(argumentos: list[str]) -> int:
    """Troca a senha de um usuário pelo terminal, e derruba as sessões dele.

    É o caminho de recuperação que não existia: perdida a senha sorteada do
    administrador, não havia volta. Derrubar as sessões abertas é o mesmo que a
    troca pela API faz (H19) — senha redefinida com sessão antiga ainda de pé
    não revogaria o acesso de quem motivou a troca.
    """
    p = argparse.ArgumentParser(prog="python -m app.cli redefinir-senha")
    p.add_argument("--login", required=True)
    a = p.parse_args(argumentos)

    s = Sessao()
    try:
        usuario = s.scalar(select(Usuario).where(Usuario.login == a.login))
        if usuario is None:
            print(f"Não existe o login {a.login!r}.", file=sys.stderr)
            return 1

        try:
            senha = _ler_senha(a.login)
            validar_forca(senha, a.login)
        except (ValueError, SenhaFraca) as e:
            print(f"Recusado: {e}", file=sys.stderr)
            return 1

        usuario.senha_hash = gerar_hash(senha)
        derrubadas = sessoes.revogar_do_usuario(
            s, usuario.id, sessoes.Motivo.SENHA_REDEFINIDA
        )
        s.commit()
        usuario_id = usuario.id
    finally:
        s.close()

    # `SENHA_REDEFINIDA`, e sem autor: quem escolheu a senha não foi a dona da conta, e
    # o terminal não sabe quem está nele. Antes saía `SENHA_ALTERADA` com ela como
    # autora, e a trilha dizia que a própria pessoa trocou a senha (#315).
    auditoria.registrar(
        Acao.SENHA_REDEFINIDA,
        detalhes={
            "alvo": usuario_id,
            "login": a.login,
            "sessoes_encerradas": derrubadas,
            "via": "cli",
        },
        origem="cli",
    )
    print(f"Senha redefinida para {a.login}. Sessões encerradas: {derrubadas}.")
    return 0


def reprocessar_segmentos(argumentos: list[str]) -> int:
    """Recalcula a segmentação de uma base já carregada (H33).

    A importação segmenta o que ela grava, mas quem já tinha dados antes desta
    história ficaria sem segmento nenhum até importar de novo — e o painel
    mostraria a distribuição vazia sem dizer por quê. Este comando fecha essa
    porta.

    Serve também para depois de mudar um limiar (H34) e para reconstruir a
    classificação quando a regra muda: como `reprocessar` é idempotente, rodar
    à toa não faz mal.
    """
    p = argparse.ArgumentParser(prog="python -m app.cli reprocessar-segmentos")
    p.add_argument(
        "--periodo-id",
        type=int,
        help="Só este período. O padrão é a base inteira.",
    )
    a = p.parse_args(argumentos)

    s = Sessao()
    try:
        if a.periodo_id is None:
            periodos = reprocessar_tudo(s)
            s.commit()
            print(f"Segmentação recalculada em {periodos} período(s).")
            return 0

        if s.get(Periodo, a.periodo_id) is None:
            print(f"Não existe o período {a.periodo_id}.", file=sys.stderr)
            return 1

        distribuicao = reprocessar(s, a.periodo_id)
        s.commit()
        print(f"Segmentação recalculada no período {a.periodo_id}:")
        for segmento, quantos in sorted(distribuicao.items(), key=lambda kv: -kv[1]):
            print(f"  {segmento.value:<14} {quantos}")
        return 0
    finally:
        s.close()


def configurar_segmentacao(argumentos: list[str]) -> int:
    """Lê ou altera os limiares da segmentação pelo terminal (RF21, H34).

    Existe porque **não há tela de administração**: sem ele, mudar um limiar
    exigiria montar a requisição à mão contra a API. Sem argumento nenhum, só
    mostra o que está em vigor.

    Valida pelo **mesmo** esquema da API, `LimiaresSegmentacao`, em vez de
    repetir os limites aqui, onde eles divergiriam na primeira mudança.
    """
    p = argparse.ArgumentParser(prog="python -m app.cli configurar-segmentacao")
    p.add_argument("--top-n", type=int, help="Quantos parceiros formam o Top N.")
    p.add_argument("--periodos-tendencia", type=int, help="Períodos consecutivos de queda ou alta.")
    p.add_argument("--periodos-novato", type=int, help="Abaixo disto, o parceiro é recém-chegado.")
    p.add_argument(
        "--reprocessar",
        action="store_true",
        help="Reclassifica a base inteira depois de alterar. Sem isto, só o painel mais recente"
        " muda na próxima importação.",
    )
    a = p.parse_args(argumentos)

    s = Sessao()
    try:
        vigentes = limiares_vigentes(s)
        mudancas = {
            campo: valor
            for campo, valor in (
                ("top_n", a.top_n),
                ("periodos_tendencia", a.periodos_tendencia),
                ("periodos_novato", a.periodos_novato),
            )
            if valor is not None
        }

        if not mudancas:
            print("Limiares em vigor:")
            print(f"  top_n                {vigentes.top_n}")
            print(f"  periodos_tendencia   {vigentes.periodos_tendencia}")
            print(f"  periodos_novato      {vigentes.periodos_novato}")
            return 0

        try:
            novos = LimiaresSegmentacao(
                top_n=mudancas.get("top_n", vigentes.top_n),
                periodos_tendencia=mudancas.get(
                    "periodos_tendencia", vigentes.periodos_tendencia
                ),
                periodos_novato=mudancas.get("periodos_novato", vigentes.periodos_novato),
            )
        except ValueError as e:
            print(f"Recusado: {e}", file=sys.stderr)
            return 1

        configuracao = s.get(ConfiguracaoSegmentacao, 1)
        if configuracao is None:
            configuracao = ConfiguracaoSegmentacao(id=1, **novos.model_dump())
            s.add(configuracao)
        else:
            for campo, valor in novos.model_dump().items():
                setattr(configuracao, campo, valor)
        s.flush()

        periodos = 0
        if a.reprocessar:
            periodos = reprocessar_tudo(s, Limiares(**novos.model_dump()))
        s.commit()
    finally:
        s.close()

    auditoria.registrar(
        Acao.SEGMENTACAO_CONFIGURADA,
        detalhes={
            "anterior": {
                "top_n": vigentes.top_n,
                "periodos_tendencia": vigentes.periodos_tendencia,
                "periodos_novato": vigentes.periodos_novato,
            },
            "novo": novos.model_dump(),
            "via": "cli",
            "periodos": periodos,
        },
        origem="cli",
    )

    print("Limiares atualizados:")
    for campo, valor in novos.model_dump().items():
        anterior = getattr(vigentes, campo)
        marca = "" if anterior == valor else f"  (era {anterior})"
        print(f"  {campo:<20} {valor}{marca}")
    if a.reprocessar:
        print(f"Segmentação recalculada em {periodos} período(s).")
    else:
        print(
            "Os períodos já classificados mantêm a classificação antiga. "
            "Use --reprocessar, ou o comando reprocessar-segmentos."
        )
    return 0


def treinar_modelo(argumentos: list[str]) -> int:
    """Treina o modelo preditivo pelo terminal (UC07, H45).

    O mesmo treino da tela, com as mesmas regras: recusa com histórico curto
    (UC07-E1) ou com outro treino rodando, e só põe em uso a versão que supera
    as referências (UC07-A1). Aqui ele roda até o fim antes de o comando
    voltar — não há tela para acompanhar. Serve para a base de demonstração
    nascer com previsão, pelo `resetar_banco.py`.
    """
    argparse.ArgumentParser(prog="python -m app.cli treinar-modelo").parse_args(argumentos)

    s = Sessao()
    try:
        try:
            treino = servico_previsao.iniciar(s, usuario_id=None)
        except servico_previsao.TreinoRecusado as recusa:
            print(recusa.erro, file=sys.stderr)
            print(recusa.ajuda, file=sys.stderr)
            return 1
        s.commit()
        treino_id = treino.id
    finally:
        s.close()

    print(f"Treinando (treino {treino_id})...")
    servico_previsao.executar(treino_id, origem="cli")

    s = Sessao()
    try:
        treino = s.get(TreinoModelo, treino_id)
        if treino.situacao is not SituacaoTreino.CONCLUIDO:
            print(f"O treino falhou: {treino.motivo}", file=sys.stderr)
            return 1
        print(
            f"Concluído: {treino.parceiros} parceiros, {treino.periodos} períodos, "
            f"{treino.amostras_teste} amostras de teste."
        )
        def br(texto: str) -> str:
            return texto.replace(".", ",")

        print(
            br(
                f"  MAPE   rede {treino.mape_modelo:.2%} · último período {treino.mape_ultimo:.2%}"
                f" · média móvel {treino.mape_media_movel:.2%}"
            )
        )
        print(
            br(
                f"  Brier  rede {treino.brier_modelo:.4f}"
                f" · referência {treino.brier_referencia:.4f}"
            )
        )
        print(f"Versão em uso: {treino.versao_em_uso}")
        if treino.motivo:
            print(treino.motivo)
        return 0
    finally:
        s.close()


# O gerador da massa sintética: dentro da imagem da API, copiado pelo Dockerfile;
# fora dela, na raiz do repositório. Ele mora em `scripts/` porque o núcleo e as
# medições o usam de lá — o teste do cenário do otimizador lê o catálogo de ações
# direto do arquivo.
GERADOR = (
    Path("/scripts/gerar_dados_sinteticos.py"),
    Path(__file__).resolve().parents[2] / "scripts" / "gerar_dados_sinteticos.py",
)


def _gerador():
    caminho = next((c for c in GERADOR if c.exists()), None)
    if caminho is None:
        return None
    especificacao = importlib.util.spec_from_file_location("gerar_dados_sinteticos", caminho)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


def popular_demonstracao(argumentos: list[str]) -> int:
    """A base de demonstração inteira, de dentro do contêiner (H72, RNF27).

    **Para quem avalia, sem Python na máquina.** O `scripts/resetar_banco.py` faz
    o mesmo pelo host, e pede as dependências da API instaladas nele — no ensaio
    da H72, quem seguia o README chegava à tela vazia e parava num
    `ModuleNotFoundError`. Aqui é um comando só, na imagem que já tem tudo: gera
    a massa sintética, segmenta e treina o modelo preditivo, e a aplicação abre
    com painel, previsão e campanha.

    **Sobre uma base vazia, não apaga nada**: grava a massa ao lado dos usuários
    que já existem. Com dados de negócio na base, só roda com `--substituir`, e aí
    o gerador esvazia as tabelas — **e os usuários vão junto**: `usuario.parceiro_id`
    aponta para `parceiro`, e o `TRUNCATE ... CASCADE` esvazia quem aponta. O
    comando recria o administrador e avisa, como o `resetar_banco.py`.
    """
    from gih_modelo import PERIODOS_MINIMOS

    p = argparse.ArgumentParser(prog="python -m app.cli popular-demonstracao")
    p.add_argument("--parceiros", type=int, default=500, help="100 a 10.000 (padrão: 500)")
    p.add_argument("--periodos", type=int, default=12, help="semanas de histórico (padrão: 12)")
    p.add_argument("--semente", type=int, default=42, help="a mesma semente, a mesma rede")
    p.add_argument(
        "--substituir", action="store_true", help="apaga os dados de negócio que já existem"
    )
    a = p.parse_args(argumentos)
    if not 100 <= a.parceiros <= 10_000:
        p.error("--parceiros deve estar entre 100 e 10.000 (RF16)")
    if a.periodos < PERIODOS_MINIMOS:
        p.error(f"--periodos deve ser no mínimo {PERIODOS_MINIMOS}: com menos, o modelo não treina")

    s = Sessao()
    try:
        ocupada = {
            nome: s.scalar(select(func.count()).select_from(modelo))
            for nome, modelo in (
                ("períodos", Periodo),
                ("parceiros", Parceiro),
                ("categorias", Categoria),
                ("ações comerciais", AcaoComercial),
            )
        }
    finally:
        s.close()
    ocupada = {nome: n for nome, n in ocupada.items() if n}
    if ocupada and not a.substituir:
        print(
            "A base já tem dados: "
            + ", ".join(f"{n} {nome}" for nome, n in ocupada.items())
            + ". Para trocá-los pela massa de demonstração, passe --substituir: isso apaga os "
            "dados de negócio e os usuários, e recria o administrador.",
            file=sys.stderr,
        )
        return 1

    gerador = _gerador()
    if gerador is None:
        print(
            "O gerador de dados não está nesta instalação: reconstrua a imagem da API "
            "(docker compose up -d --build).",
            file=sys.stderr,
        )
        return 1

    gerador.gerar(a.parceiros, a.periodos, a.semente, a.substituir)
    if a.substituir:
        print()
        print("Os usuários foram apagados junto com os dados. O administrador volta:")
        if criar_admin():
            return 1
        print("Os logins pessoais se recriam com criar-usuario.")
    print()
    codigo = reprocessar_segmentos([])
    if codigo:
        return codigo
    print()
    return treinar_modelo([])


# Cada comando recebe o resto da linha de comando. `criar-admin` não tem
# argumentos e é chamado pelo entrypoint a cada subida.
COMANDOS = {
    "criar-admin": lambda _argumentos: criar_admin(),
    "criar-usuario": criar_usuario,
    "redefinir-senha": redefinir_senha,
    "reprocessar-segmentos": reprocessar_segmentos,
    "configurar-segmentacao": configurar_segmentacao,
    "treinar-modelo": treinar_modelo,
    "popular-demonstracao": popular_demonstracao,
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in COMANDOS:
        print(f"Comandos: {', '.join(COMANDOS)}", file=sys.stderr)
        return 2
    return COMANDOS[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    raise SystemExit(main())
