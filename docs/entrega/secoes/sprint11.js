/**
 * Parte XI do documento — Sprint 11 acadêmica: documentação e organização.
 *
 * Os dois manuais e a revisão do código entram **inteiros**, a partir das cópias
 * congeladas desta entrega. Os manuais usam a mesma função dos PDFs próprios.
 * O resto sai das evidências e dos registros, sem números digitados. A exceção
 * é a errata: ela aponta páginas e figuras do PDF já enviado, que não muda.
 *
 * Antes de montar, tudo precisa ser da mesma versão. A geração para se:
 * - o sistema da tag não for o da rodada final (`produto.json`);
 * - um arquivo dos manuais congelados tiver mudado;
 * - a instalação do zero não for dessa tag, ou o Release não existir;
 * - uma evidência registrar falha, ou um item do enunciado não tiver resposta.
 *
 * Para um rascunho antes da tag, use `GIH_RASCUNHO_XI=1`. A parte sai marcada, e o
 * PDF entregue nunca sai assim. Não use `GIH_RASCUNHO`: ela também muda as Partes
 * IX e X, que já foram entregues.
 *
 * As evidências ficam em `evidencias/sprint11/`. Da rodada final:
 *   produto.json, casos*.json, verificacao.txt, validacoes.txt, permissoes.txt,
 *   persistencia.txt, medicoes/ e testes.txt
 * A conferência que falhou na rodada anterior fica em rodada-anterior/.
 * Depois da rodada:
 *   node docs/entrega/congelar_manuais.js sprint11
 *   cp docs/17-revisao-do-codigo.md docs/entrega/evidencias/sprint11/
 *   scripts/revisar_codigo.py, instalar_do_zero.py (com a tag), registrar_repositorio.py,
 *   registrar_bugs.py, registrar_revisoes.py e registrar_commits.js (docs/14)
 */
const { AlignmentType } = require('docx');
const { p, rich, bullet, table, espaco, mono } = require('../comum/estilos');
const { h1, h2, h3 } = require('../comum/titulos');
const { parte } = require('../comum/markdown');
const { trecho } = require('../comum/evidencias');
const { leitores, commitDaTag, arvore } = require('../comum/leitores');
const { congelados } = require('../comum/manuais');
const { montarManual, REPOSITORIO } = require('../comum/manual');
const produto = require('../registrar_produto');

const S = 'sprint11';
const RASCUNHO = process.env.GIH_RASCUNHO_XI === '1';
const ENTREGAS = `${REPOSITORIO}/blob/main/docs/entregas`;
const REVISAO = '17-revisao-do-codigo.md';
const DIREITA = AlignmentType.RIGHT;

const e = leitores(S, { rascunho: RASCUNHO });

// O que o enunciado pede em cada manual, e o capítulo que responde. Se um capítulo
// mudar de nome, a geração para: um item do enunciado não pode ficar sem resposta.
const ITENS_DOS_MANUAIS = {
  usuario: [
    ['Apresentação e objetivo do sistema', 'Apresentação e objetivo'],
    ['Público-alvo', 'Público-alvo e perfis'],
    ['Orientações de acesso e autenticação', 'Acesso e autenticação'],
    ['Principais telas e funcionalidades', 'Telas e funcionalidades'],
    ['Passo a passo dos principais fluxos', 'Passo a passo'],
    ['Cadastros, consultas, relatórios e demais recursos', 'Cadastros, consultas e relatórios'],
    ['Mensagens, validações e situações comuns', 'Mensagens, validações e situações comuns'],
  ],
  tecnico: [
    ['Visão geral da arquitetura', 'Visão geral da arquitetura'],
    ['Tecnologias, linguagens e bibliotecas', 'Tecnologias, linguagens e bibliotecas'],
    ['Organização dos módulos e componentes', 'Módulos e componentes'],
    ['Estrutura do banco de dados', 'Banco de dados'],
    ['Requisitos de ambiente e dependências', 'Requisitos de ambiente'],
    ['Instalação e configuração', 'Instalação e configuração'],
    ['Como executar o sistema', 'Execução do sistema'],
    ['Variáveis de ambiente e serviços, sem credenciais', 'Variáveis de ambiente e serviços'],
    ['APIs e integrações', 'APIs e integrações'],
    ['IA, processamento e otimização', 'IA, processamento e otimização'],
    ['Manutenção e continuidade', 'Manutenção e continuidade'],
  ],
};

// Os documentos do enunciado, com o arquivo de cada um no repositório.
const DOCUMENTOS = [
  ['Visão do produto e objetivos', ['01-visao-do-produto.md']],
  ['Requisitos e regras de negócio (RN01 a RN11)', ['02-requisitos.md']],
  ['Casos de uso', ['03-casos-de-uso.md']],
  ['Histórias, cronograma e processo', ['04-product-backlog.md', '05-cronograma.md', '06-equipe-e-processo.md']],
  ['Arquitetura e decisões (ADRs)', ['07-arquitetura-preliminar.md']],
  ['Modelo de dados e diagramas do banco', ['08-modelo-de-dados.md']],
  ['Sistema visual e mapa das telas', ['09-sistema-visual.md']],
  ['Diagramas de classes e serviços', ['10-diagrama-de-classes.md']],
  ['Funcionalidades: cada requisito com a rota, a tela e o teste', ['11-rastreabilidade.md']],
  ['Testes e casos executados', ['12-plano-de-testes.md']],
  ['APIs', ['13-api.md']],
  ['Operação, medições e entregas', ['14-guia-de-operacao.md', 'medicoes/README.md']],
];

// A errata das legendas. As figuras e as páginas são as do PDF já enviado (308 páginas).
// `caso` é o registro que prova o resultado; `manual`, a captura que mostra a tela.
const ERRATA = [
  { figura: 129, pagina: 256, entrega: 'sprint09', caso: 'CT-F22', legenda: 'o plano calculado', mostra: 'só o formulário', manual: 'campanha-plano.jpg' },
  { figura: 136, pagina: 262, entrega: 'sprint09', caso: 'CT-V15', legenda: 'quanto falta no orçamento', mostra: 'só o formulário', manual: 'campanha-sem-solucao.jpg' },
  { figura: 138, pagina: 265, entrega: 'sprint09', caso: 'CT-N07', legenda: 'o endereço que não existe', mostra: 'o Painel', manual: 'pagina-nao-encontrada.jpg' },
  { figura: 139, pagina: 266, entrega: 'sprint09', caso: 'CT-N12', legenda: 'o aviso de alterações não salvas', mostra: 'o Painel', manual: 'alteracoes-nao-salvas.jpg' },
  { figura: 147, pagina: 286, entrega: 'sprint10', caso: 'CT-F19', legenda: 'o Painel com o período importado', mostra: 'o Painel de 16 a 22/11', manual: 'importacao-gravada.jpg' },
  { figura: 149, pagina: 287, entrega: 'sprint10', caso: 'CT-F22', legenda: 'o plano calculado', mostra: 'só o formulário', manual: 'campanha-plano.jpg' },
  { figura: 152, pagina: 288, entrega: 'sprint10', caso: 'CT-F33', legenda: 'os três relatórios', mostra: 'só o relatório da Campanha', manual: 'relatorio-risco.jpg' },
];

// ---------------------------------------------------------------- auxiliares
const limpo = (texto) => texto.replace(/`/g, '').replace(/\*\*/g, '').replace(/\s+/g, ' ').trim();
const dia = (iso) => (iso ? iso.slice(0, 10).split('-').reverse().join('/') : '—');
const simNao = (valor) => (valor ? 'sim' : 'não');
const dentroDaTabela = (texto) => limpo(texto).replace(/\|/g, '/');

/** Um trecho em Markdown, com links e no modo estrito. Os caminhos partem da raiz do repositório, na tag. */
let trechosMontados = 0;
function md(texto, tag) {
  trechosMontados += 1;
  return parte(texto, {
    legendas: {},
    titulos: [],
    estrito: true,
    links: {
      prefixo: `s11_${trechosMontados}`,
      resolver: (href) => ({
        externo: /^https?:\/\//.test(href) ? href : encodeURI(`${REPOSITORIO}/blob/${tag}/${decodeURI(href)}`),
      }),
    },
  });
}

/** Tudo precisa ser da mesma versão. No rascunho, devolve o que não bate em vez de parar. */
function conferirVersao({ rodada, copia, tag, instalacao, commitDasSuites, repositorio }) {
  const problemas = [];
  const commit = commitDaTag(tag);
  if (copia.versao !== rodada.versao) problemas.push(`os manuais são da ${copia.versao}, e a rodada, da ${rodada.versao}`);
  if (!commit) problemas.push(`a tag ${tag} não existe`);
  else {
    const mudou = produto.diferencas(rodada, commit);
    if (mudou.length) problemas.push(`o sistema da tag não é o da rodada (${mudou.join(', ')})`);
    if (instalacao && !commit.startsWith(instalacao.commit)) problemas.push(`a instalação do zero é do commit ${instalacao.commit}`);
    if (commitDasSuites && arvore(commitDasSuites) !== arvore(commit)) {
      problemas.push(`as suítes rodaram no commit ${commitDasSuites}, com outros arquivos`);
    }
  }
  if (instalacao && (instalacao.versao !== rodada.versao || instalacao.referencia !== tag)) {
    problemas.push(`a instalação do zero é da ${instalacao.referencia}`);
  }
  if (!repositorio.releases.some((r) => r.tag === tag)) problemas.push(`não há um Release da ${tag}`);
  // Sem nenhuma execução, não há prova de que a CI passou.
  const ci = repositorio.ci_da_ponta;
  if (!ci.length || ci.some((x) => x.resultado !== 'success')) problemas.push('a CI da main não está verde');
  if (problemas.length && !RASCUNHO) throw new Error(`As evidências não são da mesma versão: ${problemas.join('; ')}.`);
  return { commit, problemas };
}

/** Os itens do enunciado de um manual, e a recusa se o capítulo não existir mais. */
function itensDoManual(manual, secao) {
  return ITENS_DOS_MANUAIS[manual.chave].map(([item, capitulo]) => {
    const n = manual.capitulos.indexOf(capitulo);
    if (n < 0) throw new Error(`O ${manual.titulo} não tem o capítulo "${capitulo}" (${item}).`);
    return [item, `${secao}.${n + 1} ${capitulo}`];
  });
}

/** Uma evidência que pode ainda não existir no rascunho. */
function opcional(ler) {
  try {
    return ler();
  } catch (erro) {
    if (RASCUNHO) return null;
    throw erro;
  }
}

// ------------------------------------------------------------------ as seções
function abertura(c, d) {
  c.push(h1(`Parte XI — Sprint 11: Documentação e organização${RASCUNHO ? ' (RASCUNHO — evidências provisórias)' : ''}`, { novaPagina: true }));
  if (d.versao.problemas.length) c.push(p(`RASCUNHO: ${d.versao.problemas.join('; ')}.`, { bold: true, color: 'B3261E' }));
  c.push(p(
    'Esta parte entrega o que falta para outra pessoa entender, instalar, usar e manter o sistema: os dois manuais, '
    + 'a documentação revista, a revisão do código e o repositório organizado. Tudo se refere à versão '
    + `${d.rodada.versao}, que tem a tag ${d.tag}.`,
  ));
  c.push(p(
    'Os manuais e o relatório da revisão estão inteiros aqui. Os manuais também têm PDF próprio. Os números vêm das '
    + 'evidências e dos registros desta entrega. Só a errata cita páginas e figuras do PDF já enviado.',
  ));

  c.push(h2('As entregas do enunciado, e onde estão'));
  c.push(table([500, 3000, 6138], [
    ['#', 'Entrega', 'Onde está'],
    ['1', 'Manual do Usuário', `Seção 1, inteiro: ${d.usuario.capitulos.length} capítulos e ${d.usuario.figuras} telas`],
    ['2', 'Manual Técnico', `Seção 2, inteiro: ${d.tecnico.capitulos.length} capítulos, com o banco, as variáveis, o backup e a manutenção`],
    ['3', 'Documentação final', 'Seção 3: os links de cada documento e o que mudou para ficar igual ao sistema'],
    ['4', 'Revisão completa do código', 'Seção 4: o método, as correções, o que ficou e por quê, as ferramentas e a rodada final'],
    ['5', 'Organização do GitHub', 'Seção 5: cada item do enunciado, com a situação lida do próprio GitHub'],
    ['—', 'Registro das correções e melhorias', `Seção 6: ${d.bugs.length} defeitos, com a causa e a correção, e a errata das partes anteriores`],
    ['—', 'Link do repositório', 'Seção 7: o repositório, a versão instalada do zero, os commits e as revisões'],
    ['—', 'Pendências e próximos passos', 'Seção 8'],
  ], { zebra: true, align: [AlignmentType.CENTER], boldCol: 1, size: 18 }));

  c.push(h2('Números desta entrega'));
  const linhas = [
    ['Medida', 'Valor'],
    ['A versão', `${d.rodada.versao}, com a tag ${d.tag}`],
    ['Casos executados pela tela', `${d.edge.passaram} de ${d.edge.total} no ${d.edge.navegador}`],
    ['Casos de navegação em outro navegador', `${d.chrome.passaram} de ${d.chrome.total} no ${d.chrome.navegador}`],
    ['Verificação de ponta a ponta', d.verificacao],
    ['Validações e mensagens', d.validacoes],
    ['Permissões dos quatro perfis', d.permissoes],
    ['Regras de negócio', d.regras],
    ['Desligar, religar e conferir os dados', d.persistencia],
    ['Telas medidas no navegador', `${d.telas.total} telas, ${d.telas.medidas} medidas e ${d.telas.auditorias} auditorias sem nenhum problema`],
    ['Testes automatizados', d.suites ? e.aprovado('testes.txt') : 'pendente no rascunho'],
    ['Instalação do zero', d.instalacao ? d.instalacao.resultado : 'pendente no rascunho'],
    ['Defeitos registrados e corrigidos', `${d.corrigidos.length} de ${d.bugs.length}`],
    ['Pull Requests desta sprint', `${d.revisoes.length}, ${d.aprovados} com a aprovação de um colega no GitHub`],
  ];
  c.push(table([4200, 5438], linhas, { zebra: true, boldCol: 0, size: 18 }));
}

function manualInteiro(c, d, manual, secao, arquivoPdf) {
  c.push(h1(`${secao}. ${manual.titulo}`, { novaPagina: true }));
  c.push(...md(
    `O manual completo, com o mesmo texto e as mesmas imagens do [PDF próprio](${ENTREGAS}/${arquivoPdf}). Ele também `
    + `está no repositório, em [docs/${manual.arquivo}](docs/${manual.arquivo}): o link abre o texto usado aqui. Um `
    + 'teste compara o manual com o sistema a cada Pull Request ([test_manuais.py](api/tests/test_manuais.py)).',
    // O commit da cópia, e não a tag: o Manual Técnico mudou depois dela.
    d.copia.commit,
  ));
  c.push(table([4800, 4838], [['O que o enunciado pede', 'Onde está'], ...itensDoManual(manual, secao)], { zebra: true, boldCol: 0, size: 17 }));
  c.push(espaco(80));
  c.push(...montarManual({
    arquivo: manual.caminho,
    nivel: 2,
    base: [secao],
    prefixo: manual.prefixo,
    referencia: d.tag,
    outros: d.copia.manuais.filter((m) => m !== manual).map((m) => ({ arquivo: m.caminho, prefixo: m.prefixo })),
    titulos: [],
  }));
}

function documentacaoFinal(c, d) {
  c.push(h1('3. Documentação final', { novaPagina: true }));
  c.push(p(
    'Cada documento foi comparado com o código, as telas, o banco e o GitHub. Onde havia diferença, o texto passou a '
    + 'descrever o que o sistema faz. As decisões de arquitetura não foram reescritas: cada mudança virou um adendo à '
    + 'decisão, com o motivo.',
  ));
  c.push(h2('3.1 Os documentos'));
  c.push(p(`Os links levam aos arquivos da tag ${d.tag}:`, { size: 19 }));
  const links = DOCUMENTOS.map(([assunto, arquivos]) => `| ${assunto} | ${arquivos.map((a) => `[docs/${a}](docs/${a})`).join(', ')} |`);
  c.push(...md(['| Assunto | Documento |', '|---|---|', ...links].join('\n'), d.tag));
  c.push(...md(
    `A arquitetura, o modelo de dados, as classes e as medições também estão juntos na [documentação técnica em PDF](${ENTREGAS}/GRUPO-18-GIH-DOCUMENTACAO-TECNICA.pdf).`,
    d.tag,
  ));
  c.push(h2('3.2 O que mudou nesta revisão'));
  c.push(...md([
    '- **Requisitos e casos de uso:** as contagens e os fluxos foram conferidos um a um. Dois comportamentos descritos',
    `  não foram feitos e viraram pendência, sem apagar a descrição: [#332](${REPOSITORIO}/issues/332) e`,
    `  [#333](${REPOSITORIO}/issues/333).`,
    '- **Processo:** o texto mostra como o trabalho aconteceu. Os Pull Requests entram com commit de merge, a `main` não',
    '  exige a CI, e faltam as aprovações dos colegas.',
    '- **Arquitetura e dados:** adendos às decisões que mudaram. Cardinalidades, índices e diagramas são os do sistema',
    '  atual.',
    '- **Rastreabilidade:** o RNF26 passou de "atende" para "em parte". A CI roda em todo Pull Request, mas a `main` não',
    '  exige que ela passe.',
    '- **Manual Técnico, depois da tag:** o modelo completo do banco ficava ilegível na página e deu lugar a cinco',
    '  diagramas, com as mesmas ligações. O sistema não mudou.',
    '- **Números e datas:** a soma dos pontos e os totais foram refeitos por script, e o plano até 05/12 foi atualizado.',
    '',
    `Um teste confere cada requisito com a rota, a tela e o teste dele ([test_rastreabilidade.py](api/tests/test_rastreabilidade.py)), e`,
    'outro compara o modelo de dados com o banco ([test_modelo_de_dados.py](api/tests/test_modelo_de_dados.py)).',
  ].join('\n'), d.tag));
}

function revisaoDoCodigo(c, d) {
  c.push(h1('4. Revisão do código', { novaPagina: true }));
  c.push(...md(
    `O relatório completo da revisão, como está em [docs/${REVISAO}](${REPOSITORIO}/blob/main/docs/${REVISAO}). Depois dele, vêm os números e a rodada final.`,
    d.tag,
  ));
  const texto = e.texto(REVISAO);
  const corpo = texto.slice(texto.search(/^## /m));
  const capitulos = [...corpo.matchAll(/^## /gm)].length;
  c.push(...parte(corpo, {
    legendas: {},
    titulos: [],
    estrito: true,
    numeracao: { base: [4], de: 2, ate: 3 },
    links: {
      prefixo: 'rc',
      resolver: (href, ancoras) => {
        if (/^https?:\/\//.test(href)) return { externo: href };
        if (href.startsWith('#')) return { interno: ancoras.get(decodeURI(href.slice(1))) };
        return { externo: encodeURI(`${REPOSITORIO}/blob/main/${href.replace(/^\.\.\//, '')}`) };
      },
    },
  }));

  const r = d.revisao;
  c.push(h2(`4.${capitulos + 1} Os números`));
  c.push(p(`Gerados por scripts/revisar_codigo.py, no commit ${r.commit.slice(0, 7)}:`, { size: 19 }));
  c.push(table([5638, 2000, 2000], [
    ['Módulo', 'Arquivos', 'Linhas'],
    ...r.tamanho.modulos.map((m) => [m.nome, m.arquivos, m.linhas.toLocaleString('pt-BR')]),
  ], { zebra: true, boldCol: 0, size: 17, align: [null, DIREITA, DIREITA] }));
  c.push(espaco(80));
  c.push(table([7000, 2638], [
    ['Análise que a CI exige', 'Resultado'],
    ...r.analises.map((a) => [a.nome, a.passou ? 'nenhum aviso' : 'FALHA']),
  ], { zebra: true, boldCol: 0, size: 17 }));
  c.push(espaco(80));
  const a = r.auditorias;
  c.push(table([4200, 5438], [
    ['Ferramenta externa', 'Resultado'],
    ['gitleaks: segredos no histórico', `${a.segredos.achados} em ${a.segredos.commits} commits públicos; no teste da ferramenta, ela achou os ${a.segredos.controle} segredos falsos`],
    ['pip-audit: imagem da API', `${a.python.pacotes} pacotes; com aviso: ${a.python.com_aviso.map((x) => `${x.pacote} ${x.versao} (${x.avisos.length})`).join(', ') || 'nenhum'}`],
    ['npm audit: interface', `${a.npm_interface.avisos} avisos em ${a.npm_interface.dependencias} dependências`],
    ['npm audit: gerador do PDF', `${a.npm_gerador.avisos} avisos em ${a.npm_gerador.dependencias} dependências; só roda no computador de quem gera o documento`],
    ['vulture: código Python sem uso', `${a.sem_uso.vulture_no_produto} no sistema e ${a.sem_uso.vulture_fora_do_produto} nos testes e roteiros, todos parâmetros obrigatórios`],
    ['knip: código sem uso na interface', a.sem_uso.knip.join('; ') || 'nada'],
  ], { zebra: true, boldCol: 0, size: 17 }));
  c.push(espaco(60));
  c.push(p(
    `Indicadores, que não são defeitos: no Python do sistema, ${r.tamanho.funcoes_longas.length} funções têm 80 linhas ou mais, `
    + `e ${r.indicadores.funcoes_complexas.length} passam de 10 em complexidade. O código do sistema tem `
    + `${r.indicadores.marcas_de_pendencia.length} marcas de pendência, como TODO e FIXME.`,
    { size: 18 },
  ));

  c.push(h2(`4.${capitulos + 2} A rodada final`));
  const falhou = (nome, regex) => e.achar(`rodada-anterior/${nome}`, regex);
  // Com falha, o roteiro conta as que falharam, e não as que passaram.
  const [, vFalhas, vTotal] = falhou('verificacao.txt', /^(\d+) de (\d+) verificações falharam/m);
  const [, rOk, rTotal] = falhou('validacoes.txt', /Resultado: (\d+) de (\d+) respostas/);
  c.push(p(
    'A rodada foi refeita a cada mudança no sistema depois dela. Fora as quatro suítes e a instalação do zero, os '
    + 'resultados desta parte são os da última, feita no '
    + `commit ${d.rodada.commit.slice(0, 7)}. Os hashes dos arquivos desse commit são iguais aos da tag ${d.tag}.`,
  ));
  c.push(p(
    `Uma das rodadas não passou de primeira: a verificação terminou com ${vTotal - vFalhas} de ${vTotal}, e as validações, com `
    + `${rOk} de ${rTotal}. As duas conferências procuravam o código interno "RN03", que tinha saído da mensagem (#337), `
    + 'e elas não tinham sido atualizadas. O sistema respondia certo. As conferências foram corrigidas, e os dois '
    + 'roteiros rodaram de novo por inteiro.',
  ));
  if (d.suites) {
    c.push(p(`As quatro suítes rodaram depois, no commit ${d.commitDasSuites}, com os mesmos arquivos da tag ${d.tag}:`));
    c.push(table([3638, 1200, 1200, 1200, 1200, 1200], [
      ['Suíte', 'Testes', 'Passaram', 'Falharam', 'Pulados', 'Tempo'],
      ...d.suites.map((x) => [x.suite, x.total, x.passaram, x.falharam, x.pulados, `${x.segundos} s`]),
    ], { zebra: true, boldCol: 0, size: 17, align: [null, DIREITA, DIREITA, DIREITA, DIREITA, DIREITA] }));
  }
}

function organizacaoDoGithub(c, d) {
  const r = d.repositorio;
  const falta = Object.entries(r.arquivos).filter(([, existe]) => !existe).map(([nome]) => nome);
  if (falta.length && !RASCUNHO) throw new Error(`Falta na main: ${falta.join(', ')}.`);
  const apagados = opcional(() => e.json('ramos-apagados.json'));
  const abertos = r.marcos.filter((m) => m.situacao === 'aberto');
  const fechados = r.marcos.filter((m) => m.situacao === 'fechado');

  c.push(h1('5. Organização do GitHub', { novaPagina: true }));
  c.push(p(`A situação abaixo foi lida do GitHub em ${dia(r.gerado_em)} por scripts/registrar_repositorio.py, que não muda nada no repositório.`));
  c.push(h2('5.1 O que o enunciado pede'));
  c.push(table([3400, 6238], [
    ['Item', 'Como está'],
    ['Organização das pastas e arquivos', 'Uma pasta por parte do sistema, com dono no CODEOWNERS. As pastas web, nucleo, modelo e remoto e as migrações têm README'],
    ['Código-fonte atualizado', `A main está em ${r.ponta.slice(0, 7)}, com a CI verde. A versão entregue tem a tag ${d.tag}`],
    ['README com instruções de execução', 'A seção "Como executar". A instalação do zero segue esses passos (seção 7)'],
    ['Documentação técnica disponível', 'Na pasta docs/, com links no README, e em PDF em docs/entregas/'],
    ['Configuração e dependências', 'O .env.example, o Docker Compose, os requirements e os arquivos lock da interface e do gerador'],
    ['Histórico de commits organizado', 'Conventional Commits e um commit de merge por Pull Request. A lista está na seção 7'],
    ['Sem arquivos desnecessários nem dados sensíveis', `O gitleaks achou ${d.revisao.auditorias.segredos.achados} segredos em ${d.revisao.auditorias.segredos.commits} commits. O .gitignore cobre os .env, os backups do banco e os relatórios de teste`],
    ['Integrantes e informações gerais', 'No README: a equipe, as disciplinas e o objetivo. Os direitos estão no LICENSE, e os cuidados de segurança, no SECURITY.md'],
  ], { zebra: true, boldCol: 0, size: 17 }));

  c.push(h2('5.2 O que foi organizado'));
  if (apagados) {
    const doTipo = (tipo) => apagados.apagados.filter((x) => x.tipo === tipo);
    const total = apagados.apagados.length;
    const incorporados = doTipo('incorporado').length;
    const equivalentes = doTipo('equivalente').length;
    const substituidos = doTipo('substituido');
    if (incorporados + equivalentes + substituidos.length !== total) throw new Error('ramos-apagados.json tem um ramo sem tipo conhecido.');
    c.push(bullet(
      `Ramos: ${total} foram apagados. Antes, o nome e o commit de cada um foram salvos. `
      + `${incorporados} já estavam na main, e em outros ${equivalentes} cada commit tem um igual nela. `
      + `${substituidos.map((x) => `O ${x.ramo} tinha ${x.motivo}. `).join('')}`
      + 'Os commits que não estão na main foram guardados fora do repositório, e a restauração foi testada. '
      + `Agora o repositório tem ${r.ramos.length} ${r.ramos.length === 1 ? 'ramo' : 'ramos'}: ${r.ramos.join(', ')}.`,
    ));
  }
  c.push(bullet(`Apagar o ramo ao mesclar: ${simNao(r.apaga_o_ramo_ao_mesclar)}.`));
  c.push(bullet(`Marcos: ${fechados.length} fechados e ${abertos.length} abertos (${abertos.map((m) => `${m.titulo.split(' · ')[0]}, com ${m.issues_abertas} issues abertas`).join('; ')}).`));
  c.push(bullet(`Issues: ${r.issues.fechadas} fechadas e ${r.issues.abertas.length} abertas.`));
  c.push(bullet(`Tópicos: ${r.topicos.join(', ') || 'nenhum'}.`));
  c.push(bullet(`Releases: ${r.releases.map((x) => `${x.tag}, de ${dia(x.publicado_em)}`).join('; ')}.`));

  c.push(h2('5.3 O que a main exige, e o que não exige'));
  const x = r.protecao;
  c.push(table([6200, 3438], [
    ['Regra', 'Situação'],
    ['Toda mudança passa por um Pull Request', simNao(x.exige_pull_request)],
    ['Aprovações pedidas em cada Pull Request', x.aprovacoes_pedidas],
    ['A CI precisa passar para mesclar', x.testes_exigidos.length ? `sim: ${x.testes_exigidos.join(', ')}` : 'não exigido'],
    ['As regras valem para os administradores', simNao(x.vale_para_administradores)],
    ['O histórico pode ser reescrito', simNao(x.permite_reescrever_o_historico)],
    ['Pull Requests mesclados, até agora', r.pull_requests.mesclados],
    ['Com revisão pedida', r.pull_requests.com_revisao_pedida],
    ['Com a aprovação de um colega no GitHub', r.pull_requests.com_aprovacao_de_colega],
  ], { zebra: true, boldCol: 0, size: 17 }));
  c.push(espaco(60));
  c.push(p(
    'A CI roda em todo Pull Request, e o combinado da equipe é esperar que ela passe. Como a regra não vale para os '
    + 'administradores, um Pull Request pode entrar sem aprovação. Por isso, o RNF25 e o RNF26 estão "em parte" (seção 8).',
    { size: 19 },
  ));
}

function correcoesEMelhorias(c, d) {
  c.push(h1('6. Correções e melhorias', { novaPagina: true }));
  c.push(p(
    'Cada defeito tem uma issue com o que apareceu, a causa, a correção e como foi encontrado. O registro é gerado a '
    + `partir dessas issues. ${e.aprovado('bugs.txt')}.`,
  ));
  c.push(h2('6.1 As melhorias'));
  c.push(bullet('Dois manuais conferidos por testes a cada Pull Request, com imagens do sistema no ar.'));
  c.push(bullet('O backup e a restauração do banco foram testados e explicados passo a passo.'));
  c.push(bullet('Os testes conferem mais coisas: as mensagens sem códigos internos, o limite do leitor de formulários, os links dos documentos e os erros nos scripts.'));
  c.push(bullet('A geração da entrega recusa evidências com falha e manuais diferentes da versão testada.'));

  c.push(h2('6.2 Os defeitos'));
  for (const b of d.bugs) {
    // Um título de verdade, para não ficar sozinho no fim da página.
    c.push(h3(`#${b.numero} — ${limpo(b.titulo)}`));
    c.push(p(`Apareceu: ${limpo(b.apareceu)}`, { size: 17 }));
    c.push(p(`Causa: ${limpo(b.causa)}`, { size: 17 }));
    c.push(p(`${b.situacao === 'corrigido' ? 'Correção' : 'O que fazer'}: ${limpo(b.correcao)}`, { size: 17 }));
    c.push(p(`Como foi encontrado: ${limpo(b.encontrado)}`, { size: 17 }));
  }

  c.push(h2('6.3 Errata das Partes IX e X'));
  c.push(p(
    'As partes já entregues não mudam. Na revisão, apareceram sete legendas que não correspondem às imagens. O roteiro fotografa '
    + 'a tela no fim de cada caso, e nessas capturas a tela já tinha mudado, não mostrava tudo ou o resultado estava mais '
    + 'abaixo. O resultado de cada caso está no registro da execução:',
  ));
  c.push(table([1150, 1900, 1700, 2988, 1900], [
    ['Figura', 'A legenda diz', 'A imagem mostra', 'O que o registro do caso traz', 'Tela no Manual do Usuário'],
    ...ERRATA.map((x) => {
      const caso = leitores(x.entrega).json('casos.json').casos.find((k) => k.id === x.caso);
      if (!caso || caso.situacao !== 'ok') throw new Error(`${x.caso} não passou em ${x.entrega}: revise a errata.`);
      const legenda = new RegExp(`\\(manual/telas/${x.manual.replace('.', '\\.')} "([^"]+)"\\)`).exec(d.textoDoUsuario);
      if (!legenda) throw new Error(`O Manual do Usuário não tem a tela ${x.manual}: revise a errata.`);
      const obtido = dentroDaTabela(caso.obtido);
      return [
        `${x.figura}, p. ${x.pagina} (${x.caso})`, x.legenda, x.mostra,
        obtido.length > 170 ? `${obtido.slice(0, obtido.lastIndexOf(' ', 168))}…` : obtido,
        legenda[1],
      ];
    }),
  ], { zebra: true, boldCol: 0, size: 15 }));
  c.push(espaco(60));
  c.push(p('Outros três pontos das partes anteriores:'));
  c.push(bullet('Página 280: a lista dos requisitos não funcionais "em parte" não traz o RNF26. Ele pede a CI obrigatória, e a main não a exige. Desde a versão 1.4 do docs/11, ele está "em parte".'));
  c.push(bullet('Página 282: a lista dos Pull Requests da Sprint 10 termina em 21/11 e não traz os cinco seguintes, #292 e #297 a #300. Eles estão na seção 7.'));
  c.push(bullet(
    'Páginas 281 e 283: a instalação do zero da 1.0.0-rc.1 aparece com 16 de 16 conferências. O registro traz '
    + `${leitores('sprint10').instalacao().resultado.replace(/ conferências passaram$/, '')}. O documento usou por engano o `
    + 'resultado da persistência, que roda dentro da instalação. Nenhuma conferência falhou.',
  ));
}

function repositorio(c, d) {
  c.push(h1('7. Repositório', { novaPagina: true }));
  c.push(...md([
    `- **Repositório:** [${d.repositorio.endereco.replace('https://', '')}](${d.repositorio.endereco})`,
    `- **Esta versão:** [${d.tag}](${REPOSITORIO}/releases/tag/${d.tag})${d.versao.commit ? `, no commit ${d.versao.commit.slice(0, 7)}` : ''}`,
    `- **Manuais em PDF:** [Manual do Usuário](${ENTREGAS}/GRUPO-18-GIH-MANUAL-DO-USUARIO.pdf) e [Manual Técnico](${ENTREGAS}/GRUPO-18-GIH-MANUAL-TECNICO.pdf)`,
  ].join('\n'), d.tag));
  if (d.instalacao) {
    const i = d.instalacao;
    c.push(h2('7.1 A instalação do zero'));
    c.push(p(
      `Em ${i.quando}, a ${i.referencia} foi instalada num clone novo, só com os passos do README`
      + `${i.semCache ? ' e com as imagens construídas sem o cache do Docker' : ''}. O ensaio usou um projeto separado e conferiu:`,
      { size: 19 },
    ));
    i.lista.forEach((x) => c.push(bullet(x)));
    c.push(rich([{ t: 'Resultado: ', b: true, s: 19 }, { t: i.resultado, s: 19 }]));
    c.push(p('O ensaio não substitui a instalação por quem não escreveu o código (H72), que continua pendente.', { size: 18 }));
  }
  c.push(h2('7.2 Os Pull Requests'));
  c.push(p(
    'A primeira lista traz os que entraram depois da janela da Sprint 10 e não aparecem na Parte X. Eles fecharam as '
    + 'Sprints 09 e 10: as correções dos testes, as Partes IX e X e o PDF das duas.',
    { size: 19 },
  ));
  c.push(...mono(trecho(`${S}/commits.txt`, 'Sprint 10, fechamento', 'depois da última janela')));
  c.push(h2('7.3 Commits e autoria'));
  const { autores, coautores, commits } = e.autoria();
  c.push(p(
    `Os ${commits} commits do histórico têm ${autores.length === 1 ? 'o mesmo autor' : `${autores.length} autores`}. Os outros `
    + `integrantes aparecem como coautores, conforme a área de cada um (${coautores.map((x) => `${x.nome.split(' ')[0]} ${x.n}`).join(', ')}).`,
  ));
  c.push(h2('7.4 As revisões'));
  c.push(p(
    `O registro lista cada Pull Request do marco da Sprint 11 e quem foi chamado a revisar. ${e.aprovado('revisoes.txt')}. `
    + 'O #298 e o #300, que fecharam as Sprints 09 e 10, não estão em nenhum registro de revisões: cada um deles foi '
    + 'gerado antes do próprio merge.',
    { size: 19 },
  ));
  c.push(...mono(trecho(`${S}/revisoes.txt`, 'Resumo', 'Resultado:')));
}

function pendencias(c, d) {
  const fora = /^(H11[1-5]|Entrega da Sprint 11)\b/;
  const abertas = d.repositorio.issues.abertas.filter((i) => !fora.test(i.titulo));
  const acoes = {
    164: 'Thiago ou João Pedro instala numa máquina limpa, só com o README ou o Manual Técnico, e registra o resultado na issue',
    166: 'Gravar até 04/12, depois da apresentação do núcleo à equipe',
    167: 'Gravar até 04/12, depois da apresentação do núcleo à equipe',
    307: 'A equipe aprova uma regra; talvez mude o banco',
    308: 'A equipe aprova uma regra',
    309: 'Testar o limite em todos os fluxos, depois da entrega',
    332: 'Depois da entrega',
    333: 'Depois da entrega',
    343: 'Depois da entrega, com um teste da hora da gravação, todos os testes e uma nova rodada final',
  };
  const semAcao = abertas.filter((i) => !acoes[i.numero]);
  if (semAcao.length && !RASCUNHO) throw new Error(`Pendência sem o próximo passo: ${semAcao.map((i) => `#${i.numero}`).join(', ')}.`);

  c.push(h1('8. Pendências e próximos passos', { novaPagina: true }));
  c.push(p('As pendências abertas no GitHub e o que depende de pessoas, de outros equipamentos ou de novas medições:'));
  c.push(table([5200, 4438], [
    ['Pendência', 'Próximo passo'],
    ...abertas.map((i) => [`#${i.numero} — ${i.titulo}`, acoes[i.numero] ?? 'a definir']),
    ['O Manual do Usuário testado por alguém de fora (RNF20 e #301)', 'Uma pessoa que não participou do desenvolvimento segue dois fluxos só com o manual. Um integrante acompanha e registra o resultado, sem dizer quem testou'],
    ['Os Pull Requests aprovados por um colega (RNF25)', `${d.repositorio.pull_requests.com_aprovacao_de_colega} de ${d.repositorio.pull_requests.mesclados} têm a aprovação no GitHub. Cada dono aprova os próximos antes do merge`],
    ['A CI obrigatória na main (RNF26)', 'Depende de uma decisão da equipe sobre as regras da main'],
    ['O aval da equipe para a trava do último administrador (#21)', 'Cada integrante responde na issue. A trava já funciona e tem teste'],
    ['Os pontos das histórias H111 a H115', 'A equipe confirma a estimativa: 8, 5, 5, 8 e 3 pontos'],
    ['O Firefox (RNF08)', 'Rodar nele os casos de navegação. O sistema já foi conferido no Edge e no Chrome'],
    ['A base com 52 períodos (RNF04)', 'Medir. A maior medição até agora tem 10.000 parceiros e 12 períodos'],
    ['O núcleo conhecido por mais gente (R4)', 'Apresentar o núcleo à equipe e escrever docs/banca.md antes de gravar os vídeos'],
  ], { zebra: true, boldCol: 0, size: 16 }));
  c.push(espaco(80));
  c.push(p('O que a revisão do código deixou para depois, com o motivo de cada item, está na seção 4.', { size: 18 }));
  c.push(h2('Próximos passos, até 05/12'));
  c.push(bullet('Registrar os testes dos manuais, com a conta de quem fez cada um.'));
  c.push(bullet('Apresentar o núcleo à equipe, preparar a base de demonstração e gravar os dois vídeos até 04/12.'));
  c.push(bullet(`Passar da ${d.rodada.versao} para a 1.0.0, só com correções. Antes de publicá-la, repetir os testes, a rodada final e a instalação do zero.`));
}

function montar() {
  const rodada = e.json('produto.json');
  const tag = `v${rodada.versao}`;
  const copia = congelados(S);
  const [usuario, tecnico] = copia.manuais;
  const instalacao = opcional(() => e.instalacao());
  const commitDasSuites = opcional(() => e.achar('testes.txt', /^Gerado em .+, no commit ([0-9a-f]{7,40})$/m)[1]);
  const dadosDoRepositorio = e.json('repositorio.json');
  const bugs = e.json('bugs.json');
  const revisoes = e.json('revisoes.json');
  const revisao = e.json('revisao.json');
  if (!revisao.auditorias) throw new Error('O revisao.json não tem as auditorias: rode o revisar_codigo.py com --auditorias.');
  e.aprovado('revisao.txt');

  const d = {
    rodada, tag, copia, usuario, tecnico, instalacao, commitDasSuites, bugs, revisoes, revisao,
    repositorio: dadosDoRepositorio,
    versao: conferirVersao({ rodada, copia, tag, instalacao, commitDasSuites, repositorio: dadosDoRepositorio }),
    corrigidos: bugs.filter((b) => b.situacao === 'corrigido'),
    aprovados: revisoes.filter((r) => r.aprovado).length,
    edge: e.casos(),
    chrome: e.casos('casos-chrome.json'),
    verificacao: e.aprovado('verificacao.txt', 'verificações passaram').replace(/^As /, ''),
    validacoes: e.aprovado('validacoes.txt'),
    permissoes: e.aprovado('permissoes.txt'),
    persistencia: e.aprovado('persistencia.txt'),
    regras: e.aprovado('medicoes/regras.md'),
    telas: e.telas(),
    suites: opcional(() => e.suites()),
    textoDoUsuario: e.texto(`manuais/${usuario.arquivo}`),
  };

  const c = [];
  abertura(c, d);
  manualInteiro(c, d, usuario, 1, 'GRUPO-18-GIH-MANUAL-DO-USUARIO.pdf');
  manualInteiro(c, d, tecnico, 2, 'GRUPO-18-GIH-MANUAL-TECNICO.pdf');
  documentacaoFinal(c, d);
  revisaoDoCodigo(c, d);
  organizacaoDoGithub(c, d);
  correcoesEMelhorias(c, d);
  repositorio(c, d);
  pendencias(c, d);
  return c;
}

module.exports = { montar };
