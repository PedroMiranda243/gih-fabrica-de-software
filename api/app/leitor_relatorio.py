"""Interpretador do relatório de desempenho colado ou enviado como CSV.

O formato é **tolerante e guiado por cabeçalho**, decidido pela equipe e
registrado na ADR-009:

    Parceiro;Faturamento;Pedidos
    Comércio Alfa;12500,40;312

O separador pode ser `;`, tabulação ou `,`; a ordem das colunas não importa; e
os nomes aceitam sinônimos. A razão é prática: colar de planilha produz
tabulação, exportar em CSV produz vírgula ou ponto-e-vírgula, e exigir que o
usuário arrume o texto antes de colar transformaria a ingestão num obstáculo.

Este módulo **não toca no banco**. É função pura de texto para resultado — é o
que permite a prévia da H24 usar exatamente o mesmo código da gravação da H21,
sem risco de a prévia mostrar uma coisa e a gravação fazer outra.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from decimal import Decimal

from app.texto import chave_do_nome, normalizar

# Sinônimos aceitos por coluna, já normalizados (minúsculo, sem acento).
COLUNAS = {
    "nome": {"parceiro", "nome", "estabelecimento", "loja", "comercio", "restaurante"},
    "faturamento": {"faturamento", "vendas", "valor", "receita", "total"},
    "pedidos": {"pedidos", "qtd", "quantidade", "numero de pedidos", "n de pedidos"},
}

# Separadores, em ordem de preferência. A vírgula vem por último de propósito:
# em português ela também é separador decimal, e "12.500,40" num arquivo
# separado por vírgula partiria o número ao meio.
SEPARADORES = [";", "\t", "|", ","]

# Os limites das colunas no banco, que este módulo não acessa: `test_leitor_relatorio`
# os confere com `modelos.py`. Sem eles, a prévia aceitava a linha, e a gravação
# falhava inteira, com erro 500 (#321).
NOME_MAXIMO = 160
FATURAMENTO_MAXIMO = Decimal("9999999999.99")
PEDIDOS_MAXIMO = 2_147_483_647

# O quanto de uma linha ilegível volta na resposta: ela pode ter centenas de milhares
# de caracteres.
CONTEUDO_MOSTRADO = 200


@dataclass
class LinhaLida:
    linha: int
    nome: str
    faturamento: Decimal
    pedidos: int
    # A linha como chegou, já cortada: quem confere contra a base pode precisar recusá-la.
    conteudo: str = ""


@dataclass
class LinhaRejeitada:
    linha: int
    conteudo: str
    motivo: str


@dataclass
class Leitura:
    reconhecidos: list[LinhaLida] = field(default_factory=list)
    rejeitados: list[LinhaRejeitada] = field(default_factory=list)
    separador: str | None = None
    primeiras_linhas: list[str] = field(default_factory=list)


class FormatoNaoReconhecido(ValueError):
    """Nenhuma linha foi interpretável (UC03, fluxo A4).

    Carrega as primeiras linhas recebidas: a mensagem sozinha não ajuda ninguém
    a descobrir o que veio errado no que foi colado.
    """

    def __init__(self, mensagem: str, primeiras_linhas: list[str]):
        super().__init__(mensagem)
        self.primeiras_linhas = primeiras_linhas


def detectar_separador(cabecalho: str) -> str:
    """O separador que melhor divide o cabeçalho.

    Decide pelo **cabeçalho**, não pelo corpo: é a única linha em que se sabe o
    que esperar, e valores monetários no corpo estão cheios de pontos e vírgulas
    que confundiriam a contagem.
    """
    for sep in SEPARADORES:
        if cabecalho.count(sep) >= 1:
            return sep
    raise FormatoNaoReconhecido(
        "Não foi possível identificar o separador das colunas.", [cabecalho]
    )


def mapear_colunas(cabecalho: list[str]) -> dict[str, int]:
    """Posição de cada coluna esperada. Levanta se faltar alguma."""
    posicoes: dict[str, int] = {}
    for i, bruto in enumerate(cabecalho):
        rotulo = normalizar(bruto)
        for campo, sinonimos in COLUNAS.items():
            if campo not in posicoes and rotulo in sinonimos:
                posicoes[campo] = i

    faltando = [c for c in COLUNAS if c not in posicoes]
    if faltando:
        raise FormatoNaoReconhecido(
            "O cabeçalho não traz as colunas necessárias: " + ", ".join(faltando) + ".",
            [";".join(cabecalho)],
        )
    return posicoes


class NumeroAmbiguo(ValueError):
    """O mesmo texto é um número em português e outro em inglês. A mensagem diz os dois."""


# **O formato é conferido inteiro.** Até a #320, o que não era dígito nem separador era
# apagado, e o resto virava número sem aviso: "10,00" pedidos eram 1.000, "12a34" era
# 1.234, "1,23E+05" era 1,2305, e "12 mil", 12. Agora, o que não está num destes
# formatos é recusado, com o motivo.
_FORMATOS = (
    # (o formato, o separador de milhar, o separador decimal)
    (re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?"), ".", ","),  # 12.500 · 12.500,40 (#293)
    (re.compile(r"\d{1,3}(?:,\d{3})+\.\d+"), ",", "."),  # 1,234.56, o formato em inglês
    (re.compile(r"\d+(?:,\d+)?"), "", ","),  # 12500 · 12500,40
    (re.compile(r"\d+\.\d+"), "", "."),  # 12500.40
)
# Dez e meio, ou dez mil e quinhentos? Em português é um, e em inglês, o outro.
_AMBIGUO = re.compile(r"(\d{1,3}),(\d{3})")

_REAIS = re.compile(r"(-?)\s*(?:R\$)?\s*(-?)(\S+?)(?:\s+rea(?:l|is))?", re.IGNORECASE)
_UNIDADES = re.compile(r"(-?)()(\S+?)(?:\s+pedidos?)?", re.IGNORECASE)


def _ler_numero(bruto: str, escrita: re.Pattern[str]) -> Decimal:
    """O número, se o texto **inteiro** estiver num formato conhecido.

    `escrita` diz o que pode vir em volta dele. É uma lista curta de propósito:
    com qualquer palavra aceita depois do número, "12 mil" voltaria a ser 12.
    """
    partes = escrita.fullmatch(bruto.strip())
    if partes is None:
        raise ValueError("formato desconhecido")
    sinal, outro_sinal, numero = partes.groups()
    # `isascii`: o `\d` aceita dígitos de outros alfabetos, e ninguém os digita aqui.
    if (sinal and outro_sinal) or not numero.isascii():
        raise ValueError("formato desconhecido")

    ambiguo = _AMBIGUO.fullmatch(numero)
    if ambiguo:
        com_casas = numero.rstrip("0").rstrip(",")
        raise NumeroAmbiguo(
            f"pode ser {com_casas}, com casas decimais, ou {ambiguo[1]}.{ambiguo[2]}, com milhar. "
            "Use ponto no milhar e vírgula só nas casas decimais, como em 1.234,50"
        )
    for formato, milhar, decimal in _FORMATOS:
        if formato.fullmatch(numero):
            if milhar:
                numero = numero.replace(milhar, "")
            valor = Decimal(numero.replace(decimal, "."))
            return -valor if sinal or outro_sinal else valor
    raise ValueError("formato desconhecido")


def ler_decimal(bruto: str) -> Decimal:
    """Converte valor monetário em português.

    Aceita `12.500,40`, `12500,40`, `12500.40`, `1,234.56`, `R$ 12.500,40` e
    `12.500`. Ponto sem vírgula, seguido de grupos de exatamente três dígitos, é
    milhar: dinheiro tem no máximo dois dígitos de centavos, então `12.500` só
    pode ser doze mil e quinhentos; lido como decimal, gravava R$ 12,50 em
    silêncio (#293). Com **vírgula** e três dígitos, `12,500`, não dá para saber,
    e a linha é recusada (#320).
    """
    return _ler_numero(bruto, _REAIS)


def ler_inteiro(bruto: str) -> int:
    """Converte um número de pedidos: `312`, `1.312`, `312 pedidos`.

    Casas decimais, só com zeros: as planilhas costumam exportar dez pedidos como
    `10,00`. Não existe meio pedido, então `12,5` é recusado (decidido em 28/11,
    #320).
    """
    valor = _ler_numero(bruto, _UNIDADES)
    if valor != valor.to_integral_value():
        raise ValueError("casas decimais que não são zero")
    return int(valor)


def _campos(linha: str, separador: str) -> list[str]:
    return next(csv.reader([linha], delimiter=separador))


def _mostrar(linha: str) -> str:
    return linha if len(linha) <= CONTEUDO_MOSTRADO else linha[:CONTEUDO_MOSTRADO] + "…"


def _recusar_numero(campo: str, problema: str, bruto: str, erro: ValueError) -> str:
    """O motivo da recusa, com o valor que veio e, se for ambíguo, o que ele pode ser."""
    if isinstance(erro, NumeroAmbiguo):
        return f"{campo} ambíguo: {_mostrar(bruto)!r} {erro}."
    return f"{campo} {problema}: {_mostrar(bruto)!r}."


def interpretar(texto: str) -> Leitura:
    """Interpreta o relatório inteiro, sem tocar no banco.

    Linha ruim **não interrompe a leitura**: vira rejeição com motivo, e o
    usuário decide na prévia se segue com o resto (UC03, A5). Interromper no
    primeiro erro faria uma célula errada esconder as outras noventa e nove.
    """
    # `splitlines` ja trata a quebra de linha do Windows, que chega com dois
    # caracteres, e a do Mac antigo. Dividir na mao erraria os dois casos.
    linhas = texto.splitlines()
    primeiras = [_mostrar(x) for x in linhas if x.strip()][:3]

    # Guarda o numero da linha **original**: o usuario procura no que colou,
    # onde as linhas em branco contam.
    uteis = [(i + 1, x) for i, x in enumerate(linhas) if x.strip()]
    if not uteis:
        raise FormatoNaoReconhecido("O conteúdo enviado está vazio.", [])

    numero_cabecalho, cabecalho_bruto = uteis[0]
    try:
        separador = detectar_separador(cabecalho_bruto)
        cabecalho = _campos(cabecalho_bruto, separador)
        posicoes = mapear_colunas(cabecalho)
    except csv.Error as e:
        # Um campo maior que o limite do leitor de CSV do Python (#321).
        raise FormatoNaoReconhecido(
            "O cabeçalho não pôde ser lido: há uma coluna grande demais.", primeiras
        ) from e
    except FormatoNaoReconhecido as e:
        # As duas funções só conhecem o cabeçalho. Quem colou o relatório precisa ver as
        # linhas como elas chegaram, em qualquer recusa (UC03, A4, #332).
        raise FormatoNaoReconhecido(str(e), primeiras) from e

    leitura = Leitura(separador=separador, primeiras_linhas=primeiras)
    vistos: dict[str, int] = {}

    def rejeitar(numero: int, bruta: str, motivo: str) -> None:
        leitura.rejeitados.append(LinhaRejeitada(numero, _mostrar(bruta), motivo))

    for numero, bruta in uteis[1:]:
        try:
            campos = _campos(bruta, separador)
        except csv.Error:
            motivo = "A linha não pôde ser lida: há uma coluna grande demais."
            rejeitar(numero, bruta, motivo)
            continue
        maximo = max(posicoes.values())
        if len(campos) <= maximo:
            motivo = f"A linha tem {len(campos)} coluna(s); esperado ao menos {maximo + 1}."
            rejeitar(numero, bruta, motivo)
            continue

        nome = campos[posicoes["nome"]].strip()
        if not nome:
            rejeitar(numero, bruta, "Nome do parceiro em branco.")
            continue

        if len(nome) > NOME_MAXIMO:
            motivo = f"O nome do parceiro tem {len(nome)} caracteres; o máximo é {NOME_MAXIMO}."
            rejeitar(numero, bruta, motivo)
            continue

        bruto = campos[posicoes["faturamento"]]
        try:
            faturamento = ler_decimal(bruto)
        except ValueError as e:
            motivo = _recusar_numero("Faturamento", "não numérico", bruto, e)
            rejeitar(numero, bruta, motivo)
            continue

        bruto = campos[posicoes["pedidos"]]
        try:
            pedidos = ler_inteiro(bruto)
        except ValueError as e:
            motivo = _recusar_numero("Número de pedidos", "inválido", bruto, e)
            rejeitar(numero, bruta, motivo)
            continue

        if faturamento < 0 or pedidos < 0:
            rejeitar(numero, bruta, "Faturamento e pedidos não podem ser negativos.")
            continue

        # O banco arredonda para centavos antes de conferir o limite. A conta é esta, e
        # não `round`, que falha com um número de mais de 28 dígitos.
        passa_do_limite = faturamento >= FATURAMENTO_MAXIMO + Decimal("0.005")
        if passa_do_limite or pedidos > PEDIDOS_MAXIMO:
            rejeitar(numero, bruta, "Faturamento ou pedidos acima do que o sistema grava.")
            continue

        # Duas linhas do mesmo parceiro no mesmo período: gravar as duas
        # violaria a unicidade (parceiro, período) e perderia uma delas em
        # silêncio. Recusar a segunda e dizer qual é a primeira deixa o usuário
        # resolver — pode ser duplicata, pode ser nome repetido por engano.
        chave = chave_do_nome(nome)
        if chave in vistos:
            motivo = f"Parceiro repetido — já aparece na linha {vistos[chave]}."
            rejeitar(numero, bruta, motivo)
            continue
        vistos[chave] = numero

        leitura.reconhecidos.append(
            LinhaLida(numero, nome, faturamento, pedidos, _mostrar(bruta))
        )

    if not leitura.reconhecidos and not leitura.rejeitados:
        raise FormatoNaoReconhecido(
            f"O cabeçalho foi reconhecido na linha {numero_cabecalho}, "
            "mas não veio nenhuma linha de dados.",
            primeiras,
        )

    return leitura
