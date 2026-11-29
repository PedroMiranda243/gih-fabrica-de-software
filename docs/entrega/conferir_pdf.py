"""Confere um PDF exportado pelo Word antes de ele ser entregue.

O documento da disciplina é acumulado, e as partes já enviadas não podem mudar. O
Word não avisa quando uma página fica em branco, quando uma figura é cortada ou
quando uma parte antiga muda de página. Este roteiro confere:

1. **as partes entregues**, contra o PDF enviado: o texto, quantas páginas cada uma
   ocupa, onde começa e **cada página como imagem** — é o que pega a figura trocada,
   que o texto não mostra;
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
import difflib
import re
import sys
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image, ImageChops, ImageDraw

ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII"]
RODAPE = re.compile(r"^Growth Intelligence Hub · Grupo 18 · .+ · \d+$")
ESCALA = 0.5
# A área útil, sem as margens e sem o rodapé, que muda a cada entrega ("Sprint 10 · 12").
TOPO, BASE, ESQUERDA, DIREITA = 0.05, 0.93, 0.06, 0.94
# Abaixo disto, a página tem pouco conteúdo e merece ser olhada.
OCUPACAO_MINIMA = 0.25
# Quanto um pixel pode mudar, de 0 a 255, entre duas exportações da mesma página. Medido
# nas 244 páginas das Partes I a VIII, do PDF da Sprint 08 para o da Sprint 10: 243 são
# idênticas e uma muda até 7, na suavização. Qualquer pixel acima disto é mudança. O
# primeiro critério era uma fração de pixels e deixava passar meia figura apagada.
TOLERANCIA = 16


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
    """Se algum pixel da área útil mudou mais do que a suavização explica."""
    a, b = util(a), util(b)
    return a.size != b.size or ImageChops.difference(a, b).getextrema()[1] > TOLERANCIA


def ocupacao(imagem: Image.Image) -> float:
    """Quanto da altura útil vai da primeira à última linha com conteúdo."""
    area = util(imagem)
    caixa = area.point(lambda v: 255 if v < 200 else 0).getbbox()
    return (caixa[3] - caixa[1]) / area.size[1] if caixa else 0.0


def comparar(novo: Pdf, entregue: Pdf) -> int:
    print("\n== as partes entregues, contra o PDF enviado")
    mudaram = 0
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
        imagens = [
            novo.inicio[parte] + i + 1 for i in pares
            if mudou(novo.imagem(novo.inicio[parte] + i), entregue.imagem(entregue.inicio[parte] + i))
        ]
        problemas = []
        if a != b:
            problemas.append("o texto muda")
        if paginas[0] != paginas[1] or comeco[0] != comeco[1]:
            problemas.append("a paginação muda")
        if imagens:
            problemas.append(f"a imagem muda nas páginas {', '.join(map(str, imagens[:12]))}"
                             + ("…" if len(imagens) > 12 else ""))
        print(f"Parte {parte}: {'DIFERE — ' + '; '.join(problemas) if problemas else 'igual'} · {onde}")
        if a != b:
            trocas = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
            for _, i1, i2, j1, j2 in trocas[:5]:
                print(f"   novo    «{a[max(0, i1 - 50):i2 + 50]}»\n   enviado «{b[max(0, j1 - 50):j2 + 50]}»")
        mudaram += bool(problemas)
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
