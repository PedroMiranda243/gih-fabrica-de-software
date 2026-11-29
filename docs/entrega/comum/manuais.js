/**
 * Os dois manuais e a cópia congelada deles.
 *
 * Cada entrega lê a cópia que está na pasta dela, e nunca os arquivos vivos de
 * `docs/`: um manual corrigido depois mudaria uma parte já entregue. A cópia
 * repete os caminhos a partir de `docs/`, para as imagens citadas no texto
 * continuarem no mesmo lugar em relação a ele.
 *
 * O `manuais.json` guarda o hash de cada arquivo. `congelados()` confere todos
 * antes de entregar a cópia a quem monta o documento: um arquivo mudado, a mais
 * ou a menos para a geração.
 */
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const EVIDENCIAS = path.join(__dirname, '..', 'evidencias');

const MANUAIS = [
  { chave: 'usuario', arquivo: '15-manual-do-usuario.md', prefixo: 'mu', titulo: 'Manual do Usuário' },
  { chave: 'tecnico', arquivo: '16-manual-tecnico.md', prefixo: 'mt', titulo: 'Manual Técnico' },
];

/** O hash do conteúdo. O texto entra com LF: o git troca o fim de linha no Windows. */
function hash(caminho, dados) {
  const conteudo = /\.(md|json|txt)$/i.test(caminho)
    ? Buffer.from(dados.toString('utf8').replace(/\r\n/g, '\n'), 'utf8')
    : dados;
  return crypto.createHash('sha256').update(conteudo).digest('hex');
}

/** Os arquivos de uma pasta e das que estão dentro dela, com o caminho no estilo do git. */
function arquivosDe(pasta, base = pasta) {
  return fs.readdirSync(pasta, { withFileTypes: true }).flatMap((item) => {
    const caminho = path.join(pasta, item.name);
    return item.isDirectory() ? arquivosDe(caminho, base) : [path.relative(base, caminho).split(path.sep).join('/')];
  }).sort();
}

/**
 * A cópia congelada de uma entrega, já conferida.
 * @param {string} entrega a pasta dela, como `sprint11`
 */
function congelados(entrega, evidencias = EVIDENCIAS) {
  const registroEm = path.join(evidencias, entrega, 'manuais.json');
  const pasta = path.join(evidencias, entrega, 'manuais');
  if (!fs.existsSync(registroEm) || !fs.existsSync(pasta)) {
    throw new Error(`Faltam os manuais congelados de ${entrega}. Rode: node docs/entrega/congelar_manuais.js ${entrega}`);
  }
  const registro = JSON.parse(fs.readFileSync(registroEm, 'utf8'));
  const gravados = Object.keys(registro.arquivos).sort();
  const presentes = arquivosDe(pasta);
  const problemas = [
    ...gravados.filter((a) => !presentes.includes(a)).map((a) => `falta ${a}`),
    ...presentes.filter((a) => !gravados.includes(a)).map((a) => `sobra ${a}`),
    ...gravados
      .filter((a) => presentes.includes(a))
      .filter((a) => hash(a, fs.readFileSync(path.join(pasta, a))) !== registro.arquivos[a])
      .map((a) => `${a} não é o que foi congelado`),
  ];
  if (problemas.length) throw new Error(`Os manuais congelados de ${entrega} não conferem: ${problemas.join('; ')}.`);
  return {
    ...registro,
    manuais: MANUAIS.map((m) => ({ ...m, ...registro.manuais[m.chave], caminho: path.join(pasta, m.arquivo) })),
  };
}

module.exports = { MANUAIS, hash, arquivosDe, congelados };
