/**
 * Os testes do conversor dos manuais. Rode em docs/entrega: `npm test`.
 *
 * Cada teste monta um manual pequeno e lê o `document.xml` do .docx gerado. É o
 * que o Word recebe, e foi assim que se viu que imagem e link sumiam sem aviso.
 * O jszip vem com o docx: nenhuma dependência nova.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { test, beforeEach, after } = require('node:test');
const zlib = require('node:zlib');
const JSZip = require('jszip');
const { Document, Packer } = require('docx');

const { parte, ancora } = require('../comum/markdown');
const { dimensoes, medir } = require('../comum/imagens');
const { montarManual, imagensDe } = require('../comum/manual');
const { reiniciarContador } = require('../comum/figuras');

const PASTA = fs.mkdtempSync(path.join(os.tmpdir(), 'gih-manual-'));
after(() => fs.rmSync(PASTA, { recursive: true, force: true }));
beforeEach(() => reiniciarContador());

// ------------------------------------------------------------- as imagens de teste
function png(largura, altura) {
  const pedaco = (tipo, dados) => {
    const corpo = Buffer.concat([Buffer.from(tipo, 'ascii'), dados]);
    const tamanho = Buffer.alloc(4);
    tamanho.writeUInt32BE(dados.length);
    const soma = Buffer.alloc(4);
    soma.writeUInt32BE(zlib.crc32(corpo));
    return Buffer.concat([tamanho, corpo, soma]);
  };
  const cabecalho = Buffer.alloc(13);
  cabecalho.writeUInt32BE(largura, 0);
  cabecalho.writeUInt32BE(altura, 4);
  cabecalho[8] = 8;
  const linhas = Buffer.alloc((largura + 1) * altura);
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    pedaco('IHDR', cabecalho), pedaco('IDAT', zlib.deflateSync(linhas)), pedaco('IEND', Buffer.alloc(0)),
  ]);
}

/** Um JPEG só com os marcadores: o que interessa é achar o tamanho depois de outros blocos. */
function jpeg(largura, altura, sof = 0xc0) {
  const app0 = Buffer.from([0xff, 0xe0, 0x00, 0x04, 0x11, 0x22]);
  const dht = Buffer.from([0xff, 0xc4, 0x00, 0x03, 0x00]);
  const quadro = Buffer.from([0xff, 0xff, sof, 0x00, 0x0b, 8, 0, 0, 0, 0, 1, 0x11, 0]);
  quadro.writeUInt16BE(altura, 6);
  quadro.writeUInt16BE(largura, 8);
  return Buffer.concat([Buffer.from([0xff, 0xd8]), app0, dht, quadro, Buffer.alloc(12), Buffer.from([0xff, 0xd9])]);
}

fs.mkdirSync(path.join(PASTA, 'telas'));
fs.writeFileSync(path.join(PASTA, 'telas', 'entrar.png'), png(40, 20));
fs.writeFileSync(path.join(PASTA, 'telas', 'painel.jpg'), jpeg(1440, 900));

// --------------------------------------------------------------- os textos de teste
const USUARIO = `# 15 — Manual de teste

**Versão:** 1.0

## Como entrar

Abra o **endereço** e veja [a instalação](16-tecnico.md#instalação-do-zero) ou [o painel](#o-painel).
Há também [o guia](14-guia-de-operacao.md#acesso), [o README](../README.md) e [um site](https://exemplo.test/a).

![A tela de entrada, com o campo de login e o da senha](telas/entrar.png "A tela de entrada")

### A senha

| Situação | O que fazer |
|---|---|
| Esqueci | Fale com o administrador<br>da sua equipe |

## O painel

![O painel com os indicadores da semana](telas/painel.jpg "O painel da semana")
`;
const TECNICO = `# 16 — Técnico de teste

## Instalação do zero

Volte ao [manual do usuário](15-usuario.md).
`;
const arquivoDoUsuario = path.join(PASTA, '15-usuario.md');
const arquivoTecnico = path.join(PASTA, '16-tecnico.md');
fs.writeFileSync(arquivoDoUsuario, USUARIO.replace(/\n/g, '\r\n'));
fs.writeFileSync(arquivoTecnico, TECNICO);

async function abrir(blocos) {
  const buf = await Packer.toBuffer(new Document({ sections: [{ children: blocos }] }));
  const zip = await JSZip.loadAsync(buf);
  return {
    xml: await zip.file('word/document.xml').async('string'),
    ligacoes: await zip.file('word/_rels/document.xml.rels').async('string'),
    midias: Object.keys(zip.files).filter((n) => /^word\/media\/./.test(n)),
  };
}
const texto = (xml) => [...xml.matchAll(/<w:t(?: [^>]*)?>([^<]*)<\/w:t>|<w:br\/>/g)].map((m) => m[1] ?? '\n').join('');
const textoDosTitulos = (xml) => [...xml.matchAll(/<w:p>(?:(?!<\/w:p>).)*?<w:pStyle w:val="Heading(\d)"\/>(?:(?!<\/w:p>).)*?<\/w:p>/gs)]
  .map((m) => `${m[1]}:${texto(m[0])}`);
const montar = (extra = {}) => montarManual({
  arquivo: arquivoDoUsuario, nivel: 1, prefixo: 'mu', referencia: 'v9', titulos: [], ...extra,
});

// ------------------------------------------------------------------------ os testes
test('o manual começa no primeiro capítulo, numerado, no PDF próprio e na Parte XI', async () => {
  const titulos = [];
  const proprio = await abrir(montar({ titulos }));
  assert.deepEqual(textoDosTitulos(proprio.xml), ['1:1. Como entrar', '2:1.1 A senha', '1:2. O painel']);
  assert.ok(!texto(proprio.xml).includes('Versão:'), 'o cabeçalho do arquivo ficou de fora');
  assert.deepEqual(titulos.map((t) => [t.nivel, t.texto, t.marcador]), [
    [1, '1. Como entrar', 'mu_001'], [2, '1.1 A senha', 'mu_002'], [1, '2. O painel', 'mu_003'],
  ]);

  reiniciarContador();
  const naParte = await abrir(montar({ nivel: 2, base: [1] }));
  assert.deepEqual(textoDosTitulos(naParte.xml), ['2:1.1 Como entrar', '3:1.1.1 A senha', '2:1.2 O painel']);
});

test('fora os números dos títulos, o texto é o mesmo nos dois lugares', async () => {
  const semNumero = (xml) => texto(xml).replace(/(\d+\.)+\d* ?(?=[A-ZÀ-Ý])/g, '');
  const proprio = await abrir(montar());
  reiniciarContador();
  const naParte = await abrir(montar({ nivel: 2, base: [1], outros: [{ arquivo: arquivoTecnico, prefixo: 'mt' }] }));
  assert.equal(semNumero(proprio.xml), semNumero(naParte.xml));
});

test('a imagem entra com legenda, texto alternativo e sem se separar da legenda', async () => {
  const { xml, midias } = await abrir(montar());
  assert.equal(midias.length, 2);
  assert.ok(midias.some((n) => n.endsWith('.png')) && midias.some((n) => n.endsWith('.jpg')), midias.join());
  assert.ok(texto(xml).includes('Figura 1 — A tela de entrada'));
  assert.ok(texto(xml).includes('Figura 2 — O painel da semana'));
  assert.match(xml, /descr="O painel com os indicadores da semana"/);
  for (const p of xml.match(/<w:p>(?:(?!<\/w:p>).)*<w:drawing>.*?<\/w:p>/gs)) assert.match(p, /<w:keepNext\/>/);
});

test('cada link vai para o lugar certo, e o outro manual é interno quando está no mesmo documento', async () => {
  const proprio = await abrir(montar());
  assert.match(proprio.xml, /<w:bookmarkStart[^>]*w:name="mu_003"/);
  assert.match(proprio.xml, /<w:hyperlink[^>]*w:anchor="mu_003"/);
  for (const destino of [
    'https://github.com/PedroMiranda243/gih-fabrica-de-software/blob/v9/docs/16-tecnico.md#instala%C3%A7%C3%A3o-do-zero',
    'https://github.com/PedroMiranda243/gih-fabrica-de-software/blob/v9/docs/14-guia-de-operacao.md#acesso',
    'https://github.com/PedroMiranda243/gih-fabrica-de-software/blob/v9/README.md',
    'https://exemplo.test/a',
  ]) assert.ok(proprio.ligacoes.includes(`Target="${destino}"`), `falta o link ${destino}`);

  const outros = [{ arquivo: arquivoTecnico, prefixo: 'mt' }];
  const naParte = await abrir(montar({ nivel: 2, base: [1], outros }));
  assert.match(naParte.xml, /<w:hyperlink[^>]*w:anchor="mt_001"/);
  assert.ok(!naParte.ligacoes.includes('16-tecnico.md'), 'o outro manual está no mesmo documento');
});

test('o link para uma seção que não existe para a geração', () => {
  const quebrado = path.join(PASTA, 'quebrado.md');
  fs.writeFileSync(quebrado, '# X\n\n## A\n\nVeja [isto](#nao-existe).\n');
  assert.throws(() => montar({ arquivo: quebrado }), /não há a seção #nao-existe/);
  fs.writeFileSync(quebrado, '# X\n\n## A\n\nVeja [isto](16-tecnico.md#nada).\n');
  assert.throws(() => montar({ arquivo: quebrado, outros: [{ arquivo: arquivoTecnico, prefixo: 'mt' }] }), /não tem a seção #nada/);
});

test('a imagem que falta para a geração', () => {
  const semImagem = path.join(PASTA, 'sem-imagem.md');
  fs.writeFileSync(semImagem, '# X\n\n## A\n\n![Uma tela](telas/nada.png "Legenda")\n');
  assert.throws(() => montar({ arquivo: semImagem }), /Falta a imagem nada\.png/);
});

test('a quebra de linha na célula da tabela não some nem emenda as palavras', async () => {
  const { xml } = await abrir(montar());
  assert.ok(texto(xml).includes('administrador\nda sua equipe'), texto(xml));
});

test('o capítulo pedido começa no alto da página, e só ele', async () => {
  const { xml } = await abrir(montar({ novaPagina: (t) => t === 'O painel' }));
  assert.equal((xml.match(/<w:pageBreakBefore\/>/g) ?? []).length, 1);
});

const RECUSADOS = {
  'imagem no meio do texto': ['Veja ![uma tela](telas/entrar.png "L") aqui.', /sozinha num parágrafo/],
  'imagem numa lista': ['- um\n\n  ![uma tela](telas/entrar.png "L")', /(uma lista|mais de um parágrafo)/],
  'imagem numa tabela': ['| a |\n|---|\n| ![uma tela](telas/entrar.png "L") |', /sozinha num parágrafo/],
  'imagem sem legenda': ['![uma tela](telas/entrar.png)', /sem legenda/],
  'imagem sem texto alternativo': ['![](telas/entrar.png "Legenda")', /sem texto alternativo/],
  'HTML em bloco': ['<div>some</div>', /HTML/],
  'HTML na linha': ['Tecla <kbd>Esc</kbd>.', /HTML/],
  'dois parágrafos no mesmo item': ['- um\n\n  dois', /mais de um parágrafo/],
  'caixa de marcar': ['- [ ] fazer', /caixa de marcar/],
  'número no título': ['### 2.1 Entrar', /numera os títulos/],
  'número da figura no texto': ['Veja a Figura 3.', /sai da legenda/],
  'título fundo demais': ['##### Cinco', /quarto nível/],
  'diagrama sem marcador': ['```mermaid\nflowchart TD\n```', /sem o marcador/],
};
for (const [nome, [corpo, motivo]] of Object.entries(RECUSADOS)) {
  test(`modo estrito: recusa ${nome}`, () => {
    const arquivo = path.join(PASTA, 'recusado.md');
    fs.writeFileSync(arquivo, `# X\n\n## A\n\n${corpo}\n`);
    assert.throws(() => montar({ arquivo }), (e) => /^Modo estrito/.test(e.message) && motivo.test(e.message));
  });
}

test('modo estrito: o título que pula um nível é recusado', () => {
  const arquivo = path.join(PASTA, 'recusado.md');
  fs.writeFileSync(arquivo, '# X\n\n### Sem capítulo antes\n\n## A\n\n#### Pulou\n');
  // O "###" de antes do primeiro capítulo fica fora, com o cabeçalho.
  assert.doesNotThrow(() => montar({ arquivo }));
  assert.throws(
    () => parte('### B\n', { deslocamento: 0, legendas: {}, titulos: [], numeracao: { de: 2, ate: 3 } }),
    /pula um nível/,
  );
});

test('o comentário, a lista numerada e o bloco de código continuam valendo no modo estrito', async () => {
  const arquivo = path.join(PASTA, 'aceito.md');
  fs.writeFileSync(arquivo, '# X\n\n## A\n\n<!-- um aviso -->\n\n1. um\n2. dois\n   - dentro\n\n```bash\ndocker compose up\n```\n');
  const { xml } = await abrir(montar({ arquivo }));
  for (const t of ['1. ', '2. ', 'dentro', 'docker compose up']) assert.ok(texto(xml).includes(t), t);
});

test('sem as opções, o conversor continua como era', async () => {
  const titulos = [];
  const blocos = parte(
    '# Parte\n\n## 1. Um\n\nVeja [o guia](guia.md) e ![a tela](x.png "L").\n\n| a |\n|---|\n| um<br>dois |\n',
    { legendas: {}, titulos },
  );
  const { xml, ligacoes, midias } = await abrir(blocos);
  assert.deepEqual(titulos, [{ nivel: 1, texto: 'Parte' }, { nivel: 2, texto: '1. Um' }]);
  assert.ok(texto(xml).includes('Veja o guia e '), 'o link sai só como texto');
  assert.ok(texto(xml).includes('umdois'), 'a quebra da célula some, como sempre sumiu');
  assert.ok(!/hyperlink|bookmark|pageBreakBefore|w:u /.test(xml));
  assert.equal(midias.length, 0);
  assert.ok(!ligacoes.includes('guia.md'));
});

test('as âncoras são as do GitHub', () => {
  assert.equal(ancora('9. Telas e navegação'), '9-telas-e-navegação');
  assert.equal(ancora('O `.env` e a senha (RF07)'), 'o-env-e-a-senha-rf07');
  assert.equal(ancora('Sem GPU — e agora?'), 'sem-gpu--e-agora');
});

test('as dimensões vêm do arquivo, no PNG e nos dois tipos de JPEG', () => {
  assert.deepEqual(dimensoes(png(40, 20)), { tipo: 'png', largura: 40, altura: 20 });
  assert.deepEqual(dimensoes(jpeg(1440, 900)), { tipo: 'jpg', largura: 1440, altura: 900 });
  assert.deepEqual(dimensoes(jpeg(768, 1024, 0xc2)), { tipo: 'jpg', largura: 768, altura: 1024 });
  assert.throws(() => dimensoes(Buffer.from('não é imagem, é só um texto comprido')), /não é um PNG nem um JPEG/);
});

test('a imagem cabe na página sem deformar nem crescer', () => {
  assert.deepEqual(medir({ largura: 1440, altura: 900 }, 600, 430), { width: 600, height: 375 });
  assert.deepEqual(medir({ largura: 768, altura: 1024 }, 600, 430), { width: 323, height: 430 });
  assert.deepEqual(medir({ largura: 200, altura: 100 }, 600, 430), { width: 200, height: 100 });
  assert.deepEqual(medir({ largura: 4000, altura: 1000 }, 9999, 9999), { width: 642, height: 161 });
});

test('o diagrama usa mais espaço que a tela, para as letras não ficarem pequenas', async () => {
  const pasta = fs.mkdtempSync(path.join(PASTA, 'tamanhos-'));
  const arquivo = path.join(pasta, '16-tamanhos.md');
  const larguraEAltura = async (caminho, [largura, altura]) => {
    const imagem = path.join(pasta, caminho);
    fs.mkdirSync(path.dirname(imagem), { recursive: true });
    fs.writeFileSync(imagem, png(largura, altura));
    fs.writeFileSync(arquivo, `# Manual\n\n## Capítulo\n\n![O texto alternativo](${caminho} "A legenda")\n`);
    const { xml } = await abrir(montarManual({
      arquivo, nivel: 1, prefixo: 'm', referencia: 'v9', titulos: [],
    }));
    const [, cx, cy] = /<wp:extent cx="(\d+)" cy="(\d+)"/.exec(xml);
    return [Number(cx) / 9525, Number(cy) / 9525]; // de EMU para pixels
  };
  // Um diagrama largo usa toda a largura da página, e um alto, quase toda a altura.
  assert.deepEqual(await larguraEAltura('manual/telas/larga.png', [1284, 400]), [600, 187]);
  assert.deepEqual(await larguraEAltura('entrega/diagramas/largo.png', [1284, 400]), [642, 200]);
  assert.deepEqual(await larguraEAltura('manual/telas/alta.png', [800, 1580]), [218, 430]);
  assert.deepEqual(await larguraEAltura('entrega/diagramas/alto.png', [800, 1580]), [400, 790]);
});

test('as imagens de um manual saem na ordem em que aparecem', () => {
  assert.deepEqual(imagensDe(arquivoDoUsuario), ['telas/entrar.png', 'telas/painel.jpg']);
});
