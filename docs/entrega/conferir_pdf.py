"""Confere um PDF exportado pelo Word antes de ele ser entregue.

O documento da disciplina é acumulado, e as partes já enviadas não podem mudar. O
Word não avisa quando uma página fica em branco, quando uma figura é cortada ou
quando uma parte antiga muda de página. Este roteiro confere:

1. **as partes entregues**, contra o PDF enviado: o texto, quantas páginas cada uma
   ocupa, onde começa e **tudo o que há em cada página**: cada letra, com a fonte, o
   tamanho e a cor, cada linha, cada fundo e cada figura, no mesmo lugar. É o que pega a
   figura trocada, que o texto não mostra. A imagem da página só conta quantas o Word
   redesenhou;
2. **as páginas quase vazias**, pela altura que o conteúdo ocupa;
3. **as miniaturas** das partes pedidas, para uma pessoa olhar página por página.

Uso, num ambiente só para isto, com `pypdfium2` (BSD-3 e Apache-2.0) e `Pillow`
(MIT-CMU). Nenhum dos dois entra nas dependências do projeto:

    python -m venv <ambiente>
    <ambiente>/Scripts/python -m pip install pypdfium2 Pillow
    <ambiente>/Scripts/python docs/entrega/conferir_pdf.py <novo.pdf> \
        --entregue <enviado.pdf> --saida <pasta> --miniaturas XI

Sem `--entregue`, confere só as páginas e as miniaturas, como nos manuais. Sai com
1 se uma parte entregue mudou; as páginas quase vazias são um aviso, porque o fim de
uma seção às vezes é curto.
"""
from __future__ import annotations

import argparse
import ctypes
import difflib
import re
import sys
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII"]
RODAPE = re.compile(r"^Growth Intelligence Hub · Grupo 18 · .+ · \d+$")
ESCALA = 0.5
# A área útil, sem as margens e sem o rodapé, que muda a cada entrega ("Sprint 10 · 12").
TOPO, BASE, ESQUERDA, DIREITA = 0.05, 0.93, 0.06, 0.94
# Abaixo disto, a página tem pouco conteúdo e merece ser olhada.
OCUPACAO_MINIMA = 0.25
# Quanto um pixel pode mudar, de 0 a 255, sem que a página conte como redesenhada, ou a
# figura com outra resolução, como outra figura. Medido nas 244 páginas das Partes I a
# VIII, do PDF da Sprint 08 para o da Sprint 10: 243 são idênticas e uma muda até 7.
TOLERANCIA = 16
# Uma atualização do Word desenha as mesmas páginas com diferenças que não aparecem. De um
# PDF da Sprint 10 para outro da 11, com o Word atualizado no meio, a imagem mudou em 264
# das 304 páginas. Nada mudou no conteúdo, e o que mais se moveu andou 0,03 ponto (0,01 mm).
# Aceitar mais diferença na imagem esconderia erros de verdade: a linha branca de um
# cabeçalho, redesenhada, muda tanto quanto uma borda apagada. E a imagem reduzida não
# mostra uma figura que andou meio ponto. Por isso, em toda página, vale o conteúdo dela.
# Este é o maior deslocamento aceito, em pontos (0,09 mm).
DESLOCAMENTO_MAXIMO = 0.25
# O rodapé fica abaixo desta altura, em pontos, e muda a cada entrega ("Sprint 10 · 12").
ALTURA_DO_RODAPE = 50


class Pdf:
    def __init__(self, caminho: str) -> None:
        self.caminho = caminho
        self.documento = pdfium.PdfDocument(caminho)
        self.texto = [
            [linha for linha in pagina.get_textpage().get_text_range().splitlines()
             if not RODAPE.match(linha.strip())]
            for pagina in self.documento
        ]
        self.inicio = self._inicio_das_partes()
        self.partes = [r for r in ROMANOS if r in self.inicio]

    def __len__(self) -> int:
        return len(self.texto)

    def _inicio_das_partes(self) -> dict[str, int]:
        """A página em que cada parte começa: o título no corpo, e não a linha do sumário."""
        inicio: dict[str, int] = {}
        vistos = 0
        for n, linhas in enumerate(self.texto):
            for linha in (x.strip() for x in linhas):
                # A Parte I não repete o título no corpo: vale o segundo "1. Identificação da equipe".
                if linha == "1. Identificação da equipe":
                    vistos += 1
                    if vistos == 2:
                        inicio.setdefault("I", n)
                m = re.match(r"Parte ([IVX]+) — Sprint", linha)
                if m and m.group(1) in ROMANOS:
                    inicio[m.group(1)] = n
        return inicio

    def fim(self, parte: str) -> int:
        """A página seguinte à última da parte."""
        k = self.partes.index(parte)
        return self.inicio[self.partes[k + 1]] if k + 1 < len(self.partes) else len(self)

    def texto_da_parte(self, parte: str) -> str:
        """O texto da parte, sem espaços nem marcadores, que o Word separa de jeitos diferentes."""
        k = self.partes.index(parte)
        seguinte = self.partes[k + 1] if k + 1 < len(self.partes) else None
        junto = "\n".join("\n".join(p) for p in self.texto[self.inicio[parte]:self.fim(parte) + 1])
        a = junto.find("1. Identificação da equipe" if parte == "I" else f"Parte {parte} — Sprint")
        b = junto.find(f"Parte {seguinte} — Sprint") if seguinte else len(junto)
        return re.sub(r"\s+", "", junto[a:b]).replace("●", "").replace("￾", "-").replace("­", "-")

    def imagem(self, n: int) -> Image.Image:
        return self.documento[n].render(scale=ESCALA).to_pil().convert("L")


def util(imagem: Image.Image) -> Image.Image:
    w, h = imagem.size
    return imagem.crop((int(w * ESQUERDA), int(h * TOPO), int(w * DIREITA), int(h * BASE)))


def mudou(a: Image.Image, b: Image.Image) -> bool:
    """Se a página foi redesenhada: algum pixel mudou mais do que a suavização explica."""
    a, b = util(a), util(b)
    return a.size != b.size or ImageChops.difference(a, b).getextrema()[1] > TOLERANCIA


def limites(objeto: pdfium.PdfObject) -> tuple[float, ...]:
    v = [ctypes.c_float() for _ in range(4)]
    pdfium_c.FPDFPageObj_GetBounds(objeto.raw, *(ctypes.byref(x) for x in v))
    return tuple(x.value for x in v)


def cor(ler, *de) -> tuple[int, ...] | None:
    v = [ctypes.c_uint() for _ in range(4)]
    return tuple(x.value for x in v) if ler(*de, *(ctypes.byref(x) for x in v)) else None


def letras(pagina: pdfium.PdfPage) -> list[tuple]:
    """Cada letra acima do rodapé: o que ela é, com a fonte, o tamanho e a cor, e onde está."""
    texto = pagina.get_textpage()
    nome = ctypes.create_string_buffer(256)
    caixa = [ctypes.c_double() for _ in range(4)]
    achadas = []
    for k in range(texto.count_chars()):
        letra = pdfium_c.FPDFText_GetUnicode(texto, k)
        if letra in (0, 9, 10, 13, 32, 0xA0):
            continue
        pdfium_c.FPDFText_GetCharBox(texto, k, *(ctypes.byref(x) for x in caixa))
        onde = tuple(x.value for x in caixa)
        if onde[2] < ALTURA_DO_RODAPE:
            continue
        nome.value = b""
        pdfium_c.FPDFText_GetFontInfo(texto, k, nome, len(nome), None)
        # O começo do nome ("ABCDEF+") é sorteado a cada exportação.
        fonte = nome.value.rsplit(b"+", 1)[-1]
        tamanho = round(pdfium_c.FPDFText_GetFontSize(texto, k), 2)
        achadas.append(((letra, fonte, tamanho, cor(pdfium_c.FPDFText_GetFillColor, texto, k)), onde))
    return achadas


def tracos(objetos: list[pdfium.PdfObject]) -> list[tuple]:
    """Cada linha, borda ou fundo: as cores, a espessura e a forma, e onde está."""
    achados = []
    for objeto in objetos:
        if objeto.type != pdfium_c.FPDF_PAGEOBJ_PATH:
            continue
        preenche, contorna, espessura = ctypes.c_int(), ctypes.c_int(), ctypes.c_float()
        pdfium_c.FPDFPath_GetDrawMode(objeto.raw, ctypes.byref(preenche), ctypes.byref(contorna))
        pdfium_c.FPDFPageObj_GetStrokeWidth(objeto.raw, ctypes.byref(espessura))
        achados.append((
            (preenche.value, cor(pdfium_c.FPDFPageObj_GetFillColor, objeto.raw) if preenche.value else None,
             contorna.value, cor(pdfium_c.FPDFPageObj_GetStrokeColor, objeto.raw) if contorna.value else None,
             round(espessura.value, 2) if contorna.value else 0,
             pdfium_c.FPDFPath_CountSegments(objeto.raw)),
            limites(objeto),
        ))
    return achados


def mesma_figura(a: pdfium.PdfObject, b: pdfium.PdfObject) -> bool:
    """Se a figura é a mesma, ainda que com outra resolução.

    O Word guarda cada imagem uma vez só, no maior tamanho em que ela aparece. Quando
    uma parte nova usa maior uma figura antiga, a antiga também pode ganhar resolução.

    As duas são postas no mesmo tamanho, como na página: o lugar que elas ocupam é
    conferido à parte. Não vale comparar a proporção dos pontos, porque o Word arredonda a
    altura. Num diagrama baixo, só isso já a muda em 0,5%.
    """
    x, y = (o.get_bitmap(render=False).to_pil().convert("RGB") for o in (a, b))
    if x.size == y.size:
        return x.tobytes() == y.tobytes()
    menor = min(x.size, y.size)
    x, y = (i.resize(menor, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)) for i in (x, y))
    return max(v for _, v in ImageChops.difference(x, y).getextrema()) <= TOLERANCIA


def por_dentro(a: pdfium.PdfPage, b: pdfium.PdfPage) -> tuple[str | None, float]:
    """O que muda no conteúdo de duas páginas, ou `None`, e o maior deslocamento, em pontos."""
    objetos = [list(p.get_objects(max_depth=8)) for p in (a, b)]
    figuras = [[o for o in lista if o.type == pdfium_c.FPDF_PAGEOBJ_IMAGE] for lista in objetos]
    # O tipo, na ordem: um objeto a mais, como um fundo branco por cima do texto, também aparece.
    outros = [[o.type for o in lista if o.type not in (pdfium_c.FPDF_PAGEOBJ_TEXT, pdfium_c.FPDF_PAGEOBJ_FORM)]
              for lista in objetos]
    if outros[0] != outros[1]:
        return f"{len(outros[0])} linhas, fundos e figuras (enviado: {len(outros[1])}), ou em outra ordem", 0.0
    if not all(mesma_figura(x, y) for x, y in zip(*figuras)):
        return "uma figura mudou", 0.0
    maior = 0.0
    partes = [
        ("uma letra, a fonte, o tamanho ou a cor", letras(a), letras(b)),
        ("uma linha ou um fundo", tracos(objetos[0]), tracos(objetos[1])),
        ("uma figura", *([((), limites(o)) for o in lista] for lista in figuras)),
    ]
    for nome, do_novo, do_enviado in partes:
        if [x[0] for x in do_novo] != [x[0] for x in do_enviado]:
            return f"{nome} mudou", maior
        for (_, x), (_, y) in zip(do_novo, do_enviado):
            maior = max(maior, *(abs(p - q) for p, q in zip(x, y)))
    if maior > DESLOCAMENTO_MAXIMO:
        return f"algo se moveu {maior:.2f} ponto(s)", maior
    return None, maior


def ocupacao(imagem: Image.Image) -> float:
    """Quanto da altura útil vai da primeira à última linha com conteúdo."""
    area = util(imagem)
    caixa = area.point(lambda v: 255 if v < 200 else 0).getbbox()
    return (caixa[3] - caixa[1]) / area.size[1] if caixa else 0.0


def comparar(novo: Pdf, entregue: Pdf) -> int:
    print("\n== as partes entregues, contra o PDF enviado")
    mudaram = redesenhadas = 0
    maior = 0.0
    for parte in entregue.partes:
        if parte not in novo.partes:
            print(f"Parte {parte}: NÃO ESTÁ no PDF novo")
            mudaram += 1
            continue
        a, b = novo.texto_da_parte(parte), entregue.texto_da_parte(parte)
        paginas = novo.fim(parte) - novo.inicio[parte], entregue.fim(parte) - entregue.inicio[parte]
        comeco = novo.inicio[parte] + 1, entregue.inicio[parte] + 1
        onde = (f"{paginas[0]} páginas (enviado: {paginas[1]}), "
                f"começa na {comeco[0]} (enviado: {comeco[1]})")
        # A última página do PDF enviado divide a folha com o fim do documento, e não com a parte nova.
        pares = range(min(paginas))
        paginas_mudadas = []
        for i in pares:
            p, q = novo.inicio[parte] + i, entregue.inicio[parte] + i
            motivo, andou = por_dentro(novo.documento[p], entregue.documento[q])
            if motivo:
                paginas_mudadas.append(f"{p + 1} ({motivo})")
            else:
                redesenhadas += mudou(novo.imagem(p), entregue.imagem(q))
                maior = max(maior, andou)
        problemas = []
        if a != b:
            problemas.append("o texto muda")
        if paginas[0] != paginas[1] or comeco[0] != comeco[1]:
            problemas.append("a paginação muda")
        if paginas_mudadas:
            problemas.append(f"mudam as páginas {', '.join(paginas_mudadas[:12])}"
                             + ("…" if len(paginas_mudadas) > 12 else ""))
        print(f"Parte {parte}: {'DIFERE — ' + '; '.join(problemas) if problemas else 'igual'} · {onde}")
        if a != b:
            trocas = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
            for _, i1, i2, j1, j2 in trocas[:5]:
                print(f"   novo    «{a[max(0, i1 - 50):i2 + 50]}»\n   enviado «{b[max(0, j1 - 50):j2 + 50]}»")
        mudaram += bool(problemas)
    if redesenhadas:
        print(f"{redesenhadas} página(s) com outro desenho e o mesmo conteúdo: "
              f"o que mais se moveu andou {maior:.3f} ponto ({maior * 25.4 / 72:.3f} mm).")
    return mudaram


def miniaturas(novo: Pdf, partes: list[str], saida: Path) -> None:
    """Folhas de 5 × 4 páginas, com o número de cada uma, para uma pessoa olhar."""
    saida.mkdir(parents=True, exist_ok=True)
    for parte in partes:
        paginas = range(len(novo)) if parte == "tudo" else range(novo.inicio[parte], novo.fim(parte))
        for k in range(0, len(paginas), 20):
            grupo = [(n + 1, novo.imagem(n)) for n in paginas[k:k + 20]]
            largura = 260
            altura = int(largura * grupo[0][1].size[1] / grupo[0][1].size[0])
            folha = Image.new("L", (5 * (largura + 10) + 10, 4 * (altura + 30) + 10), 255)
            desenho = ImageDraw.Draw(folha)
            for i, (numero, imagem) in enumerate(grupo):
                x, y = 10 + (i % 5) * (largura + 10), 10 + (i // 5) * (altura + 30)
                folha.paste(imagem.resize((largura, altura)), (x, y + 20))
                desenho.rectangle((x, y + 20, x + largura - 1, y + 19 + altura), outline=120)
                desenho.text((x, y + 4), f"p. {numero}", fill=0)
            nome = saida / f"miniaturas-{parte.lower()}-{k // 20 + 1}.jpg"
            folha.save(nome, quality=80)
            print(f"  {nome.name}: páginas {grupo[0][0]} a {grupo[-1][0]}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Confere um PDF exportado pelo Word.")
    ap.add_argument("novo", help="o PDF exportado")
    ap.add_argument("--entregue", help="o PDF já enviado, para comparar as partes")
    ap.add_argument("--saida", type=Path, default=Path("conferencia"), help="a pasta das miniaturas")
    ap.add_argument("--miniaturas", nargs="*", default=[], metavar="PARTE",
                    help="as partes com miniaturas, como XI; ou 'tudo'")
    args = ap.parse_args()

    novo = Pdf(args.novo)
    print(f"{Path(args.novo).name}: {len(novo)} páginas")
    if novo.partes:
        print("  " + " · ".join(f"{r}: {novo.inicio[r] + 1}" for r in novo.partes))

    mudaram = 0
    if args.entregue:
        entregue = Pdf(args.entregue)
        print(f"{Path(args.entregue).name}: {len(entregue)} páginas")
        mudaram = comparar(novo, entregue)

    print(f"\n== páginas com menos de {OCUPACAO_MINIMA:.0%} da altura ocupada")
    poucas = [(n + 1, o) for n in range(len(novo)) if (o := ocupacao(novo.imagem(n))) < OCUPACAO_MINIMA]
    for n, o in poucas:
        parte = max((r for r in novo.partes if novo.inicio[r] < n), key=lambda r: novo.inicio[r], default="")
        print(f"  página {n}{f' (Parte {parte})' if parte else ''}: {'em branco' if o == 0 else f'{o:.0%}'}")
    if not poucas:
        print("  nenhuma")

    if args.miniaturas:
        print("\n== miniaturas")
        miniaturas(novo, args.miniaturas, args.saida)

    print(f"\nResultado: {'NENHUMA parte entregue mudou' if not mudaram else f'{mudaram} parte(s) entregue(s) MUDARAM'}"
          if args.entregue else "\nResultado: conferido, sem PDF enviado para comparar")
    return 1 if mudaram else 0


if __name__ == "__main__":
    sys.exit(main())
