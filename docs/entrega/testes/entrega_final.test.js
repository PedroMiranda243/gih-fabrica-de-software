/**
 * Os testes das recusas do gerador da entrega final. O documento vai para os
 * professores com os links que estiverem nele: um link errado só aparece quando
 * alguém clica. Rode em docs/entrega: `npm test`.
 */
const assert = require('node:assert/strict');
const { test } = require('node:test');

const {
  EQUIPE, TURMA, OBRIGATORIOS,
  conferirLink, conferirLinks, conferirEquipe, devolutivas, requisitos, numerosPrincipais, rotulo,
  marcacoesNoInstagram, conferirMarcacoes, textosDasMarcacoes,
} = require('../gerar_entrega_final');

const REPO = 'https://github.com/PedroMiranda243/gih-fabrica-de-software';
const NO_GIT = new Set([
  'v1.0.0:docs/08-modelo-de-dados.md',
  'v1.0.0:api/migrations',
  'HEAD:docs/entregas/GRUPO-18-GIH-MANUAL-TECNICO-1.0.0.pdf',
  'HEAD:docs/entregas/GRUPO-18-GIH-SPRINT-12.pdf',
  'HEAD:docs/entregas/GRUPO-18-GIH-MANUAL-TECNICO.pdf',
  'HEAD:docs/entrega/evidencias/sprint12/testes.txt',
  'HEAD:docs/entrega/evidencias/sprint11/testes.txt',
]);
const CTX = {
  repositorio: REPO,
  tag: 'v1.0.0',
  versao: '1.0.0',
  entrega: 'sprint12',
  pdfsDaEntrega: ['GRUPO-18-GIH-SPRINT-12.pdf'],
  existe: (ref, caminho) => NO_GIT.has(`${ref}:${caminho}`),
};
const link = (chave, url) => conferirLink(chave, url, CTX);

test('os links certos passam', () => {
  assert.equal(link('banco', `${REPO}/blob/v1.0.0/docs/08-modelo-de-dados.md`), null);
  assert.equal(link('migracoes', `${REPO}/tree/v1.0.0/api/migrations`), null);
  assert.equal(link('manual-tecnico', `${REPO}/blob/main/docs/entregas/GRUPO-18-GIH-MANUAL-TECNICO-1.0.0.pdf`), null);
  assert.equal(link('sprint12', `${REPO}/blob/main/docs/entregas/GRUPO-18-GIH-SPRINT-12.pdf`), null);
  assert.equal(link('testes', `${REPO}/blob/main/docs/entrega/evidencias/sprint12/testes.txt`), null);
  assert.equal(link('tag', `${REPO}/tree/v1.0.0`), null);
  assert.equal(link('release', `${REPO}/releases/tag/v1.0.0`), null);
  assert.equal(link('commits', `${REPO}/commits/v1.0.0`), null);
  assert.equal(link('x', `${REPO}/issues/164`), null);
  assert.equal(link('video-horizontal', 'https://www.youtube.com/watch?v=abcDEF12345'), null);
  assert.equal(link('video-horizontal', 'https://youtu.be/abcDEF12345'), null);
  assert.equal(link('video-vertical', 'https://www.instagram.com/reel/C1a2B3c4D5e/'), null);
});

test('o item sem link é recusado', () => {
  assert.match(link('video-horizontal', null), /sem link/);
  assert.match(link('video-vertical', ''), /sem link/);
});

test('o link provisório é recusado', () => {
  assert.match(link('video-horizontal', 'http://youtu.be/abcDEF12345'), /https/);
  assert.match(link('video-horizontal', 'https://www.youtube.com/watch?v=EXEMPLO1234'), /provisório/);
  assert.match(link('banco', 'https://localhost:5173/banco'), /provisório/);
  assert.match(link('video-vertical', 'https://www.instagram.com/reel/<id>/'), /provisório/);
});

test('o link fora do site certo é recusado', () => {
  assert.match(link('video-horizontal', 'https://vimeo.com/123456789'), /YouTube/);
  assert.match(link('video-horizontal', 'https://www.youtube.com/@canal'), /YouTube/);
  assert.match(link('video-vertical', 'https://www.instagram.com/gih.grupo18/'), /Instagram/);
  assert.match(link('video-vertical', 'https://www.tiktok.com/@gih/video/1'), /Instagram/);
  assert.match(link('banco', 'https://github.com/outra-conta/gih/blob/v1.0.0/docs/08-modelo-de-dados.md'), /fora do repositório/);
  assert.match(link('banco', 'https://drive.google.com/file/d/abc'), /fora do repositório/);
});

test('o link de outra versão é recusado', () => {
  assert.match(link('banco', `${REPO}/blob/v1.0.0-rc.2/docs/08-modelo-de-dados.md`), /não para a v1\.0\.0/);
  assert.match(link('banco', `${REPO}/blob/docs/355-ramo/docs/08-modelo-de-dados.md`), /não para a v1\.0\.0/);
  assert.match(link('release', `${REPO}/releases/tag/v1.0.0-rc.2`), /Release não é o da v1\.0\.0/);
  assert.match(link('tag', `${REPO}/tree/v1.0.0-rc.1`), /não é a da v1\.0\.0/);
  assert.match(link('testes', `${REPO}/blob/main/docs/entrega/evidencias/sprint11/testes.txt`), /evidência da sprint11/);
  assert.match(link('manual-tecnico', `${REPO}/blob/main/docs/entregas/GRUPO-18-GIH-MANUAL-TECNICO.pdf`), /não é o PDF da versão 1\.0\.0/);
});

test('o link para um arquivo que não existe é recusado', () => {
  assert.match(link('banco', `${REPO}/blob/v1.0.0/docs/99-nao-existe.md`), /não existe na v1\.0\.0/);
  assert.match(link('documentacao-tecnica', `${REPO}/blob/main/docs/entregas/GRUPO-18-GIH-DOCUMENTACAO-TECNICA-1.0.0.pdf`),
    /não existe neste commit/);
});

test('falta de chave no links.json é recusada, e cada problema diz a chave', () => {
  const problemas = conferirLinks({ ...CTX, links: { banco: `${REPO}/blob/v1.0.0/docs/99.md` } }, { existe: CTX.existe });
  assert.ok(problemas.includes('video-vertical: falta no links.json'));
  assert.equal(problemas.filter((pr) => pr.endsWith('falta no links.json')).length, OBRIGATORIOS.length - 1);
  assert.ok(problemas.some((pr) => pr.startsWith('banco: ')));
});

/** Uma tabela da equipe como a do docs/06 e a do README. */
const tabelaDaEquipe = (equipe, turma = TURMA) => [
  `**Turma:** ${turma}`, '',
  '| Integrante | Matrícula | GitHub | Papel |', '|---|---|---|---|',
  ...equipe.map(([nome, matricula, papel]) => `| ${nome} | ${matricula} | [@x](https://github.com/x) | ${papel} |`),
].join('\n');

test('a equipe e a turma do repositório passam', () => {
  assert.deepEqual(conferirEquipe({ 'docs/06': tabelaDaEquipe(EQUIPE), README: tabelaDaEquipe(EQUIPE) }), []);
});

test('nome, matrícula ou turma diferentes são recusados', () => {
  const trocada = EQUIPE.map((m, i) => (i === 2 ? ['Marcio', m[1], m[2]] : m));
  assert.match(conferirEquipe({ 'docs/06': tabelaDaEquipe(trocada) })[0], /falta Marcio Maycom — 01607574; sobra Marcio — 01607574/);
  const matricula = EQUIPE.map((m, i) => (i === 0 ? [m[0], '01642899', m[2]] : m));
  assert.match(conferirEquipe({ README: tabelaDaEquipe(matricula) })[0], /01642899/);
  assert.match(conferirEquipe({ README: tabelaDaEquipe(EQUIPE, 'CC8MA') })[0], /turma é CC8MA/);
  assert.match(conferirEquipe({ README: tabelaDaEquipe(EQUIPE.slice(1)) })[0], /falta Ingryd/);
});

const linhaDevolutiva = (sprint, situacao) => `| ${sprint} | Observação **${sprint}** | Feito com [link](x.md) | [Onde](y.md) | ${situacao} |`;
const DEVOLUTIVAS = [
  '# As devolutivas', '', '| Sprint | Observação | O que foi feito | Onde conferir | Situação |', '|---|---|---|---|---|',
  ...Array.from({ length: 9 }, () => linhaDevolutiva('01', 'Resolvida')),
  linhaDevolutiva('02', 'Resolvida de outro modo'),
  linhaDevolutiva('02', 'Em parte'),
  linhaDevolutiva('04', 'Em aberto'),
  linhaDevolutiva('04', 'Em aberto'),
  '', 'Os números acima foram lidos do GitHub em 03/12/2026.',
].join('\n');

test('as 13 devolutivas são lidas sem o Markdown, com a contagem', () => {
  const dev = devolutivas(DEVOLUTIVAS);
  assert.equal(dev.obs.length, 13);
  assert.deepEqual(dev.obs[12], { sprint: '04', observacao: 'Observação 04', feito: 'Feito com link', situacao: 'Em aberto' });
  assert.deepEqual([dev.resolvidas, dev.deOutroModo, dev.emParte, dev.emAberto], [9, 1, 1, 2]);
  assert.equal(dev.lidoEm, '03/12/2026');
});

test('devolutivas a mais, a menos ou sem a data do GitHub são recusadas', () => {
  assert.throws(() => devolutivas(`${DEVOLUTIVAS}\n${linhaDevolutiva('05', 'Resolvida')}`), /14 observações/);
  assert.throws(() => devolutivas(DEVOLUTIVAS.replace(/^\| 01 .*\n/m, '')), /12 observações/);
  assert.throws(() => devolutivas(DEVOLUTIVAS.replace(/lidos do GitHub em .*/, '')), /lidas do GitHub/);
});

test('os totais dos requisitos são lidos mesmo com a frase quebrada na citação', () => {
  const texto = '> **56 de 56 requisitos funcionais implementados**, cada um\n\n'
    + '> **30 requisitos não funcionais: 24 atendidos, 5 em parte (RNF07, RNF08) e 1 em\n> aberto (RNF27).** O que falta';
  assert.deepEqual(requisitos(texto), {
    rf: { feitos: '56', total: '56' },
    rnf: { total: '30', atendidos: '24', emParte: '5', quaisEmParte: 'RNF07, RNF08', emAberto: '1', quaisEmAberto: 'RNF27' },
  });
  assert.throws(() => requisitos('nada aqui'), /totais dos requisitos/);
});

test('os números principais saem da tabela da banca, sem negrito e sem link', () => {
  const banca = '# Banca\n\n## 2. Os números principais\n\nMedido no **contêiner**.\nCom 8 threads.\n\n'
    + '| Número | O que é | De onde vem |\n|---|---|---|\n| **248 ms** | O cálculo na GPU | [núcleo](medicoes/nucleo.md) |\n\n## 3. Outra';
  assert.deepEqual(numerosPrincipais(banca), { contexto: 'Medido no contêiner. Com 8 threads.', numeros: [['248 ms', 'O cálculo na GPU']] });
});

test('o link do repositório aparece como caminho e versão', () => {
  assert.equal(rotulo(`${REPO}/blob/v1.0.0/docs/08-modelo-de-dados.md`, REPO), 'docs/08-modelo-de-dados.md (v1.0.0)');
  assert.equal(rotulo(`${REPO}/blob/v1.0.0/README.md#instalação-e-configuração`, REPO),
    'README.md, seção "instalação e configuração" (v1.0.0)');
  assert.equal(rotulo(`${REPO}/releases/tag/v1.0.0`, REPO), 'o Release v1.0.0');
  assert.equal(rotulo(`${REPO}/issues/164`, REPO), '#164');
  assert.equal(rotulo('https://youtu.be/abcDEF12345', REPO), 'https://youtu.be/abcDEF12345');
});

test('as marcações do Reel dizem quem ficou só na legenda', () => {
  assert.deepEqual(marcacoesNoInstagram(['@pryscillabgoncalves']),
    { marcados: ['@pryscillabgoncalves'], soNaLegenda: ['@antenorparnaiba'] });
  assert.deepEqual(marcacoesNoInstagram(['@antenorparnaiba', '@pryscillabgoncalves']).soNaLegenda, []);
});

test('o documento só diz "as duas marcações" quando as duas ficaram', () => {
  const duas = textosDasMarcacoes(['@pryscillabgoncalves', '@antenorparnaiba']);
  assert.equal(duas.item, 'Publicado no Instagram, com as duas marcações (seção 7)');
  assert.equal(duas.detalhe, ', com @pryscillabgoncalves e @antenorparnaiba marcados.');

  const uma = textosDasMarcacoes(['@pryscillabgoncalves']);
  assert.equal(uma.item, 'Publicado no Instagram, com 1 das 2 marcações; a outra está na legenda (seção 7)');
  assert.match(uma.detalhe, /Marcação na publicação: @pryscillabgoncalves\. O Instagram não gravou a marcação de @antenorparnaiba/);
  assert.doesNotMatch(uma.item + uma.detalhe, /as duas marcações/);
});

test('a lista de marcações falta ou tem alguém que não é professor: recusada', () => {
  const reel = { links: { 'video-vertical': 'https://www.instagram.com/reel/AbCdEf12345/' } };
  assert.match(conferirMarcacoes(reel)[0], /^marcados_no_instagram: abra o Reel sem login/);
  assert.match(conferirMarcacoes({ ...reel, marcados_no_instagram: ['@outra.conta'] })[0], /@outra\.conta não é um dos professores/);
  assert.deepEqual(conferirMarcacoes({ ...reel, marcados_no_instagram: ['@pryscillabgoncalves'] }), []);
  // Sem o vídeo publicado, quem acusa é a conferência dos links.
  assert.deepEqual(conferirMarcacoes({ links: { 'video-vertical': null } }), []);
});
