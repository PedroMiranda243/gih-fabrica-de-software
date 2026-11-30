/**
 * Os testes dos leitores das evidências. O principal é a recusa: uma evidência
 * com falha não pode virar documento. Rode em docs/entrega: `npm test`.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { test, after } = require('node:test');

const { leitores, commitDaTag } = require('../comum/leitores');

const BASE = fs.mkdtempSync(path.join(os.tmpdir(), 'gih-leitores-'));
after(() => fs.rmSync(BASE, { recursive: true, force: true }));

/** Os leitores de uma entrega que só tem estes arquivos. */
function com(arquivos, opcoes = {}) {
  const pasta = fs.mkdtempSync(path.join(BASE, 'entrega-'));
  for (const [nome, conteudo] of Object.entries(arquivos)) {
    fs.mkdirSync(path.dirname(path.join(pasta, nome)), { recursive: true });
    fs.writeFileSync(path.join(pasta, nome), typeof conteudo === 'string' ? conteudo : JSON.stringify(conteudo));
  }
  return leitores(path.basename(pasta), { evidencias: BASE, ...opcoes });
}

test('a linha do resultado sai sem o rótulo e sem o ponto', () => {
  const e = com({ 'a.txt': 'x\r\nResultado: 35 de 35 conferências passaram.\r\n', 'b.md': '**Resultado: 79 de 79 conferências passaram, nas 11 regras.**\n' });
  assert.equal(e.aprovado('a.txt'), '35 de 35 conferências passaram');
  assert.equal(e.aprovado('b.md'), '79 de 79 conferências passaram, nas 11 regras');
});

test('uma evidência com falha, incompleta ou sem resultado é recusada', () => {
  const e = com({
    'falha.txt': '  FALHA o período\nResultado: 2 de 2 conferências passaram.\n',
    'parcial.txt': 'Resultado: 63 de 64 respostas como esperado.\n',
    'vazia.txt': 'começou e parou\n',
  });
  assert.throws(() => e.aprovado('falha.txt'), /registra 1 falha/);
  assert.throws(() => e.aprovado('parcial.txt'), /só 63 de 64 passaram/);
  assert.throws(() => e.aprovado('vazia.txt'), /Sem a linha de resultado/);
  assert.throws(() => e.aprovado('outra.txt'), /Falta .*outra\.txt/);
});

test('a instalação usa o próprio resultado, e não o de um roteiro que ela rodou', () => {
  const transcricao = ({ roteiro = '2 de 2', instalacao = '3 de 3' } = {}) => ({
    'instalacao.txt': [
      '29/11/2026 23:14 · Windows 10',
      '$ git clone --depth 1 --branch v9.9.9 https://exemplo.test/repositorio.git',
      '  commit: abc1234 Um commit',
      '  {"status": "ok", "banco": "ok", "versao": "9.9.9"}',
      '$ python e2e/persistencia.py',
      `  Resultado: ${roteiro} conferências passaram.`,
      'Conferências:',
      '  ok    a primeira',
      '  ok    a segunda',
      '  ok    a terceira',
      '',
      `Resultado: ${instalacao} conferências passaram.`,
    ].join('\n'),
  });
  const lida = com(transcricao()).instalacao();
  assert.equal(lida.resultado, '3 de 3 conferências passaram');
  assert.equal(lida.lista.length, 3);
  // Um roteiro incompleto no meio reprova, mesmo que o resultado final diga que passou.
  assert.throws(() => com(transcricao({ roteiro: '1 de 2' })).instalacao(), /só 1 de 2 passaram/);
  assert.throws(() => com(transcricao({ instalacao: '4 de 4' })).instalacao(), /a lista tem 3 conferências/);
});

test('um caso que não passou para a geração, menos no rascunho', () => {
  const registro = {
    navegador: 'Edge',
    executado_em: '2026-11-29T11:28',
    casos: [{ id: 'CT-F01', situacao: 'ok' }, { id: 'CT-F02', situacao: 'falha' }],
  };
  assert.throws(() => com({ 'casos.json': registro }).casos(), /CT-F02 \(falha\)/);
  const rascunho = com({ 'casos.json': registro }, { rascunho: true }).casos();
  assert.deepEqual([rascunho.passaram, rascunho.total], [1, 2]);
  assert.throws(() => com({ 'casos.json': { casos: [] } }).casos(), /não tem nenhum caso/);
});

test('as quatro suítes precisam estar lá, e nenhuma pode ter falha', () => {
  const suite = (nome, falharam) => `  ${nome}   10 testes    9 passaram    ${falharam} falharam    1 pulados    5 s`;
  const registro = (falharam, quantas = 4) => [
    ...['API', 'modelo', 'otimizador', 'interface'].slice(0, quantas).map((n) => suite(n, n === 'modelo' ? falharam : 0)),
    'Resultado: 40 testes.',
  ].join('\n');
  assert.equal(com({ 'testes.txt': registro(0) }).suites().length, 4);
  assert.throws(() => com({ 'testes.txt': registro(0, 3) }).suites(), /não tem as quatro suítes/);
  assert.throws(() => com({ 'testes.txt': registro(1) }).suites(), /teste que falhou/);
});

test('uma tela com problema é recusada', () => {
  const medicao = (cortadas, violacoes, pares) => ({
    'medicoes/acessibilidade.md': `**${pares} de 77 pares passam nos dois temas.**\n\n`
      + `**30 telas. Com a página rolando na horizontal ou conteúdo cortado: ${cortadas} das 60 medidas. `
      + `Com violação do axe no navegador: ${violacoes} das 60 auditorias** (nos dois temas).\n`,
  });
  assert.deepEqual(com(medicao(0, 0, 77)).telas(), { total: '30', medidas: '60', auditorias: '60', pares: '77' });
  for (const caso of [medicao(1, 0, 77), medicao(0, 1, 77), medicao(0, 0, 76)]) {
    assert.throws(() => com(caso).telas(), /registra um defeito/);
  }
});

test('a tag que não existe devolve nulo', () => {
  assert.equal(commitDaTag('v0.0.0-nunca-existiu'), null);
});

test('as evidências reais desta entrega são lidas sem falha', () => {
  const e = leitores('sprint11');
  assert.match(e.aprovado('verificacao.txt', 'verificações passaram'), /^As [1-9][0-9]* verificações passaram$/);
  for (const nome of ['validacoes.txt', 'permissoes.txt', 'persistencia.txt', 'casos.txt', 'medicoes/regras.md']) {
    assert.match(e.aprovado(nome), /^(\d+) de \1 /);
  }
  assert.equal(e.casos().passaram, e.casos().total);
  assert.equal(e.casos('casos-chrome.json').navegador.includes('Chrome'), true);
  assert.ok(Number(e.telas().total) > 0);
  assert.equal(e.instalacao().resultado, `${e.instalacao().lista.length} de ${e.instalacao().lista.length} conferências passaram`);
});
