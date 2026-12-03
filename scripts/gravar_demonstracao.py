"""Grava as cenas do sistema para os vídeos — histórias H74, H75 e H117.

O roteiro faz os cliques de cada cena no **sistema que está no ar**, com um cursor
visível, e grava o que aparece na tela. Nada é simulado: os planos, os treinos, os
benchmarks e as respostas do assistente são calculados durante a gravação.

Cada cena vira um MP4, as fotos dos momentos que o documento mostra (em `telas/`) e uma
entrada no `tempos.json`, com:

- quando foi gravada, a versão do sistema e a duração;
- **os números daquela execução**, lidos da resposta da API. São eles que a narração usa;
- as esperas longas. A cena com espera sai em duas versões: a completa e a que encurta
  só a espera, com o aviso "tempo reduzido". O começo e o resultado são da mesma execução.

**Grava dados no sistema:** cria treinos, planos e benchmarks, e aprova uma mensagem. Faça
um backup antes, para poder repetir as cenas a partir da mesma base. Nenhuma importação é
gravada: a cena mostra só a prévia.

**O que não aparece:** a senha (a entrada é feita pela API, fora da gravação), nem a coluna
Origem da auditoria, que fica invisível na gravação porque mostra endereços da rede.

Estes tempos são os da preparação técnica. Eles não substituem o ensaio da equipe.

Uso, da raiz do repositório, com a GPU e o assistente no ar:

    GIH_DEMO_SENHA=... api/.venv/Scripts/python scripts/gravar_demonstracao.py \
        --saida <pasta fora do repositório> [--formato vertical] [--so 04,08] [--listar] \n        [--parceiro "Nome"]

As contas são `<prefixo>.gestora`, `.analista`, `.parceiro` e `.adm`. O prefixo é `demo`, e
todas usam a mesma senha. O FFmpeg precisa estar no PATH ou em `--ffmpeg`.

Na cena 06, o parceiro aberto é o de maior risco. O vídeo vertical conta a história de um
parceiro em risco, fora do Top e **no plano**, e o de maior risco pode não estar nele: com
`--parceiro`, a cena abre o parceiro escolhido, que precisa estar na primeira página da lista.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "scripts"), str(RAIZ / "api")]
from testar_na_tela import confirmar, resposta, sossegar  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WEB = "http://localhost:5173"
QUADROS_POR_SEGUNDO = 30
# Quanto dura na versão curta uma espera que passa de ESPERA_LONGA_S.
ESPERA_LONGA_S = 6.0
ESPERA_CURTA_S = 3.0


@dataclass(frozen=True)
class Formato:
    """A área da tela em pixels de CSS e a escala que a leva ao tamanho do vídeo.

    As contas são exatas. Uma escala como 4/3 arredondaria a janela, e o quadro teria de
    ser redimensionado, o que borra o texto.
    """

    largura: int
    altura: int
    escala: float

    @property
    def video(self) -> tuple[int, int]:
        return round(self.largura * self.escala), round(self.altura * self.escala)


FORMATOS = {
    "horizontal": Formato(1280, 720, 1.5),  # 1920 x 1080
    "vertical": Formato(720, 1280, 1.5),  # 1080 x 1920
}
# Nas cenas de tabela larga: em 1280, a última coluna fica cortada.
HORIZONTAL_LARGO = Formato(1536, 864, 1.25)  # também 1920 x 1080

CONTAS = {
    "GESTOR": "gestora", "ANALISTA": "analista", "PARCEIRO": "parceiro", "ADMINISTRADOR": "adm",
}

# O cursor do sistema não sai na gravação. Este segue os eventos reais do mouse, e o clique
# mostra um anel. Ele não recebe cliques nem muda o tamanho da página.
CURSOR = """
(() => {
  if (window.top !== window) return;
  const criar = () => {
    if (document.getElementById('cursor-da-gravacao')) return;
    const c = document.createElement('div');
    c.id = 'cursor-da-gravacao';
    c.setAttribute('aria-hidden', 'true');
    c.innerHTML = '<svg width="26" height="34" viewBox="0 0 26 34"><path d="M2 2v25l6.4-6 4.2 10 4.6-2-4.2-9.8H22z" fill="#141414" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg>';
    c.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;visibility:hidden;will-change:transform';
    document.documentElement.appendChild(c);
    addEventListener('mousemove', (e) => {
      c.style.visibility = 'visible';
      c.style.transform = `translate(${e.clientX - 2}px, ${e.clientY - 2}px)`;
    }, true);
    addEventListener('mousedown', (e) => {
      const anel = document.createElement('div');
      anel.setAttribute('aria-hidden', 'true');
      anel.style.cssText = `position:fixed;left:${e.clientX - 22}px;top:${e.clientY - 22}px;width:44px;height:44px;border:4px solid #ffd400;outline:2px solid #141414;border-radius:50%;z-index:2147483646;pointer-events:none`;
      document.documentElement.appendChild(anel);
      anel.animate([{ transform: 'scale(.35)', opacity: 1 }, { transform: 'scale(1)', opacity: 0 }],
        { duration: 550, easing: 'ease-out' }).onfinish = () => anel.remove();
    }, true);
  };
  if (document.documentElement) criar();
  document.addEventListener('DOMContentLoaded', criar);
})()
"""


# ------------------------------------------------------------------ a gravação
class Gravador:
    """Recebe os quadros da tela e monta o MP4, com o tempo em que cada um apareceu.

    O navegador só manda um quadro quando algo muda. Por isso, cada quadro dura até o
    seguinte, e o último, até o fim da gravação.
    """

    def __init__(self, pagina, formato: Formato, ffmpeg: str) -> None:
        self.pagina, self.formato, self.ffmpeg = pagina, formato, ffmpeg
        self.quadros: list[tuple[float, Path]] = []
        self.esperas: list[tuple[float, float]] = []
        self.pasta: Path | None = None
        self.cdp = pagina.context.new_cdp_session(pagina)
        self.cdp.on("Page.screencastFrame", self._recebeu)

    def _recebeu(self, e: dict) -> None:
        if self.pasta is not None:
            arquivo = self.pasta / f"{len(self.quadros):06d}.jpg"
            arquivo.write_bytes(base64.b64decode(e["data"]))
            self.quadros.append((e["metadata"]["timestamp"], arquivo))
        self.cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})

    def comecar(self) -> None:
        self.pasta = Path(tempfile.mkdtemp(prefix="gih-cena-"))
        self.quadros, self.esperas = [], []
        largura, altura = self.formato.video
        self.cdp.send("Page.startScreencast", {
            "format": "jpeg", "quality": 95, "maxWidth": largura, "maxHeight": altura,
            "everyNthFrame": 1,
        })

    def espera(self, inicio: float, fim: float) -> None:
        self.esperas.append((inicio, fim))

    def terminar(self) -> float:
        self.fim = time.time()
        self.cdp.send("Page.stopScreencast")
        if not self.quadros:
            raise SystemExit("A gravação não recebeu nenhum quadro.")
        return self.fim - self.quadros[0][0]

    def _duracoes(self, encurtar: bool) -> tuple[list[float], list[tuple[float, float]]]:
        """Quanto dura cada quadro e, na versão curta, quando o aviso aparece."""
        longas = [(a, b) for a, b in self.esperas if b - a > ESPERA_LONGA_S] if encurtar else []

        def no_video(t: float) -> float:
            desconto = 0.0
            for a, b in longas:
                fator = 1 - ESPERA_CURTA_S / (b - a)
                desconto += max(0.0, min(t, b) - a) * fator
            return t - desconto

        marcas = [t for t, _ in self.quadros] + [self.fim]
        duracoes = [max(no_video(b) - no_video(a), 0.001)
                    for a, b in zip(marcas, marcas[1:], strict=False)]
        inicio = no_video(marcas[0])
        return duracoes, [(no_video(a) - inicio, no_video(b) - inicio) for a, b in longas]

    def montar(self, saida: Path, aviso: Path | None = None) -> float:
        duracoes, avisos = self._duracoes(encurtar=aviso is not None)
        lista = self.pasta / "lista.txt"
        with lista.open("w", encoding="utf-8") as f:
            for (_, arquivo), dura in zip(self.quadros, duracoes, strict=True):
                f.write(f"file '{arquivo.name}'\nduration {dura:.6f}\n")
            f.write(f"file '{self.quadros[-1][1].name}'\n")

        total = sum(duracoes)
        # Os quadros chegam com a cor em faixa completa. O vídeo usa a faixa e a matriz que
        # o YouTube e o Instagram esperam: sem isso, as cores mudam.
        base = (f"fps={QUADROS_POR_SEGUNDO},scale=in_range=full:out_range=tv:"
                "out_color_matrix=bt709,format=yuv420p")
        entradas = ["-f", "concat", "-safe", "0", "-i", str(lista)]
        if avisos:
            entradas += ["-i", str(aviso)]
            quando = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in avisos)
            filtro = ["-filter_complex",
                      f"[0:v]{base}[v];[v][1:v]overlay=(W-w)/2:H-h-70:enable='{quando}',"
                      "format=yuv420p"]
        else:
            filtro = ["-vf", base]
        subprocess.run(
            [self.ffmpeg, "-y", "-loglevel", "error", *entradas, *filtro, "-t", f"{total:.3f}",
             "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-colorspace", "bt709",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
             str(saida)],
            check=True, stdin=subprocess.DEVNULL,
        )
        return total

    def limpar(self) -> None:
        shutil.rmtree(self.pasta, ignore_errors=True)
        self.pasta = None


# ------------------------------------------------------------------- os gestos
@dataclass
class Cena:
    """O que uma cena usa: a página, o cursor e os números que ela mostra."""

    pg: object
    formato: Formato
    gravador: Gravador
    prefixo: str
    senha: str
    valores: dict = field(default_factory=dict)
    telas: Path | None = None
    parceiro: str | None = None

    def __post_init__(self) -> None:
        self.x, self.y = self.formato.largura * 0.55, self.formato.altura * 0.62

    # --- antes de gravar
    def entrar(self, perfil: str, destino: str) -> None:
        """Abre a sessão pela API, fora da gravação, e espera a página ficar pronta."""
        r = self.pg.context.request.post(WEB + "/api/sessao", data={
            "login": f"{self.prefixo}.{CONTAS[perfil]}", "senha": self.senha})
        if r.status != 201:
            # Uma tentativa só: cinco erros bloqueiam a entrada desta máquina.
            raise SystemExit(f"A conta {self.prefixo}.{CONTAS[perfil]} não entrou ({r.status}).")
        self.pg.goto(WEB + destino)
        sossegar(self.pg)

    def api(self, caminho: str) -> dict:
        r = self.pg.context.request.get(WEB + caminho)
        if r.status != 200:
            raise SystemExit(f"{caminho} respondeu {r.status}.")
        return r.json()

    def gravar(self) -> None:
        self.gravador.comecar()
        self.pg.mouse.move(self.x, self.y)
        self.pausa(1.0)

    # --- durante a gravação
    def foto(self, nome: str) -> None:
        """A tela deste momento, para o documento. É a mesma execução do vídeo."""
        if self.telas is not None:
            self.telas.mkdir(parents=True, exist_ok=True)
            self.pg.screenshot(path=str(self.telas / f"{nome}.jpg"), type="jpeg", quality=88)

    def pausa(self, segundos: float) -> None:
        self.pg.wait_for_timeout(segundos * 1000)

    def rolar(self, alvo, dura: float = 1.2, folga: float = 0.22) -> None:
        """Leva o alvo para perto do alto da tela, devagar e sem tranco."""
        alvo.evaluate(
            """(el, [dura, folga]) => new Promise((pronto) => {
              const inicio = scrollY;
              const limite = document.documentElement.scrollHeight - innerHeight;
              const fim = Math.max(0, Math.min(limite,
                inicio + el.getBoundingClientRect().top - innerHeight * folga));
              if (Math.abs(fim - inicio) < 4) return pronto();
              const t0 = performance.now();
              (function passo(t) {
                const f = Math.min(1, (t - t0) / (dura * 1000));
                scrollTo({ top: inicio + (fim - inicio) * f * f * (3 - 2 * f), behavior: 'instant' });
                f < 1 ? requestAnimationFrame(passo) : pronto();
              })(t0);
            })""",
            [dura, folga],
        )
        self.pausa(0.3)

    def mover(self, alvo, dura: float = 0.8) -> None:
        # A primeira linha do alvo: o meio de um link de duas linhas cai no vão entre elas,
        # e o clique não acerta o link.
        linha = "el => { const r = el.getClientRects()[0]; return r && {x: r.x, y: r.y, width: r.width, height: r.height}; }"
        caixa = alvo.evaluate(linha)
        if caixa is None:
            raise SystemExit("O alvo do cursor não está na tela.")
        if caixa["x"] < 0 or caixa["x"] + min(caixa["width"], 120) > self.formato.largura:
            # Na tela estreita do vertical, a tabela rola para o lado, e a coluna pode estar
            # fora da vista: o cursor ia para fora da tela, e o clique se perdia.
            alvo.evaluate("el => el.scrollIntoView({block: 'nearest', inline: 'nearest', behavior: 'smooth'})")
            self.pausa(0.9)
            caixa = alvo.evaluate(linha)
        topo, base = 90, self.formato.altura - 30
        if caixa["y"] < topo or caixa["y"] + min(caixa["height"], 60) > base:
            self.rolar(alvo, folga=0.4)
            caixa = alvo.evaluate(linha)
        x = caixa["x"] + min(caixa["width"] / 2, 160)
        y = caixa["y"] + min(caixa["height"] / 2, 60)
        x0, y0, comeco = self.x, self.y, time.perf_counter()
        while True:
            f = min(1.0, (time.perf_counter() - comeco) / dura)
            s = f * f * (3 - 2 * f)
            self.pg.mouse.move(x0 + (x - x0) * s, y0 + (y - y0) * s)
            if f >= 1:
                break
            self.pausa(0.008)
        self.x, self.y = x, y
        self.pausa(0.2)

    def clicar(self, alvo, dura: float = 0.8) -> None:
        self.mover(alvo, dura)
        self.pg.mouse.down()
        self.pausa(0.09)
        self.pg.mouse.up()
        self.pausa(0.25)

    def digitar(self, alvo, texto: str, por_tecla: int = 60) -> None:
        self.clicar(alvo)
        self.pg.keyboard.press("Control+A")
        self.pg.keyboard.type(texto, delay=por_tecla)
        self.pausa(0.3)

    def preencher(self, alvo, valor: str) -> None:
        """Para datas e listas, que não são digitadas letra por letra."""
        self.mover(alvo)
        if alvo.evaluate("el => el.tagName") == "SELECT":
            alvo.select_option(valor)
        else:
            alvo.fill(valor)
        self.pausa(0.5)

    def esperar(self, enquanto: str, limite: float) -> None:
        """Espera uma frase sumir da tela e guarda o intervalo, para a versão curta."""
        inicio = time.time()
        self.pg.wait_for_function(
            "(frase) => !document.body.innerText.includes(frase)", arg=enquanto,
            timeout=limite * 1000,
        )
        sossegar(self.pg)
        # Sobra um pouco da espera no começo e no fim, para o corte ficar claro.
        self.gravador.espera(inicio + 1.0, max(inicio + 1.0, time.time() - 0.5))


CENAS: dict[str, tuple[str, Callable[[Cena], None], bool]] = {}


def cena(ident: str, nome: str, larga: bool = False):
    def registrar(funcao: Callable[[Cena], None]) -> Callable[[Cena], None]:
        CENAS[ident] = (nome, funcao, larga)
        return funcao
    return registrar


def semana_seguinte(c: Cena) -> tuple[str, str]:
    ultimo = c.api("/api/painel/recortes")["periodos"][0]
    inicio = date.fromisoformat(ultimo["data_fim"]) + timedelta(days=1)
    return inicio.isoformat(), (inicio + timedelta(days=6)).isoformat()


def relatorio_da_semana(c: Cena) -> str:
    """Um relatório fictício, perto dos valores da semana anterior de cada parceiro.

    A segunda linha usa a vírgula no milhar, como em "57,841": pode ser 57 ou 57 mil. O
    sistema não adivinha, e recusa a linha com o motivo.
    """
    maiores = c.api("/api/painel/ranking?tamanho=4")["itens"]
    saida = ["Parceiro;Faturamento;Pedidos"]
    for n, (p, fator) in enumerate(zip(maiores, (1.021, 1.034, 0.988, 1.012), strict=False)):
        valor = float(p["faturamento"]) * fator
        texto = f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))
        saida.append(f"{p['nome']};{f'{valor:,.0f}' if n == 1 else texto};"
                     f"{round(p['pedidos'] * fator)}")
    return "\n".join(saida) + "\n"


# -------------------------------------------------------------------- as cenas
@cena("01", "problema")
def problema(c: Cena) -> None:
    c.entrar("GESTOR", "/")
    c.gravar()
    c.pausa(1.5)
    ranking = c.pg.locator(".bloco--ranking")
    c.rolar(ranking, dura=3.5)
    c.pausa(1.5)
    linhas = ranking.locator("tbody tr")
    c.rolar(linhas.nth(min(14, linhas.count() - 1)), dura=5.0, folga=0.5)
    c.pausa(2.5)


@cena("04", "importacao")
def importacao(c: Cena) -> None:
    c.entrar("ANALISTA", "/importacao")
    inicio, fim = semana_seguinte(c)
    linhas = relatorio_da_semana(c)
    c.gravar()
    c.preencher(c.pg.locator("#campo-periodo_inicio"), inicio)
    c.preencher(c.pg.locator("#campo-periodo_fim"), fim)
    campo = c.pg.locator("#campo-texto")
    c.clicar(campo)
    campo.fill(linhas)
    c.pausa(1.6)
    r = resposta(c.pg, "POST", r"/api/importacoes/previa$",
                 lambda: c.clicar(c.pg.get_by_role("button", name="Ver a prévia")))
    sossegar(c.pg)
    previa = r.json()
    c.valores = {"reconhecidas": previa["total_reconhecido"],
                 "rejeitadas": [x["motivo"] for x in previa["rejeitados"]]}
    motivo = c.pg.get_by_text(previa["rejeitados"][0]["motivo"]).first
    c.rolar(c.pg.get_by_role("heading", name=re.compile("^Prévia de")))
    c.pausa(1.0)
    c.mover(motivo)
    c.pausa(1.0)
    c.foto("04-previa")
    c.pausa(3.0)


@cena("05", "painel")
def painel(c: Cena) -> None:
    c.entrar("GESTOR", "/")
    c.gravar()
    c.pausa(1.0)
    c.mover(c.pg.locator(".faixa-kpi").first, dura=1.2)
    c.pausa(3.0)
    mudou = c.pg.get_by_text("Quem entrou e quem saiu").first
    c.rolar(mudou, folga=0.35)
    if mudou.evaluate("el => !!el.closest('summary')"):
        c.clicar(mudou)
    else:
        c.mover(mudou)
    c.pausa(1.0)
    c.foto("05-indicadores")
    c.pausa(3.0)
    c.rolar(c.pg.locator(".bloco--segmentos"), dura=1.6)
    c.pausa(3.0)
    ranking = c.pg.locator(".bloco--ranking")
    c.rolar(ranking, dura=1.6)
    em_risco = ranking.locator("tbody tr", has_text="Em risco")
    if em_risco.count():
        c.mover(em_risco.first)
        c.valores["top_em_risco"] = " ".join(em_risco.first.inner_text().split())
    c.pausa(1.0)
    c.foto("05-ranking")
    c.pausa(3.0)


@cena("06", "parceiro-em-risco", larga=True)
def parceiro_em_risco(c: Cena) -> None:
    c.entrar("GESTOR", "/parceiros")
    c.gravar()
    c.preencher(c.pg.locator("#filtro-segmento"), "EM_RISCO")
    sossegar(c.pg)
    c.pausa(0.8)
    c.clicar(c.pg.get_by_role("button", name=re.compile("^Risco de queda")).first)
    sossegar(c.pg)
    c.pausa(0.8)
    c.foto("06-lista")
    c.pausa(0.7)
    links = c.pg.get_by_role("region", name="Tabela: Parceiros").locator("tbody a")
    if c.parceiro:
        alvo = links.filter(has_text=re.compile(rf"^\s*{re.escape(c.parceiro)}\s*$"))
        if not alvo.count():
            raise SystemExit(f"{c.parceiro} não está na primeira página dos parceiros em risco.")
        c.mover(alvo)
        c.pausa(1.2)
    else:
        alvo = links.first
    c.valores["parceiro"] = alvo.inner_text()
    c.clicar(alvo)
    c.pg.wait_for_url(re.compile(r"/parceiros/\d+"))
    sossegar(c.pg)
    ident = int(c.pg.url.rsplit("/", 1)[1])
    c.valores["previsao"] = c.api(f"/api/parceiros/{ident}/previsao")
    c.pausa(2.5)
    previsao = c.pg.locator("#titulo-previsao")
    c.rolar(previsao, dura=1.6, folga=0.55)
    c.mover(previsao)
    c.pausa(1.0)
    c.foto("06-previsao")
    c.pausa(3.0)


@cena("07", "modelo")
def modelo(c: Cena) -> None:
    c.entrar("GESTOR", "/modelo")
    c.gravar()
    c.pausa(1.0)
    c.clicar(c.pg.get_by_role("button", name="Treinar agora"))
    c.pausa(1.5)
    botao = c.pg.locator(".confirmacao").get_by_role("button", name="Treinar", exact=True)
    c.mover(botao)
    r = confirmar(c.pg, "Treinar", ("POST", r"/api/modelo/treinos$"))
    treino = r.json()["id"]
    c.esperar("Treinando", 900)
    c.pausa(2.5)
    c.rolar(c.pg.locator("#t-erro"), dura=1.6, folga=0.18)
    c.pausa(1.0)
    c.foto("07-modelo")
    c.pausa(4.0)
    c.valores["treino"] = c.api(f"/api/modelo/treinos/{treino}")


def _calcular(c: Cena, orcamento: str, maximo: str, cauda: str) -> dict:
    c.digitar(c.pg.locator("#campo-orcamento"), orcamento)
    c.digitar(c.pg.locator("#campo-maximo_acoes"), maximo)
    c.digitar(c.pg.locator("#campo-cota_cauda_longa"), cauda)
    c.clicar(c.pg.get_by_role("button", name="Calcular plano").first)
    c.pausa(0.8)
    botao = c.pg.locator(".confirmacao").get_by_role("button", name="Calcular plano", exact=True)
    c.mover(botao)
    r = confirmar(c.pg, "Calcular plano", ("POST", r"/api/otimizacoes$"))
    c.esperar("Calculando", 300)
    plano = c.api(f"/api/otimizacoes/{r.json()['id']}")
    plano.pop("itens", None)
    return plano


@cena("08", "campanha")
def campanha(c: Cena) -> None:
    c.entrar("GESTOR", "/campanha")
    c.gravar()
    c.valores["plano"] = _calcular(c, "12.000,00", "45", "30")
    c.rolar(c.pg.locator("#t-plano"), dura=1.6, folga=0.18)
    c.pausa(1.0)
    c.foto("08-plano")
    c.pausa(5.0)


@cena("08b", "campanha-inviavel")
def campanha_inviavel(c: Cena) -> None:
    c.entrar("GESTOR", "/campanha")
    c.gravar()
    c.valores["plano"] = _calcular(c, "900,00", "45", "30")
    c.rolar(c.pg.locator("#t-plano"), dura=1.4, folga=0.18)
    c.pausa(1.0)
    c.foto("08b-sem-solucao")
    c.pausa(5.0)


@cena("09", "comparacao")
def comparacao(c: Cena) -> None:
    c.entrar("GESTOR", "/execucoes?resultado=VIAVEL")
    marcas = c.pg.locator("input.marca-comparar:visible")
    # O mais novo e outro com um limite de ações diferente: dois pedidos parecidos dão
    # planos quase iguais, e a comparação não mostra quase nada.
    planos = c.api(f"/api/otimizacoes?resultado=VIAVEL&tamanho={max(marcas.count(), 1)}")["itens"]
    limite = planos[0]["parametros"]["maximo_acoes"] if planos else None
    outro = next((n for n, p in enumerate(planos)
                  if p["parametros"]["maximo_acoes"] != limite), None)
    if outro is None:
        raise SystemExit("A comparação precisa de dois planos com limites de ações diferentes.")
    c.valores["comparados"] = [planos[0]["id"], planos[outro]["id"]]
    c.gravar()
    c.clicar(marcas.nth(0))
    c.clicar(marcas.nth(outro))
    c.pausa(0.5)
    c.clicar(c.pg.get_by_role("button", name="Comparar os dois"))
    c.pg.wait_for_url("**/execucoes/comparar**")
    sossegar(c.pg)
    c.pausa(3.5)
    c.rolar(c.pg.locator("#t-saiu"), dura=1.6, folga=0.18)
    c.pausa(1.0)
    c.foto("09-comparacao")
    c.pausa(2.5)
    c.rolar(c.pg.locator("#t-parceiros"), dura=1.6, folga=0.18)
    c.pausa(3.0)


@cena("10", "benchmark")
def benchmark(c: Cena) -> None:
    c.entrar("GESTOR", "/benchmark")
    c.gravar()
    c.digitar(c.pg.get_by_label("Parceiros", exact=True), "2000")
    r = resposta(c.pg, "POST", r"/api/benchmarks$",
                 lambda: c.clicar(c.pg.get_by_role("button", name="Rodar benchmark")))
    c.esperar("Benchmark em andamento", 1800)
    c.valores["benchmark"] = c.api(f"/api/benchmarks/{r.json()['id']}")
    c.rolar(c.pg.locator("#t-resultado"), dura=1.6, folga=0.18)
    c.pausa(1.0)
    c.foto("10-resultado")
    c.pausa(7.0)
    grafico = c.pg.locator("section", has=c.pg.locator("#t-resultado")).locator("svg[role=img]")
    if grafico.count():
        c.rolar(grafico.last, dura=1.8, folga=0.25)
        c.pausa(1.0)
        c.foto("10-escalabilidade")
        c.pausa(5.0)


@cena("11", "mensagens")
def mensagens(c: Cena) -> None:
    c.entrar("GESTOR", "/aprovacao")
    cartao = c.pg.locator("ol.lista-mensagens > li").first
    dados = cartao.locator("summary")
    c.gravar()
    c.pausa(1.0)
    if dados.count():
        c.clicar(dados.first)
        c.pausa(3.0)
        # Fechados, o campo, o aviso e os botões cabem juntos na tela.
        c.clicar(dados.first)
    c.rolar(cartao, folga=0.14)
    c.clicar(cartao.get_by_role("button", name="Editar", exact=True))
    c.rolar(cartao, folga=0.14)
    caixa = cartao.locator("textarea")
    original = caixa.input_value()
    valor = re.search(r"R\$\s?[\d.]+,\d\d", original)
    c.clicar(caixa)
    c.pausa(0.8)
    # Um valor que não está nos dados do parceiro: o sistema precisa avisar.
    caixa.fill(original.replace(valor.group(0), "R$ 999,99", 1) if valor
               else f"{original} Um bônus de R$ 999,99 para você.")
    c.pausa(1.5)
    r = resposta(c.pg, "POST", r"/edicao$",
                 lambda: c.clicar(cartao.get_by_role("button", name="Salvar o texto")))
    sossegar(c.pg)
    c.valores["fora_dos_dados"] = r.json()["numeros_fora_dos_fatos"]
    c.rolar(cartao, folga=0.14)
    c.mover(cartao.get_by_text("R$ 999,99").last)
    c.pausa(0.8)
    c.foto("11-aviso")
    c.pausa(3.7)
    c.clicar(cartao.get_by_role("button", name="Editar", exact=True))
    c.rolar(cartao, folga=0.14)
    c.clicar(caixa)
    caixa.fill(original)
    c.pausa(1.2)
    r = resposta(c.pg, "POST", r"/edicao$",
                 lambda: c.clicar(cartao.get_by_role("button", name="Salvar o texto")))
    sossegar(c.pg)
    c.valores["depois_de_corrigir"] = r.json()["numeros_fora_dos_fatos"]
    c.rolar(cartao, folga=0.14)
    c.pausa(1.5)
    r = resposta(c.pg, "POST", r"/aprovacao$",
                 lambda: c.clicar(cartao.get_by_role("button", name="Aprovar", exact=True)))
    sossegar(c.pg)
    c.valores["aprovada"] = r.json()["estado"]
    c.rolar(c.pg.locator("#t-fila"), folga=0.35)
    c.pausa(0.8)
    c.foto("11-aprovada")
    c.pausa(3.2)


@cena("12", "assistente")
def assistente(c: Cena) -> None:
    c.entrar("GESTOR", "/assistente")
    c.gravar()
    c.valores["respostas"] = []
    for pergunta in ("Qual foi o faturamento total da rede na última semana?",
                     "Qual vai ser a cotação do dólar amanhã?"):
        c.digitar(c.pg.locator("#campo-pergunta"), pergunta, por_tecla=35)
        inicio = time.time()
        r = resposta(c.pg, "POST", r"/api/assistente/perguntas$",
                     lambda: c.clicar(c.pg.get_by_role("button", name="Perguntar")), 240000)
        sossegar(c.pg, 240000)
        c.gravador.espera(inicio + 1.5, max(inicio + 1.5, time.time() - 0.5))
        corpo = r.json()
        c.valores["respostas"].append(
            {"pergunta": pergunta, "situacao": corpo["situacao"], "texto": corpo["texto"]})
        c.rolar(c.pg.locator("#titulo-respostas"), folga=0.2)
        c.pausa(1.0)
        c.foto("12-resposta" if corpo["situacao"] == "RESPONDIDA" else "12-recusa")
        c.pausa(4.0)
        c.rolar(c.pg.locator("#campo-pergunta"), folga=0.35)


@cena("13", "portal-do-parceiro")
def portal(c: Cena) -> None:
    c.entrar("PARCEIRO", "/meu-desempenho")
    c.gravar()
    c.pausa(2.0)
    c.rolar(c.pg.locator("#titulo-meu-faturamento"), dura=1.6)
    c.pausa(1.0)
    c.foto("13-portal")
    c.pausa(3.0)


@cena("13b", "auditoria", larga=True)
def auditoria(c: Cena) -> None:
    c.entrar("ADMINISTRADOR", "/auditoria")
    autor = c.pg.locator("#t-autor")
    nome = f"({c.prefixo}.gestora"
    opcao = autor.locator("option", has_text=nome).first
    # A origem mostra endereços da rede: o conteúdo dela some, e as linhas da tabela ficam.
    c.pg.add_style_tag(content=(
        "table th:nth-child(5) { color: transparent !important; }"
        "table td:nth-child(5) * { visibility: hidden !important; }"))
    c.gravar()
    c.pausa(1.0)
    c.preencher(autor, opcao.get_attribute("value"))
    sossegar(c.pg)
    c.pausa(1.5)
    c.rolar(c.pg.get_by_role("table").first, dura=1.4)
    c.pausa(1.0)
    c.foto("13b-auditoria")
    c.pausa(3.0)


# ------------------------------------------------------------------- a execução
def preparar_janela(nav, formato: Formato):
    """Uma janela cuja área de dentro tem exatamente o tamanho do formato."""
    contexto = nav.new_context(no_viewport=True, locale="pt-BR", color_scheme="light")
    contexto.add_init_script(CURSOR)
    pagina = contexto.new_page()
    cdp = contexto.new_cdp_session(pagina)
    janela = cdp.send("Browser.getWindowForTarget")["windowId"]
    pedido = [formato.largura, formato.altura]
    for _ in range(8):
        dentro = pagina.evaluate("[innerWidth, innerHeight]")
        if dentro == pedido:
            return pagina
        atual = cdp.send("Browser.getWindowBounds", {"windowId": janela})["bounds"]
        cdp.send("Browser.setWindowBounds", {"windowId": janela, "bounds": {
            "width": atual["width"] + pedido[0] - dentro[0],
            "height": atual["height"] + pedido[1] - dentro[1]}})
        pagina.wait_for_timeout(300)
    raise SystemExit(f"A janela ficou com {dentro}, e o formato pede {pedido}.")


def desenhar_aviso(nav, escala: float, destino: Path) -> None:
    """O aviso da espera encurtada, com a fonte e as cores do projeto."""
    fonte = next((RAIZ / "web" / "node_modules" / "@fontsource-variable").glob(
        "atkinson-hyperlegible-next/files/*-latin-wght-normal.woff2"))
    dados = base64.b64encode(fonte.read_bytes()).decode()
    contexto = nav.new_context(viewport={"width": 600, "height": 120}, device_scale_factor=escala)
    pagina = contexto.new_page()
    pagina.set_content(
        "<style>@font-face{font-family:A;font-weight:200 800;src:url(data:font/woff2;base64,"
        f"{dados})}}body{{margin:0;background:transparent}}#a{{display:inline-block;"
        "padding:12px 22px;background:#ffd400;color:#1a1500;border:2px solid #141414;"
        "border-radius:6px;font:700 24px A,sans-serif}</style><div id=a>Tempo reduzido</div>")
    pagina.evaluate("document.fonts.ready")
    pagina.locator("#a").screenshot(path=str(destino), omit_background=True)
    contexto.close()


def principal() -> int:
    p = argparse.ArgumentParser(description="Grava as cenas do sistema para os vídeos.")
    p.add_argument("--saida", help="pasta dos vídeos, fora do repositório")
    p.add_argument("--formato", choices=sorted(FORMATOS), default="horizontal")
    p.add_argument("--so", default="", help="cenas separadas por vírgula (ex.: 04,08)")
    p.add_argument("--prefixo", default="demo", help="o começo do login das contas")
    p.add_argument("--ffmpeg", default=shutil.which("ffmpeg"), help="o executável do FFmpeg")
    p.add_argument("--listar", action="store_true", help="mostra as cenas e termina")
    p.add_argument("--parceiro", help="na cena 06, o parceiro a abrir, em vez do de maior risco")
    args = p.parse_args()

    if args.listar:
        for ident, (nome, *_) in CENAS.items():
            print(f"{ident:<4} {nome}")
        return 0
    senha = os.environ.get("GIH_DEMO_SENHA")
    if not senha or not args.saida or not args.ffmpeg:
        raise SystemExit("Informe GIH_DEMO_SENHA, --saida e o FFmpeg (no PATH ou em --ffmpeg).")
    saida = Path(args.saida).resolve()
    if saida.is_relative_to(RAIZ):
        raise SystemExit("Os vídeos ficam fora do repositório. Escolha outra pasta.")
    escolhidas = [x.strip() for x in args.so.split(",") if x.strip()] or list(CENAS)
    desconhecidas = [x for x in escolhidas if x not in CENAS]
    if desconhecidas:
        raise SystemExit(f"Não existe: {', '.join(desconhecidas)}. Veja com --listar.")

    from playwright.sync_api import sync_playwright

    pasta = saida / args.formato
    pasta.mkdir(parents=True, exist_ok=True)
    registro = pasta / "tempos.json"
    tempos = json.loads(registro.read_text("utf-8")) if registro.exists() else {}

    with sync_playwright() as pw:
        for ident in escolhidas:
            nome, funcao, larga = CENAS[ident]
            formato = FORMATOS[args.formato]
            if larga and args.formato == "horizontal":
                formato = HORIZONTAL_LARGO
            # O fator de escala é o do navegador. Com o que o Playwright emula, os quadros
            # sairiam no tamanho do CSS, e o texto ficaria borrado ao ser ampliado.
            nav = pw.chromium.launch(channel="msedge", args=[
                "--hide-scrollbars", f"--force-device-scale-factor={formato.escala}",
                f"--window-size={formato.largura},{formato.altura}"])
            pagina = preparar_janela(nav, formato)
            erros: list[str] = []
            pagina.on("pageerror", lambda e, erros=erros: erros.append(str(e)))
            c = Cena(pagina, formato, Gravador(pagina, formato, args.ffmpeg), args.prefixo, senha,
                     telas=pasta / "telas", parceiro=args.parceiro)
            arquivo = pasta / f"{ident}-{nome}"
            quando = datetime.now().isoformat(timespec="seconds")
            try:
                funcao(c)
            except Exception:
                # Mostra como a tela estava, e não só em que linha a cena parou.
                pagina.screenshot(path=str(pasta / f"ERRO-{ident}.png"))
                print(f"{ident}: parou. A tela está em ERRO-{ident}.png.", file=sys.stderr)
                raise
            dura = c.gravador.terminar()
            pagina.screenshot(path=str(arquivo.with_suffix(".png")))
            c.gravador.montar(arquivo.with_suffix(".mp4"))
            longas = [b - a for a, b in c.gravador.esperas if b - a > ESPERA_LONGA_S]
            curta = None
            if longas:
                aviso = c.gravador.pasta / "aviso.png"
                with pw.chromium.launch(channel="msedge") as outro:
                    desenhar_aviso(outro, formato.escala, aviso)
                curta = round(c.gravador.montar(pasta / f"{arquivo.name}-curta.mp4", aviso), 1)
            c.gravador.limpar()
            c.pg.context.request.delete(WEB + "/api/sessao")
            versao = pagina.context.request.get(WEB + "/api/health").json()["versao"]
            nav.close()

            tempos[ident] = {
                "cena": nome, "gravada_em": quando, "versao": versao, "duracao_s": round(dura, 1),
                "duracao_curta_s": curta, "esperas_s": [round(x, 1) for x in longas],
                "quadros": len(c.gravador.quadros), "valores": c.valores,
            }
            registro.write_text(
                json.dumps(tempos, ensure_ascii=False, indent=2) + "\n", "utf-8")
            print(f"{ident:<4} {nome:<20} {dura:6.1f} s"
                  + (f", {curta:.1f} s na versão curta" if curta else "")
                  + (f"  ERROS NA PÁGINA: {erros}" if erros else ""))
    print(f"\nOs vídeos e o registro estão em {pasta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
