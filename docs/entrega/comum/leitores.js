/**
 * Os leitores das evidências, da Parte XI em diante.
 *
 * Cada parte entregue tem os seus, escritos na própria seção, e eles não mudam.
 * Aqui eles ficam num lugar só, recebem a pasta da entrega e seguem a mesma
 * regra: **nenhum número é digitado, e uma evidência com falha para a geração**.
 * `rascunho` serve só para ver o documento antes da rodada final. O PDF entregue
 * nunca sai assim.
 */
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const PADRAO = path.join(__dirname, '..', 'evidencias');

/** Os leitores de uma entrega, como `sprint11`. */
function leitores(entrega, { rascunho = false, evidencias = PADRAO } = {}) {
  const pasta = path.join(evidencias, entrega);

  function texto(nome) {
    const arquivo = path.join(pasta, nome);
    if (!fs.existsSync(arquivo)) throw new Error(`Falta ${entrega}/${nome}. Gere essa evidência antes do documento.`);
    return fs.readFileSync(arquivo, 'utf8').replace(/\r\n/g, '\n');
  }
  const linhas = (nome) => texto(nome).split('\n');
  const json = (nome) => JSON.parse(texto(nome));

  /** O trecho que a expressão acha, ou um erro que diz onde faltou. */
  function achar(nome, regex, conteudo = texto(nome)) {
    const achado = regex.exec(conteudo);
    if (!achado) throw new Error(`Não achei ${regex} em ${entrega}/${nome}. Gere a evidência de novo ou corrija o leitor.`);
    return achado;
  }

  /**
   * A linha do resultado, sem "Resultado:" e sem o ponto final. Uma transcrição,
   * como a da instalação, traz também os resultados dos roteiros que ela roda: o
   * dela é o último. Recusa o arquivo com falha e qualquer resultado em que nem
   * tudo passou ("159 de 160").
   */
  function aprovado(nome, marcador = 'Resultado:') {
    const todas = linhas(nome);
    const resultados = todas.filter((l) => l.includes(marcador));
    if (!resultados.length) throw new Error(`Sem a linha de resultado em ${entrega}/${nome}.`);
    const falhas = todas.filter((l) => /\bFALHA\b/.test(l)).length;
    if (falhas) throw new Error(`${entrega}/${nome} registra ${falhas} falha(s).`);
    for (const resultado of resultados) {
      const partes = /(\d+) de (\d+) (?:conferências|respostas|casos|análises)/.exec(resultado);
      if (partes && partes[1] !== partes[2]) throw new Error(`${entrega}/${nome}: só ${partes[1]} de ${partes[2]} passaram.`);
    }
    return resultados[resultados.length - 1].trim().replace(/^\**Resultado:\s*/, '').replace(/\.?\**$/, '');
  }

  /** Os casos executados pela tela, e a recusa se algum não passou. */
  function casos(nome = 'casos.json') {
    const registro = json(nome);
    if (!registro.casos.length) throw new Error(`${entrega}/${nome} não tem nenhum caso.`);
    const outros = registro.casos.filter((c) => c.situacao !== 'ok');
    if (outros.length && !rascunho) {
      throw new Error(`${entrega}/${nome}: ${outros.map((c) => `${c.id} (${c.situacao})`).join(', ')}.`);
    }
    return { navegador: registro.navegador, em: registro.executado_em, total: registro.casos.length, passaram: registro.casos.length - outros.length };
  }

  /** As quatro suítes, lidas do registro de testes. */
  function suites(nome = 'testes.txt') {
    aprovado(nome);
    const achadas = linhas(nome)
      .map((l) => /^\s{2}(\S.+?)\s{2,}(\d+) testes\s+(\d+) passaram\s+(\d+) falharam\s+(\d+) pulados\s+(\d+) s/.exec(l))
      .filter(Boolean)
      .map(([, suite, total, passaram, falharam, pulados, segundos]) => ({ suite, total, passaram, falharam, pulados, segundos }));
    if (achadas.length !== 4) throw new Error(`${entrega}/${nome} não tem as quatro suítes.`);
    if (achadas.some((s) => Number(s.falharam)) && !rascunho) throw new Error(`${entrega}/${nome} tem teste que falhou.`);
    return achadas;
  }

  /** A medição das telas, e a recusa se alguma rolar, cortar ou violar o axe. */
  function telas(nome = 'medicoes/acessibilidade.md') {
    const [, pares, totalDePares] = achar(nome, /\*\*(\d+) de (\d+) pares passam nos dois temas\.\*\*/);
    const [, total, comProblema, medidas, comViolacao, auditorias] = achar(
      nome,
      /\*\*(\d+) telas\. Com a página rolando na horizontal ou conteúdo cortado: (\d+) das (\d+) medidas\. Com violação do axe no navegador: (\d+) das (\d+) auditorias\*\*/,
    );
    if (Number(comProblema) || Number(comViolacao) || pares !== totalDePares) {
      throw new Error(`${entrega}/${nome} registra um defeito nas telas.`);
    }
    return { total, medidas, auditorias, pares };
  }

  /** As conferências de uma transcrição: as linhas "ok" depois de "Conferências:". */
  function conferencias(nome) {
    const todas = linhas(nome);
    const inicio = todas.findIndex((l) => /^Conferências:/.test(l.trim()));
    if (inicio < 0) throw new Error(`Sem a lista de conferências em ${entrega}/${nome}.`);
    return todas.slice(inicio + 1).filter((l) => /^\s+ok\s/.test(l)).map((l) => l.trim().replace(/^ok\s+/, ''));
  }

  /** O que a instalação do zero registrou: o que instalou, onde e com que resultado. */
  function instalacao(nome = 'instalacao.txt') {
    const resultado = aprovado(nome);
    const lista = conferencias(nome);
    if (!resultado.startsWith(`${lista.length} de ${lista.length} `)) {
      throw new Error(`${entrega}/${nome}: o resultado é "${resultado}", e a lista tem ${lista.length} conferências.`);
    }
    return {
      resultado,
      quando: achar(nome, /^(\d{2}\/\d{2}\/\d{4}) \d{2}:\d{2} · /m)[1],
      maquina: achar(nome, /^\d{2}\/\d{2}\/\d{4} \d{2}:\d{2} · (.+)$/m)[1],
      referencia: achar(nome, /^\$ git clone --depth 1 --branch (\S+)/m)[1],
      commit: achar(nome, /^\s+commit: (\S+)/m)[1],
      versao: achar(nome, /"versao": "([^"]+)"/)[1],
      semCache: /as imagens foram construídas sem o cache/.test(texto(nome)),
      lista,
    };
  }

  /** Os autores e os coautores do registro de commits, e o total de commits. */
  function autoria(nome = 'commits.txt') {
    const ler = (tipo) => linhas(nome)
      .map((l) => new RegExp(`^\\s{2}${tipo}\\s+(.+?)\\s{2,}(\\d+)$`).exec(l))
      .filter(Boolean)
      .map(([, pessoa, n]) => ({ nome: pessoa, n: Number(n) }));
    const autores = ler('autor');
    if (!autores.length) throw new Error(`${entrega}/${nome} não traz a autoria.`);
    return { autores, coautores: ler('coautor'), commits: autores.reduce((soma, a) => soma + a.n, 0) };
  }

  return { texto, linhas, json, achar, aprovado, casos, suites, telas, conferencias, instalacao, autoria };
}

/** O commit para onde a tag aponta, ou `null` se ela não existir no git. */
function commitDaTag(tag) {
  try {
    return execFileSync('git', ['rev-parse', '--verify', '--quiet', `refs/tags/${tag}^{commit}`], { encoding: 'utf8', cwd: __dirname }).trim();
  } catch {
    return null;
  }
}

/** A árvore de um commit: duas iguais têm exatamente os mesmos arquivos. */
function arvore(ref) {
  return execFileSync('git', ['rev-parse', '--verify', `${ref}^{tree}`], { encoding: 'utf8', cwd: __dirname }).trim();
}

module.exports = { leitores, commitDaTag, arvore };
