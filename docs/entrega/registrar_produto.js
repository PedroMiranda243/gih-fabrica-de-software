/**
 * Registra o que define o sistema, pelo hash dos arquivos versionados.
 *
 * As evidências de uma entrega valem para o código em que rodaram. Se uma
 * correção entrar depois, elas passam a descrever outro sistema, e ninguém
 * percebe. Por isso, a rodada final grava estes hashes, e quem congela os
 * manuais e monta a Parte XI os confere: se algum mudou, a geração para.
 *
 * Entra tudo o que vai para o sistema no ar. Ficam de fora os textos (`.md` e
 * `README`), os testes e o `nucleo/spike/`: mudá-los não muda o sistema.
 *
 * Uso, da raiz do projeto:
 *   node docs/entrega/registrar_produto.js [ref] > docs/entrega/evidencias/sprint11/produto.json
 */
const { execFileSync } = require('child_process');
const crypto = require('crypto');
const path = require('path');

const RAIZ = path.join(__dirname, '..', '..');

const GRUPOS = {
  'api/app': ['api/app'],
  'api/migrations': ['api/migrations'],
  'api (imagem e dependências)': ['api/Dockerfile', 'api/entrypoint.sh', 'api/requirements.txt', 'api/alembic.ini'],
  web: ['web'],
  nucleo: ['nucleo'],
  modelo: ['modelo'],
  remoto: ['remoto'],
  compose: ['docker-compose.yml', 'docker-compose.gpu.yml', '.env.example'],
};

const git = (...args) => execFileSync('git', args, { cwd: RAIZ, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
const eTexto = (p) => /\.md$/i.test(p) || /(^|\/)README$/.test(p) || p.startsWith('nucleo/spike/');
const eTeste = (p) => /(^|\/)tests\//.test(p) || /\.test\.(js|jsx)$/.test(p) || p.startsWith('web/src/testes/');

/** Cada grupo, com a quantidade de arquivos e o hash da lista deles (modo, conteúdo e caminho). */
function grupos(ref = 'HEAD') {
  return Object.fromEntries(Object.entries(GRUPOS).map(([nome, caminhos]) => {
    const linhas = git('ls-tree', '-r', ref, '--', ...caminhos)
      .trim()
      .split('\n')
      .filter(Boolean)
      .filter((linha) => {
        const caminho = linha.split('\t')[1].replace(/^"|"$/g, '');
        return !eTexto(caminho) && !eTeste(caminho);
      });
    if (!linhas.length) throw new Error(`Nenhum arquivo em ${nome}, na referência ${ref}.`);
    const sha256 = crypto.createHash('sha256').update(linhas.join('\n')).digest('hex');
    return [nome, { arquivos: linhas.length, sha256 }];
  }));
}

/** Os grupos que diferem entre um registro gravado e uma referência do git. */
function diferencas(registro, ref = 'HEAD') {
  const agora = grupos(ref);
  const nomes = new Set([...Object.keys(registro.grupos), ...Object.keys(agora)]);
  return [...nomes].filter((n) => JSON.stringify(registro.grupos[n]) !== JSON.stringify(agora[n]));
}

/** A versão do sistema naquela referência, lida da interface (a API tem a mesma, por teste). */
function versao(ref = 'HEAD') {
  return JSON.parse(git('show', `${ref}:web/package.json`)).version;
}

module.exports = { grupos, diferencas, versao };

if (require.main === module) {
  const ref = process.argv[2] || 'HEAD';
  console.log(JSON.stringify({
    commit: git('rev-parse', ref).trim(),
    versao: versao(ref),
    criterio: 'arquivos versionados do sistema, sem textos (.md e README), sem o spike e sem os testes',
    grupos: grupos(ref),
  }, null, 2));
}
