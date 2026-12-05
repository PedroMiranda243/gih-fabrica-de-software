/**
 * Gera o documento da entrega final — história H118 (#355).
 *
 * Um documento curto, de 5 a 8 páginas, para o avaliador achar tudo sem procurar:
 * a equipe e a turma, o projeto, os 11 itens do comunicado de 01/12 com a situação
 * e o link de cada um, os documentos e as evidências da versão 1.0.0, as devolutivas,
 * os vídeos, como executar e as observações técnicas.
 *
 * Os links ficam em `final/links.json`. Os números saem das evidências da Sprint 12,
 * pelos mesmos leitores da Parte XII, e dos documentos do repositório: nenhum é
 * digitado aqui.
 *
 * O gerador recusa, e diz o motivo:
 * - item sem link, ou com link provisório (de exemplo, local ou sem https);
 * - link fora do site certo: o repositório no GitHub, o vídeo horizontal no YouTube
 *   e o vertical no Instagram;
 * - link do repositório que não aponta para a tag nem para a `main`, ou para um
 *   arquivo que não existe nela;
 * - documento ou evidência de outra versão, e produto daqui diferente do da tag;
 * - nome, matrícula ou turma diferente do `docs/06` e do README;
 * - devolutivas que não sejam as 13;
 * - links que ninguém abriu (`links_abertos_em` vazio).
 *
 * Uso, da raiz do projeto:
 *   node docs/entrega/gerar_entrega_final.js              # o que vai ser enviado
 *   node docs/entrega/gerar_entrega_final.js --rascunho   # para ver antes de ter tudo
 *
 * O rascunho lista o que falta, marca "PENDENTE" no lugar de cada link e sai com
 * outro nome: ele nunca é o documento enviado. Depois, o PDF pelo Word (Arquivo >
 * Exportar > Criar PDF), com o nome GRUPO-18-GIH-ENTREGA-FINAL.pdf.
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, Footer, PageNumber, ExternalHyperlink,
  Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, HeadingLevel, convertMillimetersToTwip,
} = require('docx');

const { CW, AZUL, espaco, quebra } = require('./comum/estilos');
const { leitores, commitDaTag } = require('./comum/leitores');
const produto = require('./registrar_produto');

const RAIZ = path.join(__dirname, '..', '..');
const GRUPO = '18';
const TURMA = 'CC8MB';
const PROJETO = 'GROWTH INTELLIGENCE HUB (GIH)';
const ENTREGA = 'sprint12';
const LINKS = path.join(__dirname, 'final', 'links.json');
const ENTREGAS = path.join(RAIZ, 'docs', 'entregas');
const COR_LINK = '1F4E9E';
const VERMELHO = 'B3261E';
const CINZA_TEXTO = '5A6B7E';

// Ordem alfabética por nome, como nas entregas. Conferida contra o docs/06 e o README.
const EQUIPE = [
  ['Ingryd Vitoria de Araújo Barbosa', '01642893', 'Desenvolvedora Frontend'],
  ['João Pedro Nunes de França', '01626444', 'Banco de Dados, Documentação e Testes'],
  ['Marcio Maycom', '01607574', 'Product Owner'],
  ['Pedro Miranda', '01607408', 'Desenvolvedor Backend / Núcleo Computacional'],
  ['Thiago José Falcão de Freitas', '01597267', 'Scrum Master'],
];

// Os PDFs de docs/entregas que podem ser citados sem o número da versão no nome.
const PDFS_DA_ENTREGA = ['GRUPO-18-GIH-SPRINT-12.pdf'];

// Todo link que o documento usa. Faltar um no links.json é erro, e não um buraco no PDF.
const OBRIGATORIOS = [
  'tag', 'release', 'commits', 'manual-tecnico', 'manual-do-usuario', 'documentacao-tecnica', 'banco',
  'migracoes', 'arquitetura', 'instalacao', 'guia-de-operacao', 'rastreabilidade', 'medicoes', 'limitacoes',
  'plano-de-testes', 'testes', 'rodada', 'instalacao-da-tag', 'sprint12', 'devolutivas',
  'instalacao-por-terceiro', 'uso-sem-treinamento', 'video-horizontal', 'video-vertical',
];

const VIDEOS = {
  'video-horizontal': {
    site: 'YouTube',
    padrao: /^https:\/\/(www\.youtube\.com\/watch\?v=[\w-]{11}(&[\w=&.%-]*)?|youtu\.be\/[\w-]{11}(\?[\w=&.%-]*)?)$/,
  },
  'video-vertical': {
    site: 'Instagram',
    padrao: /^https:\/\/www\.instagram\.com\/(reel|p)\/[\w-]+\/?(\?[\w=&.%-]*)?$/,
  },
};

const PROVISORIO = /todo|pendente|exemplo|example|xxx|localhost|127\.0\.0\.1|0\.0\.0\.0|\.test(\/|$)|\.local(\/|$)|[<>{}]/i;

// Os dois professores que o comunicado pede marcados no vídeo vertical.
const PROFESSORES = ['@pryscillabgoncalves', '@antenorparnaiba'];

// ---------- as marcações do vídeo vertical ----------

/**
 * Quem ficou marcado no Reel e quem ficou só na legenda. A lista vem do
 * links.json (`marcados_no_instagram`), conferida no Reel aberto sem login: o
 * Instagram pode descartar uma marcação sem avisar, e o documento não pode
 * dizer "as duas marcações" se uma não ficou.
 */
function marcacoesNoInstagram(lista) {
  return {
    marcados: PROFESSORES.filter((p) => lista.includes(p)),
    soNaLegenda: PROFESSORES.filter((p) => !lista.includes(p)),
  };
}

/** Os problemas da lista de marcações, um por linha. */
function conferirMarcacoes(config) {
  if (!config.links?.['video-vertical']) return [];
  const lista = config.marcados_no_instagram;
  if (!Array.isArray(lista)) {
    return ['marcados_no_instagram: abra o Reel sem login e registre quem ficou marcado (uma lista, como ["@pryscillabgoncalves"])'];
  }
  return lista.filter((m) => !PROFESSORES.includes(m))
    .map((m) => `marcados_no_instagram: ${m} não é um dos professores (${PROFESSORES.join(', ')})`);
}

/** O que a lista dos 11 itens e a seção 7 dizem das marcações. */
function textosDasMarcacoes(lista) {
  if (!Array.isArray(lista)) return { item: 'Publicado no Instagram (seção 7)', detalhe: '.' };
  const { marcados, soNaLegenda } = marcacoesNoInstagram(lista);
  if (!soNaLegenda.length) {
    return {
      item: 'Publicado no Instagram, com as duas marcações (seção 7)',
      detalhe: `, com ${PROFESSORES.join(' e ')} marcados.`,
    };
  }
  const resto = soNaLegenda.length === 1 ? 'a outra está na legenda' : 'as outras estão na legenda';
  return {
    item: `Publicado no Instagram, com ${marcados.length} das ${PROFESSORES.length} marcações; ${resto} (seção 7)`,
    detalhe: `. Marcação na publicação: ${marcados.length ? marcados.join(' e ') : 'nenhuma'}. O Instagram não gravou `
      + `a marcação de ${soNaLegenda.join(' e ')}, e a legenda cita ${soNaLegenda.length === 1 ? 'o perfil' : 'os perfis'}.`,
  };
}

// ---------- a conferência dos links ----------

/** O problema de um link, ou `null` se ele está certo. */
function conferirLink(chave, url, ctx) {
  if (!url) return 'sem link';
  if (typeof url !== 'string' || !url.startsWith('https://')) return `não é um endereço https: ${url}`;
  if (/\s/.test(url)) return `tem espaço no endereço: ${url}`;
  if (PROVISORIO.test(url)) return `link provisório: ${url}`;

  const video = VIDEOS[chave];
  if (video) return video.padrao.test(url) ? null : `não é um link de vídeo do ${video.site}: ${url}`;

  const { repositorio, tag } = ctx;
  if (url !== repositorio && !url.startsWith(`${repositorio}/`)) return `fora do repositório ${repositorio}: ${url}`;
  const resto = url.slice(repositorio.length).replace(/[#?].*$/, '');
  if (!resto) return null;

  let achado = /^\/releases\/tag\/([^/]+)$/.exec(resto);
  if (achado) return achado[1] === tag ? null : `o Release não é o da ${tag}: ${achado[1]}`;
  achado = /^\/commits\/([^/]+)$/.exec(resto);
  if (achado) return [tag, 'main'].includes(achado[1]) ? null : `o histórico não é o da ${tag} nem o da main: ${achado[1]}`;
  achado = /^\/tree\/([^/]+)$/.exec(resto);
  if (achado) return achado[1] === tag ? null : `a árvore não é a da ${tag}: ${achado[1]}`;
  if (/^\/(issues|pull)\/\d+$/.test(resto)) return null;

  achado = /^\/(blob|tree)\/([^/]+)\/(.+)$/.exec(resto);
  if (!achado) return `formato de link inesperado: ${url}`;
  const ref = achado[2];
  const caminho = decodeURIComponent(achado[3]);
  if (![tag, 'main'].includes(ref)) return `aponta para ${ref}, e não para a ${tag} nem para a main`;
  const evidencia = /evidencias\/(sprint\d{2})(\/|$)/.exec(caminho);
  if (evidencia && evidencia[1] !== ctx.entrega) return `é evidência da ${evidencia[1]}, e não da ${ctx.entrega}`;
  if (/-rc\.\d+/.test(caminho)) return `é de uma versão candidata: ${caminho}`;
  if (/^docs\/entregas\/.+\.pdf$/.test(caminho)
    && !caminho.endsWith(`-${ctx.versao}.pdf`)
    && !ctx.pdfsDaEntrega.includes(path.posix.basename(caminho))) {
    return `não é o PDF da versão ${ctx.versao}: ${caminho}`;
  }
  if (!ctx.existe(ref === 'main' ? 'HEAD' : ref, caminho)) {
    return `${caminho} não existe ${ref === 'main' ? 'neste commit, que é o que vai para a main' : `na ${ref}`}`;
  }
  return null;
}

/** Os problemas de todos os links, um por linha. */
function conferirLinks(config, { existe, entrega = ENTREGA, pdfsDaEntrega = PDFS_DA_ENTREGA } = {}) {
  const { links = {} } = config;
  const ctx = { ...config, existe, entrega, pdfsDaEntrega };
  return [
    ...OBRIGATORIOS.filter((chave) => !(chave in links)).map((chave) => `${chave}: falta no links.json`),
    ...Object.entries(links)
      .map(([chave, url]) => [chave, conferirLink(chave, url, ctx)])
      .filter(([, problema]) => problema)
      .map(([chave, problema]) => `${chave}: ${problema}`),
  ];
}

/** A equipe e a turma do documento contra as de um arquivo do repositório. */
function conferirEquipe(textos) {
  const esperadas = EQUIPE.map(([nome, matricula]) => `${nome} — ${matricula}`);
  return Object.entries(textos).flatMap(([arquivo, texto]) => {
    const problemas = [];
    const turma = /\*\*Turma:\*\* (\S+)/.exec(texto)?.[1];
    if (turma !== TURMA) problemas.push(`${arquivo} diz que a turma é ${turma ?? '(nenhuma)'}, e o documento diz ${TURMA}`);
    const linhas = [...texto.matchAll(/^\| ([^|]+?) \| (\d{8}) \|/gm)].map(([, nome, matricula]) => `${nome} — ${matricula}`);
    const diferencas = [
      ...esperadas.filter((linha) => !linhas.includes(linha)).map((linha) => `falta ${linha}`),
      ...linhas.filter((linha) => !esperadas.includes(linha)).map((linha) => `sobra ${linha}`),
    ];
    if (diferencas.length) problemas.push(`a equipe do documento não é a de ${arquivo}: ${diferencas.join('; ')}`);
    return problemas;
  });
}

// ---------- o que se lê dos documentos ----------

/** O texto de uma célula de Markdown, sem negrito, código e links. */
function limpar(texto) {
  return texto
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\*\*|`/g, '')
    .replace(/<br>/g, ' ')
    .trim();
}

/** As células de uma linha de tabela de Markdown. */
const celulas = (linha) => linha.trim().replace(/^\|\s*|\s*\|$/g, '').split(/\s+\|\s+/);

/** As 13 observações das devolutivas, com a situação de cada uma. */
function devolutivas(texto) {
  const obs = texto.split(/\r?\n/)
    .filter((linha) => /^\| \d{2} \|/.test(linha))
    .map(celulas)
    .map(([sprint, observacao, feito, , situacao]) => ({
      sprint, observacao: limpar(observacao), feito: limpar(feito), situacao: limpar(situacao),
    }));
  if (obs.length !== 13) throw new Error(`docs/devolutivas.md tem ${obs.length} observações, e não as 13 das devolutivas.`);
  const lidoEm = /lidos do GitHub em (\d{2}\/\d{2}\/\d{4})/.exec(texto)?.[1];
  if (!lidoEm) throw new Error('docs/devolutivas.md não diz quando a autoria e as revisões foram lidas do GitHub.');
  const contar = (situacao) => obs.filter((o) => o.situacao === situacao).length;
  return {
    obs,
    lidoEm,
    resolvidas: contar('Resolvida'),
    deOutroModo: contar('Resolvida de outro modo'),
    emParte: contar('Em parte'),
    emAberto: contar('Em aberto'),
  };
}

/** Os totais dos requisitos, do docs/11. */
function requisitos(texto) {
  const corrido = texto.replace(/\r?\n>\s*/g, ' ');
  const rf = /\*\*(\d+) de (\d+) requisitos funcionais implementados\*\*/.exec(corrido);
  const rnf = /\*\*(\d+) requisitos não funcionais: (\d+) atendidos, (\d+) em parte \(([^)]+)\) e (\d+) em aberto \(([^)]+)\)\.\*\*/
    .exec(corrido);
  if (!rf || !rnf) throw new Error('Não achei os totais dos requisitos em docs/11-rastreabilidade.md.');
  return {
    rf: { feitos: rf[1], total: rf[2] },
    rnf: { total: rnf[1], atendidos: rnf[2], emParte: rnf[3], quaisEmParte: rnf[4], emAberto: rnf[5], quaisEmAberto: rnf[6] },
  };
}

/** A tabela "Os números principais" da preparação da banca, e a frase que a explica. */
function numerosPrincipais(texto) {
  const secao = texto.split(/^## /m).find((s) => s.startsWith('2. Os números principais'));
  if (!secao) throw new Error('Não achei "Os números principais" em docs/banca.md.');
  const linhas = secao.split(/\r?\n/);
  const inicio = linhas.findIndex((l) => l.trim() && !l.startsWith('2.'));
  const fim = linhas.findIndex((l, i) => i > inicio && !l.trim());
  const contexto = limpar(linhas.slice(inicio, fim).join(' '));
  const numeros = linhas.filter((l) => l.startsWith('| **')).map((l) => celulas(l).slice(0, 2).map(limpar));
  if (!numeros.length) throw new Error('A tabela dos números principais de docs/banca.md está vazia.');
  return { contexto, numeros };
}

// ---------- o documento ----------

/** O texto de um link do repositório: o caminho e a versão, em vez do endereço inteiro. */
function rotulo(url, repositorio) {
  if (!url.startsWith(repositorio)) return url;
  const resto = url.slice(repositorio.length);
  if (!resto) return url.replace(/^https:\/\//, '');
  let achado = /^\/(?:blob|tree)\/([^/]+)\/([^#?]+)(?:#(.+))?$/.exec(resto);
  if (achado) {
    const secao = achado[3] ? `, seção "${decodeURIComponent(achado[3]).replace(/-/g, ' ')}"` : '';
    return `${decodeURIComponent(achado[2])}${secao} (${achado[1]})`;
  }
  achado = /^\/tree\/([^/]+)$/.exec(resto);
  if (achado) return `o código na tag ${achado[1]}`;
  achado = /^\/releases\/tag\/(.+)$/.exec(resto);
  if (achado) return `o Release ${achado[1]}`;
  achado = /^\/commits\/(.+)$/.exec(resto);
  if (achado) return `os commits até a ${achado[1]}`;
  achado = /^\/(?:issues|pull)\/(\d+)$/.exec(resto);
  if (achado) return `#${achado[1]}`;
  return url;
}

function criarDocumento({ config, dados, rascunho, problemas }) {
  const { links, repositorio, tag, versao } = config;
  const marcacoes = textosDasMarcacoes(config.marcados_no_instagram);
  const { suites, edge, chrome, instalacao, verificacao, validacoes, permissoes, persistencia, regras, telas } = dados;

  const trecho = (parte, base) => {
    if (typeof parte === 'string') {
      return [new TextRun({ text: parte, font: 'Calibri', size: base.size, bold: base.bold, color: base.color })];
    }
    if ('link' in parte) {
      const url = links[parte.link];
      if (!url) return [new TextRun({ text: 'PENDENTE', font: 'Calibri', size: base.size, bold: true, color: VERMELHO })];
      return [new ExternalHyperlink({
        link: url,
        children: [new TextRun({
          text: parte.t ?? rotulo(url, repositorio), font: 'Calibri', size: base.size, color: COR_LINK, underline: {},
        })],
      })];
    }
    return [new TextRun({
      text: parte.t,
      font: parte.mono ? 'Consolas' : 'Calibri',
      size: parte.s ?? (parte.mono ? base.size - 2 : base.size),
      bold: parte.b ?? base.bold,
      italics: parte.i,
      color: parte.c ?? base.color,
    })];
  };
  const par = (partes, o = {}) => new Paragraph({
    alignment: o.align,
    spacing: { before: o.before ?? 0, after: o.after ?? 110 },
    indent: o.indent,
    keepNext: o.keepNext,
    children: [].concat(partes).flatMap((parte) => trecho(parte, { size: o.size ?? 20, bold: o.bold, color: o.color })),
  });
  // Os títulos são menores que os das entregas: o documento inteiro cabe em poucas páginas.
  const h1 = (texto) => new Paragraph({
    heading: HeadingLevel.HEADING_1,
    keepNext: true,
    spacing: { before: 220, after: 120 },
    children: [new TextRun({ text: texto, bold: true, size: 28, color: AZUL, font: 'Calibri' })],
  });
  const h2 = (texto) => par({ t: texto, b: true, c: AZUL }, { size: 22, before: 110, after: 70, keepNext: true });
  const comando = (linhas) => linhas.map((linha, i) => par({ t: linha, mono: true }, {
    size: 18, after: i === linhas.length - 1 ? 110 : 0, indent: { left: 280 },
  }));

  const paragrafosDe = (conteudo) => {
    if (Array.isArray(conteudo) && Array.isArray(conteudo[0])) return conteudo;
    return [[].concat(conteudo)];
  };
  const borda = (cor) => ({ style: BorderStyle.SINGLE, size: 2, color: cor });
  const tabela = (larguras, linhas, { tamanho = 17 } = {}) => new Table({
    width: { size: CW, type: WidthType.DXA },
    columnWidths: larguras,
    borders: {
      top: borda('C8D2DE'), bottom: borda('C8D2DE'), left: borda('C8D2DE'), right: borda('C8D2DE'),
      insideHorizontal: borda('DDE4EC'), insideVertical: borda('DDE4EC'),
    },
    rows: linhas.map((linha, i) => new TableRow({
      tableHeader: i === 0,
      cantSplit: true,
      children: linha.map((conteudo, j) => new TableCell({
        width: { size: larguras[j], type: WidthType.DXA },
        shading: i === 0 ? { type: ShadingType.CLEAR, fill: AZUL, color: 'auto' } : undefined,
        margins: { top: 35, bottom: 35, left: 80, right: 80 },
        children: paragrafosDe(conteudo).map((partes, k) => par(partes, {
          size: tamanho, after: 0, before: k ? 30 : 0, color: i === 0 ? 'FFFFFF' : undefined, bold: i === 0,
        })),
      })),
    })),
  });

  const total = (campo) => suites.reduce((soma, s) => soma + Number(s[campo]), 0);
  const milhar = (n) => Number(n).toLocaleString('pt-BR');
  const suite = (inicio) => suites.find((s) => s.suite.startsWith(inicio));
  const otimizador = suite('Otimizador');
  const { rf, rnf } = dados.requisitos;
  const dev = dados.devolutivas;
  const resolvidas = dev.resolvidas + dev.deOutroModo;
  const C = AlignmentType.CENTER;
  const comPonto = (texto) => (/[.!?]$/.test(texto) ? texto : `${texto}.`);
  // "RNF07, RNF08, RNF20" vira "RNF07, RNF08 e RNF20".
  const emLista = (texto) => texto.replace(/, ([^,]+)$/, ' e $1');

  // ---------- a capa ----------
  const capa = [
    espaco(700),
    par('CENTRO UNIVERSITÁRIO MAURÍCIO DE NASSAU', { align: C, bold: true, size: 22, color: AZUL, after: 40 }),
    par('Bacharelado em Ciência da Computação', { align: C, size: 20 }),
    espaco(360),
    par(`GRUPO ${GRUPO}  ·  TURMA ${TURMA}`, { align: C, bold: true, size: 26, color: '2C5B8F', after: 220 }),
    par(PROJETO, { align: C, bold: true, size: 44, color: AZUL, after: 100 }),
    par('Plataforma de inteligência de crescimento para redes de parceiros', { align: C, size: 24, after: 40 }),
    par('em marketplaces regionais de delivery', { align: C, size: 24 }),
    espaco(320),
    par('ENTREGA FINAL', { align: C, bold: true, size: 30, color: '2C5B8F', after: 60 }),
    par(`O sistema na versão ${versao}: links, documentos, evidências, vídeos e como executar`, { align: C, size: 20 }),
    ...(rascunho ? [par('RASCUNHO — NÃO ENVIAR', { align: C, bold: true, size: 26, color: VERMELHO, before: 120 })] : []),
    espaco(360),
    par('EQUIPE', { align: C, bold: true, size: 20, color: CINZA_TEXTO, after: 100 }),
    ...EQUIPE.map(([nome, matricula, papel]) => par([
      { t: nome, b: true }, `  —  ${matricula}  —  `, { t: papel, c: CINZA_TEXTO },
    ], { align: C, size: 20, after: 50 })),
    espaco(320),
    par('Projeto Integrador', { align: C, bold: true, size: 21, after: 60 }),
    par('Fábrica de Software  ·  Prof.ª Pryscilla Gonçalves', { align: C, size: 20, after: 40 }),
    par('Tópicos Avançados  ·  Prof. Antenor Parnaíba', { align: C, size: 20, after: 220 }),
    par('2026.2', { align: C, bold: true, size: 22 }),
    quebra(),
  ];

  // ---------- 1. O projeto ----------
  const projeto = [
    h1('1. O projeto'),
    par(
      'O time comercial de uma rede de delivery acompanha de perto os maiores parceiros e quase não vê os outros. O GIH '
      + 'recebe o relatório semanal da rede e mostra quem cresce e quem cai. Uma rede neural treinada pela equipe prevê o '
      + 'faturamento e o risco de cada parceiro. Com essa previsão, um otimizador escrito pela equipe escolhe quem recebe '
      + 'cada ação da campanha, dentro do orçamento e das cotas, em CPU paralela ou em GPU, com o mesmo plano nas duas. Um '
      + 'modelo de linguagem que roda na própria máquina redige as mensagens e responde ao assistente, mas não calcula '
      + 'nenhum número. Nada é enviado sem a aprovação de um gestor.',
    ),
    par([
      { t: 'O caminho dos dados: ', b: true },
      'relatório → segmentos e ranking → previsão → plano da campanha → mensagens. A API orquestra as etapas, e cada uma '
      + 'grava o resultado no banco, de onde a seguinte lê. É aí que as duas disciplinas se encontram:',
    ]),
    tabela([CW / 2, CW / 2], [
      ['Fábrica de Software', 'Tópicos Avançados'],
      [
        [
          [`Requisitos: ${rf.feitos} de ${rf.total} funcionais implementados, e as regras de negócio RN01 a RN12`],
          ['A API em Python (FastAPI), com o controle de acesso por perfil e a trilha de auditoria'],
          ['O banco PostgreSQL 16, criado pelas migrações (Alembic)'],
          ['A interface em React, com as telas medidas no navegador'],
          [`Os testes: ${milhar(total('total'))} automáticos e os casos executados pela tela`],
          [`Os documentos, os manuais e as versões: rc.1, rc.2 e ${versao}`],
        ],
        [
          ['A rede neural (PyTorch), que prevê o faturamento e o risco de queda'],
          ['O otimizador genético, escrito pela equipe em C++'],
          ['O OpenMP, que divide a busca entre os núcleos da CPU'],
          ['O CUDA, que roda a mesma busca na GPU, com a população na placa'],
          ['O benchmark dos quatro modos na própria tela, com o mesmo plano'],
          ['O assistente, com um modelo de linguagem local e a guarda que recusa número inventado'],
        ],
      ],
    ]),
    espaco(60),
  ];

  // ---------- 2. Os 11 itens ----------
  const itens = [
    ['Sistema completo e funcional',
      `Atendido. A versão ${versao} passou na rodada pela tela (${edge.passaram} de ${edge.total} casos no Edge e `
      + `${chrome.passaram} de ${chrome.total} no Chrome) e na instalação do zero pela tag`, 'release'],
    ['Todas as funcionalidades previstas',
      `Atendido: ${rf.feitos} de ${rf.total} requisitos funcionais. Dos ${rnf.total} não funcionais, ${rnf.atendidos} `
      + `atendidos, ${rnf.emParte} em parte e ${rnf.emAberto} em aberto, cada um com o motivo`, 'rastreabilidade'],
    ['IA e/ou otimização integrada',
      'Atendido: a rede neural, o otimizador em C++ com OpenMP e CUDA e o assistente local. A API chama os três, e as '
      + 'telas mostram os resultados', 'medicoes'],
    ['Código completo, organizado e atualizado no GitHub',
      `Atendido: o repositório público, com a tag ${tag} e o Release`, 'tag'],
    ['Banco de dados e instruções de instalação e execução',
      'Atendido: o modelo do banco, as migrações e o README, com a instalação e a execução', 'banco'],
    ['Documentação técnica', `Atendido: o documento da versão ${versao} e o Manual Técnico`, 'documentacao-tecnica'],
    ['Manual do Usuário', `Atendido: o manual da versão ${versao}, tela por tela`, 'manual-do-usuario'],
    ['Evidências dos testes',
      `Atendido: ${milhar(total('total'))} testes automáticos (${milhar(total('passaram'))} passaram, ${total('pulados')} `
      + `pulados e nenhum falhou), os casos pela tela e a instalação da tag`, 'testes'],
    ['Correções e complementações pedidas nos feedbacks',
      `${resolvidas} das 13 resolvidas, ${dev.emParte} em parte e ${dev.emAberto} em aberto, com o motivo (seção 6)`, 'devolutivas'],
    ['Vídeo horizontal', links['video-horizontal'] ? 'Publicado no YouTube (seção 7)' : 'Falta publicar', 'video-horizontal'],
    ['Vídeo vertical',
      links['video-vertical'] ? marcacoes.item : 'Falta publicar', 'video-vertical'],
  ];
  const lista = [
    h1('2. Os 11 itens do comunicado de 01/12'),
    par([
      'Os links do repositório mostram o caminho do arquivo e, entre parênteses, a versão: ',
      { t: tag, b: true }, ' é a tag entregue, e ', { t: 'main', b: true },
      ` guarda o que foi gravado depois dela, como os PDFs da versão ${versao} e as evidências. O repositório é `,
      { link: 'tag', t: repositorio.replace(/^https:\/\//, '') }, '.',
    ], { size: 19 }),
    tabela([420, 2500, 4118, 2600], [
      ['Nº', 'Item', 'Situação', 'Onde conferir'],
      ...itens.map(([item, situacao, chave], i) => [String(i + 1), item, situacao, { link: chave }]),
    ]),
    espaco(60),
  ];

  // ---------- 3. O repositório ----------
  const repositorioSecao = [
    h1('3. O repositório e a versão'),
    par([{ t: 'Repositório: ', b: true }, { link: 'tag', t: repositorio }]),
    par([
      { t: 'Versão entregue: ', b: true },
      `${versao}, na tag `, { link: 'tag', t: tag }, `, que aponta para o commit ${dados.commit.slice(0, 7)}. `,
      'O ', { link: 'release', t: `Release ${tag}` }, ' descreve a versão, e ', { link: 'commits' },
      ' mostram o histórico, com o coautor de cada commit.',
    ]),
    par([
      `Depois da tag, só entraram textos, evidências, PDFs e os scripts que geram os documentos: o produto daqui é igual ao da ${tag}, arquivo por arquivo `
      + '(o registro do produto confere a API, as migrações, a interface, o núcleo, o modelo e o Compose).',
    ], { size: 19, color: CINZA_TEXTO }),
  ];

  // ---------- 4. Os documentos ----------
  const documentos = [
    h1(`4. Os documentos da versão ${versao}`),
    tabela([2500, 4338, 2800], [
      ['Documento', 'O que tem', 'Link'],
      ['Manual Técnico (PDF)', 'Arquitetura, tecnologias, banco, instalação, configuração, execução, APIs, IA e otimização, '
        + 'testes, manutenção e limitações', { link: 'manual-tecnico' }],
      ['Manual do Usuário (PDF)', 'Perfis, acesso, cada tela, passo a passo, cadastros, relatórios, mensagens e glossário',
        { link: 'manual-do-usuario' }],
      ['Modelo do banco de dados', 'Os diagramas entidade-relacionamento, cada tabela, as restrições e os índices. As '
        + 'migrações criam o banco sozinhas, a cada subida', [[{ link: 'banco' }], [{ link: 'migracoes' }]]],
      ['Arquitetura e decisões', 'As camadas, o caminho dos dados e as decisões registradas (ADRs)', { link: 'arquitetura' }],
      ['Instalação e execução', 'Os requisitos, a instalação, o primeiro acesso, a GPU e o assistente. O guia de operação '
        + 'traz o resto: testes, medições e administração', [[{ link: 'instalacao' }], [{ link: 'guia-de-operacao' }]]],
      ['Documentação técnica final (PDF)', 'A arquitetura, o modelo de dados, as classes e os serviços e os resultados '
        + 'medidos, num documento só', { link: 'documentacao-tecnica' }],
    ]),
    espaco(60),
  ];

  // ---------- 5. As evidências ----------
  const resumoDasSuites = suites.map((s) => {
    const pulados = Number(s.pulados) ? `, ${s.pulados} pulados` : '';
    return `${s.suite.replace(/ \(.*\)$/, '')}: ${milhar(s.passaram)} de ${milhar(s.total)}${pulados}`;
  }).join(' · ');
  const evidencias = [
    h1('5. As evidências dos testes'),
    par(`As suítes, a rodada e a instalação foram registradas por script no commit da tag ${tag}, e nenhuma registra falha.`, { size: 19 }),
    tabela([2500, 4638, 2500], [
      ['Evidência', 'Resultado', 'Link'],
      ['O plano de testes', 'A estratégia, os níveis de teste e o catálogo dos casos executados pela tela', { link: 'plano-de-testes' }],
      ['As quatro suítes automáticas', `${resumoDasSuites}. Nenhum teste falhou. O otimizador rodou na GPU (${dados.gpu})`,
        { link: 'testes' }],
      ['A rodada pela tela e de ponta a ponta', [
        [`Casos: ${edge.passaram} de ${edge.total} no Edge e ${chrome.passaram} de ${chrome.total} no Chrome`],
        [`Ponta a ponta: ${verificacao}`],
        [`Dados inválidos: ${validacoes}. Permissões: ${permissoes}. Regras de negócio: ${regras}. Persistência: ${persistencia}`],
        [`Telas: ${telas.total} telas, sem rolagem lateral nem violação do axe; ${telas.pares} de ${telas.pares} pares de cores no contraste`],
      ], { link: 'rodada' }],
      ['A instalação do zero pela tag',
        `${instalacao.resultado}, num clone novo da ${instalacao.referencia} e ${instalacao.semCache ? 'sem o cache do Docker' : 'com o cache do Docker'}, em ${instalacao.quando}`,
        { link: 'instalacao-da-tag' }],
      ['A Parte XII do documento da Sprint 12', 'A versão final, a verificação, o congelamento, o ensaio e os vídeos',
        { link: 'sprint12' }],
    ]),
    espaco(40),
    par([
      'Dois testes dependem de pessoas de fora do código e seguem em aberto: a instalação só com o README, por quem não '
      + 'escreveu o sistema (', { link: 'instalacao-por-terceiro' }, '), e o uso sem treinamento (', { link: 'uso-sem-treinamento' },
      '). Por script, a instalação pela tag passou.',
    ], { size: 19, color: CINZA_TEXTO }),
  ];

  // ---------- 6. As devolutivas ----------
  const abertas = dev.obs.filter((o) => o.situacao !== 'Resolvida' && o.situacao !== 'Resolvida de outro modo');
  const feedbacks = [
    h1('6. As correções pedidas nos feedbacks'),
    par([
      `A equipe recebeu 13 observações nas devolutivas das Sprints 01 a 04: ${dev.resolvidas} estão resolvidas, `
      + `${dev.deOutroModo} foi resolvida de outro modo, ${dev.emParte} está em parte e ${dev.emAberto} estão em aberto. `
      + 'O que foi feito em cada uma, e onde conferir, está em ', { link: 'devolutivas' }, '.',
    ]),
    tabela([700, 6438, 2500], [
      ['Sprint', 'Observação', 'Situação'],
      ...dev.obs.map((o) => [o.sprint, o.observacao, o.situacao]),
    ], { tamanho: 16 }),
    espaco(40),
    ...abertas.map((o) => par([{ t: `${o.observacao} (${o.situacao.toLowerCase()}): `, b: true }, comPonto(o.feito)], { size: 18, after: 60 })),
    par(`Os números da autoria e das revisões foram lidos do GitHub em ${dev.lidoEm}.`, { size: 18, color: CINZA_TEXTO }),
  ];

  // ---------- 7. Os vídeos ----------
  // O link fica na linha do título: o documento cabe em 5 páginas, sem uma sexta quase vazia.
  const video = (chave, titulo, detalhe) => [
    par([{ t: `${titulo}: `, b: true }, { link: chave }], { after: 30, keepNext: true }),
    par(detalhe, { size: 19, after: 120, color: CINZA_TEXTO }),
  ];
  const videos = [
    h1('7. Os vídeos'),
    ...video('video-horizontal', 'Vídeo horizontal (YouTube)',
      'A equipe, o problema e a solução, a arquitetura, o sistema funcionando, a IA, o uso do CUDA e os resultados.'),
    ...video('video-vertical', 'Vídeo vertical (Instagram)',
      `A divulgação do GIH como produto: o problema, a solução e os diferenciais${marcacoes.detalhe}`),
  ];

  // ---------- 8. Como executar ----------
  const executar = [
    h1('8. Como executar'),
    par([
      'Para avaliar, basta o Docker (no Windows, o Docker Desktop com o WSL2) e o Git. São cerca de 5 GB de disco e '
      + `8 GB de memória. A versão entregue é a tag ${tag}. No Windows, clone numa pasta de caminho curto, como C:\\gih.`,
    ]),
    ...comando([
      `git clone --branch ${tag} ${repositorio}.git`,
      'cd gih-fabrica-de-software',
      'cp .env.example .env',
      'docker compose up -d',
      'docker compose exec api python -m app.cli popular-demonstracao',
    ]),
    par([
      'A primeira subida leva alguns minutos. A aplicação abre em ', { t: 'http://localhost:5173', b: true },
      ', e a documentação de cada rota da API, em http://localhost:8000/api/docs. O último comando cria uma base de '
      + 'demonstração, com 500 parceiros e 12 semanas, e treina o modelo.',
    ]),
    h2('Com a GPU e com o assistente'),
    par('Com uma placa NVIDIA, o otimizador roda em CUDA. Sem ela, o sistema usa a CPU paralela e a tela da Campanha diz por quê:'),
    ...comando(['docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build']),
    par('O assistente sobe num perfil à parte. A primeira vez baixa cerca de 13 GB, e a primeira resposta leva perto de 45 s:'),
    ...comando(['docker compose -f docker-compose.yml -f docker-compose.gpu.yml --profile assistente up -d --build']),
    h2('O primeiro acesso'),
    par('Para avaliar, crie o seu próprio usuário. A senha é digitada no terminal, duas vezes, e o perfil Gestor abre tudo o '
      + 'que a avaliação precisa:'),
    ...comando(['docker compose exec api python -m app.cli criar-usuario --login avaliador --nome "Avaliador"']),
    par('A senha do administrador é sorteada na primeira subida e aparece uma única vez no log, com a frase "Senha sorteada" '
      + '(docker compose logs api). Ela pode ser trocada em Minha conta.'),
    h2('Por que não há endereço público nem senha publicada'),
    par(
      'O sistema não fica na internet, de propósito: todas as portas ficam presas à própria máquina (RNF30). Com a tela de '
      + 'entrada ao alcance de qualquer pessoa, cinco senhas erradas de um estranho bloqueariam a entrada de todos, porque o '
      + 'bloqueio é por origem (RNF11). E o repositório é público: uma senha escrita aqui, ou no código, valeria em toda '
      + 'instalação que esquecesse de trocá-la. Por isso, quem avalia instala o sistema na própria máquina e cria a própria '
      + 'conta. Para usar de outro aparelho, há o acesso por rede privada, descrito no guia de operação.',
    ),
  ];

  // ---------- 9. Observações técnicas ----------
  const observacoes = [
    h1('9. Observações técnicas'),
    h2('Os dados são fictícios'),
    par(
      'Toda a base é sintética, gerada pelo próprio sistema. Nenhum dado real de empresa ou pessoa entrou no projeto (RNF29). '
      + 'Os resultados da rede neural valem para essa base: numa rede de verdade, seria preciso treinar e medir de novo.',
    ),
    h2('Os resultados'),
    par(dados.numeros.contexto, { size: 19 }),
    tabela([1900, 7738], [['Número', 'O que é'], ...dados.numeros.numeros]),
    espaco(60),
    h2('As limitações'),
    par([
      'A lista completa, cada uma com o motivo, está no ', { link: 'limitacoes', t: 'Manual Técnico' }, '. As principais: o ganho '
      + 'do plano é uma estimativa, feita com os valores do catálogo; nas campanhas pequenas, a GPU demora mais para começar '
      + 'do que ganha; o sistema não envia as mensagens nem recebe dados dos aplicativos; e o assistente precisa da GPU para '
      + `responder rápido. Dos requisitos não funcionais, os ${emLista(rnf.quaisEmParte)} estão em parte, e o ${rnf.quaisEmAberto}, em aberto. `
      + 'O que falta em cada um está na ', { link: 'rastreabilidade', t: 'rastreabilidade' }, '.',
    ]),
    h2('Por que CUDA, e não OpenCL'),
    par(
      `A disciplina recomendou o CUDA, e a máquina da equipe tem uma placa NVIDIA (${dados.gpu}). Com ele, o kernel é `
      + 'compilado pelo nvcc ao lado do C++ do OpenMP, e o resultado na GPU confere com o da CPU (ADR-006). O OpenCL, a '
      + 'alternativa aberta, ficou registrado no risco R1 e na ADR-005: só faria sentido se a placa NVIDIA saísse do caminho. '
      + 'O CUDA Toolkit é gratuito, mas não é aberto, e é a exceção registrada à regra de usar só software livre. Numa máquina '
      + 'sem GPU, o sistema roda o mesmo plano na CPU paralela (RNF06).',
    ),
    ...(config.links_abertos_em
      ? [par(`Todos os links deste documento foram abertos, um a um, em ${config.links_abertos_em}.`, { size: 18, color: CINZA_TEXTO, before: 120 })]
      : []),
  ];

  const children = [
    ...capa, ...projeto, ...lista, ...repositorioSecao, ...documentos, ...evidencias,
    ...feedbacks, ...videos, ...executar, ...observacoes,
  ];
  if (rascunho && problemas.length) {
    children.push(quebra(), h1('Rascunho: o que falta'), ...problemas.map((pr) => par(pr, { size: 18, color: VERMELHO, after: 40 })));
  }

  return new Document({
    creator: `Grupo ${GRUPO} — Equipe GIH`,
    title: `Entrega final — ${PROJETO}`,
    description: `Entrega final, versão ${versao} — Fábrica de Software e Tópicos Avançados, 2026.2`,
    styles: { default: { document: { run: { font: 'Calibri', size: 20 } } } },
    sections: [{
      properties: {
        page: {
          margin: {
            top: convertMillimetersToTwip(20), bottom: convertMillimetersToTwip(20),
            left: convertMillimetersToTwip(20), right: convertMillimetersToTwip(20),
          },
        },
      },
      footers: {
        default: new Footer({
          children: [new Paragraph({
            alignment: AlignmentType.CENTER,
            children: [new TextRun({
              children: [`Growth Intelligence Hub · Grupo ${GRUPO} · Turma ${TURMA} · Entrega final · `, PageNumber.CURRENT],
              size: 16, color: '8A97A8', font: 'Calibri',
            })],
          })],
        }),
      },
      children,
    }],
  });
}

// ---------- a geração ----------

const git = (...args) => execFileSync('git', args, { cwd: RAIZ, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });

function existeNoGit(ref, caminho) {
  try {
    git('cat-file', '-e', `${ref}:${caminho}`);
    return true;
  } catch {
    return false;
  }
}

/** Os números e as conferências de versão, das evidências e dos documentos. */
function lerDados(config, { rascunho }) {
  const problemas = [];
  const ler = (arquivo) => fs.readFileSync(path.join(RAIZ, arquivo), 'utf8');
  const e = leitores(ENTREGA, { rascunho });

  const commit = commitDaTag(config.tag);
  if (!commit) throw new Error(`A tag ${config.tag} não existe neste clone.`);
  const versaoDaTag = produto.versao(config.tag);
  if (versaoDaTag !== config.versao) problemas.push(`a ${config.tag} é da versão ${versaoDaTag}, e o links.json diz ${config.versao}`);

  const registro = e.json('produto.json');
  if (registro.commit !== commit) {
    problemas.push(`as evidências da ${ENTREGA} são do commit ${registro.commit.slice(0, 7)}, e a ${config.tag} é o ${commit.slice(0, 7)}`);
  }
  const naTag = produto.diferencas(registro, config.tag);
  if (naTag.length) problemas.push(`o produto das evidências não é o da ${config.tag}: ${naTag.join(', ')}`);
  const aqui = produto.diferencas(registro, 'HEAD');
  if (aqui.length) problemas.push(`o produto deste commit não é igual ao da ${config.tag}: ${aqui.join(', ')}`);

  const instalacao = e.instalacao();
  if (instalacao.referencia !== config.tag || instalacao.versao !== config.versao || !commit.startsWith(instalacao.commit)) {
    problemas.push(`a instalação registrada é da ${instalacao.referencia} (${instalacao.versao}, ${instalacao.commit}), e não da ${config.tag}`);
  }
  const [, commitDosTestes] = e.achar('testes.txt', /no commit ([0-9a-f]{7,40})/);
  if (!commit.startsWith(commitDosTestes)) problemas.push(`os testes registrados são do commit ${commitDosTestes}, e não do da ${config.tag}`);

  problemas.push(...conferirEquipe({ 'docs/06-equipe-e-processo.md': ler('docs/06-equipe-e-processo.md'), README: ler('README.md') }));

  return {
    problemas,
    dados: {
      commit,
      suites: e.suites(),
      edge: e.casos(),
      chrome: e.casos('casos-chrome.json'),
      instalacao,
      verificacao: e.aprovado('verificacao.txt', 'verificações passaram').replace(/^As /, ''),
      validacoes: e.aprovado('validacoes.txt'),
      permissoes: e.aprovado('permissoes.txt'),
      persistencia: e.aprovado('persistencia.txt'),
      regras: e.aprovado('medicoes/regras.md'),
      telas: e.telas(),
      gpu: e.achar('testes.txt', /GPU: (NVIDIA .+?) \(/)[1],
      requisitos: requisitos(ler('docs/11-rastreabilidade.md')),
      devolutivas: devolutivas(ler('docs/devolutivas.md')),
      numeros: numerosPrincipais(ler('docs/banca.md')),
    },
  };
}

async function main() {
  const rascunho = process.argv.includes('--rascunho');
  const config = JSON.parse(fs.readFileSync(LINKS, 'utf8'));
  const { problemas, dados } = lerDados(config, { rascunho });
  problemas.push(...conferirLinks(config, { existe: existeNoGit }));
  problemas.push(...conferirMarcacoes(config));
  if (!config.links_abertos_em || !/^\d{2}\/\d{2}\/\d{4}$/.test(config.links_abertos_em)) {
    problemas.push('links_abertos_em: abra cada link, num aparelho sem login, e registre a data (dd/mm/aaaa)');
  }

  if (problemas.length && !rascunho) {
    throw new Error(`O documento não pode ser enviado assim:\n- ${problemas.join('\n- ')}`);
  }
  const nome = `GRUPO-${GRUPO}-GIH-ENTREGA-FINAL${rascunho ? '-RASCUNHO' : ''}.docx`;
  const saida = path.join(ENTREGAS, nome);
  const buffer = await Packer.toBuffer(criarDocumento({ config, dados, rascunho, problemas }));
  fs.mkdirSync(ENTREGAS, { recursive: true });
  fs.writeFileSync(saida, buffer);
  console.log(`gerado: docs/entregas/${nome} (${(buffer.length / 1024).toFixed(0)} KB)`);
  if (rascunho) {
    console.log(problemas.length ? `Rascunho. Falta resolver:\n- ${problemas.join('\n- ')}` : 'Rascunho, sem pendências: gere sem --rascunho.');
  }
}

if (require.main === module) {
  main().catch((erro) => {
    console.error(`Não gerei a entrega final. ${erro.message}`);
    process.exit(1);
  });
}

module.exports = {
  EQUIPE, TURMA, OBRIGATORIOS, PROFESSORES,
  conferirLink, conferirLinks, conferirEquipe, devolutivas, requisitos, numerosPrincipais, rotulo,
  marcacoesNoInstagram, conferirMarcacoes, textosDasMarcacoes,
};
