"""Testes do interpretador do relatório, isolados da API e do banco.

A tolerância do formato é a decisão da ADR-009, e é justamente o que precisa de
teste: cada variação aqui corresponde a uma forma real de o relatório chegar —
colado de planilha, exportado em CSV, com cifrão, com coluna fora de ordem.
"""
from __future__ import annotations

from decimal import Decimal

import pytest

from app.leitor_relatorio import (
    CONTEUDO_MOSTRADO,
    FATURAMENTO_MAXIMO,
    NOME_MAXIMO,
    PEDIDOS_MAXIMO,
    FormatoNaoReconhecido,
    NumeroAmbiguo,
    interpretar,
    ler_decimal,
    ler_inteiro,
)


def um_reconhecido(texto: str):
    leitura = interpretar(texto)
    assert len(leitura.reconhecidos) == 1, leitura.rejeitados
    return leitura.reconhecidos[0]


# --------------------------------------------------------------- separadores
def test_aceita_ponto_e_virgula():
    linha = um_reconhecido("Parceiro;Faturamento;Pedidos\nComércio Alfa;1000,00;10\n")
    assert linha.nome == "Comércio Alfa"
    assert linha.faturamento == Decimal("1000.00")


def test_aceita_tabulacao_que_e_o_que_sai_ao_colar_de_planilha():
    linha = um_reconhecido("Parceiro\tFaturamento\tPedidos\nComércio Alfa\t1000,00\t10\n")
    assert linha.pedidos == 10


def test_aceita_virgula_quando_nao_ha_outro_separador():
    linha = um_reconhecido("Parceiro,Faturamento,Pedidos\nComércio Alfa,1000.00,10\n")
    assert linha.faturamento == Decimal("1000.00")


def test_ponto_e_virgula_vence_a_virgula():
    """Com os dois presentes, a vírgula é decimal, não separador de coluna.

    É por isso que a vírgula é o último separador testado: em `1.000,50` ela
    partiria o número ao meio.
    """
    linha = um_reconhecido("Parceiro;Faturamento;Pedidos\nComércio Alfa;1.000,50;10\n")
    assert linha.faturamento == Decimal("1000.50")


# ------------------------------------------------------------------- colunas
def test_a_ordem_das_colunas_nao_importa():
    linha = um_reconhecido("Pedidos;Parceiro;Faturamento\n10;Comércio Alfa;1000,00\n")
    assert linha.nome == "Comércio Alfa"
    assert linha.pedidos == 10


def test_aceita_sinonimos_de_cabecalho():
    linha = um_reconhecido("Estabelecimento;Vendas;Quantidade\nComércio Alfa;1000,00;10\n")
    assert linha.nome == "Comércio Alfa"


def test_cabecalho_com_acento_e_caixa_diferente():
    linha = um_reconhecido("PARCEIRO;FATURAMENTO;PEDIDOS\nComércio Alfa;1000,00;10\n")
    assert linha.pedidos == 10


def test_colunas_extras_sao_ignoradas():
    """Exportação real vem cheia de coluna que não interessa."""
    texto = "Parceiro;Cidade;Faturamento;Pedidos;Observação\nComércio Alfa;Recife;1000,00;10;ok\n"
    assert um_reconhecido(texto).faturamento == Decimal("1000.00")


def test_cabecalho_sem_as_colunas_necessarias():
    with pytest.raises(FormatoNaoReconhecido, match="colunas necessárias"):
        interpretar("Parceiro;Cidade\nComércio Alfa;Recife\n")


# ------------------------------------------------------------------- números
@pytest.mark.parametrize(
    ("bruto", "esperado"),
    [
        ("12.500,40", "12500.40"),
        ("12500,40", "12500.40"),
        ("12500.40", "12500.40"),
        ("R$ 12.500,40", "12500.40"),
        ("1.234.567,89", "1234567.89"),
        ("0,00", "0.00"),
        ("1,234.56", "1234.56"),  # formato em inglês
        # Ponto sem vírgula, com grupos de três dígitos, é milhar (#293): era
        # lido como decimal, e "12.500" gravava R$ 12,50.
        ("12.500", "12500"),
        ("1.234.567", "1234567"),
        ("R$ 12.500", "12500"),
        # Com dois dígitos ou um depois do ponto, continua decimal.
        ("12.50", "12.50"),
        ("12.5", "12.5"),
        # O que a planilha põe em volta: o espaço que não quebra (\xa0), o cifrão colado
        # e o sinal antes ou depois dele.
        ("R$\xa012.500,40", "12500.40"),
        ("  R$12.500,40\xa0", "12500.40"),
        ("r$ 10", "10"),
        ("1.500,00 reais", "1500.00"),
        ("1 real", "1"),
        ("-12,50", "-12.50"),
        ("-R$ 12,50", "-12.50"),
        ("R$ -12,50", "-12.50"),
        # Mais de três casas, ou quatro dígitos antes da vírgula: não tem como ser milhar.
        ("1234,5678", "1234.5678"),
        ("1234.5678", "1234.5678"),
        ("1234,567", "1234.567"),
        ("1,234,567.89", "1234567.89"),
    ],
)
def test_le_valor_monetario(bruto, esperado):
    assert ler_decimal(bruto) == Decimal(esperado)


@pytest.mark.parametrize(
    ("bruto", "esperado"),
    [
        ("312", 312),
        (" 312 ", 312),
        ("312 pedidos", 312),
        ("1 pedido", 1),
        ("0", 0),
        ("-5", -5),  # recusado depois, com o motivo próprio dos negativos
        # Milhar com ponto, como se escreve aqui.
        ("1.312", 1312),
        ("10.000", 10000),
        ("1.234.567", 1234567),
        # As planilhas exportam inteiros com casas decimais: só com zeros (#320).
        ("10,0", 10),
        ("10,00", 10),
        ("10.0", 10),
        ("10.00", 10),
        ("1.312,00", 1312),
        ("1,312.00", 1312),
    ],
)
def test_le_quantidade(bruto, esperado):
    assert ler_inteiro(bruto) == esperado


# Antes da #320, vários destes viravam um número, sem aviso.
NEM_UM_NEM_OUTRO = [
    "", "   ", "abacaxi", "12a34", "12k", "12 mil", "12 mil reais", "dez", "1,23E+05", "1e5",
    "(1.500,00)", "12,5%", "12/5", "12-5", "--5", "-R$ -5", "1 312", "12.34,56", "1.23.456",
    "1,234,567", "12,", ",5", ".5", "12..5", "R$", "R$ -", "US$ 10", "NaN", "Infinity",
    # Dígitos que não são os nossos: os árabes e os de largura inteira.
    "\u0661\u0662", "\uff11\uff12",
]


@pytest.mark.parametrize("bruto", NEM_UM_NEM_OUTRO)
@pytest.mark.parametrize("ler", [ler_decimal, ler_inteiro])
def test_o_que_nao_e_um_numero_inteiro_do_comeco_ao_fim_e_recusado(ler, bruto):
    with pytest.raises(ValueError):
        ler(bruto)


@pytest.mark.parametrize("bruto", ["12,5", "12.5", "1.312,50", "10,01", "0,5"])
def test_nao_existe_meio_pedido(bruto):
    with pytest.raises(ValueError):
        ler_inteiro(bruto)
    ler_decimal(bruto)  # no faturamento, o mesmo texto vale


@pytest.mark.parametrize("bruto", ["R$ 10", "10 reais"])
def test_dinheiro_nao_vale_como_pedidos(bruto):
    with pytest.raises(ValueError):
        ler_inteiro(bruto)


def test_pedidos_nao_valem_como_dinheiro():
    with pytest.raises(ValueError):
        ler_decimal("10 pedidos")


@pytest.mark.parametrize(
    ("bruto", "com_casas", "com_milhar"),
    [("10,000", "10", "10.000"), ("12,500", "12,5", "12.500"), ("1,234", "1,234", "1.234")],
)
@pytest.mark.parametrize("ler", [ler_decimal, ler_inteiro])
def test_virgula_com_tres_digitos_e_ambigua_e_diz_os_dois_sentidos(
    ler, bruto, com_casas, com_milhar
):
    with pytest.raises(NumeroAmbiguo) as e:
        ler(bruto)

    assert f"pode ser {com_casas}, com casas decimais" in str(e.value)
    assert f"ou {com_milhar}, com milhar" in str(e.value)


def test_numero_enorme_nao_quebra_a_leitura():
    """Cabe no campo do CSV, e tem mais dígitos do que as contas padrão do Decimal aceitam."""
    for enorme in ("9" * 40, "9" * 5000, "9" * 40 + ",99"):
        leitura = interpretar(f"Parceiro;Faturamento;Pedidos\nAlfa;{enorme};1\n")
        assert "acima do que o sistema grava" in leitura.rejeitados[0].motivo
    leitura = interpretar("Parceiro;Faturamento;Pedidos\nAlfa;1;" + "9" * 5000 + "\n")
    assert leitura.rejeitados and not leitura.reconhecidos


# ------------------------------------------------------------------ rejeições
def test_linha_ruim_nao_interrompe_a_leitura():
    """Uma célula errada não pode esconder as outras noventa e nove (UC03, A5)."""
    texto = (
        "Parceiro;Faturamento;Pedidos\n"
        "Comércio Alfa;1000,00;10\n"
        "Comércio Beta;abacaxi;20\n"
        "Comércio Gama;3000,00;30\n"
    )
    leitura = interpretar(texto)

    assert len(leitura.reconhecidos) == 2
    assert len(leitura.rejeitados) == 1
    assert leitura.rejeitados[0].linha == 3


def test_valor_negativo_e_rejeitado():
    texto = "Parceiro;Faturamento;Pedidos\nComércio Alfa;-100,00;10\n"
    leitura = interpretar(texto)

    assert not leitura.reconhecidos
    assert "negativos" in leitura.rejeitados[0].motivo


def test_parceiro_repetido_aponta_a_primeira_ocorrencia():
    """Gravar as duas violaria a unicidade (parceiro, período) e perderia uma
    delas em silêncio."""
    texto = (
        "Parceiro;Faturamento;Pedidos\n"
        "Comércio Alfa;1000,00;10\n"
        "comercio alfa;2000,00;20\n"
    )
    leitura = interpretar(texto)

    assert len(leitura.reconhecidos) == 1
    assert "linha 2" in leitura.rejeitados[0].motivo


def test_numero_da_linha_conta_as_linhas_em_branco():
    """O usuário procura no texto que colou, onde a linha em branco ocupa espaço."""
    texto = "Parceiro;Faturamento;Pedidos\n\nComércio Alfa;abacaxi;10\n"
    leitura = interpretar(texto)

    assert leitura.rejeitados[0].linha == 3


def test_texto_vazio():
    with pytest.raises(FormatoNaoReconhecido, match="vazio"):
        interpretar("   \n\n")


def test_cabecalho_sozinho_sem_dados():
    with pytest.raises(FormatoNaoReconhecido, match="nenhuma linha de dados"):
        interpretar("Parceiro;Faturamento;Pedidos\n")


def test_quebra_de_linha_do_windows():
    """Colar do Bloco de Notas traz CR LF; dividir só por LF deixaria um CR
    grudado no último campo e o número viraria texto."""
    leitura = interpretar("Parceiro;Faturamento;Pedidos\r\nComércio Alfa;1000,00;10\r\n")

    assert leitura.reconhecidos[0].pedidos == 10


def rejeicao(linha: str):
    """A recusa da linha, com uma linha boa depois para provar que a leitura continua."""
    leitura = interpretar(f"Parceiro;Faturamento;Pedidos\n{linha}\nComércio Zeta;10,00;1\n")
    assert [x.nome for x in leitura.reconhecidos] == ["Comércio Zeta"]
    [recusada] = leitura.rejeitados
    assert recusada.linha == 2
    return recusada


# ============================================== #320 · o motivo de cada recusa
@pytest.mark.parametrize(
    ("linha", "motivo"),
    [
        ("Alfa;12 mil;10", "Faturamento não numérico: '12 mil'."),
        ("Alfa;(1.500,00);10", "Faturamento não numérico: '(1.500,00)'."),
        ("Alfa;100,00;12,5", "Número de pedidos inválido: '12,5'."),
        ("Alfa;100,00;1e3", "Número de pedidos inválido: '1e3'."),
    ],
)
def test_a_recusa_diz_o_campo_e_o_valor(linha, motivo):
    assert rejeicao(linha).motivo == motivo


def test_a_recusa_do_numero_ambiguo_explica_como_escrever():
    assert rejeicao("Alfa;100,00;10,000").motivo == (
        "Número de pedidos ambíguo: '10,000' pode ser 10, com casas decimais, ou 10.000, com "
        "milhar. Use ponto no milhar e vírgula só nas casas decimais, como em 1.234,50."
    )
    assert rejeicao("Alfa;12,500;10").motivo.startswith("Faturamento ambíguo: '12,500' pode ser")


# ==================================================== #321 · os limites do banco
def test_os_limites_sao_os_das_colunas():
    """O leitor não acessa o banco: se a coluna mudar, este teste cobra o limite novo."""
    from sqlalchemy import Integer

    from app.modelos import Metrica, Parceiro

    faturamento = Metrica.__table__.c.faturamento.type
    inteiros = faturamento.precision - faturamento.scale
    assert FATURAMENTO_MAXIMO == Decimal(10) ** inteiros - Decimal(10) ** -faturamento.scale
    assert Parceiro.__table__.c.nome.type.length == NOME_MAXIMO
    assert type(Metrica.__table__.c.pedidos.type) is Integer
    assert PEDIDOS_MAXIMO == 2**31 - 1


def test_o_valor_no_limite_passa():
    leitura = interpretar(
        "Parceiro;Faturamento;Pedidos\n"
        f"{'x' * NOME_MAXIMO};9.999.999.999,99;{PEDIDOS_MAXIMO}\n"
        "Beta;9999999999,994;1\n"  # o banco arredonda para 9.999.999.999,99
    )

    assert not leitura.rejeitados
    assert leitura.reconhecidos[0].faturamento == FATURAMENTO_MAXIMO


@pytest.mark.parametrize(
    ("linha", "motivo"),
    [
        ("x" * 161 + ";1;1", "O nome do parceiro tem 161 caracteres; o máximo é 160."),
        ("Alfa;10.000.000.000,00;1", "Faturamento ou pedidos acima do que o sistema grava."),
        # Arredondado para centavos, vira 10.000.000.000,00 e não cabe.
        ("Alfa;9999999999,995;1", "Faturamento ou pedidos acima do que o sistema grava."),
        ("Alfa;1;2147483648", "Faturamento ou pedidos acima do que o sistema grava."),
    ],
)
def test_so_a_linha_acima_do_limite_e_recusada(linha, motivo):
    assert rejeicao(linha).motivo == motivo


def test_coluna_grande_demais_recusa_a_linha_e_mostra_so_o_comeco():
    """O leitor de CSV do Python para em 131.072 caracteres, e isso dava erro 500."""
    recusada = rejeicao("x" * 140_000 + ";1;1")

    assert "coluna grande demais" in recusada.motivo
    assert len(recusada.conteudo) == CONTEUDO_MOSTRADO + 1
    assert recusada.conteudo.endswith("…")


def test_coluna_grande_demais_no_cabecalho_e_formato_nao_reconhecido():
    with pytest.raises(FormatoNaoReconhecido, match="grande demais") as e:
        interpretar("Parceiro;" + "x" * 140_000 + ";Pedidos\nAlfa;1;1\n")

    assert all(len(x) <= CONTEUDO_MOSTRADO + 1 for x in e.value.primeiras_linhas)


@pytest.mark.parametrize(
    ("cabecalho", "motivo"),
    [
        ("z" * 5000, "separador"),
        ("Parceiro;Cidade;" + "z" * 5000, "colunas necessárias"),
        ("Parceiro;" + "z" * 140_000 + ";Pedidos", "grande demais"),
    ],
    # O texto inteiro viraria o nome do teste, e o Windows não aceita um tão longo.
    ids=["sem separador", "sem as colunas", "coluna grande demais"],
)
def test_formato_nao_reconhecido_traz_as_tres_primeiras_linhas_cortadas(cabecalho, motivo):
    """UC03, A4 — as linhas como chegaram, seja qual for a recusa. Antes, duas delas
    devolviam só o cabeçalho, inteiro (#332)."""
    with pytest.raises(FormatoNaoReconhecido, match=motivo) as e:
        interpretar(f"{cabecalho}\n\nlinha dois\n   \nlinha, três\nlinha quatro\n")

    assert e.value.primeiras_linhas == [
        cabecalho[:CONTEUDO_MOSTRADO] + "…",
        "linha dois",
        "linha, três",
    ]


def test_o_cabecalho_sem_dados_tambem_volta_cortado():
    cabecalho = "Parceiro;Faturamento;Pedidos;" + "z" * 5000
    with pytest.raises(FormatoNaoReconhecido, match="nenhuma linha de dados") as e:
        interpretar(cabecalho)

    assert e.value.primeiras_linhas == [cabecalho[:CONTEUDO_MOSTRADO] + "…"]


@pytest.mark.parametrize("outro", ["casa azul", "CASA AZUL", "Cása Âzul", "Casa   Azul"])
def test_o_mesmo_nome_de_outro_jeito_e_parceiro_repetido(outro):
    """RN12 — antes, só os espaços das pontas eram ignorados."""
    leitura = interpretar(f"Parceiro;Faturamento;Pedidos\nCasa Azul;10;1\n{outro};20;2\n")

    assert [x.nome for x in leitura.reconhecidos] == ["Casa Azul"]
    [repetida] = leitura.rejeitados
    assert repetida.motivo == "Parceiro repetido — já aparece na linha 2."


@pytest.mark.parametrize("linha", ["y" * 5000, "Alfa;" + "9" * 5000 + "x;1"])
def test_toda_linha_longa_recusada_volta_cortada(linha):
    recusada = rejeicao(linha)

    assert len(recusada.conteudo) <= CONTEUDO_MOSTRADO + 1
    assert len(recusada.motivo) < 400
