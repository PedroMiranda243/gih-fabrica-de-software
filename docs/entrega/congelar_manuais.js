/**
 * Congela os dois manuais, com as imagens que eles usam, na pasta de uma entrega.
 *
 * Tudo sai do git, e não do disco: a cópia é sempre a de um commit. O script
 * recusa se:
 *
 * - houver mudança não commitada nos manuais ou nas imagens deles;
 * - o sistema mudou desde a rodada final (`produto.json`): as capturas e as
 *   evidências seriam de outro código;
 * - os manuais não forem da versão testada na rodada;
 * - uma imagem citada não estiver no git.
 *
 * Com o mesmo commit, o resultado é sempre o mesmo. Uso, da raiz do projeto:
 *   node docs/entrega/congelar_manuais.js sprint11
 */
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const { MANUAIS, hash } = require('./comum/manuais');
const { imagensDe } = require('./comum/manual');
const produto = require('./registrar_produto');

const RAIZ = path.join(__dirname, '..', '..');
const git = (...args) => execFileSync('git', args, { cwd: RAIZ, maxBuffer: 64 * 1024 * 1024 });

function main() {
  const entrega = process.argv[2];
  if (!/^sprint\d{2}$/.test(entrega || '')) throw new Error('Diga a entrega, como sprint11.');
  const evidencias = path.join(__dirname, 'evidencias', entrega);
  const registroDoProduto = path.join(evidencias, 'produto.json');
  if (!fs.existsSync(registroDoProduto)) throw new Error(`Falta ${entrega}/produto.json, o registro da rodada final.`);

  const rodada = JSON.parse(fs.readFileSync(registroDoProduto, 'utf8'));
  const mudou = produto.diferencas(rodada);
  if (mudou.length) {
    throw new Error(`O sistema mudou desde a rodada final (${mudou.join(', ')}). Refaça a rodada e as capturas afetadas.`);
  }

  // As imagens citadas, com o caminho a partir de docs/, e o texto de cada manual.
  const arquivos = new Map();
  const manuais = {};
  for (const m of MANUAIS) {
    const texto = git('show', `HEAD:docs/${m.arquivo}`).toString('utf8').replace(/\r\n/g, '\n');
    if (!texto.split('\n## ', 1)[0].includes(`para o sistema na versão ${rodada.versao}\n`)) {
      throw new Error(`${m.arquivo} não é o manual da versão ${rodada.versao}.`);
    }
    const imagens = [...new Set(imagensDe(path.join(RAIZ, 'docs', m.arquivo)))];
    arquivos.set(m.arquivo, Buffer.from(texto, 'utf8'));
    for (const imagem of imagens) arquivos.set(path.posix.normalize(imagem), git('show', `HEAD:docs/${imagem}`));
    manuais[m.chave] = {
      capitulos: [...texto.matchAll(/^## (.+)$/gm)].map((c) => c[1]),
      figuras: imagens.length,
    };
  }

  const caminhos = [...arquivos.keys()].map((a) => `docs/${a}`);
  const pendentes = git('status', '--porcelain', '--', ...caminhos).toString().trim();
  if (pendentes) throw new Error(`Há mudanças não commitadas:\n${pendentes}`);

  // A cópia anterior sai inteira: um arquivo que o manual não usa mais não pode ficar.
  const destino = path.join(evidencias, 'manuais');
  fs.rmSync(destino, { recursive: true, force: true });
  for (const [arquivo, dados] of arquivos) {
    fs.mkdirSync(path.dirname(path.join(destino, arquivo)), { recursive: true });
    fs.writeFileSync(path.join(destino, arquivo), dados);
  }

  const registro = {
    versao: rodada.versao,
    // O último commit que mudou algum destes arquivos, e não o HEAD: assim, congelar de novo dá o mesmo registro.
    commit: git('log', '-1', '--format=%H', '--', ...caminhos).toString().trim(),
    manuais,
    arquivos: Object.fromEntries([...arquivos].sort(([a], [b]) => (a < b ? -1 : 1)).map(([a, d]) => [a, hash(a, d)])),
  };
  fs.writeFileSync(path.join(evidencias, 'manuais.json'), `${JSON.stringify(registro, null, 2)}\n`);
  const total = [...arquivos.values()].reduce((soma, d) => soma + d.length, 0);
  console.log(`${arquivos.size} arquivos congelados (${(total / 1048576).toFixed(1)} MB), da versão ${registro.versao}, commit ${registro.commit.slice(0, 7)}`);
  for (const m of MANUAIS) console.log(`  ${m.titulo}: ${manuais[m.chave].capitulos.length} capítulos, ${manuais[m.chave].figuras} figuras`);
}

try {
  main();
} catch (erro) {
  console.error(`Não congelei os manuais. ${erro.message}`);
  process.exit(1);
}
