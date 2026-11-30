/**
 * Um manual (`docs/15`, `docs/16`) como blocos do Word.
 *
 * **A mesma função monta o manual nos dois lugares**: inteiro dentro da Parte XI
 * e no PDF dele. Assim, o texto, as figuras e a ordem são os mesmos. Só mudam o
 * nível dos títulos, os números que vêm antes dos deles e o destino dos links
 * para o outro manual, que na Parte XI está no mesmo documento.
 *
 * O cabeçalho do arquivo (o título, a versão e os responsáveis) fica de fora: o
 * manual começa no primeiro capítulo (`##`), e quem chama põe a capa ou a
 * abertura. O modo estrito está sempre ligado: o que o conversor não sabe
 * converter para a geração (`markdown.js`).
 */
const fs = require('fs');
const path = require('path');
const { parte, ancorasDe } = require('./markdown');
const { figura, LARGURA_MAXIMA, ALTURA_MAXIMA } = require('./imagens');

const REPOSITORIO = 'https://github.com/PedroMiranda243/gih-fabrica-de-software';

// As letras de um diagrama encolhem com ele. Por isso, o diagrama usa toda a largura e pode
// ocupar a página inteira. As telas continuam menores, para caberem duas por página.
const TAMANHO_DO_DIAGRAMA = { largura: LARGURA_MAXIMA, altura: ALTURA_MAXIMA };
const ehDiagrama = (href) => /(^|\/)diagramas\//.test(href);

function ler(arquivo) {
  return fs.readFileSync(arquivo, 'utf8').replace(/\r\n/g, '\n');
}

/** Do primeiro capítulo em diante. */
function semCabecalho(texto, nome) {
  const inicio = texto.search(/^## /m);
  if (inicio < 0) throw new Error(`${nome} não tem nenhum capítulo (##).`);
  return texto.slice(inicio);
}

/**
 * Quem decide o destino de cada link do manual.
 * @param {string} nome o arquivo do manual, como `15-manual-do-usuario.md`
 * @param {string} referencia a etiqueta ou o ramo para onde os links do repositório apontam
 * @param {Map<string, Map<string, string>>} outros os manuais que estão no mesmo
 *   documento: o nome do arquivo, com as âncoras e os marcadores dele
 */
function destinos(nome, referencia, outros) {
  return (href, ancoras) => {
    if (/^https?:\/\//.test(href)) return { externo: href };
    const [arquivo, ancora = ''] = decodeURI(href).split('#');
    if (!arquivo || arquivo === nome) {
      const interno = ancoras.get(ancora);
      if (!interno) throw new Error(`${nome}: não há a seção #${ancora}.`);
      return { interno };
    }
    if (outros.has(arquivo)) {
      const doOutro = outros.get(arquivo);
      // Sem a seção, o link vai para o começo do outro manual.
      const interno = ancora ? doOutro.get(ancora) : [...doOutro.values()][0];
      if (!interno) throw new Error(`${nome}: ${arquivo} não tem a seção #${ancora}.`);
      return { interno };
    }
    // O manual fica em docs/, e os links dele são relativos a essa pasta.
    const caminho = path.posix.normalize(path.posix.join('docs', arquivo));
    if (caminho.startsWith('..')) throw new Error(`${nome}: o link ${href} sai do repositório.`);
    const tipo = caminho.endsWith('/') ? 'tree' : 'blob';
    return { externo: encodeURI(`${REPOSITORIO}/${tipo}/${referencia}/${caminho}${ancora ? `#${ancora}` : ''}`) };
  };
}

/**
 * Os blocos de um manual.
 * @param {object} opcoes
 * @param {string} opcoes.arquivo o caminho do Markdown
 * @param {string} [opcoes.imagens] a pasta de onde os caminhos das imagens partem; por padrão, a do arquivo
 * @param {number} opcoes.nivel o nível dos capítulos: 1 no PDF próprio, 2 na Parte XI
 * @param {number[]} [opcoes.base] os números antes dos do manual; na Parte XI, o da seção
 * @param {string} opcoes.prefixo o começo do nome dos marcadores, diferente em cada manual
 * @param {string} opcoes.referencia a etiqueta ou o ramo dos links para o repositório
 * @param {{arquivo: string, prefixo: string}[]} [opcoes.outros] os outros manuais do mesmo documento
 * @param {object} [opcoes.legendas] a legenda de cada diagrama
 * @param {Array} opcoes.titulos onde guardar os títulos, para o sumário
 * @param {(texto: string) => boolean} [opcoes.novaPagina] os capítulos no alto da página
 */
function montarManual({
  arquivo, imagens, nivel, base = [], prefixo, referencia, outros = [], legendas = {}, titulos, novaPagina,
}) {
  const nome = path.basename(arquivo);
  const pasta = imagens ?? path.dirname(arquivo);
  const ancorasDosOutros = new Map(outros.map((o) => [
    path.basename(o.arquivo), ancorasDe(semCabecalho(ler(o.arquivo), path.basename(o.arquivo)), o.prefixo),
  ]));
  return parte(semCabecalho(ler(arquivo), nome), {
    deslocamento: nivel - 2,
    legendas,
    titulos,
    estrito: true,
    numeracao: { base, de: nivel, ate: nivel + 1 },
    links: { prefixo, resolver: destinos(nome, referencia, ancorasDosOutros) },
    imagens: ({ href, alternativo, legenda }) => figura(
      path.join(pasta, decodeURI(href)),
      { alternativo, legenda, ...(ehDiagrama(href) ? TAMANHO_DO_DIAGRAMA : {}) },
    ),
    novaPagina: novaPagina && ((n, texto) => n === nivel && novaPagina(texto)),
  });
}

/** As imagens que um manual usa, pelos caminhos escritos nele. */
function imagensDe(arquivo) {
  return [...ler(arquivo).matchAll(/^!\[[^\]]*\]\(([^)\s]+)/gm)].map((m) => decodeURI(m[1]));
}

module.exports = { montarManual, imagensDe, REPOSITORIO };
