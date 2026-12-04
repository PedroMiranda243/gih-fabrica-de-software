/**
 * Gera o Manual do Usuário e o Manual Técnico, cada um no seu documento.
 *
 * O texto e as imagens são os da **cópia congelada** da entrega, e quem monta é
 * a mesma `montarManual` da Parte XI. Por isso, o manual no PDF próprio e o que
 * está dentro do documento da entrega são o mesmo, com numeração e capa
 * diferentes. Os links para o repositório apontam para a tag da versão.
 *
 * Uso, da raiz do projeto, depois de congelar os manuais:
 *   node docs/entrega/congelar_manuais.js sprint12
 *   node docs/entrega/gerar_manuais.js sprint12
 *
 * Só os da Sprint 11 saem sem a versão no nome: a Parte XI tem links para eles, e
 * os PDFs deles não podem ser trocados. Os de qualquer outra entrega levam a versão,
 * como `GRUPO-18-GIH-MANUAL-TECNICO-1.0.0.docx`, e nunca ficam por cima daqueles.
 *
 * Depois, o PDF de cada um pelo Word (Arquivo > Exportar > Criar PDF).
 */
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, Footer, PageNumber, InternalHyperlink,
  convertMillimetersToTwip,
} = require('docx');

const { p, h1, espaco, quebra, AZUL } = require('./comum/estilos');
const { congelados } = require('./comum/manuais');
const { montarManual } = require('./comum/manual');
const { reiniciarContador } = require('./comum/figuras');

const GRUPO = '18';
const PROJETO = 'GROWTH INTELLIGENCE HUB (GIH)';
const ENTREGAS = path.join(__dirname, '..', 'entregas');
const CENTRO = AlignmentType.CENTER;

// Ordem alfabética por nome, como nas entregas.
const EQUIPE = [
  ['Ingryd Vitoria de Araújo Barbosa', '01642893'],
  ['João Pedro Nunes de França', '01626444'],
  ['Marcio Maycom', '01607574'],
  ['Pedro Miranda', '01607408'],
  ['Thiago José Falcão de Freitas', '01597267'],
];

// O que muda de um manual para o outro: o nome do arquivo e a frase da capa.
const DOCUMENTOS = {
  usuario: {
    nome: 'MANUAL-DO-USUARIO',
    frase: 'Como entrar, usar cada tela e resolver as situações mais comuns',
  },
  tecnico: {
    nome: 'MANUAL-TECNICO',
    frase: 'Da arquitetura e da instalação à operação e à manutenção',
  },
};

function capa(manual, versao) {
  const c = [
    espaco(1000),
    p('CENTRO UNIVERSITÁRIO MAURÍCIO DE NASSAU', { align: CENTRO, bold: true, size: 22, color: AZUL }),
    p('Bacharelado em Ciência da Computação', { align: CENTRO, size: 20 }),
    espaco(500),
    p(`GRUPO ${GRUPO}`, { align: CENTRO, bold: true, size: 26, color: '2C5B8F', after: 240 }),
    p(PROJETO, { align: CENTRO, bold: true, size: 44, color: AZUL, after: 100 }),
    p('Plataforma de inteligência de crescimento para redes de parceiros', { align: CENTRO, size: 24, after: 40 }),
    p('em marketplaces regionais de delivery', { align: CENTRO, size: 24 }),
    espaco(420),
    p(manual.titulo.toUpperCase(), { align: CENTRO, bold: true, size: 30, color: '2C5B8F', after: 60 }),
    p(DOCUMENTOS[manual.chave].frase, { align: CENTRO, size: 20, after: 40 }),
    p(`Para o sistema na versão ${versao}`, { align: CENTRO, size: 19, color: '5A6B7E' }),
    espaco(480),
    p('EQUIPE', { align: CENTRO, bold: true, size: 20, color: '5A6B7E', after: 100 }),
    ...EQUIPE.map(([nome, matricula]) => p(`${nome}  —  ${matricula}`, { align: CENTRO, size: 20, after: 50 })),
    espaco(420),
    p('Projeto Integrador', { align: CENTRO, bold: true, size: 21, after: 60 }),
    p('Fábrica de Software  ·  Prof.ª Pryscilla Gonçalves', { align: CENTRO, size: 20, after: 40 }),
    p('Tópicos Avançados  ·  Prof. Antenor Parnaíba', { align: CENTRO, size: 20 }),
    espaco(420),
    p('2026.2', { align: CENTRO, bold: true, size: 22 }),
  ];
  return [...c, quebra()];
}

/** O sumário: cada linha leva ao seu título. */
function sumario(titulos) {
  const linha = ({ nivel, texto, marcador }) => new Paragraph({
    spacing: nivel === 1 ? { before: 130, after: 50 } : { after: 30 },
    indent: nivel === 1 ? undefined : { left: 280 },
    children: [new InternalHyperlink({
      anchor: marcador,
      children: [new TextRun({
        text: texto, font: 'Calibri', bold: nivel === 1, size: nivel === 1 ? 20 : 18,
        color: nivel === 1 ? '2C5B8F' : undefined,
      })],
    })],
  });
  return [h1('Sumário'), ...titulos.filter((t) => t.nivel <= 2).map(linha)];
}

function documento(manual, children) {
  return new Document({
    creator: `Grupo ${GRUPO} — Equipe GIH`,
    title: `${manual.titulo} — ${PROJETO}`,
    description: `${DOCUMENTOS[manual.chave].frase} — Fábrica de Software e Tópicos Avançados, 2026.2`,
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
            alignment: CENTRO,
            children: [new TextRun({
              children: [`Growth Intelligence Hub · Grupo ${GRUPO} · ${manual.titulo} · `, PageNumber.CURRENT],
              size: 16, color: '8A97A8', font: 'Calibri',
            })],
          })],
        }),
      },
      children,
    }],
  });
}

/** O nome do arquivo. Os da Sprint 11, que a Parte XI cita, são os únicos sem a versão. */
function nomeDoArquivo(chave, entrega, versao) {
  if (!/^\d+\.\d+\.\d+(-rc\.\d+)?$/.test(versao)) throw new Error(`Versão inesperada nos manuais congelados: ${versao}.`);
  const sufixo = entrega === 'sprint11' ? '' : `-${versao}`;
  return `GRUPO-${GRUPO}-GIH-${DOCUMENTOS[chave].nome}${sufixo}.docx`;
}

async function main() {
  const entrega = process.argv[2] || 'sprint11';
  const copia = congelados(entrega);
  fs.mkdirSync(ENTREGAS, { recursive: true });
  for (const manual of copia.manuais) {
    reiniciarContador();
    const titulos = [];
    const corpo = montarManual({
      arquivo: manual.caminho,
      nivel: 1,
      prefixo: manual.prefixo,
      referencia: `v${copia.versao}`,
      titulos,
      // O primeiro capítulo começa depois do sumário, numa página nova. O glossário também:
      // sem isso, as últimas linhas dele ficavam sozinhas na última página.
      novaPagina: (texto) => texto === manual.capitulos[0] || texto === 'Glossário',
    });
    const children = [...capa(manual, copia.versao), ...sumario(titulos), ...corpo];
    const saida = path.join(ENTREGAS, nomeDoArquivo(manual.chave, entrega, copia.versao));
    const dados = await Packer.toBuffer(documento(manual, children));
    fs.writeFileSync(saida, dados);
    console.log(`gerado: docs/entregas/${path.basename(saida)}`);
    console.log(`        ${(dados.length / 1024).toFixed(0)} KB · ${titulos.filter((t) => t.nivel === 1).length} capítulos · ${manual.figuras} figuras`);
  }
}

main().catch((erro) => {
  console.error(`Não gerei os manuais. ${erro.message}`);
  process.exit(1);
});
