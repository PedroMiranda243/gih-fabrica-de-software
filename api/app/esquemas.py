"""Contrato da API: o que entra e o que sai.

Estes modelos **são** o contrato entre `api/` e `web/` (ver CLAUDE.md, seção 5).
O frontend codifica contra eles, não contra a implementação — e é daqui que sai
a especificação publicada em `/api/docs`.

Regra que vale para o arquivo inteiro: nenhuma resposta carrega `senha_hash`,
`token_hash` ou qualquer coisa parecida. Por isso as respostas são declaradas
campo a campo, em vez de serializarem a entidade inteira.
"""
from __future__ import annotations

import enum
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.config import config
from app.modelos import (
    EstadoMensagem,
    ModoExecucao,
    OrigemCategoria,
    OrigemImportacao,
    Perfil,
    RedatorMensagem,
    Segmento,
    SituacaoExecucao,
    SituacaoTreino,
    StatusComercial,
)

# Senha longa demais é trabalho de hash caro sem ganho nenhum — o Argon2 leva o
# tempo que for pedido dele. O teto é proteção de recurso (RNF15).
SENHA_MAXIMA = 200

LOGIN = Field(
    min_length=3,
    max_length=60,
    pattern=r"^[a-z0-9._-]+$",
    description="Minúsculas, dígitos, ponto, hífen e sublinhado.",
)


class Entrada(BaseModel):
    """A base de tudo o que o cliente manda no corpo do pedido.

    O PostgreSQL não grava o caractere nulo (`\\u0000`) em texto. Sem esta
    conferência, ele só era recusado na gravação, com erro 500 — inclusive no
    login, que é público (#313). Aqui, a recusa diz qual é o campo.
    """

    @field_validator("*", mode="before")
    @classmethod
    def sem_caractere_nulo(cls, valor):
        if isinstance(valor, str) and "\x00" in valor:
            raise ValueError("O texto tem um caractere que não é aceito. Digite de novo.")
        return valor


def _aparar(valor):
    return valor.strip() if isinstance(valor, str) else valor


# Sem os espaços das pontas, e **antes** de conferir o tamanho: depois dele, um nome
# só de espaços passava pelo mínimo e era gravado vazio (#314).
Aparado = BeforeValidator(_aparar)


# --------------------------------------------------------------------- sessão
class Credenciais(Entrada):
    login: str = Field(min_length=1, max_length=60)
    senha: str = Field(min_length=1, max_length=SENHA_MAXIMA)


class UsuarioResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    nome: str
    perfil: Perfil
    ativo: bool
    parceiro_id: int | None
    criado_em: datetime


class ParceiroDoVinculo(BaseModel):
    """O parceiro, como o Administrador o vê: o que basta para vincular uma conta (RF56).

    Só o nome e a situação. O desempenho, o segmento, a categoria e o contato
    são do cadastro, que continua do Gestor e do Analista.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    ativo: bool


class UsuarioDetalhe(UsuarioResposta):
    """A conta aberta na tela: com o parceiro do vínculo pelo nome (H101)."""

    parceiro: ParceiroDoVinculo | None = None


class UsuarioAtualResposta(UsuarioResposta):
    """Quem está autenticado, e o que o perfil dele abre.

    `telas` serve para a interface montar o menu — e **não** é controle de
    acesso: cada rota continua verificando o perfil (regra 2.5). A lista é lida
    das próprias rotas (ver `dependencias.telas_de`), para o menu nunca prometer
    uma tela que o servidor recusa.
    """

    telas: list[str]


class SessaoResposta(BaseModel):
    usuario: UsuarioAtualResposta
    expira_em: datetime


# -------------------------------------------------------------------- usuários
class _PerfilComParceiro(Entrada):
    """Regra compartilhada: só o perfil Parceiro se vincula a um parceiro.

    O banco já garante isso por CHECK, mas violar lá vira erro 500 genérico.
    Validar aqui devolve a mensagem que explica o que fazer.
    """

    @model_validator(mode="after")
    def conferir_vinculo(self):
        perfil = getattr(self, "perfil", None)
        if perfil is None:
            return self

        parceiro_id = getattr(self, "parceiro_id", None)
        if perfil == Perfil.PARCEIRO and parceiro_id is None:
            raise ValueError("O perfil Parceiro exige um parceiro vinculado.")
        if perfil != Perfil.PARCEIRO and parceiro_id is not None:
            raise ValueError("Somente o perfil Parceiro pode ter parceiro vinculado.")
        return self


class NovoUsuario(_PerfilComParceiro):
    login: str = LOGIN
    nome: Annotated[str, Aparado] = Field(min_length=2, max_length=120)
    senha: str = Field(min_length=1, max_length=SENHA_MAXIMA)
    perfil: Perfil
    parceiro_id: int | None = None


class EdicaoUsuario(_PerfilComParceiro):
    """Tudo opcional: o que não vier fica como está.

    `senha` não está aqui de propósito. Administrador redefinir a senha alheia é
    outra operação, com outra consequência para as sessões e para a auditoria,
    e tem rota própria (RF54, H93). A troca da própria é a do RF07 (H19).
    """

    nome: Annotated[str | None, Aparado] = Field(default=None, min_length=2, max_length=120)
    perfil: Perfil | None = None
    parceiro_id: int | None = None
    ativo: bool | None = None

    @model_validator(mode="after")
    def algo_para_mudar(self):
        if all(
            getattr(self, campo) is None
            for campo in ("nome", "perfil", "parceiro_id", "ativo")
        ):
            raise ValueError("Informe ao menos um campo para alterar.")
        return self


class TrocaSenha(Entrada):
    senha_atual: str = Field(min_length=1, max_length=SENHA_MAXIMA)
    senha_nova: str = Field(min_length=1, max_length=SENHA_MAXIMA)


class RedefinicaoSenha(Entrada):
    """A senha nova que o Administrador dá a outra conta (RF54). Sem a atual: ele não a sabe."""

    senha_nova: str = Field(min_length=1, max_length=SENHA_MAXIMA)


# ------------------------------------------------------------------- auditoria
class RegistroAuditoria(BaseModel):
    """Um evento da trilha, como a tela o lê (RF08, H89).

    O código da ação e os `detalhes` crus continuam aqui, para investigar; o
    `rotulo` e o `resumo` são a frase, montada no servidor.
    """

    id: int
    usuario_id: int | None
    autor: str | None = Field(description="O nome de quem fez; nulo sem usuário (UC14-A1).")
    autor_login: str | None
    acao: str
    rotulo: str = Field(description="A ação em português.")
    resumo: str = Field(description="O que aconteceu, a partir dos detalhes gravados.")
    detalhes: dict | None
    origem: str | None
    ocorrido_em: datetime


class AcaoAuditavel(BaseModel):
    """Uma ação que a trilha registra, para o filtro da tela."""

    acao: str
    rotulo: str


class EventoDoParceiro(BaseModel):
    """Um evento do cadastro de um parceiro (RF50, H90) — sem a origem, que é da auditoria."""

    acao: str
    rotulo: str
    resumo: str
    autor: str | None
    ocorrido_em: datetime


class PaginaAuditoria(BaseModel):
    """Paginada porque a tabela cresce sem teto e a consulta não pode varrer tudo."""

    itens: list[RegistroAuditoria]
    total: int
    pagina: int
    tamanho: int


# ------------------------------------------------------------------ importação
class PedidoImportacao(Entrada):
    """Entrada da prévia e da gravação.

    `periodo_inicio` e `periodo_fim` são **obrigatórios e sem valor padrão**
    (RF10, RN03). A explicação de por quê vai junto na resposta de erro — ver
    `app/erros.py`.
    """

    periodo_inicio: date
    periodo_fim: date
    texto: str = Field(min_length=1, max_length=config.tamanho_maximo_relatorio)
    substituir: bool = Field(
        default=False,
        description=(
            "Apaga o conteúdo anterior do período antes de gravar. "
            "O padrão é não substituir: o RF12 manda cancelar."
        ),
    )

    @model_validator(mode="after")
    def periodo_coerente(self):
        if self.periodo_fim < self.periodo_inicio:
            raise ValueError("A data final do período não pode ser anterior à inicial.")
        return self


class LinhaReconhecida(BaseModel):
    linha: int
    nome: str
    faturamento: Decimal
    pedidos: int


class LinhaRejeitadaResposta(BaseModel):
    linha: int
    conteudo: str
    motivo: str


class PeriodoResposta(BaseModel):
    """Janela de tempo de um relatório.

    O `id` é o que permite ao cliente pedir um período específico ao painel —
    sem ele, o parâmetro `periodo_id` existiria sem ninguém ter como preenchê-lo.

    Vem nulo **só** na prévia da importação, onde o período ainda não foi
    gravado: mostrar um id ali seria inventar um registro que não existe.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    data_inicio: date
    data_fim: date


class PreviaImportacao(BaseModel):
    """O que será gravado, antes de gravar (RF11, H24).

    Os rejeitados vêm com o motivo de cada um: "3 linhas rejeitadas" não permite
    corrigir nada.
    """

    periodo: PeriodoResposta
    reconhecidos: list[LinhaReconhecida]
    rejeitados: list[LinhaRejeitadaResposta]
    parceiros_novos: list[str]
    total_reconhecido: int
    total_rejeitado: int
    periodo_ja_importado: bool


class AutorResposta(BaseModel):
    """Quem trouxe o dado, no histórico.

    Só id e nome: a listagem responde "quem importou", e carregar login e perfil
    junto exporia dado de conta numa tela que não precisa dele.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str


class ImportacaoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    periodo: PeriodoResposta
    autor: AutorResposta
    origem: OrigemImportacao
    total_gravado: int
    total_rejeitado: int
    enviado_em: datetime
    metricas_vigentes: int = Field(
        default=0,
        description=(
            "Quantas métricas desta importação continuam no banco. "
            "Zero significa que outra importação substituiu o período."
        ),
    )


class PaginaImportacoes(BaseModel):
    """Paginada pelo mesmo motivo da auditoria: a lista só cresce."""

    itens: list[ImportacaoResposta]
    total: int
    pagina: int
    tamanho: int


# ------------------------------------------------------- parceiros e categorias
class NovaCategoria(Entrada):
    nome: Annotated[str, Aparado] = Field(min_length=2, max_length=60)


class CategoriaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    ativa: bool


class SugestaoCategoria(BaseModel):
    """A sugestão da RN05 para um nome — nula quando ele não aponta uma categoria só."""

    categoria: CategoriaResposta | None


class NovoParceiro(Entrada):
    """Cadastro de parceiro (RF14).

    **`origem_categoria` não entra aqui de propósito.** Quem cadastra pela API é
    uma pessoa escolhendo a categoria, e isso é confirmação — a rota grava
    `MANUAL`. Deixar o cliente informar a origem permitiria marcar como confirmada
    uma classificação que ninguém confirmou, que é exatamente o que a RN05 impede.
    """

    nome: Annotated[str, Aparado] = Field(min_length=2, max_length=160)
    categoria_id: int | None = None
    status: StatusComercial = StatusComercial.ATIVO
    contato: Annotated[str | None, Aparado] = Field(default=None, max_length=120)


class EdicaoParceiro(Entrada):
    """Tudo opcional: o que não vier fica como está.

    `categoria_id` aceita nulo **explicitamente** para permitir desclassificar um
    parceiro. Por isso a ausência do campo e o nulo precisam ser distinguidos —
    ver `campos_informados` abaixo.
    """

    nome: Annotated[str | None, Aparado] = Field(default=None, min_length=2, max_length=160)
    categoria_id: int | None = None
    status: StatusComercial | None = None
    contato: Annotated[str | None, Aparado] = Field(default=None, max_length=120)
    ativo: bool | None = None

    @model_validator(mode="after")
    def algo_para_mudar(self):
        if not self.model_fields_set:
            raise ValueError("Informe ao menos um campo para alterar.")
        return self

    @property
    def campos_informados(self) -> set[str]:
        """Quais campos vieram no corpo, distinguindo ausente de nulo."""
        return self.model_fields_set


class ParceiroResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    categoria: CategoriaResposta | None
    origem_categoria: OrigemCategoria | None
    status: StatusComercial
    contato: str | None
    ativo: bool
    criado_em: datetime


class Ordenacao(enum.StrEnum):
    """Por onde a lista de parceiros pode ser ordenada (RF23).

    Enum, e não texto livre: o valor entra num `ORDER BY`, e interpolar o que
    chegar na URL é injeção. Sendo enum, o FastAPI recusa qualquer outra coisa
    antes de a consulta existir — e o Swagger ainda lista as opções.
    """

    NOME = "nome"
    FATURAMENTO = "faturamento"
    PEDIDOS = "pedidos"
    TICKET_MEDIO = "ticket_medio"
    VARIACAO = "variacao"
    # A chance de queda da versão em uso do modelo (H80): "em quem investir?" feito
    # à rede inteira de uma vez, que a Parte V deixou como próximo passo.
    RISCO = "risco"


class DesempenhoParceiro(BaseModel):
    """O que o parceiro fez no período mais recente (RF23).

    Vem **junto da lista** porque a H36 deixa ordenar por estes valores, e
    ordenar por um número que a tela não mostra é pedir para o usuário confiar
    numa ordem que ele não consegue conferir.

    Todos nulos quando o parceiro não teve métrica no período — que é diferente
    de ter faturado zero.
    """

    segmento: Segmento | None = None
    faturamento: Decimal | None = None
    pedidos: int | None = None
    ticket_medio: Decimal | None = None
    variacao_percentual: Decimal | None = None


class ParceiroComDesempenho(ParceiroResposta):
    desempenho: DesempenhoParceiro
    # Fora do `desempenho` de propósito: aquilo é o que o parceiro **fez**, medido;
    # isto é o que o modelo **estima** que ele vai fazer. As duas coisas não se
    # misturam na resposta, como não se misturam na tela (docs/09, seção 9).
    risco_queda: float | None = Field(
        default=None,
        description=(
            "Probabilidade de o parceiro entrar em risco no próximo período, pela versão em uso do "
            "modelo (RF28, H80). Nula quando ele não tem previsão nessa versão."
        ),
    )


class OrigemDoRisco(BaseModel):
    """De onde vem o risco da lista: a versão em uso e o período de onde ela parte.

    **É estimativa, e a resposta diz de onde ela vem** — a tela mostra isso junto
    da coluna, como o cadastro do parceiro já mostra junto da previsão (H44).
    """

    modelo_versao: str
    periodo_base: PeriodoResposta
    desatualizada: bool = Field(
        description=(
            "Há período importado mais recente que o do último treino: o risco parte de dado "
            "antigo."
        ),
    )


class PaginaParceiros(BaseModel):
    """A lista de parceiros, paginada (RF23, H36).

    Paginada porque a base chega a 10.000 (RNF04): medido antes desta história,
    devolver tudo levava 141 ms com 5.000 parceiros e 295 ms com 10.000 — a
    única consulta do painel que crescia com o tamanho da base.
    """

    itens: list[ParceiroComDesempenho]
    total: int
    pagina: int
    tamanho: int
    risco: OrigemDoRisco | None = Field(
        default=None,
        description=(
            "De onde vem o risco de queda da lista. Nulo quando o modelo nunca foi treinado."
        ),
    )
    periodo: PeriodoResposta | None = Field(
        default=None,
        description="Período de onde vem o desempenho. Nulo quando não há nenhum importado.",
    )


class VinculoParceiro(BaseModel):
    """O que impede um parceiro de ser excluído, contado por tipo.

    Devolvido junto com a recusa do `DELETE`: dizer apenas "não é possível excluir"
    obriga o usuário a adivinhar o que apagar antes.
    """

    metricas: int
    segmentos: int
    previsoes: int
    itens_de_plano: int
    mensagens: int
    usuarios: int

    @property
    def total(self) -> int:
        return (
            self.metricas + self.segmentos + self.previsoes
            + self.itens_de_plano + self.mensagens + self.usuarios
        )


# ---------------------------------------------------------------------- painel
# Contrato do UC05. Três convenções valem para tudo o que vem abaixo, e o
# frontend depende delas:
#
#   1. `periodo` nulo significa **base vazia** (UC05, A1) — não é erro, é o
#      estado inicial de quem ainda não importou nada.
#   2. `periodo_anterior` nulo significa **período único** (UC05, A2): não há
#      contra o que comparar, e toda variação vem nula junto.
#   3. Variação nula **não** é zero. Zero é "não mudou"; nulo é "não dá para
#      dizer" — sem período anterior, ou com base anterior zerada, que tornaria
#      a divisão indefinida. Desenhar zero nesses casos seria afirmar
#      estabilidade que ninguém mediu.
class VariacaoIndicadores(BaseModel):
    """Variação percentual de cada indicador contra o período anterior (RF17)."""

    faturamento: Decimal | None
    pedidos: Decimal | None
    ticket_medio: Decimal | None
    parceiros_ativos: Decimal | None


class IndicadoresPainel(BaseModel):
    """Indicadores consolidados do período (RF17, H30).

    **Ticket médio é derivado aqui, nunca lido de coluna** (RN04): é o
    faturamento somado dividido pelos pedidos somados. Guardá-lo faria o valor
    divergir das parcelas que o originam na primeira correção de dado.

    Note que o ticket médio da rede **não** é a média dos tickets dos parceiros:
    é a razão dos totais, que é o que responde "quanto vale um pedido nesta
    rede". A média das médias daria peso igual a quem fez 3 pedidos e a quem fez
    3.000.
    """

    periodo: PeriodoResposta | None
    periodo_anterior: PeriodoResposta | None
    categoria: CategoriaResposta | None = Field(
        default=None,
        description="A categoria do recorte (H82). Nula quando os números são da rede inteira.",
    )
    faturamento: Decimal
    pedidos: int
    ticket_medio: Decimal | None
    parceiros_ativos: int
    variacao: VariacaoIndicadores | None
    em_risco: ContagemSegmento | None = Field(
        default=None,
        description=(
            "Nulo quando o período não tem segmentação calculada. Zero seria "
            "mentira: diria 'ninguém em risco' onde o certo é 'ainda não sei'."
        ),
    )


class ContagemSegmento(BaseModel):
    """Quantos parceiros num segmento, e o movimento contra o período anterior.

    O delta é **absoluto**, e não percentual: "6 a mais" responde a pergunta do
    gestor melhor que "+19%", e nesta contagem o percentual esconde a escala —
    de 1 para 2 também é +100%.
    """

    total: int
    delta: int | None = Field(
        default=None,
        description="Nulo quando não há período anterior segmentado para comparar.",
    )


class LinhaRanking(BaseModel):
    """Um parceiro no ranking do período (RF18, H31)."""

    parceiro_id: int
    nome: str
    categoria: str | None
    segmento: Segmento | None = Field(
        default=None,
        description=(
            "Nulo quando a segmentação ainda não foi calculada para o período. "
            "É diferente de ESTAVEL: um diz 'não sei', o outro diz 'sem tendência'."
        ),
    )
    posicao: int
    posicao_anterior: int | None
    faturamento: Decimal
    pedidos: int
    ticket_medio: Decimal | None
    variacao_percentual: Decimal | None
    estreante: bool = Field(
        description=(
            "Não tinha métrica no período anterior. É diferente de ter caído: "
            "sem esta marca, posição anterior nula seria lida como queda."
        ),
    )


class PaginaRanking(BaseModel):
    """O ranking do período. Com `categoria`, vêm só os parceiros dela — e a
    posição de cada um continua a da rede inteira (RN02, H82)."""

    periodo: PeriodoResposta | None
    periodo_anterior: PeriodoResposta | None
    categoria: CategoriaResposta | None = None
    itens: list[LinhaRanking]
    total: int
    pagina: int
    tamanho: int


class FatiaSegmento(BaseModel):
    segmento: Segmento
    total: int


class DistribuicaoSegmentos(BaseModel):
    """Quantos parceiros em cada segmento no período (RF20, H33).

    `itens` vem **vazio** quando o período não tem segmentação calculada, e não
    com seis zeros: seis zeros desenham um gráfico que afirma uma distribuição
    plana que ninguém mediu.
    """

    periodo: PeriodoResposta | None
    categoria: CategoriaResposta | None = None
    total: int
    itens: list[FatiaSegmento]


class RecortesPainel(BaseModel):
    """O que o painel oferece para escolher (H82): os períodos importados, do
    mais recente ao mais antigo, e as categorias que têm parceiro."""

    periodos: list[PeriodoResposta]
    categorias: list[CategoriaResposta]


class ParceiroEmRisco(BaseModel):
    """Um parceiro entre os de maior chance de queda, com o medido e o previsto (H83)."""

    parceiro_id: int
    nome: str
    categoria: str | None
    probabilidade_queda: float
    faturamento: Decimal = Field(description="O medido no período de onde a previsão parte.")
    faturamento_previsto: Decimal


class PrevisaoNoPainel(BaseModel):
    """O próximo período, pelo modelo, somado no recorte (RF28, H83).

    **O medido é o dos mesmos parceiros.** Somar a previsão de quem tem previsão
    contra o faturamento da rede inteira compararia dois conjuntos diferentes, e a
    diferença pareceria queda. `parceiros` diz quantos entram nas duas somas.

    Sem previsão, `disponivel` é falso e `motivo` e `ajuda` dizem o que falta.
    """

    disponivel: bool = False
    motivo: str | None = None
    ajuda: str | None = None
    periodo_base: PeriodoResposta | None = None
    modelo_versao: str | None = None
    origem: str | None = Field(default=None, description='"MODELO" ou "REFERENCIA".')
    desatualizada: bool = Field(
        default=False, description="Há período importado depois do treino que gerou a previsão."
    )
    parceiros: int = 0
    faturamento_previsto: Decimal | None = None
    faturamento_medido: Decimal | None = None
    variacao_percentual: Decimal | None = None
    maior_risco: list[ParceiroEmRisco] = []


class CampanhaNoPainel(BaseModel):
    """O último plano viável, resumido no recorte (RF30, H83). `plano` nulo: nenhum plano ainda."""

    plano: PlanoResumido | None = None
    acoes: int = 0
    custo: Decimal | None = None
    ganho_esperado: Decimal | None = None


class DecisaoPainel(BaseModel):
    """O que a previsão e a campanha dizem, dentro do painel (H83, UC05-A5)."""

    categoria: CategoriaResposta | None = None
    previsao: PrevisaoNoPainel
    campanha: CampanhaNoPainel


class MovimentoTopN(BaseModel):
    """Um parceiro que entrou ou saiu do Top N."""

    parceiro_id: int
    nome: str
    posicao: int | None = Field(
        default=None, description="Nula quando o parceiro não faturou no período."
    )
    posicao_anterior: int | None = Field(
        default=None, description="Nula quando não havia métrica no período anterior."
    )


class MobilidadeTopN(BaseModel):
    """Quem entrou e quem saiu do Top N entre dois períodos (RF22, H35, RN02).

    **Derivada do ranking, nunca do segmento armazenado.** Como Em Risco vence
    Top na precedência de RN01, um parceiro entre os N maiores mas em queda fica
    gravado como EM_RISCO — lê-lo de lá faria o painel anunciar uma saída que
    não aconteceu.

    Sem período anterior, as duas listas vêm vazias: ninguém entrou nem saiu de
    lugar nenhum quando não há de onde sair.
    """

    periodo: PeriodoResposta | None
    periodo_anterior: PeriodoResposta | None
    top_n: int
    entradas: list[MovimentoTopN]
    saidas: list[MovimentoTopN]


class LimiaresSegmentacao(Entrada):
    """Os limiares de RN01, configuráveis sem alterar código (RF21, H34).

    Os mínimos não são preciosismo: Top 0 não tem ninguém dentro, e tendência de
    0 períodos classificaria a rede inteira como em risco **e** em ascensão ao
    mesmo tempo. O banco cobra os mesmos limites por `CHECK` — a validação aqui
    existe para a mensagem ser útil, não para ser a única.
    """

    top_n: int = Field(ge=1, le=1000, description="Quantos parceiros formam o Top N.")
    periodos_tendencia: int = Field(
        ge=1,
        le=52,
        description="Períodos consecutivos de queda (ou de alta) para caracterizar tendência.",
    )
    periodos_novato: int = Field(
        ge=1,
        le=52,
        description="Períodos de histórico abaixo dos quais o parceiro é recém-chegado.",
    )


class PrevisaoNaAjuda(BaseModel):
    """O que a ajuda diz da previsão (RN09): o que está em uso e quanto histórico ela pede."""

    versao_em_uso: str | None = Field(
        description="Nulo enquanto nenhum treino foi concluído: a ajuda diz que não há modelo."
    )
    origem: str | None = Field(description="MODELO ou REFERENCIA.")
    periodos_minimos_do_treino: int = Field(
        description="Períodos importados que o treino exige (RN09, item 2)."
    )
    periodos_minimos_do_parceiro: int = Field(
        description="Com menos períodos que isto, o parceiro não recebe previsão (RN09, item 3)."
    )


class RegrasDaAjuda(BaseModel):
    """Os números das regras que a tela de ajuda cita — RF55, UC16.

    Em vigor, e não escritos na tela: mudar um limiar na configuração (RF21)
    muda o que a ajuda diz.
    """

    segmentos: list[Segmento] = Field(description="Na ordem de precedência da RN01.")
    top_n: int
    periodos_tendencia: int
    periodos_novato: int
    previsao: PrevisaoNaAjuda


class ConfiguracaoSegmentacaoResposta(LimiaresSegmentacao):
    atualizado_em: datetime
    atualizado_por: str | None = Field(
        default=None, description="Quem mudou por último. Nulo quando são os valores de fábrica."
    )
    periodos_reprocessados: int = Field(
        default=0,
        description=(
            "Quantos períodos foram reclassificados agora. Mudar um limiar só "
            "reprocessa o período mais recente — os anteriores mantêm a "
            "classificação antiga até o comando de terminal rodar."
        ),
    )


class PontoSerie(BaseModel):
    """Um período na série (RF19, H32).

    Os três valores vêm **nulos juntos** quando não houve medição naquele
    período. A lacuna é explícita de propósito: omitir o ponto faria o gráfico
    ligar os vizinhos com uma reta, desenhando uma tendência onde não houve
    medição nenhuma.
    """

    periodo: PeriodoResposta
    faturamento: Decimal | None
    pedidos: int | None
    ticket_medio: Decimal | None


class SerieHistorica(BaseModel):
    escopo: str = Field(description='"rede", "categoria" ou "parceiro".')
    parceiro_id: int | None
    parceiro_nome: str | None
    categoria: CategoriaResposta | None = None
    pontos: list[PontoSerie]


class VariacaoDoParceiro(BaseModel):
    """O período mais recente contra o anterior, do próprio parceiro — sem comparação
    com a rede (RF26)."""

    faturamento: Decimal | None
    pedidos: Decimal | None
    ticket_medio: Decimal | None


class MeuDesempenho(BaseModel):
    """O portal do Parceiro (UC13, H39): o histórico dele, e nada da rede."""

    parceiro: str
    categoria: str | None = Field(description="Só a categoria confirmada (RN05).")
    atual: PontoSerie | None = Field(
        description="O período mais recente, com os valores dele — nulos se ele não entrou "
        "na última importação."
    )
    anterior: PeriodoResposta | None
    variacao: VariacaoDoParceiro | None
    pontos: list[PontoSerie] = Field(
        description="A série desde a primeira medição dele. Vazia: nenhuma importação o "
        "incluiu ainda (UC13-A1)."
    )


# ------------------------------------------------------------ modelo preditivo
class VolumeTreino(BaseModel):
    """O volume de dados do treino (RF27)."""

    parceiros: int | None
    periodos: int | None
    amostras_treino: int | None
    amostras_validacao: int | None
    amostras_teste: int | None


class MetricasTreino(BaseModel):
    """As métricas no conjunto de teste, lado a lado com as referências.

    O MAPE vem em fração (0,098 = 9,8%), como sai do cálculo: formatar é
    trabalho da tela.
    """

    mape_modelo: float | None
    mape_ultimo: float | None
    mape_media_movel: float | None
    brier_modelo: float | None
    brier_referencia: float | None
    calibracao_modelo: float | None
    calibracao_referencia: float | None


class FaixaCalibracao(BaseModel):
    inicio: float
    fim: float
    previsto: float
    observado: float
    amostras: int


class TreinoResposta(BaseModel):
    """Um treino do modelo (RF27, UC07).

    `versao` é o nome da rede treinada nele; `versao_em_uso`, a que ficou
    valendo depois dele — a própria, se superou as referências, ou a anterior,
    com o `motivo` (UC07-A1).
    """

    id: int
    situacao: SituacaoTreino
    autor: str | None = Field(description="Nome de quem disparou. Nulo quando veio do terminal.")
    iniciado_em: datetime
    concluido_em: datetime | None
    periodo_base: PeriodoResposta
    volume: VolumeTreino
    metricas: MetricasTreino
    curva: list[FaixaCalibracao]
    segundos: float | None
    promovido: bool | None
    versao: str
    versao_em_uso: str | None
    motivo: str | None


class PaginaTreinos(BaseModel):
    itens: list[TreinoResposta]
    total: int
    pagina: int
    tamanho: int


class EstadoModelo(BaseModel):
    """O que a tela do modelo mostra ao abrir (UC07, passo 1).

    **Se dá para treinar agora é decisão da API** (regra 2.4): a tela recebe
    `pode_treinar` e o porquê, em vez de refazer a conta dos períodos.
    """

    versao_em_uso: str | None
    origem: str | None = Field(description="MODELO ou REFERENCIA.")
    treino_da_versao: TreinoResposta | None = Field(
        description="O treino que produziu a versão em uso, com as métricas dela."
    )
    ultimo_treino: TreinoResposta | None
    em_andamento: TreinoResposta | None
    periodos_na_base: int
    periodos_minimos: int
    periodo_mais_recente: PeriodoResposta | None
    periodo_das_previsoes: PeriodoResposta | None = Field(
        description="De onde partem as previsões em uso: o período-base do último treino concluído."
    )
    desatualizado: bool = Field(
        description="Há período mais novo que o das previsões em uso; um novo treino o incorpora."
    )
    pode_treinar: bool
    motivo_bloqueio: str | None


class PrevisaoParceiro(BaseModel):
    """Previsão e risco de um parceiro (RF28, H44) — ou o porquê de não haver.

    **É estimativa, e a resposta diz de onde ela vem**: o período-base, a
    versão e se saiu da rede ou da referência. Sem previsão, `motivo` e `ajuda`
    dizem por quê (RN09) — a tela não adivinha.
    """

    disponivel: bool
    faturamento_previsto: Decimal | None = None
    probabilidade_queda: float | None = None
    periodo_base: PeriodoResposta | None = None
    modelo_versao: str | None = None
    origem: str | None = Field(default=None, description="MODELO ou REFERENCIA.")
    gerada_em: datetime | None = None
    desatualizada: bool = False
    motivo: str | None = None
    ajuda: str | None = None



# --------------------------------------------------------------- campanha (UC08)
def _fracao(descricao: str, obrigatoria: bool = True):
    """Uma fração entre 0 e 1, com até 4 casas: 0,14 é 14%."""
    return Field(
        ... if obrigatoria else None,
        ge=0,
        le=1,
        max_digits=5,
        decimal_places=4,
        description=descricao,
    )


# O nome da ação também perde os espaços repetidos no meio, na criação e na edição.
SemSobra = BeforeValidator(lambda v: " ".join(v.split()) if isinstance(v, str) else v)


class AcaoComercialEntrada(Entrada):
    """Uma ação do catálogo (RF29), com os dois efeitos da RN10."""

    nome: Annotated[str, SemSobra] = Field(min_length=2, max_length=80)
    custo_unitario: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    efeito_crescimento: Decimal = _fracao(
        "Fração do faturamento previsto que a ação acrescenta. 0,14 é 14%."
    )
    efeito_retencao: Decimal = _fracao(
        "Fração do faturamento que a ação preserva quando o parceiro cairia."
    )
    ativa: bool = True


class AcaoComercialEdicao(Entrada):
    """Só os campos enviados mudam."""

    nome: Annotated[str | None, SemSobra] = Field(default=None, min_length=2, max_length=80)
    custo_unitario: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    efeito_crescimento: Decimal | None = _fracao("Fração, de 0 a 1.", obrigatoria=False)
    efeito_retencao: Decimal | None = _fracao("Fração, de 0 a 1.", obrigatoria=False)
    ativa: bool | None = None


class AcaoComercialResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    custo_unitario: Decimal
    efeito_crescimento: Decimal
    efeito_retencao: Decimal
    ativa: bool


class CotaCategoria(Entrada):
    """Mínimo e máximo de ações para uma categoria, em fração do máximo de ações (RN11)."""

    categoria_id: int
    minimo: Decimal | None = _fracao("Fração mínima das ações da campanha.", obrigatoria=False)
    maximo: Decimal | None = _fracao("Fração máxima das ações da campanha.", obrigatoria=False)

    @model_validator(mode="after")
    def minimo_ate_o_maximo(self):
        if self.minimo is None and self.maximo is None:
            raise ValueError("Informe o mínimo, o máximo ou os dois.")
        if self.minimo is not None and self.maximo is not None and self.minimo > self.maximo:
            raise ValueError("O mínimo da categoria não pode passar do máximo.")
        return self


class ParametrosCampanha(Entrada):
    """As restrições da campanha e o modo de execução (RF29, RF32, UC08 passos 2 a 4).

    As cotas são frações do **máximo de ações**, e viram contagem: o mínimo
    arredonda para cima e o máximo para baixo (RN11). Frações das ações que o
    plano acabasse escolhendo deixariam o plano vazio cumprir qualquer cota.
    """

    orcamento: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    maximo_acoes: int = Field(ge=1, le=10_000)
    cota_cauda_longa: Decimal | None = _fracao(
        "Fração mínima das ações para quem está fora do Top N.", obrigatoria=False
    )
    cotas_categoria: list[CotaCategoria] = Field(default_factory=list, max_length=100)
    aplicacao_inicio: date
    aplicacao_fim: date
    modo: ModoExecucao | None = Field(
        default=None,
        description="O modo pedido (RF32). Nulo: o primeiro disponível, na ordem GPU, CPU "
        "paralelo e serial. O usado fica na execução, que diz a troca quando o pedido não "
        "está disponível (UC08-A4).",
    )

    @model_validator(mode="after")
    def coerente(self):
        if self.aplicacao_fim < self.aplicacao_inicio:
            raise ValueError("O fim da aplicação não pode ser anterior ao início.")
        ids = [c.categoria_id for c in self.cotas_categoria]
        if len(ids) != len(set(ids)):
            raise ValueError("Cada categoria entra uma vez só nas cotas.")
        return self


class ExcluidosCampanha(BaseModel):
    """Quem ficou fora do plano, e por quê (RN11)."""

    historico_curto: int = Field(description="Ativo, com menos de 4 períodos até o período-base.")
    fora_do_periodo: int = Field(description="Ativo, sem dado no período-base das previsões.")
    sem_previsao: int = Field(description="Ativo, com histórico, sem previsão da versão em uso.")
    inativos: int
    em_prospeccao: int


class CotaEmContagem(BaseModel):
    categoria_id: int | None = Field(description="Nulo na cota da cauda longa.")
    nome: str
    acoes: int | None = Field(description="Quantas o plano deu; nulo antes de haver plano.")
    minimo: int
    maximo: int


class ItemPlanoResposta(BaseModel):
    parceiro_id: int
    parceiro: str
    segmento: Segmento | None
    categoria: str | None = Field(description="Só a categoria confirmada (RN05).")
    cauda_longa: bool
    acao_id: int
    acao: str
    custo: Decimal
    ganho: Decimal


class ExecucaoResposta(BaseModel):
    """Uma execução do otimizador (UC08, RF34).

    Concluída, ela é viável — com o plano — ou inviável, com a restrição e o
    motivo (RN07). Os itens vêm só na consulta de uma execução.
    """

    id: int
    situacao: SituacaoExecucao
    autor: str | None
    modo: ModoExecucao = Field(description="O modo em que rodou; o pedido está nos parâmetros.")
    substituicao: str | None = Field(
        default=None, description="Por que o modo pedido não foi o usado (UC08-A4)."
    )
    threads: int | None = Field(
        default=None, description="As threads que calcularam, no CPU paralelo."
    )
    iniciada_em: datetime
    concluida_em: datetime | None
    parametros: ParametrosCampanha
    periodo_base: PeriodoResposta
    modelo_versao: str
    viavel: bool | None
    restricao_violada: str | None
    motivo: str | None
    ajuda: str | None
    uplift_total: Decimal | None
    custo_total: Decimal | None
    tempo_ms: int | None
    parcial: bool | None
    acoes: int | None
    elegiveis: int | None
    excluidos: ExcluidosCampanha | None
    cotas: list[CotaEmContagem]
    folga_orcamento: Decimal | None
    folga_acoes: int | None
    ganho_guloso: Decimal | None = Field(
        description="O melhor plano guloso, para comparar: o otimizador nunca fica abaixo dele."
    )
    itens: list[ItemPlanoResposta] | None = None


class ResultadoDaExecucao(enum.StrEnum):
    """Como uma execução terminou — o filtro do histórico (RF51, H91).

    Não é coluna: é a leitura de duas (`situacao` e `viavel`), que a tela não
    precisa conhecer. Em andamento não é resultado, e não entra aqui.
    """

    VIAVEL = "VIAVEL"
    INVIAVEL = "INVIAVEL"
    FALHOU = "FALHOU"


class AutorDeExecucao(BaseModel):
    """Quem já calculou um plano — a opção do filtro por autor (RF51)."""

    id: int
    nome: str


class PaginaExecucoes(BaseModel):
    itens: list[ExecucaoResposta]
    total: int
    pagina: int
    tamanho: int
    autores: list[AutorDeExecucao] = Field(
        default=[],
        description=(
            "Quem tem execução no histórico, para o filtro por autor. O Gestor e o Analista "
            "não listam os usuários do sistema, e é daqui que a tela tira as opções."
        ),
    )


class SituacaoNaComparacao(enum.StrEnum):
    """Onde o parceiro está nos dois planos (RF35)."""

    MUDOU = "MUDOU"  # nos dois, com ações diferentes
    SO_A = "SO_A"  # só no primeiro
    SO_B = "SO_B"  # só no segundo
    IGUAL = "IGUAL"  # nos dois, com a mesma ação


class ItemComparado(BaseModel):
    parceiro_id: int
    parceiro: str
    segmento: Segmento | None
    situacao: SituacaoNaComparacao
    acao_a: str | None
    acao_b: str | None
    ganho_a: Decimal | None
    ganho_b: Decimal | None


class ResumoComparacao(BaseModel):
    mudaram: int
    so_a: int
    so_b: int
    iguais: int


class ComparacaoPlanos(BaseModel):
    """Dois planos lado a lado, com o que difere (RF35, UC08-A3, H59).

    As diferenças são **do segundo para o primeiro**: `diferenca_uplift` positivo
    quer dizer que o segundo plano espera ganhar mais.
    """

    a: ExecucaoResposta
    b: ExecucaoResposta
    parametros_diferentes: list[str] = Field(
        description="Os campos dos parâmetros que mudaram de um plano para o outro."
    )
    mesmas_previsoes: bool = Field(
        description="Os dois partiram da mesma versão do modelo e do mesmo período. Sem isso, "
        "o ganho de um parceiro pode ter mudado por causa da previsão, e não do plano."
    )
    diferenca_uplift: Decimal
    diferenca_custo: Decimal
    diferenca_acoes: int
    resumo: ResumoComparacao
    itens: list[ItemComparado] = Field(
        description="Os parceiros dos dois planos: primeiro os que mudaram de ação, depois os "
        "que só estão num deles, e por fim os iguais."
    )


class CategoriaCampanha(BaseModel):
    id: int
    nome: str
    elegiveis: int = Field(description="Parceiros elegíveis com esta categoria confirmada.")


class ModoCampanha(BaseModel):
    """Um modo de execução e se ele existe nesta instalação (RF32)."""

    modo: ModoExecucao
    disponivel: bool
    motivo: str | None = Field(description="Por que não está disponível.")


class EstadoCampanha(BaseModel):
    """O que a tela de campanha mostra ao abrir (UC08, passo 1).

    **Se dá para calcular agora é decisão da API** (regra 2.4), como na tela do
    modelo: a tela recebe `pode_executar` e o porquê.
    """

    modelo_versao: str | None
    periodo_base: PeriodoResposta | None
    top_n: int
    elegiveis: int
    excluidos: ExcluidosCampanha | None
    sem_categoria: int = Field(
        description="Elegíveis sem categoria confirmada: não contam em cota."
    )
    categorias: list[CategoriaCampanha]
    acoes: list[AcaoComercialResposta]
    em_andamento: ExecucaoResposta | None
    ultima: ExecucaoResposta | None
    pode_executar: bool = Field(
        description="Se quem pergunta pode calcular agora: só o gestor, e só sem bloqueio."
    )
    motivo_bloqueio: str | None
    pode_editar_catalogo: bool = Field(
        description="Se quem pergunta edita o catálogo: só o gestor (UC08)."
    )
    modos: list[ModoCampanha] = Field(
        description="Na ordem da preferência do automático: GPU, CPU paralelo e serial."
    )
    modo_automatico: ModoExecucao = Field(
        description="O que roda quando o gestor não escolhe: o primeiro modo disponível."
    )


# ------------------------------------------------------------ o benchmark (UC09, H57)
class ColunaBenchmark(enum.StrEnum):
    """As quatro colunas da ADR-012: o baseline em Python e as três do executável."""

    PYTHON = "PYTHON"
    CPP_SERIAL = "CPP_SERIAL"
    OPENMP = "OPENMP"
    GPU = "GPU"


class SituacaoColuna(enum.StrEnum):
    MEDIDA = "MEDIDA"
    INDISPONIVEL = "INDISPONIVEL"  # a máquina não tem o modo (UC09-A1)
    FALHOU = "FALHOU"  # o modo existia e falhou durante a medição (UC09-E1)


class ParametrosBenchmark(Entrada):
    """O cenário do benchmark (UC09, passo 2): o tamanho do problema e as repetições."""

    parceiros: int = Field(ge=100, le=10000, description="Parceiros elegíveis do cenário (RF16).")
    acoes: int = Field(ge=1, le=10, description="Tipos de ação do catálogo do cenário.")
    repeticoes: int = Field(ge=1, le=10, description="Quantas vezes cada modo roda.")


class DisponibilidadeBenchmark(BaseModel):
    """Um modo do benchmark, e se esta máquina o tem (UC09, passo 3)."""

    coluna: ColunaBenchmark
    disponivel: bool
    motivo: str | None = Field(description="Por que não está disponível.")
    detalhe: str | None = Field(
        default=None, description="Com o que roda: as threads do OpenMP, o nome da GPU."
    )


class ProgressoBenchmark(BaseModel):
    passo: int
    total: int
    etapa: str = Field(description="O que está medindo agora, para a tela dizer.")


class ResultadoColuna(BaseModel):
    """Um modo, medido ou não (UC09, passo 6).

    Os tempos são os da busca, medidos por quem busca; na GPU, com o contexto da
    placa, que vem também à parte. Os ganhos de velocidade são lidos contra o
    Python — o baseline do RNF02 — e, para o OpenMP e a GPU, contra o C++ serial:
    contra o Python, o ganho mediria o compilador junto (ADR-012).
    """

    coluna: ColunaBenchmark
    situacao: SituacaoColuna
    motivo: str | None
    tempos_s: list[float] = Field(description="O tempo de cada repetição, em segundos.")
    media_s: float | None
    desvio_s: float | None = Field(description="Desvio padrão amostral; nulo com uma repetição.")
    contexto_s: float | None = Field(
        description="Só na GPU: quanto da média foi iniciar o driver e criar o contexto."
    )
    speedup_python: float | None = Field(description="O tempo do Python dividido por este.")
    speedup_cpp: float | None = Field(
        description="O tempo do C++ serial dividido por este; só no OpenMP e na GPU."
    )
    uplift: Decimal | None = Field(description="O ganho esperado do plano encontrado, em reais.")
    diferenca_uplift: float | None = Field(
        description="A diferença para o uplift do Python, em fração: 0 é o mesmo plano."
    )
    divergente: bool = Field(
        description="Passou da tolerância de 2% do RNF02: possível defeito (UC09-A3)."
    )


class AmbienteBenchmark(BaseModel):
    threads: int | None = Field(description="As threads do OpenMP: uma por núcleo físico.")
    gpu: str | None
    compilador: str | None


class PontoEscalabilidade(BaseModel):
    parceiros: int
    media_s: float
    execucao_id: int


class SerieEscalabilidade(BaseModel):
    coluna: ColunaBenchmark
    pontos: list[PontoEscalabilidade]


class EscalabilidadeBenchmark(BaseModel):
    """O tempo de cada modo pelo número de parceiros (UC09, passo 7).

    Junta as execuções concluídas com o mesmo número de ações: de cada tamanho,
    a mais recente.
    """

    acoes: int
    series: list[SerieEscalabilidade]


class ExecucaoBenchmarkResposta(BaseModel):
    id: int
    situacao: SituacaoExecucao
    autor: str | None
    iniciada_em: datetime
    concluida_em: datetime | None
    parametros: ParametrosBenchmark
    progresso: ProgressoBenchmark | None
    colunas: list[ResultadoColuna]
    ambiente: AmbienteBenchmark | None
    disputada: bool | None = Field(
        description="Outro cálculo pesado rodou junto: os tempos podem ter saído maiores."
    )
    motivo: str | None
    explicacao_gpu: str | None = Field(
        description="Por que a GPU não ganhou neste tamanho, quando não ganhou (UC09-A2)."
    )
    escalabilidade: EscalabilidadeBenchmark | None = None


class PaginaBenchmarks(BaseModel):
    itens: list[ExecucaoBenchmarkResposta]
    total: int
    pagina: int
    tamanho: int


class EstadoBenchmark(BaseModel):
    """O que a tela de benchmark mostra ao abrir (UC09, passos 1 a 3)."""

    colunas: list[DisponibilidadeBenchmark]
    padrao: ParametrosBenchmark = Field(description="O cenário que a tela sugere.")
    em_andamento: ExecucaoBenchmarkResposta | None
    ultima: ExecucaoBenchmarkResposta | None
    pode_executar: bool
    motivo_bloqueio: str | None
    python_s_por_parceiro: float | None = Field(
        description="O Python da última medição, por parceiro e repetição: a base da "
        "estimativa de duração. O genético cresce em linha com os parceiros."
    )


# ------------------------------------------------------------ mensagens (UC10, H60)
# Um lote grande demais com o modelo de linguagem levaria horas: ~3 s por
# mensagem com o modelo carregado (ADR-013). O teto é proteção de recurso (RNF15).
MAXIMO_POR_LOTE = 500


class TipoPublico(enum.StrEnum):
    FILTRO = "FILTRO"
    PLANO = "PLANO"
    SELECAO = "SELECAO"


class PublicoMensagens(Entrada):
    """Para quem as mensagens vão (UC10, passo 1).

    - `FILTRO`: um segmento, uma categoria, ou os dois juntos;
    - `PLANO`: os parceiros de um plano de campanha calculado, cada um com a ação dele;
    - `SELECAO`: os parceiros escolhidos um a um.
    """

    tipo: TipoPublico
    segmento: Segmento | None = None
    categoria_id: int | None = None
    execucao_id: int | None = Field(
        default=None, description="A execução do otimizador cujo plano dá o público."
    )
    parceiros: list[int] | None = Field(default=None, max_length=MAXIMO_POR_LOTE)

    @model_validator(mode="after")
    def criterio_do_tipo(self):
        filtro = self.segmento is not None or self.categoria_id is not None
        if self.tipo == TipoPublico.FILTRO:
            if not filtro:
                raise ValueError("Escolha um segmento, uma categoria, ou os dois.")
            if self.execucao_id is not None or self.parceiros is not None:
                raise ValueError("O público por segmento e categoria não leva plano nem seleção.")
        elif self.tipo == TipoPublico.PLANO:
            if self.execucao_id is None:
                raise ValueError("Escolha o plano de campanha.")
            if filtro or self.parceiros is not None:
                raise ValueError("O público do plano são os parceiros dele: sem outro critério.")
        else:
            if not self.parceiros:
                raise ValueError("Escolha ao menos um parceiro.")
            if filtro or self.execucao_id is not None:
                raise ValueError("A seleção manual não leva segmento, categoria nem plano.")
        return self


class ParceiroDoPublico(BaseModel):
    id: int
    nome: str
    segmento: Segmento | None
    categoria: str | None = Field(description="Só a categoria confirmada (RN05).")
    acao: str | None = Field(description="A ação do plano, quando o público é um plano.")


class PreviaPublico(BaseModel):
    """Quem entra, antes de gerar qualquer coisa (UC10, passo 2)."""

    descricao: str = Field(description="O público em palavras: 'Em risco, em Mercado'.")
    total: int
    parceiros: list[ParceiroDoPublico]
    excluidos: dict[str, int] = Field(
        description="Quem ficou de fora, por motivo: desativado, não encontrado."
    )
    maximo: int = Field(description="O maior lote que se gera de uma vez.")
    pode_gerar: bool
    motivo: str | None = Field(description="Por que não dá para gerar: público vazio ou grande.")


class EstadoAssistente(BaseModel):
    """O modelo de linguagem, e por que não está disponível, quando não está (ADR-013)."""

    disponivel: bool
    modelo: str
    motivo: str | None


class FatoMensagem(BaseModel):
    fato: str
    valor: str


class MensagemResposta(BaseModel):
    id: int
    parceiro_id: int
    parceiro: str
    segmento: Segmento | None
    acao: str | None
    texto: str = Field(description="O texto como está agora: o final, se já houve edição.")
    texto_gerado: str
    estado: EstadoMensagem
    redator: RedatorMensagem
    modelo: str | None
    motivo_redator: str | None = Field(
        description="Por que saiu do modelo fixo: o modelo fora do ar, ou o texto dele reprovado."
    )
    fatos: list[FatoMensagem]
    lote_id: int | None
    gerada_em: datetime
    categoria: str | None = Field(default=None, description="Só a categoria confirmada (RN05).")
    editada: bool = Field(
        default=False, description="O gestor mudou o texto; o redigido fica em `texto_gerado`."
    )
    numeros_fora_dos_fatos: list[str] = Field(
        default_factory=list,
        description="Números do texto que não vieram dos fatos. Só aparece no texto que o gestor "
        "editou: o do modelo passou pela guarda (RN08).",
    )
    decidida_por: str | None = None
    decidida_em: datetime | None = None
    motivo_rejeicao: str | None = None
    contato: str | None = Field(
        default=None, description="O contato do parceiro: com ele, alguém envia a aprovada."
    )


class PaginaMensagens(BaseModel):
    itens: list[MensagemResposta]
    total: int
    pagina: int
    tamanho: int


class EdicaoMensagem(Entrada):
    texto: str = Field(min_length=1, max_length=2000, description="O texto que o gestor deixou.")

    @field_validator("texto")
    @classmethod
    def sem_so_espacos(cls, texto: str) -> str:
        if not texto.strip():
            raise ValueError("Escreva o texto da mensagem.")
        return texto


class RejeicaoMensagem(Entrada):
    motivo: str | None = Field(
        default=None, max_length=240, description="Por que a mensagem não serve (UC11-A2)."
    )


# O tamanho da aprovação em lote: uma tela cheia de mensagens de um segmento.
APROVACAO_MAXIMA = 200


class AprovacaoEmLote(Entrada):
    ids: list[int] = Field(min_length=1, max_length=APROVACAO_MAXIMA)


class DecisaoJaRegistrada(BaseModel):
    mensagem_id: int
    estado: EstadoMensagem
    decidida_por: str | None
    decidida_em: datetime | None


class ResultadoAprovacaoEmLote(BaseModel):
    aprovadas: list[int]
    ja_decididas: list[DecisaoJaRegistrada] = Field(
        description="Decididas por outra pessoa no meio: ficam como estavam (UC11-E1)."
    )
    nao_encontradas: list[int]


class FalhaDoLote(BaseModel):
    parceiro_id: int
    parceiro: str
    motivo: str


class LoteResposta(BaseModel):
    id: int
    situacao: SituacaoExecucao
    autor: str | None
    publico: PublicoMensagens
    descricao: str
    iniciado_em: datetime
    concluido_em: datetime | None
    total: int
    geradas: int
    pelo_modelo: int = Field(description="Quantas o modelo de linguagem redigiu.")
    falhas: list[FalhaDoLote]
    modelo: str | None
    motivo: str | None
    mensagens: list[MensagemResposta] | None = Field(
        default=None, description="As mensagens do lote, na ordem em que ficaram prontas."
    )


class EstadoGeracao(BaseModel):
    """O que a tela de mensagens mostra ao abrir."""

    assistente: EstadoAssistente
    em_andamento: LoteResposta | None
    ultimo: LoteResposta | None
    maximo: int


# --------------------------------------------------------- assistente (UC12, H65)
class TipoPergunta(enum.StrEnum):
    """O catálogo fechado de perguntas (ADR-013). Fora dele, o assistente se abstém."""

    DESEMPENHO_DO_PARCEIRO = "desempenho_do_parceiro"
    EVOLUCAO_DO_PARCEIRO = "evolucao_do_parceiro"
    POSICAO_DO_PARCEIRO = "posicao_do_parceiro"
    SEGMENTO_DO_PARCEIRO = "segmento_do_parceiro"
    PREVISAO_DO_PARCEIRO = "previsao_do_parceiro"
    RANKING = "ranking"
    PARCEIROS_DO_SEGMENTO = "parceiros_do_segmento"
    MOBILIDADE_DO_TOP = "mobilidade_do_top"
    RESUMO_DO_PERIODO = "resumo_do_periodo"
    DISTRIBUICAO_DOS_SEGMENTOS = "distribuicao_dos_segmentos"
    ULTIMO_PLANO = "ultimo_plano"
    FORA_DO_CATALOGO = "fora_do_catalogo"


class SituacaoResposta(enum.StrEnum):
    """Como a pergunta terminou. Só a primeira traz números; as outras três são
    respostas legítimas, e não erros (UC12, A1, A2 e E1)."""

    RESPONDIDA = "RESPONDIDA"
    PRECISAO = "PRECISAO"
    ABSTENCAO = "ABSTENCAO"
    INDISPONIVEL = "INDISPONIVEL"


class PerguntaAssistente(Entrada):
    texto: str = Field(min_length=1, max_length=config.tamanho_maximo_pergunta)

    @field_validator("texto")
    @classmethod
    def sem_so_espacos(cls, texto: str) -> str:
        texto = texto.strip()
        if not texto:
            raise ValueError("Escreva a pergunta.")
        return texto


class RelatorioDaFonte(BaseModel):
    """O relatório de um período: a importação que trouxe os dados dele."""

    periodo: PeriodoResposta
    importado_em: datetime | None
    importado_por: str | None
    origem: OrigemImportacao | None


class FonteResposta(BaseModel):
    """De onde vêm os números da resposta — montada pelo código, e não pelo modelo
    (RF42, H66). O modelo nem a vê: ele não tem como citar outra."""

    texto: str = Field(description="A fonte numa frase, para a tela.")
    relatorios: list[RelatorioDaFonte] = Field(
        description="Do período mais antigo ao mais recente."
    )
    modelo_versao: str | None = Field(
        default=None, description="A versão do modelo preditivo, na previsão e no plano."
    )
    execucao_id: int | None = Field(
        default=None, description="O cálculo do plano, no último plano."
    )


class RespostaAssistente(BaseModel):
    situacao: SituacaoResposta
    tipo: TipoPergunta | None = Field(
        description="O tipo do catálogo, ou fora_do_catalogo — que o código também reconhece, "
        "na pergunta que pede conta. Nulo quando ninguém leu a pergunta: sem dados ou sem o "
        "modelo."
    )
    texto: str
    fonte: FonteResposta | None = Field(
        description="Sempre presente na resposta com números; na abstenção, quando ela veio de "
        "um período consultado."
    )
    redator: RedatorMensagem = Field(
        description="MODELO: o modelo de linguagem redigiu, e a guarda aprovou. MODELO_FIXO: o "
        "texto é o que o código montou."
    )
    motivo: str | None = Field(
        description="Por que o texto é o do código, quando o modelo tentou redigir e não passou."
    )
    fatos: list[FatoMensagem] = Field(
        description="Os valores que o código recuperou, já formatados: todo número do texto "
        "sai daqui (RN08)."
    )
    candidatos: list[str] = Field(
        description="Na precisão (A2), as opções: os parceiros, os períodos ou os segmentos."
    )


class ExemploPergunta(BaseModel):
    tipo: TipoPergunta
    descricao: str
    exemplo: str


class EstadoDoAssistente(BaseModel):
    """O que a tela do assistente mostra ao abrir: se o modelo está no ar, e o catálogo."""

    assistente: EstadoAssistente
    exemplos: list[ExemploPergunta]
    tamanho_maximo: int


# ------------------------------------------------ o parceiro no último plano (H81)
class PlanoResumido(BaseModel):
    """Qual plano é o "último": quando saiu, para quando é, e de que previsão."""

    execucao_id: int
    concluida_em: datetime
    aplicacao_inicio: date
    aplicacao_fim: date
    modelo_versao: str


class CampanhaDoParceiro(BaseModel):
    """O parceiro no último plano de campanha viável (H81) — o cadastro ligado à campanha.

    `plano` nulo: nenhum plano viável foi calculado ainda. `no_plano` falso com
    `plano` preenchido: há plano, e o parceiro ficou de fora dele. O ganho
    esperado é estimativa, como no plano (RN10).
    """

    plano: PlanoResumido | None = None
    no_plano: bool = False
    acao: str | None = None
    custo: Decimal | None = None
    uplift_esperado: Decimal | None = Field(
        default=None, description="Ganho esperado da ação, estimado pela previsão do plano (RN10)."
    )


# ------------------------------------------------------------------ relatórios
# Contrato do UC15 (RF44 a RF47). Os relatórios resumem o que as outras telas
# mostram, e por isso repetem as convenções delas: variação nula não é zero, e
# o que é estimativa vem com a versão do modelo e o período de onde ela parte.
class LinhaDesempenho(BaseModel):
    """Um grupo do relatório de desempenho — uma categoria, um segmento, ou o total."""

    chave: str | None = Field(
        description="O id da categoria ou o código do segmento. Nula em 'sem categoria' e no total."
    )
    rotulo: str
    parceiros: int
    faturamento: Decimal
    pedidos: int
    ticket_medio: Decimal | None
    variacao_percentual: Decimal | None = Field(
        description=(
            "Do faturamento, contra o período anterior. Nula quando não há com o que "
            "comparar. De que grupo, ver `RelatorioDesempenho`."
        )
    )


class RelatorioDesempenho(BaseModel):
    """O desempenho de um período, por categoria e por segmento (RF44, H84).

    `periodo` nulo é base vazia. `segmentado` falso diz que o período ainda não
    foi classificado — e `por_segmento` vem vazio, em vez de uma linha só que
    afirmaria uma classificação que ninguém fez.

    **A variação de `por_segmento` é sempre a dos mesmos parceiros**: quem está
    no segmento agora, contra o que os mesmos parceiros faturaram antes. A do
    total e de `por_categoria` é a do painel — o grupo contra ele mesmo —, a não
    ser com filtro de segmento, quando `mesmos_parceiros` vem verdadeiro e as
    três passam a ser a dos mesmos parceiros.
    """

    periodo: PeriodoResposta | None
    periodo_anterior: PeriodoResposta | None
    categoria: CategoriaResposta | None
    segmento: Segmento | None
    mesmos_parceiros: bool = Field(
        description="A variação do total e das categorias é a dos mesmos parceiros."
    )
    segmentado: bool
    total: LinhaDesempenho | None
    por_categoria: list[LinhaDesempenho]
    por_segmento: list[LinhaDesempenho]


class LinhaRisco(BaseModel):
    """Um parceiro no relatório de risco (RF45, H85)."""

    parceiro_id: int
    nome: str
    categoria: str | None
    segmento: Segmento | None
    faturamento: Decimal = Field(description="O medido no período de onde a previsão parte.")
    variacao_percentual: Decimal | None
    faturamento_previsto: Decimal | None
    probabilidade_queda: float | None
    sem_previsao: str | None = Field(
        default=None, description="Por que não há previsão (RN09). Nulo quando há."
    )
    acao: str | None = Field(default=None, description="A ação no último plano viável, se houver.")
    custo: Decimal | None = None


class RelatorioRisco(BaseModel):
    """Quem está em risco e quem o modelo prevê que caia (RF45, H85).

    Sem modelo treinado, `disponivel` é falso e `motivo` e `ajuda` dizem o que
    falta. O resumo soma o recorte inteiro, e não a página; o medido e o previsto
    somam **os mesmos parceiros** — os que têm previsão.
    """

    disponivel: bool = False
    motivo: str | None = None
    ajuda: str | None = None
    periodo_base: PeriodoResposta | None = None
    modelo_versao: str | None = None
    origem: str | None = Field(default=None, description='"MODELO" ou "REFERENCIA".')
    desatualizada: bool = False
    categoria: CategoriaResposta | None = None
    segmento: Segmento | None = None
    risco_minimo: float | None = None
    plano: PlanoResumido | None = Field(
        default=None, description="O último plano viável, de onde vem a ação de cada parceiro."
    )
    total: int = 0
    com_previsao: int = 0
    faturamento_medido: Decimal | None = None
    faturamento_previsto: Decimal | None = None
    no_plano: int = 0
    itens: list[LinhaRisco] = []
    pagina: int
    tamanho: int


class LinhaCampanha(BaseModel):
    """Um grupo do relatório da campanha — uma ação, uma categoria, um segmento, ou o total."""

    chave: str | None
    rotulo: str
    parceiros: int
    custo: Decimal
    ganho_esperado: Decimal


class RelatorioCampanha(BaseModel):
    """Onde a verba de um plano foi (RF46, H86). `plano` nulo: nenhum plano calculado ainda."""

    plano: PlanoResumido | None = None
    periodo_base: PeriodoResposta | None = Field(
        default=None, description="O período de onde o plano partiu: é dele o segmento."
    )
    orcamento: Decimal | None = None
    total: LinhaCampanha | None = None
    por_acao: list[LinhaCampanha] = []
    por_categoria: list[LinhaCampanha] = []
    por_segmento: list[LinhaCampanha] = []


class ContagemOperacao(BaseModel):
    """Quantas operações de um grupo — um tipo de ação, uma pessoa, um dia."""

    chave: str | None = Field(description="O código da ação, o id do usuário ou o dia, em ISO.")
    rotulo: str
    total: int


class RelatorioOperacoes(BaseModel):
    """O que foi feito no sistema num intervalo (RF47, H87). `de` e `ate` são as
    datas que valeram — as pedidas, ou os últimos trinta dias."""

    de: date
    ate: date
    autor: int | None
    acao: str | None
    total: int
    pessoas: int = Field(
        description="Quantas pessoas fizeram operações — todas, e não só as listadas."
    )
    por_acao: list[ContagemOperacao]
    por_usuario: list[ContagemOperacao] = Field(
        description="As que mais fizeram. As demais vêm somadas em `outras_pessoas`."
    )
    outras_pessoas: ContagemOperacao | None = None
    por_dia: list[ContagemOperacao]
