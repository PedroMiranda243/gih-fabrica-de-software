/**
 * Markdown da documentação para blocos do Word, com o estilo das entregas.
 *
 * A documentação técnica final (H73) é **a documentação viva, e não uma cópia
 * dela**: o que está em `docs/07`, `docs/08`, `docs/10` e `docs/medicoes/` entra
 * no documento como está no repositório. Uma cópia escrita à parte divergiria na
 * primeira correção — o mesmo defeito que as figuras da Parte II já tiveram.
 *
 * O que o Markdown da equipe usa, e como vira Word:
 *
 * - títulos: o `#` do arquivo vira o título da parte, e os demais descem um nível
 *   por vez — `deslocamento` empurra os de um arquivo que entra dentro de outra
 *   parte, como as medições;
 * - parágrafos, listas (aninhadas ou numeradas), tabelas e citações, com negrito,
 *   itálico e código em linha;
 * - **diagramas**: o bloco ```mermaid com o marcador `<!-- diagrama: nome -->`
 *   logo acima entra como a figura já rasterizada por `renderizar_diagramas.js`,
 *   com a legenda de `LEGENDAS` — nunca como código;
 * - o resto do código, em monoespaçada;
 * - `<details>` — as tabelas de cada execução nas medições — fica de fora: é
 *   detalhe para quem quer conferir, e o repositório o guarda.
 *
 * **O que os manuais acrescentam vem desligado**, e só `comum/manual.js` liga:
 * imagens com legenda, links, números nos títulos, título no alto da página e o
 * modo estrito. Sem estas opções, o documento sai como sempre saiu — as partes
 * entregues e a documentação técnica não mudam.
 *
 * O **modo estrito** existe porque a falha daqui é silenciosa: a imagem no meio
 * do texto virava só o texto alternativo, o HTML sumia, e dois parágrafos do
 * mesmo item de lista eram emendados. No estrito, o que este módulo não sabe
 * converter para a geração, e diz onde está.
 */
const { marked } = require('marked');
const {
  Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, Bookmark, ExternalHyperlink, InternalHyperlink,
} = require('docx');

const { CW, AZUL, CINZA } = require('./estilos');
const { diagrama, legenda } = require('./figuras');

const COR_CITACAO = '3A4A5E';
const COR_LINK = '1F4E9E';
const QUEBRA = /^<br\s*\/?>$/i;

/** O texto puro de uma sequência de tokens em linha — para títulos e cálculos de largura. */
function plano(tokens = []) {
  return tokens
    .map((t) => (t.tokens ? plano(t.tokens) : t.type === 'br' ? ' ' : (t.text ?? '')))
    .join('')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>');
}

function entidades(texto) {
  return texto
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>');
}

/** O link como link: para dentro do documento, se o destino estiver nele, ou para o endereço. */
function ligacao(t, base, contexto) {
  const destino = contexto.links.resolver(t.href, contexto.links.ancoras);
  if (!destino) throw new Error(`Link sem destino: ${t.href}`);
  // No cabeçalho da tabela, que é azul-escuro, o link fica branco como o texto.
  const cor = base.color === 'FFFFFF' ? base.color : COR_LINK;
  const children = trechos(t.tokens, { ...base, color: cor, underline: {} }, contexto);
  return destino.interno
    ? new InternalHyperlink({ anchor: destino.interno, children })
    : new ExternalHyperlink({ link: destino.externo, children });
}

/** Os trechos de um parágrafo, com a formatação de cada um. */
function trechos(tokens = [], base = {}, contexto = {}) {
  const saida = [];
  for (const t of tokens) {
    if (t.type === 'strong') saida.push(...trechos(t.tokens, { ...base, bold: true }, contexto));
    else if (t.type === 'em') saida.push(...trechos(t.tokens, { ...base, italics: true }, contexto));
    else if (t.type === 'del') saida.push(...trechos(t.tokens, { ...base, strike: true }, contexto));
    else if (t.type === 'link') {
      if (contexto.links) saida.push(ligacao(t, base, contexto));
      else saida.push(...trechos(t.tokens, base, contexto));
    } else if (t.type === 'codespan') {
      saida.push(new TextRun({
        text: entidades(t.text), font: 'Consolas', size: (base.size ?? 20) - 2,
        bold: base.bold, color: base.color ?? '2C3E55', underline: base.underline,
      }));
    } else if (t.type === 'br') saida.push(new TextRun({ break: 1 }));
    else if (t.type === 'html') {
      if (contexto.estrito && QUEBRA.test(t.raw.trim())) saida.push(new TextRun({ break: 1 }));
    } else if (t.tokens) saida.push(...trechos(t.tokens, base, contexto));
    else if (t.text) {
      saida.push(new TextRun({
        text: entidades(t.text), font: 'Calibri', size: base.size ?? 20, bold: base.bold,
        italics: base.italics, strike: base.strike, color: base.color, underline: base.underline,
      }));
    }
  }
  return saida;
}

/** A âncora que o GitHub dá a um título: minúsculas, sem pontuação e com hífens. */
function ancora(texto) {
  return texto.trim().toLowerCase().replace(/[^\p{L}\p{N} _-]/gu, '').replace(/ /g, '-');
}

/** Cada título do texto, com a âncora dele e o marcador do Word que ele recebe. */
function titulosDe(tokens, prefixo) {
  const vistas = new Map();
  return tokens.filter((t) => t.type === 'heading').map((t, i) => {
    const base = ancora(plano(t.tokens));
    const repeticao = vistas.get(base) ?? 0;
    vistas.set(base, repeticao + 1);
    return {
      titulo: t,
      ancora: repeticao ? `${base}-${repeticao}` : base,
      // O nome de um marcador do Word não aceita hífen nem acento: vai o número do título.
      marcador: `${prefixo}_${String(i + 1).padStart(3, '0')}`,
    };
  });
}

/** O número de um título, se a numeração estiver ligada e cobrir o nível dele. */
function numeroDoTitulo(numeracao, nivel, texto) {
  if (!numeracao || nivel < numeracao.de || nivel > numeracao.ate) return '';
  const i = nivel - numeracao.de;
  if (i > numeracao.contadores.length) throw new Error(`O título "${texto}" pula um nível.`);
  numeracao.contadores.length = Math.min(numeracao.contadores.length, i + 1);
  numeracao.contadores[i] = (numeracao.contadores[i] ?? 0) + 1;
  const partes = [...(numeracao.base ?? []), ...numeracao.contadores];
  return partes.length === 1 ? `${partes[0]}. ` : `${partes.join('.')} `;
}

/**
 * O que este módulo não converte para a geração, com o lugar do problema. Sem o
 * modo estrito, cada um destes casos some do documento sem aviso.
 */
function conferirEstrito(tokens, { imagens }) {
  const recusar = (porque, t) => {
    throw new Error(`Modo estrito — ${porque}: ${(t.raw ?? '').trim().split('\n')[0].slice(0, 120)}`);
  };
  const emLinha = (lista = []) => {
    for (const t of lista) {
      if (t.type === 'image') recusar('a imagem precisa estar sozinha num parágrafo', t);
      if (t.type === 'html' && !QUEBRA.test(t.raw.trim())) recusar('HTML que o documento perderia', t);
      if (t.type === 'text' && /\bFigura \d/.test(t.text ?? '')) recusar('o número da figura sai da legenda', t);
      emLinha(t.tokens);
    }
  };
  let marcador = false;
  const blocos = (lista, dentro) => {
    for (const t of lista) {
      const tinhaMarcador = marcador;
      if (t.type !== 'space') marcador = false;
      switch (t.type) {
        case 'heading':
          if (dentro) recusar(`título dentro de ${dentro}`, t);
          if (t.depth > 4) recusar('título depois do quarto nível', t);
          if (/^\d+(\.\d+)*[.)]?\s/.test(plano(t.tokens))) recusar('o gerador numera os títulos', t);
          emLinha(t.tokens);
          break;
        case 'paragraph':
          if (t.tokens.length === 1 && t.tokens[0].type === 'image') {
            if (dentro) recusar(`imagem dentro de ${dentro}`, t);
            if (!imagens) recusar('imagem sem quem a resolva', t);
            if (!t.tokens[0].text) recusar('imagem sem texto alternativo', t);
            if (!t.tokens[0].title) recusar('imagem sem legenda', t);
          } else emLinha(t.tokens);
          break;
        case 'list':
          for (const item of t.items) {
            if (item.task) recusar('item com caixa de marcar', item);
            if (item.tokens.filter((x) => x.type === 'text' || x.type === 'paragraph').length > 1) {
              recusar('item com mais de um parágrafo', item);
            }
            for (const x of item.tokens) {
              if (x.type === 'text' || x.type === 'paragraph') emLinha(x.tokens ?? [x]);
              else blocos([x], 'uma lista');
            }
          }
          break;
        case 'table':
          for (const celula of [...t.header, ...t.rows.flat()]) emLinha(celula.tokens);
          break;
        case 'blockquote':
          blocos(t.tokens, 'uma citação');
          break;
        case 'code':
          if (t.lang === 'mermaid' && !tinhaMarcador) recusar('diagrama sem o marcador', t);
          break;
        case 'html': {
          const comentario = t.raw.trim();
          if (/^<!--\s*diagrama:/i.test(comentario)) marcador = true;
          else if (!/^<!--[\s\S]*-->$/.test(comentario)) recusar('HTML que o documento perderia', t);
          break;
        }
        default:
          break;
      }
    }
  };
  blocos(tokens, null);
}

function titulo(texto, nivel, { marcador, novaPagina } = {}) {
  const estilos = {
    1: { heading: HeadingLevel.HEADING_1, size: 30, color: AZUL, before: 360, after: 180 },
    2: { heading: HeadingLevel.HEADING_2, size: 24, color: AZUL, before: 260, after: 120 },
    3: { heading: HeadingLevel.HEADING_3, size: 21, color: '2C5B8F', before: 200, after: 100 },
  };
  const e = estilos[nivel] ?? { size: 20, color: '2C5B8F', before: 160, after: 80 };
  const trecho = new TextRun({ text: texto, bold: true, size: e.size, color: e.color, font: 'Calibri' });
  return new Paragraph({
    heading: e.heading,
    spacing: { before: e.before, after: e.after },
    keepNext: true,
    pageBreakBefore: novaPagina || undefined,
    children: [marcador ? new Bookmark({ id: marcador, children: [trecho] }) : trecho],
  });
}

/* Largura das colunas pela quantidade de texto de cada uma — com um piso, para
   a coluna curta não virar uma letra por linha, e um teto, para a longa não
   espremer as outras. */
function larguras(linhas) {
  const n = linhas[0].length;
  const pesos = Array.from({ length: n }, (_, i) => {
    const maior = Math.max(...linhas.map((l) => (l[i] ?? '').length));
    return Math.min(Math.max(maior, 6), 60);
  });
  const soma = pesos.reduce((a, b) => a + b, 0);
  const brutas = pesos.map((p) => Math.floor((CW * p) / soma));
  brutas[brutas.length - 1] += CW - brutas.reduce((a, b) => a + b, 0);
  return brutas;
}

function tabela(token, contexto) {
  const cabecalho = token.header.map((c) => c.tokens);
  const linhas = token.rows.map((r) => r.map((c) => c.tokens));
  const texto = [cabecalho, ...linhas].map((l) => l.map((c) => plano(c)));
  const w = larguras(texto);
  const alinhamento = token.align.map((a) =>
    a === 'right' ? AlignmentType.RIGHT : a === 'center' ? AlignmentType.CENTER : undefined);
  const celula = (tokens, i, ri) => new TableCell({
    width: { size: w[i], type: WidthType.DXA },
    shading: ri === 0
      ? { type: ShadingType.CLEAR, fill: AZUL, color: 'auto' }
      : ri % 2 === 0 ? { type: ShadingType.CLEAR, fill: CINZA, color: 'auto' } : undefined,
    margins: { top: 50, bottom: 50, left: 80, right: 80 },
    children: [new Paragraph({
      alignment: alinhamento[i],
      spacing: { after: 0 },
      children: trechos(tokens, ri === 0 ? { bold: true, color: 'FFFFFF', size: 17 } : { size: 17 }, contexto),
    })],
  });
  const borda = { style: BorderStyle.SINGLE, size: 2, color: 'C8D2DE' };
  return new Table({
    width: { size: CW, type: WidthType.DXA },
    columnWidths: w,
    borders: {
      top: borda, bottom: borda, left: borda, right: borda,
      insideHorizontal: { style: BorderStyle.SINGLE, size: 2, color: 'DDE4EC' },
      insideVertical: { style: BorderStyle.SINGLE, size: 2, color: 'DDE4EC' },
    },
    rows: [cabecalho, ...linhas].map((l, ri) => new TableRow({
      tableHeader: ri === 0,
      cantSplit: true,
      children: l.map((c, i) => celula(c, i, ri)),
    })),
  });
}

function lista(token, nivel, contexto) {
  const saida = [];
  token.items.forEach((item, i) => {
    const marcador = token.ordered ? `${(Number(token.start) || 1) + i}. ` : null;
    const aninhadas = [];
    const texto = [];
    for (const t of item.tokens) {
      if (t.type === 'list') aninhadas.push(t);
      else if (t.type === 'text' || t.type === 'paragraph') texto.push(...(t.tokens ?? [t]));
      else if (t.type !== 'space') aninhadas.push(t);
    }
    const base = contexto.citacao ? { color: COR_CITACAO, size: 19 } : {};
    const runs = trechos(texto, base, contexto);
    saida.push(new Paragraph({
      ...(marcador ? { indent: { left: 360 * (nivel + 1), hanging: 280 } } : { bullet: { level: nivel } }),
      spacing: { after: 60 },
      children: marcador ? [new TextRun({ text: marcador, font: 'Calibri', size: 20, ...base }), ...runs] : runs,
    }));
    for (const sub of aninhadas) {
      if (sub.type === 'list') saida.push(...lista(sub, nivel + 1, contexto));
      else saida.push(...converter([sub], contexto));
    }
  });
  return saida;
}

/**
 * Os blocos do Word para uma lista de tokens.
 * @param contexto.deslocamento quantos níveis os títulos descem
 * @param contexto.legendas o texto da legenda de cada diagrama, pelo nome
 * As opções dos manuais estão em `parte`.
 */
function converter(tokens, contexto) {
  const saida = [];
  for (const t of tokens) {
    if (contexto.pulando) {
      if (t.type === 'html' && /<\/details>/i.test(t.raw)) contexto.pulando = false;
      continue;
    }
    switch (t.type) {
      case 'heading': {
        const nivel = t.depth + contexto.deslocamento;
        const texto = plano(t.tokens);
        if (contexto.parar && contexto.parar(texto)) {
          contexto.parado = true;
          return saida;
        }
        const numerado = numeroDoTitulo(contexto.numeracao, nivel, texto) + texto;
        const marcador = contexto.links?.marcadores.get(t);
        contexto.titulos.push(marcador ? { nivel, texto: numerado, marcador } : { nivel, texto: numerado });
        saida.push(titulo(numerado, nivel, { marcador, novaPagina: contexto.novaPagina?.(nivel, texto) }));
        break;
      }
      case 'paragraph': {
        if (contexto.imagens && t.tokens.length === 1 && t.tokens[0].type === 'image') {
          const { href, text, title } = t.tokens[0];
          saida.push(...contexto.imagens({ href, alternativo: entidades(text), legenda: entidades(title ?? text) }));
          break;
        }
        const base = contexto.citacao ? { color: COR_CITACAO, size: 19 } : {};
        saida.push(new Paragraph({
          spacing: { after: 120 },
          indent: contexto.citacao ? { left: 360 } : undefined,
          children: trechos(t.tokens, base, contexto),
        }));
        break;
      }
      case 'list':
        saida.push(...lista(t, 0, contexto));
        break;
      case 'table':
        saida.push(tabela(t, contexto), new Paragraph({ spacing: { after: 120 }, children: [] }));
        break;
      case 'blockquote':
        saida.push(...converter(t.tokens, { ...contexto, citacao: true }));
        break;
      case 'code':
        if (t.lang === 'mermaid' && contexto.diagrama) {
          const nome = contexto.diagrama;
          contexto.diagrama = null;
          saida.push(diagrama(nome));
          saida.push(legenda(contexto.legendas[nome] ?? nome.replace(/-/g, ' ')));
        } else {
          for (const linha of t.text.split('\n')) {
            saida.push(new Paragraph({
              spacing: { after: 0 },
              shading: { type: ShadingType.CLEAR, fill: 'F4F6F9', color: 'auto' },
              children: [new TextRun({ text: linha || ' ', font: 'Consolas', size: 16 })],
            }));
          }
          saida.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
        }
        break;
      case 'html': {
        const marcador = t.raw.match(/<!--\s*diagrama:\s*([a-z0-9-]+)\s*-->/i);
        if (marcador) contexto.diagrama = marcador[1];
        else if (/<details>/i.test(t.raw) && !/<\/details>/i.test(t.raw)) contexto.pulando = true;
        break;
      }
      case 'hr':
        saida.push(new Paragraph({ spacing: { after: 160 }, children: [] }));
        break;
      default:
        break;
    }
    if (contexto.parado) break;
  }
  return saida;
}

/**
 * Um arquivo de Markdown inteiro, como uma parte do documento.
 * @param {string} texto o Markdown
 * @param {object} opcoes
 * @param {number} [opcoes.deslocamento=0] quantos níveis os títulos descem
 * @param {string} [opcoes.titulo] o título que substitui o `#` do arquivo
 * @param {(t: string) => boolean} [opcoes.parar] para antes do título em que isto for verdade
 * @param {object} opcoes.legendas a legenda de cada diagrama
 * @param {Array} opcoes.titulos onde guardar os títulos, para o sumário
 *
 * As opções dos manuais, desligadas por padrão:
 * @param {(i: {href: string, alternativo: string, legenda: string}) => Array} [opcoes.imagens]
 *   os blocos de uma imagem sozinha num parágrafo; a legenda é o título do Markdown
 * @param {{prefixo: string, resolver: Function}} [opcoes.links] os links saem como links:
 *   `resolver(href, ancoras)` devolve `{ interno }`, com o marcador, ou `{ externo }`, com o
 *   endereço. Cada título ganha um marcador com o prefixo
 * @param {{base?: number[], de: number, ate: number}} [opcoes.numeracao] os números dos
 *   títulos, do nível `de` ao `ate`, depois dos números de `base`
 * @param {(nivel: number, texto: string) => boolean} [opcoes.novaPagina] os títulos que
 *   começam no alto da página seguinte
 * @param {boolean} [opcoes.estrito] recusa o que este módulo não converte
 */
function parte(texto, opcoes) {
  const tokens = marked.lexer(texto.replace(/\r\n/g, '\n'));
  if (opcoes.estrito) conferirEstrito(tokens, opcoes);
  if (opcoes.titulo) {
    const primeiro = tokens.find((t) => t.type === 'heading' && t.depth === 1);
    if (primeiro) primeiro.tokens = [{ type: 'text', text: opcoes.titulo }];
  }
  return converter(tokens, {
    deslocamento: opcoes.deslocamento ?? 0,
    legendas: opcoes.legendas,
    titulos: opcoes.titulos,
    parar: opcoes.parar,
    diagrama: null,
    pulando: false,
    citacao: false,
    imagens: opcoes.imagens,
    links: opcoes.links && comMarcadores(tokens, opcoes.links),
    numeracao: opcoes.numeracao && { ...opcoes.numeracao, contadores: [] },
    novaPagina: opcoes.novaPagina,
    estrito: opcoes.estrito,
  });
}

/** As âncoras do texto e o marcador de cada título, para os links de dentro do documento. */
function comMarcadores(tokens, links) {
  const lista = titulosDe(tokens, links.prefixo);
  return {
    ...links,
    ancoras: new Map(lista.map((t) => [t.ancora, t.marcador])),
    marcadores: new Map(lista.map((t) => [t.titulo, t.marcador])),
  };
}

/** As âncoras de um arquivo e os marcadores delas, para um documento ligar no outro. */
function ancorasDe(texto, prefixo) {
  const lista = titulosDe(marked.lexer(texto.replace(/\r\n/g, '\n')), prefixo);
  return new Map(lista.map((t) => [t.ancora, t.marcador]));
}

module.exports = { parte, ancora, ancorasDe };
