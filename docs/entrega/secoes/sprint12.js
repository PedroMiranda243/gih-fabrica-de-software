/**
 * Parte XII do documento — Sprint 12 acadêmica: versão final e Code Freeze.
 *
 * Os números saem das evidências e dos registros, e não são digitados. As imagens são da
 * versão 1.0.0, tiradas pelo `scripts/gravar_demonstracao.py` durante as execuções, e os
 * valores citados são os que a API devolveu na mesma hora.
 *
 * Antes de montar, tudo precisa ser da mesma versão. A geração para se:
 * - o sistema da tag não for o da rodada final (`produto.json`), ou a instalação do zero e
 *   as suítes não forem dela;
 * - o Release não existir, ou estiver marcado como pré-lançamento;
 * - a CI da main não estiver verde;
 * - uma evidência registrar falha, um defeito corrigido não tiver o Pull Request, ou um
 *   item do enunciado não tiver resposta;
 * - não houver a ata do ensaio. Sem ela, só com a decisão da equipe em `situacao.json`.
 *
 * Para um rascunho antes da tag, use `GIH_RASCUNHO_XII=1`. A parte sai marcada, e o PDF
 * entregue nunca sai assim. As outras variáveis de rascunho mudam partes já entregues.
 *
 * As evidências ficam em `evidencias/sprint12/`:
 *   da rodada: produto.json, casos*.json, verificacao.txt, validacoes.txt, permissoes.txt,
 *   persistencia.txt, medicoes/ e testes.txt. A rodada que não passou fica em
 *   rodada-anterior/, com a causa;
 *   da demonstração: preparacao.json (o tempos.json da gravação), demonstracao.txt e telas/;
 *   do GitHub: ensaio.*, bugs.*, revisoes.*, repositorio.json e commits.txt;
 *   da tag: instalacao.txt e manuais/ (congelar_manuais.js sprint12);
 *   e situacao.json, com o que a equipe decidiu sobre os vídeos, a data e quem informou.
 */
const fs = require('fs');
const path = require('path');
const { AlignmentType } = require('docx');
const { p, rich, bullet, table, espaco, mono } = require('../comum/estilos');
const { h1, h2, h3 } = require('../comum/titulos');
const { parte } = require('../comum/markdown');
const { trecho } = require('../comum/evidencias');
const { figura } = require('../comum/imagens');
const { leitores, commitDaTag, arvore } = require('../comum/leitores');
const { congelados } = require('../comum/manuais');
const { REPOSITORIO } = require('../comum/manual');
const produto = require('../registrar_produto');

const S = 'sprint12';
const RASCUNHO = process.env.GIH_RASCUNHO_XII === '1';
const PASTA = path.join(__dirname, '..', 'evidencias', S);
const DIREITA = AlignmentType.RIGHT;
const CENTRO = AlignmentType.CENTER;

const e = leitores(S, { rascunho: RASCUNHO });

// Os módulos, com a tela de cada um. A ordem é a do caminho dos dados.
const MODULOS = [
  ['Acesso e perfis', 'Quatro perfis, com as permissões conferidas pelo servidor, e o bloqueio depois de erros seguidos', 'Entrar, Minha conta e Usuários'],
  ['Importação', 'O relatório da semana em texto ou CSV, com a prévia. A linha duvidosa é recusada, com o motivo', 'Importação'],
  ['Parceiros', 'O cadastro, as categorias, o histórico e a regra de um nome para cada parceiro', 'Parceiros'],
  ['Painel e relatórios', 'Os indicadores, a série, os seis segmentos, quem entrou e quem saiu do Top e quatro relatórios', 'Painel e Relatórios'],
  ['Previsão', 'Uma rede neural criada e treinada pela equipe. Ela só entra em uso se errar menos que as contas simples', 'Modelo e a ficha do parceiro'],
  ['Campanha', 'O otimizador monta o plano dentro de todas as restrições ou diz qual falhou e quanto falta', 'Campanha e Execuções'],
  ['Processamento em GPU', 'O mesmo otimizador em Python, em C++, com OpenMP e com CUDA, comparados na tela', 'Benchmark'],
  ['Comunicação', 'As mensagens do plano, escritas com os dados do parceiro e liberadas por uma pessoa', 'Mensagens e Aprovação'],
  ['Assistente', 'As respostas sobre os dados, com a fonte, e a recusa quando não há dados para responder', 'Assistente'],
  ['Portal e controle', 'O parceiro vê só os próprios números, e as ações importantes ficam na auditoria', 'Meu desempenho, Auditoria e Configuração'],
];

// O que o enunciado manda revisar, e a evidência de cada item.
const REVISAO_GERAL = (d) => [
  ['Fluxos principais', `${d.edge.passaram} de ${d.edge.total} casos pela tela, no ${d.edge.navegador}`],
  ['Validações', d.validacoes],
  ['Permissões', `${d.permissoes}, com os quatro perfis`],
  ['Integração entre os módulos', `${d.verificacao}, do relatório à mensagem aprovada`],
  ['Persistência de dados', `${d.persistencia}. O sistema foi desligado e religado`],
  ['Componente computacional avançado', `${d.suites ? `${d.suites[2].passaram} de ${d.suites[2].total} testes do otimizador, com a GPU, e ${d.suites[1].passaram} de ${d.suites[1].total} do modelo` : 'pendente no rascunho'}`],
  ['Regras de negócio', d.regras],
  ['Navegação em outro navegador', `${d.chrome.passaram} de ${d.chrome.total} casos, no ${d.chrome.navegador}`],
];

// ---------------------------------------------------------------- auxiliares
const limpo = (texto) => texto.replace(/`/g, '').replace(/\*\*/g, '').replace(/\s+/g, ' ').trim();
const dia = (iso) => (iso ? iso.slice(0, 10).split('-').reverse().join('/') : '—');
const simNao = (valor) => (valor ? 'sim' : 'não');
const numero = (valor) => Number(valor).toLocaleString('pt-BR');
const reais = (valor) => `R$ ${Number(valor).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const porcento = (fracao, casas = 1) => `${(Number(fracao) * 100).toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas })}%`;
const segundos = (s) => (s < 1
  ? `${Math.round(s * 1000)} ms`
  : `${s.toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })} s`);

/** Uma evidência que pode ainda não existir no rascunho. */
function opcional(ler) {
  try {
    return ler();
  } catch (erro) {
    if (RASCUNHO) return null;
    throw erro;
  }
}

/** Um trecho em Markdown, com links. Os caminhos partem da raiz do repositório, na tag. */
let trechosMontados = 0;
function md(texto, tag, extra = {}) {
  trechosMontados += 1;
  return parte(texto, {
    legendas: {},
    titulos: [],
    estrito: true,
    links: {
      prefixo: `s12_${trechosMontados}`,
      resolver: (href) => ({
        externo: /^https?:\/\//.test(href) ? href : encodeURI(`${REPOSITORIO}/blob/${tag}/${decodeURI(href)}`),
      }),
    },
    ...extra,
  });
}

/** Uma tela da gravação. Sem ela, a geração para; no rascunho, uma linha marca o lugar. */
function tela(c, nome, legenda, alternativo) {
  const arquivo = path.join(PASTA, 'telas', `${nome}.jpg`);
  if (RASCUNHO && !fs.existsSync(arquivo)) {
    c.push(p(`[RASCUNHO: falta a tela ${nome}.jpg] ${legenda}`, { color: 'B3261E', size: 17 }));
    return;
  }
  c.push(...figura(arquivo, { legenda, alternativo, largura: 560 }));
}

/** Tudo precisa ser da mesma versão. No rascunho, devolve o que não bate em vez de parar. */
function conferirVersao({ rodada, copia, tag, instalacao, commitDasSuites, repositorio, congelamento }) {
  const problemas = [];
  const commit = commitDaTag(tag);
  if (/-/.test(rodada.versao)) problemas.push(`a versão ${rodada.versao} não é final`);
  if (copia && copia.versao !== rodada.versao) problemas.push(`os manuais são da ${copia.versao}, e a rodada, da ${rodada.versao}`);
  if (!commit) problemas.push(`a tag ${tag} não existe`);
  else {
    const mudou = produto.diferencas(rodada, commit);
    if (mudou.length) problemas.push(`o sistema da tag não é o da rodada (${mudou.join(', ')})`);
    if (rodada.commit !== commit) problemas.push(`a rodada foi no commit ${rodada.commit.slice(0, 7)}, e a tag aponta para ${commit.slice(0, 7)}`);
    if (congelamento && congelamento.commit !== commit) problemas.push('o commit congelado não é o da tag');
    if (instalacao && !commit.startsWith(instalacao.commit)) problemas.push(`a instalação do zero é do commit ${instalacao.commit}`);
    if (commitDasSuites && arvore(commitDasSuites) !== arvore(commit)) {
      problemas.push(`as suítes rodaram no commit ${commitDasSuites}, com outros arquivos`);
    }
  }
  if (instalacao && (instalacao.versao !== rodada.versao || instalacao.referencia !== tag)) {
    problemas.push(`a instalação do zero é da ${instalacao.referencia}`);
  }
  const release = repositorio?.releases.find((r) => r.tag === tag);
  if (!release) problemas.push(`não há um Release da ${tag}`);
  else if (release.pre_lancamento) problemas.push(`o Release da ${tag} está como pré-lançamento`);
  // Sem nenhuma execução, não há prova de que a CI passou.
  const ci = repositorio?.ci_da_ponta ?? [];
  if (!ci.length || ci.some((x) => x.resultado !== 'success')) problemas.push('a CI da main não está verde');
  if (problemas.length && !RASCUNHO) throw new Error(`As evidências não são da mesma versão: ${problemas.join('; ')}.`);
  return { commit, problemas, release };
}

/** Os valores que a API devolveu durante a gravação de uma cena. */
function valores(d, cena) {
  const achada = d.preparacao?.[cena];
  if (!achada) {
    if (RASCUNHO) return null;
    throw new Error(`O preparacao.json não tem a cena ${cena}.`);
  }
  if (achada.versao !== d.rodada.versao) throw new Error(`A cena ${cena} é da versão ${achada.versao}.`);
  return achada.valores;
}

// ------------------------------------------------------------------ as seções
function abertura(c, d) {
  c.push(h1(`Parte XII — Sprint 12: Versão final e Code Freeze${RASCUNHO ? ' (RASCUNHO — evidências provisórias)' : ''}`, { novaPagina: true }));
  if (d.versao.problemas.length) c.push(p(`RASCUNHO: ${d.versao.problemas.join('; ')}.`, { bold: true, color: 'B3261E' }));
  c.push(p(
    `O GIH está pronto, na versão ${d.rodada.versao}. O código foi congelado, verificado por inteiro e marcado com a tag `
    + `${d.tag}. Esta parte mostra o que a versão faz, como foi conferida, os defeitos corrigidos, o andamento dos vídeos e o ensaio.`,
  ));
  c.push(p(
    'Os dados da demonstração são fictícios, mas os cálculos são reais. As telas são da versão final e mostram a execução '
    + 'que gerou os números citados junto delas.',
  ));

  c.push(h2('O que o enunciado pede, e onde está'));
  c.push(table([500, 3500, 5638], [
    ['#', 'Item', 'Onde está'],
    ['1', 'Descrição da versão final do sistema', `Seção 1: ${MODULOS.length} módulos, a integração entre eles e os requisitos`],
    ['2', 'Módulos e funcionalidades em funcionamento', 'Seção 2: as telas da versão final e os resultados da verificação'],
    ['3', 'Registro da correção dos bugs', `Seção 3: ${d.bugs.length} defeitos desta sprint e as limitações, cada uma com o motivo`],
    ['4', 'Versão congelada do código (Code Freeze)', `Seção 4: o commit, a tag ${d.tag}, o Release e os hashes dos arquivos`],
    ['5', 'Link do repositório atualizado', 'Seção 5: o endereço, os Pull Requests, os commits e as revisões'],
    ['6', 'Planejamento ou andamento dos dois vídeos', 'Seção 6: os roteiros, o que já foi produzido e os prazos'],
    ['7', 'Registro do ensaio completo', 'Seção 7: a preparação e o que a equipe registrou'],
    ['8', 'Ajustes finais necessários', 'Seção 8: o que falta, quem faz e quando'],
  ], { zebra: true, align: [CENTRO], boldCol: 1, size: 18 }));

  c.push(h2('Números desta entrega'));
  c.push(table([4200, 5438], [
    ['Medida', 'Valor'],
    ['A versão', `${d.rodada.versao}, com a tag ${d.tag} e o Release final`],
    ['Testes automatizados', d.suites ? e.aprovado('testes.txt') : 'pendente no rascunho'],
    ['Casos executados pela tela', `${d.edge.passaram} de ${d.edge.total} no ${d.edge.navegador}`],
    ['Navegação em outro navegador', `${d.chrome.passaram} de ${d.chrome.total} no ${d.chrome.navegador}`],
    ['Verificação de ponta a ponta', d.verificacao],
    ['Validações e mensagens', d.validacoes],
    ['Permissões dos quatro perfis', d.permissoes],
    ['Regras de negócio', d.regras],
    ['Desligar, religar e conferir os dados', d.persistencia],
    ['Telas medidas no navegador', `${d.telas.total} telas, ${d.telas.medidas} medidas e ${d.telas.auditorias} auditorias, sem nenhum problema`],
    ['Carga máxima', `${d.carga.registros} registros importados pela API, todos iguais aos da origem`],
    ['Instalação do zero', d.instalacao ? `${d.instalacao.resultado}, a partir da tag` : 'pendente no rascunho'],
    ['Defeitos desta sprint', `${d.corrigidos.length} de ${d.bugs.length} corrigidos`],
  ], { zebra: true, boldCol: 0, size: 18 }));
}

function versaoFinal(c, d) {
  c.push(h1('1. A versão final do sistema', { novaPagina: true }));
  c.push(h2('1.1 O que o GIH resolve'));
  c.push(p(
    'Numa rede de delivery, o time comercial cuida de perto dos maiores parceiros, e os outros podem passar meses sem '
    + 'contato. Quando aparece uma verba, falta um critério para escolher onde investir. O GIH responde com dados. Ele lê '
    + 'o relatório da semana, mostra quem cresce e quem cai, prevê o próximo período e monta o plano da campanha. Depois, '
    + 'prepara as mensagens, que só são liberadas por uma pessoa.',
  ));
  c.push(h2('1.2 Os módulos'));
  c.push(table([1900, 5238, 2500], [['Módulo', 'O que entrega', 'Onde fica'], ...MODULOS], { zebra: true, boldCol: 0, size: 17 }));

  c.push(h2('1.3 Como os módulos se integram'));
  c.push(p('Cada etapa usa o resultado da anterior, e nada é digitado de novo:'));
  c.push(bullet('A importação grava as métricas e calcula os segmentos na mesma operação.'));
  c.push(bullet('O treino usa esse histórico e grava as previsões de cada parceiro.'));
  c.push(bullet('A campanha calcula o ganho com as previsões e usa o ranking para proteger a cauda longa, que é quem está fora do Top.'));
  c.push(bullet('As mensagens saem do plano, e cada uma mostra os dados usados no texto.'));
  c.push(bullet('O assistente lê as mesmas consultas das telas. Por isso, os números são iguais.'));

  c.push(h2('1.4 Os requisitos'));
  c.push(bullet(`Funcionais: ${d.requisitos.funcionais} implementados. Um teste compara cada um com a rota, a tela e o teste dele.`));
  c.push(bullet(
    `Não funcionais: ${d.requisitos.atendidos} atendidos, ${d.requisitos.emParte} em parte e ${d.requisitos.emAberto} em aberto, de `
    + `${d.requisitos.total}. O que falta em cada um, com o motivo, está na seção 3.4.`,
  ));
  c.push(bullet('As 12 regras de negócio foram conferidas em um cenário montado para cada uma.'));
  c.push(...md(`A lista completa está na [rastreabilidade](docs/11-rastreabilidade.md).`, d.tag));

  c.push(h2('1.5 O que é real e o que é fictício'));
  c.push(p('Nenhuma funcionalidade depende de simulação. Só os dados da rede e as contas da demonstração são inventados:'));
  c.push(table([2600, 3519, 3519], [
    ['Parte', 'O que é real', 'O que é fictício'],
    ['Dados', 'O banco, a importação e todas as consultas', 'Os parceiros, os valores e as contas. Nenhum dado real pode entrar no projeto'],
    ['Previsão', 'O treino, a comparação com as contas simples e a previsão', 'Nada. Como a base é fictícia, o resultado vale para ela'],
    ['Campanha e GPU', 'A busca, a conferência das restrições e os tempos medidos nesta máquina', 'Os efeitos das ações, que são valores do catálogo, e não medições. O ganho do plano é uma estimativa'],
    ['Mensagens e assistente', 'O modelo de linguagem, que roda na própria máquina, e a conferência dos números', 'Nada é enviado aos parceiros: quem envia é uma pessoa'],
  ], { zebra: true, boldCol: 0, size: 17 }));
}

function modulosFuncionando(c, d) {
  c.push(h1('2. Os módulos em funcionamento', { novaPagina: true }));
  c.push(p(
    'Um script fez os cliques no sistema real e salvou as telas durante as execuções. Os números do texto são os que a API '
    + 'respondeu na mesma hora. As contas e os parceiros são fictícios.',
  ));

  c.push(h2('2.1 Painel'));
  c.push(p('O gestor compara a semana com a anterior e vê quem entrou e quem saiu do Top. O segmento "Em risco" tem prioridade sobre o "Top". Assim, quem está no Top e caindo aparece em risco antes de sair de lá.'));
  tela(c, '05-indicadores', 'o Painel: os indicadores da semana, com quem entrou e quem saiu do Top', 'Painel com faturamento, pedidos, ticket médio, parceiros em risco e a lista de quem entrou e saiu do Top');
  tela(c, '05-ranking', 'o ranking: um parceiro do Top com o segmento "Em risco"', 'Ranking de parceiros, com o segmento de cada um e a variação do faturamento');

  const importacao = valores(d, '04');
  c.push(h2('2.2 Importação'));
  c.push(p(
    'A prévia mostra o que será gravado e o que foi recusado. Nada é gravado sem a confirmação.'
    + (importacao ? ` Nesta execução, ${importacao.reconhecidas} linhas foram aceitas e ${importacao.rejeitadas.length}, recusada, com este motivo: "${importacao.rejeitadas[0]}"` : ''),
  ));
  tela(c, '04-previa', 'a prévia: um número que pode ser lido de dois jeitos é recusado, com o motivo', 'Prévia da importação, com as linhas aceitas à esquerda e a linha recusada, com o motivo, à direita');

  const risco = valores(d, '06');
  c.push(h2('2.3 Parceiros'));
  c.push(p(
    'A lista pode ser ordenada pelo risco de queda. Na ficha, o medido aparece com traço cheio, e a previsão, tracejada e com o nome "Estimativa".'
    + (risco ? ` ${risco.parceiro} tem ${porcento(risco.previsao.probabilidade_queda, 0)} de chance de estar em risco na próxima semana.` : ''),
  ));
  tela(c, '06-lista', 'os parceiros em risco, do maior risco para o menor', 'Lista de parceiros em risco, ordenada pela coluna Risco de queda');
  tela(c, '06-previsao', 'a ficha do parceiro: a previsão da próxima semana, identificada como estimativa', 'Ficha do parceiro com o bloco Próximo período, o faturamento previsto e a chance de estar em risco');

  const treino = valores(d, '07')?.treino;
  c.push(h2('2.4 Previsão: a rede neural'));
  c.push(p(
    'A rede, feita em PyTorch, é treinada pela tela. Ela é testada numa semana que não viu no treino e só entra em uso se '
    + 'errar menos que as contas simples no faturamento e no risco. Se não conseguir, a versão anterior continua em uso.'
    + (treino ? ` Nesta execução, a ${treino.versao} ${treino.promovido ? 'superou as duas contas e entrou em uso' : `não entrou em uso: ${treino.motivo}`}.` : ''),
  ));
  tela(c, '07-modelo', 'o resultado do treino, comparado com as contas simples', 'Tela do Modelo com a versão em uso e as barras do erro da rede e das contas simples');

  const plano = valores(d, '08')?.plano;
  const inviavel = valores(d, '08b')?.plano;
  c.push(h2('2.5 Campanha: o otimizador'));
  c.push(p(
    'O plano precisa cumprir o orçamento, o máximo de ações e as cotas. Depois da busca, outro código confere todas as '
    + 'restrições. Se nenhum plano for possível, o sistema descobre antes da busca e mostra o que falta.'
    + (plano ? ` Nesta execução, o plano teve ${plano.acoes} ações, custo de ${reais(plano.custo_total)} e ganho esperado de ${reais(plano.uplift_total)}, calculado no modo ${plano.modo} em ${segundos(plano.tempo_ms / 1000)}.` : ''),
  ));
  tela(c, '08-plano', 'o plano calculado, com o ganho esperado identificado como estimativa', 'Plano de campanha com o ganho esperado, o custo, o número de ações e a lista de parceiros');
  if (inviavel) c.push(p(`Com o orçamento baixo demais, a resposta foi: "${inviavel.motivo}"`));
  tela(c, '08b-sem-solucao', 'a campanha sem solução: qual restrição falhou e quanto falta', 'Campanha sem solução viável, com a restrição e o valor que falta');
  tela(c, '09-comparacao', 'a comparação entre dois planos', 'Comparação de dois planos, com a diferença de ganho, custo e ações e as mudanças por parceiro');

  const medicao = valores(d, '10')?.benchmark;
  c.push(h2('2.6 Processamento em GPU: o benchmark'));
  c.push(p(
    'Aqui está a integração com Tópicos Avançados. O mesmo problema é resolvido em Python, em C++ com uma thread, em C++ '
    + 'com OpenMP e na GPU, com CUDA. Os sorteios não dependem da ordem das threads, e o dinheiro é calculado em centavos '
    + 'inteiros. Por isso, os quatro modos chegam ao mesmo plano.',
  ));
  if (medicao) {
    const nomes = { PYTHON: 'Python', CPP_SERIAL: 'C++, uma thread', OPENMP: `C++ com OpenMP, ${medicao.ambiente.threads} threads`, GPU: `CUDA, ${medicao.ambiente.gpu}` };
    const diferentes = medicao.colunas.filter((x) => x.situacao !== 'MEDIDA' || Number(x.diferenca_uplift) !== 0);
    if (diferentes.length && !RASCUNHO) throw new Error(`O benchmark da gravação não dá o mesmo plano em todos os modos: ${diferentes.map((x) => x.coluna).join(', ')}.`);
    c.push(table([4238, 1800, 1800, 1800], [
      ['Modo', 'Tempo médio', 'Contra o Python', 'Diferença no ganho'],
      ...medicao.colunas.map((x) => [
        nomes[x.coluna], segundos(x.media_s),
        x.coluna === 'PYTHON' ? 'base' : `${x.speedup_python.toLocaleString('pt-BR', { maximumFractionDigits: 1 })} vezes`,
        porcento(x.diferenca_uplift, 2),
      ]),
    ], { zebra: true, boldCol: 0, size: 17, align: [null, DIREITA, DIREITA, DIREITA] }));
    c.push(espaco(60));
    c.push(p(`Com ${numero(medicao.parametros.parceiros)} parceiros e ${medicao.parametros.repeticoes} repetições, nesta máquina. ${medicao.explicacao_gpu ?? ''}`, { size: 18 }));
  }
  tela(c, '10-resultado', 'o resultado do benchmark, com o mesmo plano nos quatro modos', 'Tabela do benchmark com os tempos, os ganhos de velocidade e o ganho do plano em cada modo');
  tela(c, '10-escalabilidade', 'o tempo de cada modo em três tamanhos de problema', 'Gráfico do tempo de cada modo pelo número de parceiros, em escala logarítmica');

  const mensagem = valores(d, '11');
  c.push(h2('2.7 Mensagens e aprovação'));
  c.push(p(
    'O modelo de linguagem escreve o texto, mas não calcula números. O código confere se cada número vem dos dados do '
    + 'parceiro. Se algum não vier, entra um modelo escrito pela equipe.'
    + (mensagem ? ` Nesta execução, uma pessoa trocou um valor por ${mensagem.fora_dos_dados.join(', ')}, e a tela avisou. Depois da correção, a mensagem foi aprovada.` : ''),
  ));
  tela(c, '11-aviso', 'o aviso sobre um número que não está nos dados do parceiro', 'Mensagem editada, com o aviso de que um valor não veio dos dados');
  tela(c, '11-aprovada', 'a mensagem aprovada, e a fila com uma a menos', 'Fila de aprovação depois da decisão, com o registro da mensagem aprovada');

  const respostas = valores(d, '12')?.respostas;
  c.push(h2('2.8 Assistente'));
  c.push(p('Os números das respostas vêm das consultas do sistema, e a fonte aparece junto. Quando não há dados para responder, ele diz isso.'));
  if (respostas) respostas.forEach((r) => c.push(bullet(`"${r.pergunta}" ${r.situacao === 'RESPONDIDA' ? 'Resposta' : 'Recusa'}: "${r.texto}"`)));
  tela(c, '12-resposta', 'a resposta do assistente, com a fonte dos números', 'Resposta do assistente com o faturamento da última semana e a fonte');
  tela(c, '12-recusa', 'a pergunta que o assistente não tem como responder', 'Resposta do assistente que diz que a pergunta está fora do que ele sabe');

  c.push(h2('2.9 O portal do parceiro e a auditoria'));
  c.push(p('O parceiro vê só os próprios números, e o servidor confere isso em cada pedido. O administrador vê quem fez cada ação e quando. Nesta imagem, a coluna da origem foi escondida porque mostra endereços da rede.'));
  tela(c, '13-portal', 'o portal do parceiro, só com os números dele', 'Tela Meu desempenho com o faturamento do parceiro ao longo das semanas');
  tela(c, '13b-auditoria', 'a auditoria, com as ações da demonstração', 'Tela da auditoria filtrada pela conta da gestora da demonstração');

  c.push(h2('2.10 A verificação da versão final'));
  c.push(p(`A rodada, no commit ${d.rodada.commit.slice(0, 7)}, usou a GPU e o modelo de linguagem:`));
  c.push(table([4200, 5438], [
    ['O que foi verificado', 'Resultado'],
    ...REVISAO_GERAL(d),
    ['Telas, acessibilidade e contraste', `${d.telas.total} telas, ${d.telas.medidas} medidas, ${d.telas.auditorias} auditorias e ${d.telas.pares} pares de cores, sem problemas`],
  ], { zebra: true, boldCol: 0, size: 17 }));
  if (d.suites) {
    c.push(espaco(80));
    c.push(p(`As quatro suítes rodaram no mesmo commit, sem mais nada rodando ao mesmo tempo:`));
    c.push(table([3638, 1200, 1200, 1200, 1200, 1200], [
      ['Suíte', 'Testes', 'Passaram', 'Falharam', 'Pulados', 'Tempo'],
      ...d.suites.map((x) => [x.suite, numero(x.total), numero(x.passaram), x.falharam, x.pulados, `${x.segundos} s`]),
    ], { zebra: true, boldCol: 0, size: 17, align: [null, DIREITA, DIREITA, DIREITA, DIREITA, DIREITA] }));
    c.push(espaco(60));
    c.push(p('Os testes pulados são da API e precisam do modelo de linguagem de verdade. O assistente foi conferido com ele na rodada e nas cenas.', { size: 18 }));
  }

  // A rodada que não passou aparece como foi, com a causa. Sem a pasta, não houve rodada com falha
  // no commit da tag: a do X anterior está na seção 4.3, a dos dois congelamentos.
  const antes = fs.existsSync(path.join(PASTA, 'rodada-anterior')) ? JSON.parse(e.texto('rodada-anterior/casos.json')) : null;
  if (antes) {
    const falhas = antes.casos.filter((x) => x.situacao !== 'ok');
    const causa = e.json('rodada-anterior/causa.json');
    if (!falhas.length) throw new Error('A rodada anterior não tem nenhuma falha: ela não deveria estar aqui.');
    c.push(h2('2.11 A primeira rodada não passou'));
    c.push(p(
      `Na primeira rodada, no mesmo commit, ${antes.casos.length - falhas.length} de ${antes.casos.length} casos passaram no ${antes.navegador}. `
      + `${falhas.map((x) => `O ${x.id} terminou com "${x.obtido.replace(/^console:\s*/, '')}"`).join('. ')}. No Chrome, ele passou, e a API e a interface não `
      + 'registraram nenhum erro.',
    ));
    c.push(p(
      `Poucos minutos depois, o Windows usava ${causa.reservada_gb.toLocaleString('pt-BR')} dos ${causa.limite_gb.toLocaleString('pt-BR')} GB que podia reservar, e só havia `
      + `${causa.livre_gb.toLocaleString('pt-BR')} GB de memória livre. Isso indica que faltou memória para abrir uma conexão. Com os outros programas fechados, a `
      + `rodada foi repetida por inteiro, e não só o caso que falhou. Com ${causa.livre_depois_gb.toLocaleString('pt-BR')} GB livres, tudo passou. O sistema não mudou entre as duas.`,
    ));
  }
}

function correcaoDosBugs(c, d) {
  c.push(h1('3. A correção dos bugs', { novaPagina: true }));
  c.push(h2('3.1 A revisão geral'));
  c.push(p('O enunciado pede uma revisão geral antes de congelar. Cada item tem um resultado da versão final:'));
  c.push(table([3600, 6038], [['O que foi revisado', 'Resultado na versão final'], ...REVISAO_GERAL(d)], { zebra: true, boldCol: 0, size: 17 }));

  c.push(h2('3.2 Os defeitos desta sprint'));
  c.push(p(
    `${e.aprovado('bugs.txt')}. Alguns já eram conhecidos desde a revisão do código da Sprint 11. Outros apareceram na preparação `
    + 'da demonstração. Cada um tem uma issue, com o que apareceu, a causa, a correção e um teste.',
  ));
  for (const b of d.bugs) {
    c.push(h3(`#${b.numero} — ${limpo(b.titulo)}`));
    c.push(p(`Apareceu: ${limpo(b.apareceu)}`, { size: 17 }));
    c.push(p(`Causa: ${limpo(b.causa)}`, { size: 17 }));
    c.push(p(`Correção: ${limpo(b.correcao)}`, { size: 17 }));
    c.push(p(`Como foi encontrado: ${limpo(b.encontrado)} ${b.prs.length ? `Corrigido em ${b.prs.map((n) => `#${n}`).join(', ')}.` : ''}`, { size: 17 }));
  }

  c.push(h2('3.3 O que continua aberto'));
  const defeitosAbertos = (d.repositorio?.issues.abertas ?? []).filter((i) => i.numero === 343);
  c.push(p(
    `${defeitosAbertos.length ? 'Entre os problemas técnicos com issue, só a #343 continua aberta' : 'Nenhum problema técnico com issue continua aberto'}. `
    + 'Ela atualiza o FastAPI e o Starlette, o que pode mudar o momento em que os dados são gravados. A troca precisa de '
    + 'outra rodada completa, e o risco perto da entrega é maior que o benefício. A seção 3.4 explica o efeito e o motivo.',
  ));

  // As limitações saem inteiras do Manual Técnico congelado com a tag.
  c.push(h2('3.4 As limitações, com o motivo de cada uma'));
  if (!d.copia) {
    c.push(p('[RASCUNHO: os manuais ainda não foram congelados]', { color: 'B3261E' }));
    return;
  }
  const manual = e.texto(`manuais/${d.copia.manuais.find((m) => m.chave === 'tecnico').arquivo}`);
  const secao = /^## Limitações conhecidas\n([\s\S]*?)(?=^## |(?![\s\S]))/m.exec(manual);
  if (!secao) throw new Error('O Manual Técnico congelado não tem a seção "Limitações conhecidas".');
  c.push(p(`A lista do Manual Técnico da versão ${d.rodada.versao}. Nenhuma limitação impede os fluxos principais:`));
  // Os links do manual partem de docs/, e aqui tudo parte da raiz.
  const corpo = secao[1].trim()
    .replace(/\]\((?!https?:|#|docs\/)([^)]+)\)/g, '](docs/$1)')
    .replace(/^### /gm, '#### ');
  c.push(...md(corpo, d.tag));
}

function codeFreeze(c, d) {
  c.push(h1('4. O código congelado (Code Freeze)', { novaPagina: true }));
  const f = d.congelamento;
  c.push(p('O código foi congelado depois da última correção. A partir desse commit, nenhuma funcionalidade entra. Houve dois congelamentos, e a seção 4.3 explica por quê.'));
  c.push(h2('4.1 A identificação'));
  const linhas = [
    ['Item', 'Valor'],
    ['Versão', d.rodada.versao],
    ['Commit congelado', f ? f.commit : 'pendente no rascunho'],
    ['Quando foi congelado', f ? `${f.quando}, com o merge do #${f.pr}` : 'pendente no rascunho'],
    ['Tag', `${d.tag}, criada nesse commit`],
    ['Release', d.versao.release ? `${d.versao.release.nome}, publicado em ${dia(d.versao.release.publicado_em)} como versão final` : 'pendente no rascunho'],
    ['Árvore do Git', d.versao.commit ? `${arvore(d.versao.commit)}, a mesma das suítes` : 'pendente no rascunho'],
  ];
  c.push(table([2800, 6838], linhas, { zebra: true, boldCol: 0, size: 17 }));
  c.push(espaco(60));
  if (d.versao.commit) {
    c.push(...md(`[Código da ${d.tag}](${REPOSITORIO}/tree/${d.tag}) · [Release](${REPOSITORIO}/releases/tag/${d.tag}) · [Commit](${REPOSITORIO}/commit/${d.versao.commit})`, d.tag));
  }

  c.push(h2('4.2 Como a versão foi verificada'));
  c.push(p('Todas as etapas usaram o mesmo commit. Se o sistema tivesse mudado, tudo teria de recomeçar:'));
  c.push(bullet('As quatro suítes, uma de cada vez e sem mais nada rodando (seção 2.10).'));
  c.push(bullet('A rodada completa no sistema ligado, com a GPU e o modelo de linguagem (seção 2.10). Ela passou inteira na primeira vez.'));
  if (d.instalacaoDaMain) c.push(bullet(`Um teste da instalação do zero, antes da tag: ${d.instalacaoDaMain.resultado}.`));
  if (d.instalacao) {
    c.push(bullet(
      `Depois da tag e antes do Release, a instalação do zero a partir da tag${d.instalacao.semCache ? ', com as imagens construídas sem cache' : ''}: ${d.instalacao.resultado}. Ela conferiu:`,
    ));
    d.instalacao.lista.forEach((x) => c.push(bullet(x, 1)));
  }
  c.push(p('A instalação por quem não escreveu o código (H72) ainda depende de uma pessoa da equipe (seção 8).', { size: 18, before: 60 }));

  // O primeiro congelamento aparece como foi, com a rodada que não passou.
  const a = f?.anterior;
  if (a) {
    c.push(h2('4.3 Os dois congelamentos'));
    c.push(p(
      `O código foi congelado primeiro em ${a.quando}, com o merge do #${a.pr}, no commit ${a.commit.slice(0, 7)}. Toda a `
      + 'verificação foi feita nele:',
    ));
    c.push(bullet(`As quatro suítes: ${a.suites}.`));
    c.push(bullet(`A primeira rodada: ${a.primeira_rodada}. O mesmo caso passou no Chrome, e a API e a interface não registraram erro.`));
    c.push(bullet(`A segunda rodada: ${a.segunda_rodada}. O código não mudou entre as duas.`));
    c.push(bullet(`A instalação do zero: ${a.instalacao}.`));
    c.push(p(`${f.motivo} A correção entrou pelo #${f.pr}, em ${f.quando}. Esse é o commit da tag, e os resultados desta parte são dele.`));
    c.push(...md(`Os dois registros estão na issue #353: [o primeiro](${a.registro}) e [o segundo](${f.registro}).`, d.tag));
  }

  c.push(h2(`4.${a ? 4 : 3} Os hashes do sistema`));
  c.push(p('Cada grupo tem um hash calculado com o conteúdo e o caminho dos arquivos. Se um deles mudar, a geração deste documento para:'));
  c.push(table([2900, 1100, 5638], [
    ['Grupo', 'Arquivos', 'SHA-256'],
    ...Object.entries(d.rodada.grupos).map(([nome, g]) => [nome, g.arquivos, g.sha256]),
  ], { zebra: true, boldCol: 0, size: 14, align: [null, DIREITA] }));

  c.push(h2(`4.${a ? 5 : 4} O que ainda pode mudar`));
  c.push(table([4819, 4819], [
    ['Pode mudar', 'Não muda mais'],
    ['Textos, vídeos, evidências e os documentos da entrega', 'Telas, rotas, regras, banco, rede neural e otimizador'],
    ['Só uma falha grave, como perda de dados, falha de segurança ou sistema fora do ar, permite uma correção', 'A tag publicada. A correção vira uma nova versão, a 1.0.1, e toda a verificação é repetida'],
  ], { zebra: true, size: 17 }));
}

function repositorio(c, d) {
  c.push(h1('5. O repositório', { novaPagina: true }));
  c.push(...md([
    `- **Repositório:** [${REPOSITORIO.replace('https://', '')}](${REPOSITORIO})`,
    `- **Versão final:** [${d.tag}](${REPOSITORIO}/releases/tag/${d.tag})`,
    `- **Como instalar e executar:** [README](README.md)`,
  ].join('\n'), d.tag));
  if (d.repositorio) {
    const r = d.repositorio;
    c.push(p(`A situação abaixo foi lida do GitHub em ${dia(r.gerado_em)}:`));
    c.push(table([6200, 3438], [
      ['Item', 'Situação'],
      ['A CI do último commit da main', r.ci_da_ponta.map((x) => `${x.nome}: ${x.resultado === 'success' ? 'passou' : x.resultado}`).join(', ') || 'sem execução'],
      ['Pull Requests mesclados', r.pull_requests.mesclados],
      ['Com revisão pedida', r.pull_requests.com_revisao_pedida],
      ['Com a aprovação de um colega no GitHub', r.pull_requests.com_aprovacao_de_colega],
      ['Toda mudança passa por um Pull Request', simNao(r.protecao.exige_pull_request)],
      ['Issues', `${r.issues.fechadas} fechadas e ${r.issues.abertas.length} abertas`],
      ['Releases', r.releases.map((x) => `${x.tag}${x.pre_lancamento ? ' (pré-lançamento)' : ''}`).join(', ')],
    ], { zebra: true, boldCol: 0, size: 17 }));
  }

  c.push(h2('5.1 Os Pull Requests'));
  c.push(p('O #349, com o PDF da Sprint 11, entrou depois do registro daquela parte e por isso aparece aqui.', { size: 19 }));
  c.push(...mono(trecho(`${S}/commits.txt`, 'Sprint 11, fechamento', 'depois da última janela')));
  c.push(h2('5.2 Commits e autoria'));
  const { autores, coautores, commits } = e.autoria();
  c.push(p(
    `Os ${commits} commits do histórico têm ${autores.length === 1 ? 'o mesmo autor' : `${autores.length} autores`}. Os outros `
    + `integrantes aparecem como coautores, conforme a área de cada um (${coautores.map((x) => `${x.nome.split(' ')[0]} ${x.n}`).join(', ')}).`,
  ));
  c.push(h2('5.3 As revisões'));
  c.push(p(`O registro lista cada Pull Request do marco da Sprint 12 e quem foi chamado para revisar. ${e.aprovado('revisoes.txt')}.`, { size: 19 }));
  c.push(...mono(trecho(`${S}/revisoes.txt`, 'Resumo', 'Resultado:')));
}

/** As linhas de uma tabela do roteiro, já sem a formatação. */
function tabelaDoRoteiro(nome, titulo) {
  const texto = e.texto(`videos/${nome}`);
  const depois = texto.slice(texto.indexOf(`## ${titulo}`));
  const linhas = /(?:^\|.*\n)+/m.exec(depois);
  if (!texto.includes(`## ${titulo}`) || !linhas) throw new Error(`${nome} não tem a tabela de "${titulo}".`);
  return linhas[0].trim().split('\n')
    .filter((l) => !/^\|[\s:|-]+\|$/.test(l))
    .map((l) => l.slice(1, -1).split('|').map(limpo));
}

function videos(c, d) {
  const v = d.situacao?.videos;
  c.push(h1('6. Os dois vídeos', { novaPagina: true }));
  c.push(p('O sistema aparece funcionando de verdade, e um script grava as cenas. A tabela diz como cada vídeo é narrado, editado e publicado.'));
  c.push(h2('6.1 O andamento'));
  if (v) {
    c.push(table([2238, 3700, 3700], [
      ['', 'Vídeo horizontal', 'Vídeo vertical'],
      ['Formato', '16:9, 1920×1080, até 10 minutos', '9:16, 1080×1920, 68 segundos'],
      ['Onde será publicado', v.horizontal.onde, v.vertical.onde],
      ['Roteiro', v.horizontal.roteiro, v.vertical.roteiro],
      ['Cenas do sistema', v.horizontal.cenas, v.vertical.cenas],
      ['Narração', v.horizontal.narracao, v.vertical.narracao],
      ['Edição', v.horizontal.edicao, v.vertical.edicao],
      ['Prazo interno', v.horizontal.prazo, v.vertical.prazo],
    ], { zebra: true, boldCol: 0, size: 17 }));
    c.push(espaco(60));
    c.push(p(`Situação em ${d.situacao.em}, informada por ${d.situacao.informada_por}. No vídeo vertical e na publicação, serão marcados @pryscillabgoncalves e @antenorparnaiba.`, { size: 18 }));
  } else c.push(p('[RASCUNHO: falta o situacao.json]', { color: 'B3261E' }));

  c.push(h2('6.2 O roteiro do vídeo horizontal'));
  c.push(...md('A meta é de 9min30s. O roteiro completo, com as falas, está em [docs/videos](docs/videos/roteiro-horizontal.md):', 'main'));
  const [, ...cenas] = tabelaDoRoteiro('roteiro-horizontal.md', 'O resumo');
  c.push(table([800, 5638, 1600, 1600], [['#', 'Cena', 'Começa em', 'Duração'], ...cenas], { zebra: true, size: 16, align: [CENTRO, null, DIREITA, DIREITA] }));
  c.push(espaco(60));
  c.push(p('As cenas mostram o problema, a solução, a arquitetura e as tecnologias. Depois, a demonstração do sistema, o componente de IA e otimização, os resultados e os limites, como pede o enunciado.', { size: 18 }));

  c.push(h2('6.3 O roteiro do vídeo vertical'));
  c.push(...md('A ideia é mostrar o parceiro que ninguém via, a corrida das quatro versões do otimizador e os três diferenciais. Os tempos são os do vídeo pronto. O roteiro completo, com a origem de cada número falado, está em [docs/videos](docs/videos/roteiro-vertical.md):', 'main'));
  const [cabecalho, ...quadros] = tabelaDoRoteiro('roteiro-vertical.md', 'As cenas');
  c.push(table([1100, 4738, 3800], [cabecalho, ...quadros], { zebra: true, size: 15, boldCol: 0 }));

  c.push(h2('6.4 As regras dos dois vídeos'));
  c.push(bullet('Os números falados são os da gravação, com o tamanho do problema, e não os de outra execução.'));
  c.push(bullet('Quando uma espera é encurtada, aparece o aviso "Tempo reduzido". O começo e o resultado são da mesma execução.'));
  c.push(bullet('Na corrida, vence quem terminou primeiro, mesmo que não seja a GPU.'));
  c.push(bullet('Previsão e ganho sempre aparecem como estimativas. Os dados são identificados como fictícios.'));
  c.push(bullet('Senhas, caminhos do computador e dados pessoais não aparecem. Os nomes dos integrantes ficam nos créditos.'));
}

function ensaio(c, d) {
  c.push(h1('7. O ensaio do vídeo horizontal', { novaPagina: true }));
  c.push(p(
    'Conforme avisado em sala, não haverá apresentação ao vivo, só os vídeos e os arquivos. Por isso, o ensaio foi o do '
    + 'vídeo horizontal, com o sistema rodando. Uma pessoa narra, e as outras cuidam de partes diferentes: operar o '
    + 'sistema, marcar o tempo, conferir o ambiente e anotar os problemas. Com uma só voz, fica mais fácil caber em '
    + '10 minutos e manter o ritmo.',
  ));

  c.push(h2('7.1 A preparação técnica'));
  c.push(p('Esta parte foi feita por scripts, antes do ensaio. Ela não substitui o que a equipe registrou.'));
  const demonstracao = opcional(() => e.aprovado('demonstracao.txt'));
  if (demonstracao) c.push(bullet(`Os serviços, a versão, a base, o modelo, os planos, os benchmarks, as mensagens e o assistente: ${demonstracao}.`));
  if (d.preparacao) {
    c.push(bullet('A duração de cada cena gravada do sistema:'));
    c.push(table([1200, 4438, 2000, 2000], [
      ['Cena', 'O que mostra', 'Duração', 'Sem as esperas longas'],
      ...Object.entries(d.preparacao).sort(([a], [b]) => a.localeCompare(b)).map(([id, x]) => [
        id, x.cena.replace(/-/g, ' '), segundos(x.duracao_s), x.duracao_curta_s ? segundos(x.duracao_curta_s) : 'igual',
      ]),
    ], { zebra: true, size: 16, align: [CENTRO, null, DIREITA, DIREITA] }));
  }

  c.push(h2('7.2 O ensaio da equipe'));
  const sistema = opcional(() => e.json('ensaio-no-sistema.json'));
  if (sistema) {
    c.push(p(
      `Pelos registros do sistema, o ensaio passou por ele em ${sistema.dia}, das ${sistema.inicio} às ${sistema.fim}, com `
      + `${sistema.pedidos} pedidos à API: ${sistema.usado}. ${sistema.versao} Esses registros não mostram quem usou cada `
      + 'conta, quem narrou nem o tempo de cada fala. Isso está nos registros da equipe, abaixo.',
    ));
  }
  const atas = (d.ensaio?.registros ?? []).filter((r) => r.tipo === 'ata');
  const individuais = (d.ensaio?.registros ?? []).filter((r) => r.tipo === 'individual');
  if (!atas.length) {
    const decisao = d.situacao?.sem_ensaio;
    if (!decisao && !RASCUNHO) throw new Error('Não há a ata do ensaio. Sem ela, a decisão da equipe precisa estar no situacao.json.');
    c.push(p(decisao ?? '[RASCUNHO: ainda não há a ata do ensaio]', { bold: true, color: 'B3261E' }));
    return;
  }
  c.push(...md(
    `Os registros foram copiados da [issue #${d.ensaio.issue}](${REPOSITORIO}/issues/${d.ensaio.issue}), sem mudar o texto. Cada um foi publicado pela conta indicada.`,
    d.tag,
  ));
  for (const r of [...atas, ...individuais]) {
    const quando = `${dia(r.em)}, às ${r.em.slice(11, 16)}`;
    c.push(h3(`${r.tipo === 'ata' ? 'Ata' : 'Registro individual'} — ${r.nome}, em ${quando}${r.editado ? ' (editado depois)' : ''}`));
    if (r.mesmo_texto_de) c.push(p(`Este texto é igual ao de ${r.mesmo_texto_de.map((x) => `@${x}`).join(', ')}.`, { bold: true, size: 17 }));
    if (r.campos_vazios.length) c.push(p(`Campos sem resposta: ${r.campos_vazios.join(', ')}.`, { italics: true, size: 17 }));
    c.push(...mono(r.texto.replace(/\r/g, '').split('\n').filter((l) => !/^```/.test(l)).flatMap((l) => quebrar(l))));
    c.push(espaco(60));
  }
  c.push(p(
    d.ensaio.sem_registro_individual.length
      ? `Sem registro individual: ${d.ensaio.sem_registro_individual.join(', ')}. A falta do registro não diz se a pessoa participou.`
      : 'Os cinco integrantes publicaram o registro individual.',
    { bold: true, size: 18 },
  ));
}

/** Uma linha comprida, quebrada para caber na largura da página. */
function quebrar(linha, colunas = 96) {
  const pedacos = [];
  let resto = linha;
  while (resto.length > colunas) {
    const corte = resto.lastIndexOf(' ', colunas);
    pedacos.push(resto.slice(0, corte > 0 ? corte : colunas));
    resto = resto.slice(corte > 0 ? corte + 1 : colunas);
  }
  return [...pedacos, resto];
}

function ajustesFinais(c, d) {
  const acoes = {
    164: ['Thiago ou João Pedro', 'Instalar numa máquina limpa, só com o README, e registrar o resultado na issue', 'até 04/12'],
    166: ['Equipe', 'Narrar, editar e publicar o vídeo horizontal no YouTube, como público ou não listado', 'até 04/12'],
    167: ['Equipe', 'Publicar o vídeo vertical, que está pronto, no Instagram, num Reel, com as duas marcações', 'até 04/12'],
    301: ['Marcio e Ingryd', 'Pedir a alguém de fora do desenvolvimento que siga dois fluxos, só com o Manual do Usuário, e registrar o resultado', 'até 04/12'],
    343: ['Depois da entrega', 'Atualizar o FastAPI e o Starlette, com uma rodada completa', 'depois de 05/12'],
    350: ['Pedro', 'Apresentar o otimizador e a GPU à equipe', 'até 04/12'],
    353: ['Pedro', 'Fechar a história depois deste documento. A tag e o Release já existem', 'com esta entrega'],
    354: ['Thiago e equipe', 'Fechar a história depois de concluir os registros do ensaio', 'com esta entrega'],
    355: ['Equipe', 'Enviar a entrega final, com os links dos documentos e dos dois vídeos', 'meta em 04/12; prazo em 05/12'],
  };
  const abertas = d.repositorio?.issues.abertas ?? [];
  const semAcao = abertas.filter((i) => !acoes[i.numero]);
  if (semAcao.length && !RASCUNHO) throw new Error(`Pendência sem o próximo passo: ${semAcao.map((i) => `#${i.numero}`).join(', ')}.`);

  c.push(h1('8. Os ajustes finais', { novaPagina: true }));
  c.push(h2('8.1 Os 11 itens do comunicado de 01/12'));
  c.push(p('O comunicado de 01/12 lista o que a entrega final precisa ter. Esta é a situação de cada item na data deste documento:'));
  const v = d.situacao?.videos;
  c.push(table([500, 3100, 1400, 4638], [
    ['#', 'Item', 'Situação', 'Onde está'],
    ['1', 'Sistema completo e funcional', 'Pronto', `A versão ${d.rodada.versao}, verificada por inteiro (seções 2 e 4)`],
    ['2', 'Todas as funcionalidades previstas', 'Pronto', `${d.requisitos.funcionais} requisitos funcionais. Dos não funcionais, ${d.requisitos.atendidos} atendidos, ${d.requisitos.emParte} em parte e ${d.requisitos.emAberto} em aberto, cada um com o motivo (seção 3.4)`],
    ['3', 'IA e otimização integradas', 'Pronto', 'A rede neural, o otimizador em quatro versões, inclusive em CUDA, e o assistente local (seção 2)'],
    ['4', 'Código completo e organizado no GitHub', 'Pronto', `A tag ${d.tag} e o Release final (seções 4 e 5)`],
    ['5', 'Banco de dados e instruções de instalação', 'Pronto', `O README, o modelo de dados e as migrações. A instalação do zero pela tag: ${d.instalacao ? d.instalacao.resultado : 'pendente no rascunho'}`],
    ['6', 'Documentação técnica', 'Pronto', 'O Manual Técnico, a arquitetura e a documentação da API'],
    ['7', 'Manual do Usuário', 'Pronto', 'As telas e o passo a passo. A observação de alguém de fora do desenvolvimento (#301) está em aberto'],
    ['8', 'Evidências dos testes', 'Pronto', 'Esta parte, com as suítes, a rodada e a instalação, e o plano de testes'],
    ['9', 'Correções pedidas nos feedbacks', 'Em parte', 'docs/devolutivas.md. A autoria dos commits e a revisão dos Pull Requests continuam em aberto (seção 5)'],
    ['10', 'Vídeo horizontal', v ? v.horizontal.estado : 'pendente no rascunho', `Seção 6. Prazo: ${v ? v.horizontal.prazo : 'a definir'}`],
    ['11', 'Vídeo vertical', v ? v.vertical.estado : 'pendente no rascunho', `Seção 6. Prazo: ${v ? v.vertical.prazo : 'a definir'}`],
  ], { zebra: true, align: [CENTRO], boldCol: 1, size: 16 }));

  c.push(h2('8.2 O que falta, quem faz e quando'));
  c.push(p('O sistema está congelado. O que falta é da equipe, dos vídeos e dos documentos da entrega final:'));
  c.push(table([4000, 1700, 2738, 1200], [
    ['O que falta', 'Quem', 'O que fazer', 'Quando'],
    ...abertas.map((i) => [`#${i.numero} — ${i.titulo}`, ...(acoes[i.numero] ?? ['a definir', 'a definir', 'a definir'])]),
    ['O documento da entrega final', 'Equipe', 'Pôr os links dos dois vídeos, abrir cada link e gerar o PDF. Os manuais e a documentação técnica da 1.0.0 já estão em PDF (#365)', 'até 04/12'],
    ['A revisão dos Pull Requests (RNF25)', 'Equipe', d.repositorio ? `${d.repositorio.pull_requests.com_aprovacao_de_colega} de ${d.repositorio.pull_requests.mesclados} têm a aprovação de um colega. Revisar os próximos` : 'Revisar os próximos', 'em cada PR'],
    ['Os pontos das histórias H111 a H118', 'Equipe', 'Confirmar a estimativa', 'até 04/12'],
    ['A trava do último administrador (#21)', 'Equipe', 'Dar o aval na issue. A trava já funciona e tem teste', 'até 04/12'],
  ], { zebra: true, boldCol: 0, size: 15 }));
  c.push(espaco(80));
  c.push(p('Se o ensaio ou a gravação mostrarem um problema que não seja grave, o ajuste será no roteiro ou na lista de limitações. O código continua o mesmo (seção 4.5).', { size: 18 }));
}

function montar() {
  const rodada = e.json('produto.json');
  const tag = `v${rodada.versao}`;
  const copia = opcional(() => congelados(S));
  const instalacao = opcional(() => e.instalacao());
  const instalacaoDaMain = opcional(() => e.instalacao('instalacao-main.txt'));
  const commitDasSuites = opcional(() => e.achar('testes.txt', /^Gerado em .+, no commit ([0-9a-f]{7,40})$/m)[1]);
  const dadosDoRepositorio = opcional(() => e.json('repositorio.json'));
  const congelamento = opcional(() => e.json('congelamento.json'));
  const bugs = e.json('bugs.json');

  const abertos = bugs.filter((b) => b.situacao !== 'corrigido');
  if (abertos.length && !RASCUNHO) throw new Error(`Defeito da sprint sem correção: ${abertos.map((b) => `#${b.numero}`).join(', ')}.`);
  const semPr = bugs.filter((b) => b.situacao === 'corrigido' && !b.prs.length);
  if (semPr.length && !RASCUNHO) throw new Error(`Defeito corrigido sem o Pull Request: ${semPr.map((b) => `#${b.numero}`).join(', ')}.`);

  const rastreabilidade = 'medicoes/rastreabilidade.md';
  const naoFuncionais = e.achar(rastreabilidade, /(\d+) requisitos não funcionais: (\d+) atendidos, (\d+) em parte[\s\S]*? e (\d+) em\s*(?:>\s*)?aberto/);
  const regras = e.aprovado('medicoes/regras.md');
  if (!/nas 12 regras/.test(regras)) throw new Error('A revisão das regras não traz as 12 regras.');

  const d = {
    rodada, tag, copia, instalacao, instalacaoDaMain, congelamento, bugs,
    repositorio: dadosDoRepositorio,
    versao: conferirVersao({ rodada, copia, tag, instalacao, commitDasSuites, repositorio: dadosDoRepositorio, congelamento }),
    corrigidos: bugs.filter((b) => b.situacao === 'corrigido'),
    edge: e.casos(),
    chrome: e.casos('casos-chrome.json'),
    verificacao: e.aprovado('verificacao.txt', 'verificações passaram').replace(/^As /, ''),
    validacoes: e.aprovado('validacoes.txt'),
    permissoes: e.aprovado('permissoes.txt'),
    persistencia: e.aprovado('persistencia.txt'),
    regras,
    telas: e.telas(),
    suites: opcional(() => e.suites()),
    carga: {
      resultado: e.aprovado('medicoes/importacao-10000-52.md'),
      registros: e.achar('medicoes/importacao-10000-52.md', /^\| registros importados \| ([\d.]+) \| \1 \| ok \|$/m)[1],
    },
    requisitos: {
      funcionais: e.achar(rastreabilidade, /\*\*(\d+ de \d+) requisitos funcionais implementados\*\*/)[1],
      total: naoFuncionais[1], atendidos: naoFuncionais[2], emParte: naoFuncionais[3], emAberto: naoFuncionais[4],
    },
    preparacao: opcional(() => e.json('preparacao.json')),
    ensaio: opcional(() => e.json('ensaio.json')),
    situacao: opcional(() => e.json('situacao.json')),
  };

  const c = [];
  abertura(c, d);
  versaoFinal(c, d);
  modulosFuncionando(c, d);
  correcaoDosBugs(c, d);
  codeFreeze(c, d);
  repositorio(c, d);
  videos(c, d);
  ensaio(c, d);
  ajustesFinais(c, d);
  return c;
}

module.exports = { montar };
