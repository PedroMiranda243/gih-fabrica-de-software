/**
 * As imagens dos manuais: PNG ou JPEG, com a legenda junto e o texto alternativo.
 *
 * Separado de `figuras.js`, que as partes entregues usam: aquele só lê PNG, e
 * mudá-lo poderia mudar o que já foi entregue. O que este acrescenta:
 *
 * - **JPEG.** As capturas dos manuais são JPEG, para o PDF caber no envio.
 * - **Texto alternativo**, que o leitor de tela lê no lugar da figura.
 * - **A figura na mesma página da legenda** (`keepNext`).
 * - **Um teto de altura**, para caber mais de uma tela por página.
 */
const fs = require('fs');
const path = require('path');
const { AlignmentType, ImageRun, Paragraph } = require('docx');
const { legenda } = require('./figuras');

// A largura útil da página (170 mm) e uma altura que deixa espaço para a legenda, a 96 dpi.
const LARGURA_MAXIMA = 642;
const ALTURA_MAXIMA = 790;

/** O formato e as dimensões de um PNG ou de um JPEG, lidos do próprio arquivo. */
function dimensoes(dados, nome = 'a imagem') {
  if (dados.length > 24 && dados.readUInt32BE(0) === 0x89504e47) {
    return { tipo: 'png', largura: dados.readUInt32BE(16), altura: dados.readUInt32BE(20) };
  }
  if (dados.length > 4 && dados.readUInt16BE(0) === 0xffd8) {
    // Anda de marcador em marcador até o início do quadro (SOF), que traz o tamanho.
    for (let i = 2; i < dados.length - 9;) {
      if (dados[i] !== 0xff) { i += 1; continue; }
      const m = dados[i + 1];
      if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) {
        return { tipo: 'jpg', largura: dados.readUInt16BE(i + 7), altura: dados.readUInt16BE(i + 5) };
      }
      // 0xff de preenchimento e os marcadores sem corpo (RST, SOI) não têm tamanho.
      if (m === 0xff) { i += 1; continue; }
      if ((m >= 0xd0 && m <= 0xd8) || m === 0x01) { i += 2; continue; }
      i += 2 + dados.readUInt16BE(i + 2);
    }
  }
  throw new Error(`${nome} não é um PNG nem um JPEG legível.`);
}

/** O tamanho na página, sem deformar: cabe na largura pedida e no teto de altura. */
function medir({ largura, altura }, limiteLargura, limiteAltura) {
  const escala = Math.min(
    Math.min(limiteLargura, LARGURA_MAXIMA) / largura,
    Math.min(limiteAltura, ALTURA_MAXIMA) / altura,
    1,
  );
  return { width: Math.round(largura * escala), height: Math.round(altura * escala) };
}

/**
 * A imagem com a legenda embaixo, na mesma página.
 * @param {string} arquivo o caminho do PNG ou do JPEG
 * @param {{legenda: string, alternativo: string, largura?: number, altura?: number}} opcoes
 */
function figura(arquivo, { legenda: texto, alternativo, largura = 600, altura = 430 }) {
  const nome = path.basename(arquivo);
  if (!fs.existsSync(arquivo)) throw new Error(`Falta a imagem ${nome} (${arquivo}).`);
  if (!texto || !alternativo) throw new Error(`A imagem ${nome} está sem legenda ou sem texto alternativo.`);
  const dados = fs.readFileSync(arquivo);
  const medidas = dimensoes(dados, nome);
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      keepNext: true,
      spacing: { before: 120, after: 60 },
      children: [new ImageRun({
        type: medidas.tipo,
        data: dados,
        transformation: medir(medidas, largura, altura),
        altText: { name: nome, title: texto, description: alternativo },
      })],
    }),
    legenda(texto),
  ];
}

module.exports = { dimensoes, medir, figura, LARGURA_MAXIMA, ALTURA_MAXIMA };
