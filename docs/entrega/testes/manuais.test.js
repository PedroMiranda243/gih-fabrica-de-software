/**
 * Os testes da cópia congelada dos manuais e do registro do sistema.
 * Rode em docs/entrega: `npm test`.
 */
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { test, beforeEach, after } = require('node:test');

const { MANUAIS, hash, congelados } = require('../comum/manuais');
const produto = require('../registrar_produto');

const BASE = fs.mkdtempSync(path.join(os.tmpdir(), 'gih-congelados-'));
after(() => fs.rmSync(BASE, { recursive: true, force: true }));

const PASTA = path.join(BASE, 'sprint99', 'manuais');
const IMAGEM = Buffer.from([0xff, 0xd8, 0x0d, 0x0a, 0xff, 0xd9]);
const ARQUIVOS = {
  '15-manual-do-usuario.md': Buffer.from('# 15\n\n## Um\n'),
  '16-manual-tecnico.md': Buffer.from('# 16\n\n## Dois\n'),
  'manual/telas/painel.jpg': IMAGEM,
};

/** Uma entrega congelada e correta, refeita antes de cada teste. */
beforeEach(() => {
  fs.rmSync(path.join(BASE, 'sprint99'), { recursive: true, force: true });
  for (const [arquivo, dados] of Object.entries(ARQUIVOS)) {
    fs.mkdirSync(path.dirname(path.join(PASTA, arquivo)), { recursive: true });
    fs.writeFileSync(path.join(PASTA, arquivo), dados);
  }
  fs.writeFileSync(path.join(BASE, 'sprint99', 'manuais.json'), JSON.stringify({
    versao: '9.9.9',
    commit: 'abc',
    manuais: {
      usuario: { capitulos: ['Um'], figuras: 1 },
      tecnico: { capitulos: ['Dois'], figuras: 0 },
    },
    arquivos: Object.fromEntries(Object.entries(ARQUIVOS).map(([a, d]) => [a, hash(a, d)])),
  }));
});

test('a cópia correta é entregue com o que o gerador precisa', () => {
  const copia = congelados('sprint99', BASE);
  assert.equal(copia.versao, '9.9.9');
  assert.deepEqual(copia.manuais.map((m) => m.chave), MANUAIS.map((m) => m.chave));
  assert.deepEqual(copia.manuais[0].capitulos, ['Um']);
  assert.equal(copia.manuais[0].figuras, 1);
  assert.ok(copia.manuais.every((m) => fs.existsSync(m.caminho)));
});

test('um texto mudado é recusado, com o nome do arquivo', () => {
  fs.appendFileSync(path.join(PASTA, '16-manual-tecnico.md'), 'mais uma linha\n');
  assert.throws(() => congelados('sprint99', BASE), /16-manual-tecnico\.md não é o que foi congelado/);
});

test('uma imagem trocada, faltando ou a mais é recusada', () => {
  const imagem = path.join(PASTA, 'manual', 'telas', 'painel.jpg');
  fs.writeFileSync(imagem, Buffer.from([0xff, 0xd8, 0x00, 0xff, 0xd9]));
  assert.throws(() => congelados('sprint99', BASE), /painel\.jpg não é o que foi congelado/);

  fs.rmSync(imagem);
  assert.throws(() => congelados('sprint99', BASE), /falta manual\/telas\/painel\.jpg/);

  fs.writeFileSync(imagem, IMAGEM);
  fs.writeFileSync(path.join(PASTA, 'manual', 'telas', 'sobra.jpg'), IMAGEM);
  assert.throws(() => congelados('sprint99', BASE), /sobra manual\/telas\/sobra\.jpg/);
});

test('sem a cópia, o erro diz como criá-la', () => {
  assert.throws(() => congelados('sprint98', BASE), /congelar_manuais\.js sprint98/);
});

test('o fim de linha do Windows não muda o hash do texto, mas o da imagem é exato', () => {
  assert.equal(hash('a.md', Buffer.from('um\r\ndois\r\n')), hash('a.md', Buffer.from('um\ndois\n')));
  assert.notEqual(hash('a.jpg', IMAGEM), hash('a.jpg', Buffer.from([0xff, 0xd8, 0x0a, 0xff, 0xd9])));
});

test('o registro do sistema acusa só o grupo que mudou', () => {
  const agora = { grupos: produto.grupos('HEAD') };
  assert.deepEqual(produto.diferencas(agora, 'HEAD'), []);

  const outro = structuredClone(agora);
  outro.grupos.nucleo.sha256 = '0'.repeat(64);
  assert.deepEqual(produto.diferencas(outro, 'HEAD'), ['nucleo']);

  delete outro.grupos.web;
  assert.deepEqual(produto.diferencas(outro, 'HEAD').sort(), ['nucleo', 'web']);
});

test('congelar recusa uma entrega sem o registro da rodada final', () => {
  const roteiro = path.join(__dirname, '..', 'congelar_manuais.js');
  for (const [argumento, motivo] of [['sprint98', /Falta sprint98\/produto\.json/], ['../fora', /Diga a entrega/]]) {
    assert.throws(
      () => execFileSync(process.execPath, [roteiro, argumento], { encoding: 'utf8', stdio: 'pipe' }),
      (erro) => erro.status === 1 && motivo.test(erro.stderr),
    );
  }
});
