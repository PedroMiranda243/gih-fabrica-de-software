/**
 * Os títulos da Parte XI em diante.
 *
 * Os de `estilos.js` são das partes entregues, e mudá-los mudaria essas partes.
 * Estes ficam na mesma página do parágrafo seguinte (`keepNext`) e podem começar
 * no alto da próxima página. `novaPagina` faz isso pelo próprio título, e não
 * por um `quebra()` antes dele: quando o texto anterior acaba no fim da página,
 * a quebra vai para a seguinte e deixa uma página em branco.
 *
 * Com `marcador`, outro ponto do documento pode levar a este título.
 */
const { Bookmark, HeadingLevel, Paragraph, TextRun } = require('docx');
const { AZUL } = require('./estilos');

const titulo = (heading, size, before, after, color = AZUL) => (texto, { novaPagina = false, marcador } = {}) => {
  const trecho = new TextRun({ text: texto, bold: true, size, color, font: 'Calibri' });
  return new Paragraph({
    heading,
    keepNext: true,
    pageBreakBefore: novaPagina || undefined,
    spacing: { before, after },
    children: [marcador ? new Bookmark({ id: marcador, children: [trecho] }) : trecho],
  });
};

module.exports = {
  h1: titulo(HeadingLevel.HEADING_1, 30, 360, 180),
  h2: titulo(HeadingLevel.HEADING_2, 24, 260, 120),
  h3: titulo(HeadingLevel.HEADING_3, 21, 200, 100, '2C5B8F'),
};
