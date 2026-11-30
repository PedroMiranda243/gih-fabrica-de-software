"""Aplicação FastAPI do Growth Intelligence Hub.

São públicos: `/api/health`, a abertura de sessão e a documentação da API
(`/api/docs`, `/api/redoc` e `/api/openapi.json`), que a borda do acesso remoto
bloqueia. Todo o resto exige sessão válida, e a autorização por perfil é verificada no servidor
a cada requisição (RF05, RNF14) — ver `app/dependencias.py`.
"""
import asyncio
import logging
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from python_multipart.multipart import parse_options_header
from sqlalchemy import text
from sqlalchemy.exc import DataError

from app import (
    registro,
    servico_benchmark,
    servico_mensagens,
    servico_otimizacao,
    servico_previsao,
)
from app.db import sessao
from app.documentacao_api import VERSAO, documentar
from app.erros import erro_de_validacao
from app.rotas import (
    ajuda,
    assistente,
    auditoria,
    autenticacao,
    benchmark,
    campanha,
    categorias,
    configuracao,
    importacoes,
    mensagens,
    meu_desempenho,
    modelo,
    painel,
    parceiros,
    relatorios,
    usuarios,
)

log = logging.getLogger("gih")

registro.configurar()


@asynccontextmanager
async def ciclo_de_vida(_app: FastAPI):
    """Na subida, fecha os treinos, as otimizações e os benchmarks que um reinício
    deixou em andamento.

    Sem isto, a trava do um por vez ficaria presa para sempre, e as telas do
    modelo, da campanha, do benchmark e das mensagens recusariam todo pedido
    novo (ADR-010, ADR-011). Banco
    fora do ar não impede a subida: a verificação de saúde é quem diz isso, e a
    API volta a funcionar quando o banco voltar.
    """
    try:
        with sessao() as s:
            interrompidos = servico_previsao.recuperar_interrompidos(s)
            interrompidas = servico_otimizacao.recuperar_interrompidas(s)
            benchmarks = servico_benchmark.recuperar_interrompidos(s)
            lotes = servico_mensagens.recuperar_interrompidos(s)
        if interrompidos:
            log.warning("%d treino(s) interrompido(s) marcado(s) como falho(s)", interrompidos)
        if interrompidas:
            log.warning("%d otimização(ões) interrompida(s) marcada(s) como falha", interrompidas)
        if benchmarks:
            log.warning("%d benchmark(s) interrompido(s) marcado(s) como falho(s)", benchmarks)
        if lotes:
            log.warning("%d geração(ões) de mensagens interrompida(s)", lotes)
    except Exception:
        log.exception("Não foi possível conferir o que ficou em andamento")
    yield


app = FastAPI(
    lifespan=ciclo_de_vida,
    title="Growth Intelligence Hub",
    description="API do painel de inteligência de crescimento para redes de parceiros.",
    version=VERSAO,
    # Os três endereços da documentação ficam debaixo de /api, como o README os dá e a
    # borda do acesso remoto os bloqueia. O ReDoc tinha ficado no padrão, /redoc (#286).
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)


class SemAdivinharOTipo:
    """`X-Content-Type-Options: nosniff` em toda resposta (RNF12, H70).

    A API devolve JSON com o que o usuário digitou — nome de parceiro, de
    categoria, de ação. Sem este cabeçalho, um navegador pode "adivinhar" que um
    JSON com `<script>` dentro é HTML e executá-lo, se alguém o abrir direto. Com
    ele, vale o tipo declarado, e JSON nunca é página.

    Um middleware ASGI, e não o `@app.middleware("http")`: aquele envolve a
    resposta inteira, e atrapalha a exportação em fluxo e as tarefas de fundo.
    Este só acrescenta o cabeçalho quando a resposta começa.
    """

    def __init__(self, aplicacao) -> None:
        self.aplicacao = aplicacao

    async def __call__(self, escopo, receber, enviar):
        if escopo["type"] != "http":
            await self.aplicacao(escopo, receber, enviar)
            return

        async def com_cabecalho(mensagem):
            if mensagem["type"] == "http.response.start":
                mensagem.setdefault("headers", [])
                mensagem["headers"].append((b"x-content-type-options", b"nosniff"))
            await enviar(mensagem)

        await self.aplicacao(escopo, receber, com_cabecalho)


class SemFormularioSimples:
    """Recusa o `application/x-www-form-urlencoded` antes de ler o corpo (#340).

    Nenhuma rota usa este tipo: os pedidos vêm em JSON, e o arquivo da importação,
    em `multipart/form-data`. Mas a rota do arquivo lê o formulário **antes** de
    conferir a sessão, e o Starlette em uso não limita os campos deste tipo. Um
    pedido pequeno, sem login, prendia a API por segundos. O limite só existe no
    Starlette 1.3.1, que o FastAPI em uso não aceita.

    O tipo é lido pela mesma função que o Starlette usa para escolher o leitor do
    formulário. Assim, os dois nunca discordam.
    """

    TIPO = b"application/x-www-form-urlencoded"

    def __init__(self, aplicacao) -> None:
        self.aplicacao = aplicacao

    async def __call__(self, escopo, receber, enviar):
        if escopo["type"] == "http" and any(
            nome == b"content-type" and parse_options_header(valor)[0] == self.TIPO
            for nome, valor in escopo["headers"]
        ):
            recusa = JSONResponse(
                status_code=415,
                content={
                    "detail": "Envie os dados em JSON ou, para um arquivo, em multipart/form-data.",
                },
            )
            await recusa(escopo, receber, enviar)
            return
        await self.aplicacao(escopo, receber, enviar)


class CorpoLimitado:
    """Recusa com 413 o corpo maior que o limite, antes de ele ocupar a memória (RNF15, #309).

    O FastAPI lê o corpo inteiro antes de conferir a sessão, e os limites dos campos
    só valem depois. Um pedido sem login ocupava a memória que quisesse.

    **São 2 MiB**, o mesmo limite da borda do acesso remoto (`remoto/nginx.conf`). Um
    relatório colado tem até 500 mil caracteres, e cada um pode ocupar 4 bytes: um
    limite menor recusaria um relatório válido. O arquivo tem o limite dele, menor, e
    a rota continua a explicá-lo.

    O tamanho que o pedido declara pode faltar ou mentir. Por isso, o que chega também é
    contado, e nada além do limite é guardado.

    **O resto do envio é lido e descartado antes da resposta.** Se a recusa saísse no
    meio, o uvicorn fecharia a conexão. O servidor da interface, que ainda estaria
    enviando, trocaria o 413 por um 502, e a pessoa não saberia que o arquivo é grande
    demais. O descarte não ocupa memória e também tem limite, de tamanho e de tempo.
    """

    LIMITE = 2 * 1024 * 1024
    DESCARTE = 32 * 1024 * 1024
    ESPERA_S = 10

    def __init__(self, aplicacao) -> None:
        self.aplicacao = aplicacao

    @staticmethod
    def recusa() -> HTTPException:
        """Uma exceção nova a cada pedido: guardada, ela acumularia os dados deles (#310)."""
        return HTTPException(
            status_code=413,
            detail={
                "erro": "O envio passa do limite de 2 MB.",
                "ajuda": "Envie o relatório de um período por vez.",
            },
        )

    def _declara_demais(self, escopo) -> bool:
        for nome, valor in escopo["headers"]:
            if nome == b"content-length" and valor.isdigit():
                # O número de dígitos vem antes: o Python recusa converter um longo demais.
                digitos = valor.lstrip(b"0")
                return len(digitos) > len(str(self.LIMITE)) or int(digitos or b"0") > self.LIMITE
        return False

    async def _descartar(self, receber) -> None:
        """Lê o resto do envio sem guardar, até ele acabar ou chegar a um dos limites."""
        descartado = 0
        try:
            async with asyncio.timeout(self.ESPERA_S):
                while descartado < self.DESCARTE:
                    mensagem = await receber()
                    if mensagem["type"] != "http.request" or not mensagem.get("more_body"):
                        return
                    descartado += len(mensagem.get("body", b""))
        except TimeoutError:
            pass  # Quem parou de enviar recebe a recusa assim mesmo.

    async def __call__(self, escopo, receber, enviar):
        if escopo["type"] != "http":
            await self.aplicacao(escopo, receber, enviar)
            return
        if self._declara_demais(escopo):
            await self._descartar(receber)
            recusa = self.recusa()
            resposta = JSONResponse(
                status_code=recusa.status_code, content={"detail": recusa.detail}
            )
            await resposta(escopo, receber, enviar)
            return

        recebidos = 0

        async def contando():
            nonlocal recebidos
            mensagem = await receber()
            if mensagem["type"] == "http.request":
                recebidos += len(mensagem.get("body", b""))
                if recebidos > self.LIMITE:
                    if mensagem.get("more_body"):
                        await self._descartar(receber)
                    # O FastAPI repassa sem mudar a HTTPException levantada na leitura.
                    raise self.recusa()
            return mensagem

        await self.aplicacao(escopo, contando, enviar)


class ConsultaDemorada:
    """Registra no log a consulta que passa do tempo do RNF03 (UC05, E1, #333).

    Cobre o painel e os parceiros, que são as consultas com esse limite. Gravar,
    calcular e conversar com o modelo de linguagem têm outros tempos.

    **O que vai para o log é o modelo da rota**, como `/api/parceiros/{parceiro_id}`, e
    o tempo. A busca pode ter o nome de um parceiro. O caminho que chegou pode ter uma
    quebra de linha, que imitaria outra linha do log.

    O tempo vai até a resposta começar: é o que a tela espera, com a consulta ao banco
    e a montagem da resposta. Na exportação, as linhas saem depois disso, e não contam.
    """

    LIMITE_S = 2.0
    ROTAS = ("/api/painel", "/api/parceiros")

    def __init__(self, aplicacao) -> None:
        self.aplicacao = aplicacao

    async def __call__(self, escopo, receber, enviar):
        if (
            escopo["type"] != "http"
            or escopo["method"] != "GET"
            or not escopo["path"].startswith(self.ROTAS)
        ):
            await self.aplicacao(escopo, receber, enviar)
            return

        inicio = time.perf_counter()

        async def cronometrada(mensagem):
            if mensagem["type"] == "http.response.start":
                levou = time.perf_counter() - inicio
                if levou > self.LIMITE_S:
                    # O roteador põe a rota no escopo; um endereço que não existe não tem uma.
                    rota = getattr(escopo.get("route"), "path", "(endereço desconhecido)")
                    log.warning(
                        "consulta demorada: GET %s levou %.1f s, e o limite é %.1f s",
                        rota, levou, self.LIMITE_S,
                    )
            await enviar(mensagem)

        await self.aplicacao(escopo, receber, cronometrada)


# O último a entrar fica por fora: as recusas dos outros também saem com o `nosniff`.
app.add_middleware(ConsultaDemorada)
app.add_middleware(CorpoLimitado)
app.add_middleware(SemFormularioSimples)
app.add_middleware(SemAdivinharOTipo)


# As rotas entram aqui, e a ordem não importa: cada módulo declara o próprio
# prefixo e a própria exigência de perfil.
app.include_router(autenticacao.router)
app.include_router(usuarios.router)
app.include_router(parceiros.router)
app.include_router(categorias.router)
app.include_router(importacoes.router)
app.include_router(painel.router)
app.include_router(configuracao.router)
app.include_router(modelo.router)
app.include_router(campanha.router)
app.include_router(campanha.catalogo)
app.include_router(campanha.historico)
app.include_router(benchmark.router)
app.include_router(mensagens.router)
app.include_router(meu_desempenho.router)
app.include_router(assistente.router)
app.include_router(auditoria.router)
app.include_router(relatorios.router)
app.include_router(ajuda.router)


# Erro de validacao em portugues, com a explicacao do campo quando ela existe
# (RNF20). O padrao do FastAPI responde em ingles e num formato pensado para
# quem escreve API, nao para quem preenche formulario.
app.add_exception_handler(RequestValidationError, erro_de_validacao)


@app.exception_handler(DataError)
async def erro_de_dado(request: Request, exc: DataError) -> JSONResponse:
    """Um valor que o banco não aceita é erro do pedido, e não do sistema (#313).

    É a busca com um caractere nulo, ou o identificador que não cabe na coluna. O
    corpo já é conferido campo a campo nos esquemas; aqui chega o resto, sem
    dizer qual campo foi. A pilha vai para o log com a correlação, porque um
    defeito nosso também pode montar um valor inválido, e o 422 o esconderia.
    """
    correlacao = uuid.uuid4().hex[:12]
    log.error(
        "[%s] valor recusado pelo banco em %s %s",
        correlacao, request.method, request.scope["path"], exc_info=exc,
    )
    return JSONResponse(
        status_code=422,
        content={
            "erro": "Algum valor enviado não é aceito. Confira e tente de novo.",
            "campos": [],
            "correlacao": correlacao,
        },
    )


@app.exception_handler(Exception)
async def erro_nao_tratado(request: Request, exc: Exception) -> JSONResponse:
    """Mensagem genérica ao cliente, detalhe apenas no log (RNF18).

    O identificador de correlação vai nos dois lados para que uma reclamação de
    usuário possa ser ligada ao evento no servidor sem expor a pilha (RNF19).
    """
    correlacao = uuid.uuid4().hex[:12]
    log.exception("[%s] %s %s", correlacao, request.method, request.scope["path"])
    return JSONResponse(
        status_code=500,
        content={
            "erro": "Não foi possível concluir a operação.",
            "correlacao": correlacao,
        },
        # Esta resposta é montada por fora do `SemAdivinharOTipo`, que não a alcança (#318).
        headers={"X-Content-Type-Options": "nosniff"},
    )


@app.get("/api/health", tags=["sistema"])
def health() -> dict:
    """Verificação de saúde. Público — não exige sessão."""
    try:
        with sessao() as s:
            s.execute(text("SELECT 1"))
        banco = "ok"
    except Exception:
        # A saúde do banco é informação de diagnóstico, não erro da requisição:
        # responder 200 com banco="indisponível" permite ao orquestrador
        # distinguir "API no ar, banco fora" de "API fora".
        log.warning("Banco indisponível na verificação de saúde", exc_info=True)
        banco = "indisponível"

    return {"status": "ok", "banco": banco, "versao": app.version}


# O OpenAPI completado com os resumos, os perfis, a autenticação, os formatos de
# erro e os exemplos de cada rota (H107) — o FastAPI sozinho só sabe o que o
# código das rotas diz. Ver app/documentacao_api.py.
app.openapi = lambda: documentar(app)
