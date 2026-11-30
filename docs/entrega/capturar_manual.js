/**
 * Captura as telas dos manuais (`docs/15` e `docs/16`), em `docs/manual/telas/`.
 *
 *   GIH_ADMIN_SENHA=... node docs/entrega/capturar_manual.js <etapa>
 *
 * Etapas, nesta ordem: otimizacao, acesso, analise, comunicacao, administracao e
 * importacao. A otimização vem primeiro porque o benchmark usa a placa, e o modelo
 * de linguagem ainda não pode estar carregado nela. A importação vem por último
 * porque cria uma semana nova.
 *
 * **As imagens precisam mostrar o que a legenda diz.** As que existiam não
 * serviam: telas vazias, a mesma imagem com legendas diferentes e uma semana do
 * ano 2096. Por isso:
 *
 * - **as datas saem da base** (`/api/painel/recortes`): a semana depois da última;
 * - **cada captura confere a tela antes da foto** e para a etapa se ela não
 *   mostra o que deve: o plano viável, a resposta com a fonte, a placa medida;
 * - **nada é recriado, e nada sobra.** As pessoas são descartáveis, e a limpeza é
 *   a da verificação de ponta a ponta. O roteiro conta a base antes e depois, e
 *   reprova se sobrar algo. Só ficam os registros de segurança, como a auditoria
 *   e as tentativas de entrada, e as contas desativadas.
 *
 * O parceiro novo da importação não leva a marca no nome, que sairia na foto: a
 * API o exclui depois da limpeza, quando ele já não tem histórico.
 *
 * Precisa do sistema no ar com a base de demonstração, a GPU e o assistente.
 */
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const {
  WEB, RAIZ_API, esperar, ir, pelaApi, calcularPlano, python, sessaoDe, executar,
} = require('./comum/captura');

const SAIDA = path.join(__dirname, '..', 'manual', 'telas');
// 1.280 px de tela em 1.440 px de imagem: na página, a letra fica maior do que numa tela de 1.440.
const VISOR = { width: 1280, height: 860, deviceScaleFactor: 1.125 };
// A mesma imagem, com a tela mais larga: para a tabela que não cabe em 1.280 px.
const VISOR_LARGO = { width: 1440, height: 968, deviceScaleFactor: 1 };
const QUALIDADE = 76;
const NOVO = 'Padaria Exemplo';
// A altura do cabeçalho fixo, que cobriria o alto do que se quer mostrar.
const CABECALHO = 92;

// --------------------------------------------------------------- a base, antes e depois
/** Quantas linhas há em cada tabela, fora as de segurança, e os limiares em vigor. */
function contarBase() {
  const codigo = [
    'import json, sys',
    "sys.path.insert(0, '.')",
    'from sqlalchemy import create_engine, func, select',
    'import app.modelos',
    'from app.db import Base',
    'from e2e.limpeza import url_do_banco',
    "fora = {'auditoria', 'usuario', 'sessao_acesso', 'tentativa_login'}",
    'c = create_engine(url_do_banco()).connect()',
    'r = {t.name: c.scalar(select(func.count()).select_from(t)) for t in Base.metadata.sorted_tables if t.name not in fora}',
    "t = Base.metadata.tables['configuracao_segmentacao']",
    "r['limiares'] = ' '.join(str(v) for v in c.execute(select(t.c.top_n, t.c.periodos_tendencia, t.c.periodos_novato)).one())",
    'print(json.dumps(r))',
  ].join('\n');
  return JSON.parse(execFileSync(python(), ['-c', codigo], {
    cwd: RAIZ_API, encoding: 'utf8', env: { ...process.env, PYTHONIOENCODING: 'utf-8' },
  }));
}

// ------------------------------------------------------------------- na página
const botao = (nome) => `::-p-aria([name="${nome}"][role="button"])`;

/** A tela parada: sem rede e sem nada marcado como ocupado. */
async function assentar(pagina, limite = 30000) {
  await pagina.waitForNetworkIdle({ idleTime: 400, timeout: limite }).catch(() => {});
  await pagina.waitForFunction(() => !document.querySelector('[aria-busy="true"]'), { timeout: limite });
  await esperar(300);
}

async function abrir(pagina, caminho, seletor) {
  await ir(pagina, caminho, seletor);
  await assentar(pagina);
}

/** Preenche como a pessoa: o React só percebe o valor pelo evento do próprio campo. */
async function preencher(pagina, seletor, valor) {
  await pagina.waitForSelector(seletor, { timeout: 15000 });
  await pagina.$eval(seletor, (el, v) => {
    const tipo = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement
      : el instanceof HTMLSelectElement ? HTMLSelectElement : HTMLInputElement;
    Object.getOwnPropertyDescriptor(tipo.prototype, 'value').set.call(el, v);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
  }, valor);
}

async function clicar(pagina, seletor) {
  const alvo = await pagina.waitForSelector(seletor, { visible: true, timeout: 15000 });
  await alvo.evaluate((el) => el.scrollIntoView({ block: 'center' }));
  await esperar(150);
  await alvo.click();
}

/** O clique na confirmação da própria página (o sistema nunca usa a do navegador). */
async function confirmar(pagina, acao) {
  await pagina.waitForSelector('.confirmacao', { visible: true, timeout: 15000 });
  await pagina.evaluate((nome) => {
    const b = [...document.querySelectorAll('.confirmacao button')].find((x) => x.innerText.trim() === nome);
    if (!b) throw new Error(`a confirmação não tem "${nome}"`);
    b.click();
  }, acao);
}

/** O texto que a tela precisa mostrar antes da foto. Sem ele, a etapa para. */
async function exigir(pagina, texto, porque, limite = 20000) {
  await pagina.waitForFunction(
    (t) => document.body.innerText.replace(/\s+/g, ' ').includes(t), { timeout: limite }, texto,
  ).catch(() => { throw new Error(`A tela não mostra "${texto}" — ${porque}.`); });
}

/** Rola até o alvo ficar logo abaixo do cabeçalho fixo, ou no meio da tela. */
async function rolar(pagina, seletor, onde = 'alto') {
  await pagina.waitForSelector(seletor, { timeout: 15000 });
  await pagina.$eval(seletor, (el, alto, cabecalho) => {
    if (!alto) el.scrollIntoView({ block: 'center' });
    else window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - cabecalho);
  }, onde === 'alto', CABECALHO);
  await esperar(300);
}

const soma = (dia, dias) => {
  const d = new Date(`${dia}T12:00:00Z`);
  d.setUTCDate(d.getUTCDate() + dias);
  return d.toISOString().slice(0, 10);
};

/** A semana seguinte à última da base. */
async function proximaSemana(pagina) {
  const { dados } = await pelaApi(pagina, 'GET', '/api/painel/recortes');
  const ultima = dados.periodos.map((p) => p.data_fim).sort().at(-1);
  return { inicio: soma(ultima, 1), fim: soma(ultima, 7) };
}

/** Um plano viável calculado pela gestora, para as telas que dependem dele. */
async function planoDeExemplo(gestor, orcamento = '12000.00', maximo = 20) {
  const semana = await proximaSemana(gestor);
  const plano = await calcularPlano(gestor, {
    orcamento, maximo_acoes: maximo, cota_cauda_longa: '0.3',
    aplicacao_inicio: semana.inicio, aplicacao_fim: semana.fim,
  });
  if (plano.erro || !plano.viavel) throw new Error(`O plano de exemplo não saiu: ${plano.erro ?? plano.motivo}`);
  return plano;
}

async function assistenteNoAr(pagina) {
  const { dados } = await pelaApi(pagina, 'GET', '/api/assistente');
  if (!dados?.assistente?.disponivel) throw new Error('O assistente está fora do ar: suba com o perfil "assistente".');
}

// --------------------------------------------------------------------- as etapas
async function otimizacao({ gestor, fotografar }) {
  // 1. O benchmark antes de tudo, com a placa livre.
  await abrir(gestor, '/benchmark', 'section[aria-labelledby="t-cenario"]');
  const { dados: estado } = await pelaApi(gestor, 'GET', '/api/benchmark');
  await clicar(gestor, botao('Rodar benchmark'));
  await exigir(gestor, 'Benchmark em andamento', 'o benchmark não começou');
  await gestor.waitForFunction(() => !document.body.innerText.includes('Benchmark em andamento'), { timeout: 900000 });
  await assentar(gestor);
  const { dados: feitos } = await pelaApi(gestor, 'GET', '/api/benchmarks');
  const ultimo = (feitos.itens ?? feitos)[0];
  const { dados: medido } = await pelaApi(gestor, 'GET', `/api/benchmarks/${ultimo.id}`);
  const placa = medido.colunas.find((c) => c.coluna === 'GPU');
  if (placa?.situacao !== 'MEDIDA') {
    throw new Error(`A GPU não foi medida (${placa?.motivo ?? estado?.motivo ?? 'sem motivo'}): suba com o docker-compose.gpu.yml.`);
  }
  await rolar(gestor, 'section[aria-labelledby="t-resultado"]');
  await fotografar(gestor, 'benchmark');

  // 2. A campanha: o que se pede, e o plano que sai.
  const semana = await proximaSemana(gestor);
  await abrir(gestor, '/campanha', 'section[aria-labelledby="t-restricoes"]');
  await preencher(gestor, '#campo-orcamento', '12.000,00');
  await preencher(gestor, '#campo-maximo_acoes', '20');
  await preencher(gestor, '#campo-cota_cauda_longa', '30');
  await preencher(gestor, '#campo-aplicacao_inicio', semana.inicio);
  await preencher(gestor, '#campo-aplicacao_fim', semana.fim);
  await rolar(gestor, 'section[aria-labelledby="t-restricoes"]');
  await fotografar(gestor, 'campanha-restricoes');
  await clicar(gestor, botao('Calcular plano'));
  await confirmar(gestor, 'Calcular plano');
  await exigir(gestor, 'Plano calculado', 'o plano não saiu', 180000);
  await assentar(gestor, 180000);
  await rolar(gestor, 'section[aria-labelledby="t-plano"]');
  await fotografar(gestor, 'campanha-plano');

  // 3. O catálogo, na mesma tela.
  await rolar(gestor, 'section[aria-labelledby="t-catalogo"]');
  await fotografar(gestor, 'campanha-catalogo');

  // 4. A campanha que não tem solução: a cota não cabe no orçamento.
  await abrir(gestor, '/campanha', 'section[aria-labelledby="t-restricoes"]');
  await preencher(gestor, '#campo-orcamento', '100,00');
  await preencher(gestor, '#campo-maximo_acoes', '8');
  await preencher(gestor, '#campo-cota_cauda_longa', '100');
  await preencher(gestor, '#campo-aplicacao_inicio', semana.inicio);
  await preencher(gestor, '#campo-aplicacao_fim', semana.fim);
  await clicar(gestor, botao('Calcular plano'));
  await confirmar(gestor, 'Calcular plano');
  await exigir(gestor, 'Sem solução viável', 'a campanha impossível não foi recusada', 180000);
  await assentar(gestor, 180000);
  await rolar(gestor, 'section[aria-labelledby="t-plano"]');
  await fotografar(gestor, 'campanha-sem-solucao');

  // 5. Dois planos lado a lado.
  const a = await planoDeExemplo(gestor, '8000.00', 12);
  const b = await planoDeExemplo(gestor, '15000.00', 24);
  await abrir(gestor, `/execucoes/comparar?a=${a.id}&b=${b.id}`, 'section[aria-labelledby="t-saiu"]');
  await fotografar(gestor, 'execucoes-comparar');
}

async function acesso({ gestor, navegador, fotografar }) {
  const contexto = await navegador.createBrowserContext();
  const visitante = await contexto.newPage();
  await visitante.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: 'light' }]);
  await visitante.setViewport(VISOR);
  await abrir(visitante, '/entrar', '#campo-login');
  await fotografar(visitante, 'entrar');

  // Uma senha errada só, e com um login que não existe: a resposta é a mesma, e nenhuma conta é travada.
  await preencher(visitante, '#campo-login', 'ana.exemplo');
  await preencher(visitante, '#campo-senha', 'senha-de-exemplo-errada');
  await clicar(visitante, botao('Entrar'));
  await exigir(visitante, 'Login ou senha inválidos', 'a entrada errada não foi recusada');
  await assentar(visitante);
  await fotografar(visitante, 'entrar-recusada');
  await contexto.close();

  await abrir(gestor, '/conta', 'section[aria-labelledby="t-trocar"]');
  const campos = await gestor.$$eval('section[aria-labelledby="t-trocar"] input', (l) => l.map((i) => `#${i.id}`));
  if (campos.length !== 3) throw new Error(`A troca de senha tem ${campos.length} campos, e não 3.`);
  const valores = ['nao-e-a-senha-atual', 'Exemplo-de-senha-2026', 'Exemplo-de-senha-2026'];
  for (const [i, seletor] of campos.entries()) await preencher(gestor, seletor, valores[i]);
  await clicar(gestor, botao('Trocar a senha'));
  await exigir(gestor, 'A senha atual está incorreta', 'a senha atual errada não foi recusada');
  await assentar(gestor);
  await fotografar(gestor, 'conta-senha-atual-errada');
}

async function analise({ gestor, analista, fotografar }) {
  await assistenteNoAr(analista);
  const plano = await planoDeExemplo(gestor);

  await abrir(analista, '/', 'section[aria-labelledby="titulo-indicadores"]');
  await exigir(analista, 'Última campanha', 'o painel não mostra o plano');
  await fotografar(analista, 'painel');
  await rolar(analista, 'section[aria-labelledby="titulo-ranking"]');
  await fotografar(analista, 'painel-ranking');

  // Na ordem do risco, e na janela larga: em 1.280 px, a coluna do risco fica cortada.
  await analista.setViewport(VISOR_LARGO);
  await abrir(
    analista, '/parceiros?segmento=EM_RISCO&ordenar_por=risco&descendente=true',
    'section[aria-labelledby="titulo-lista"] tbody tr',
  );
  const cortada = await analista.$eval(
    'section[aria-labelledby="titulo-lista"] table',
    (t) => t.getBoundingClientRect().right > t.parentElement.getBoundingClientRect().right + 1,
  );
  if (cortada) throw new Error('A tabela de parceiros não cabe inteira na foto.');
  await fotografar(analista, 'parceiros-em-risco');
  await analista.setViewport(VISOR);

  // A ficha de um parceiro que está no plano e tem previsão: os três blocos com conteúdo.
  const noPlano = plano.itens?.[0]?.parceiro_id;
  if (!noPlano) throw new Error('O plano de exemplo não tem itens.');
  await abrir(analista, `/parceiros/${noPlano}`, 'section[aria-labelledby="titulo-desempenho"]');
  await exigir(analista, 'Estimativa', 'a ficha não mostra a previsão');
  await fotografar(analista, 'parceiro-ficha');
  const nome = await analista.$eval('#campo-nome', (el) => el.value);

  // O aviso de alterações não salvas, ao sair pelo menu.
  await preencher(analista, '#campo-contato', 'contato@exemplo.test');
  await analista.evaluate(() => {
    [...document.querySelectorAll('nav a')].find((a) => a.getAttribute('href') === '/')?.click();
  });
  await analista.waitForSelector('[role="alertdialog"]', { visible: true, timeout: 10000 });
  await rolar(analista, '[role="alertdialog"]', 'meio');
  await fotografar(analista, 'alteracoes-nao-salvas');
  await clicar(analista, botao('Sair sem salvar'));
  await assentar(analista);

  // O cadastro recusado, com o caminho para o que já existe.
  await abrir(analista, '/parceiros/novo', '#campo-nome');
  await preencher(analista, '#campo-nome', nome);
  await clicar(analista, botao('Cadastrar parceiro'));
  await exigir(analista, 'Abrir o cadastro de', 'o nome repetido não foi recusado');
  await assentar(analista);
  await fotografar(analista, 'parceiro-nome-repetido');

  await abrir(analista, '/assistente', '#campo-pergunta');
  await preencher(analista, '#campo-pergunta', 'Quais são os 5 parceiros com maior faturamento?');
  await clicar(analista, botao('Perguntar'));
  await analista.waitForSelector('.resposta', { timeout: 240000 });
  await assentar(analista, 240000);
  await exigir(analista, 'Fonte', 'a resposta não traz a fonte');
  if (!(await analista.$('.resposta--respondida'))) throw new Error('O assistente não respondeu à pergunta de exemplo.');
  await fotografar(analista, 'assistente');

  await abrir(gestor, '/modelo', 'section[aria-labelledby="t-versao"]');
  await fotografar(gestor, 'modelo');
  await abrir(analista, '/relatorios/risco', 'article.folha table');
  await fotografar(analista, 'relatorio-risco');
}

async function comunicacao({ gestor, fotografar }) {
  await assistenteNoAr(gestor);
  const plano = await planoDeExemplo(gestor, '4000.00', 6);
  await abrir(gestor, `/mensagens?plano=${plano.id}`, 'section[aria-labelledby="t-gerar"]');
  const gerar = await gestor.waitForFunction(
    () => [...document.querySelectorAll('button')].find((b) => /^Gerar \d+ mensage/.test(b.innerText.trim())),
    { timeout: 30000 },
  );
  await assentar(gestor);
  await fotografar(gestor, 'mensagens-publico');

  await gerar.evaluate((b) => b.click());
  await gestor.waitForFunction(
    () => document.body.innerText.includes('Ver estas mensagens na fila de aprovação'), { timeout: 900000 },
  );
  await assentar(gestor, 60000);
  const { dados: geracao } = await pelaApi(gestor, 'GET', '/api/mensagens/geracao');
  const lote = geracao.ultimo.id;
  const { dados: feito } = await pelaApi(gestor, 'GET', `/api/mensagens/lotes/${lote}`);
  const doModelo = feito.mensagens.filter((m) => m.redator === 'MODELO').length;
  if (!doModelo) throw new Error('Nenhuma mensagem foi redigida pelo modelo de linguagem.');
  console.log(`mensagens: ${feito.mensagens.length}, ${doModelo} redigidas pelo modelo`);
  await rolar(gestor, 'section[aria-labelledby="t-geracao"]');
  await fotografar(gestor, 'mensagens-geradas');

  await abrir(gestor, `/aprovacao?lote=${lote}`, 'ol.lista-mensagens > li');
  await fotografar(gestor, 'aprovacao-fila');
  await clicar(gestor, `ol.lista-mensagens > li ${botao('Rejeitar')}`);
  await preencher(gestor, 'ol.lista-mensagens textarea', 'Combinar por telefone antes de enviar.');
  await rolar(gestor, 'ol.lista-mensagens textarea', 'meio');
  await fotografar(gestor, 'aprovacao-rejeitar');
}

async function administracao({ gestor, analista, administrador, outraPessoa, fotografar }) {
  const { dados: lista } = await pelaApi(gestor, 'GET', '/api/parceiros?ordenar_por=faturamento&descendente=true&tamanho=1');
  const parceiro = lista.itens[0];

  await abrir(administrador, '/usuarios', 'section[aria-labelledby="t-usuarios"] tbody tr');
  await fotografar(administrador, 'usuarios');

  // A conta de perfil Parceiro, com o parceiro achado pelo nome. O formulário não é enviado.
  await abrir(administrador, '/usuarios/novo', '#campo-login');
  await preencher(administrador, '#campo-login', 'parceiro.exemplo');
  await preencher(administrador, '#campo-nome', 'Parceiro de Exemplo');
  await preencher(administrador, '#campo-perfil', 'PARCEIRO');
  await preencher(administrador, '#campo-parceiro_id', parceiro.nome);
  await clicar(administrador, botao(parceiro.nome));
  await exigir(administrador, 'A conta vê só o desempenho de', 'o parceiro não foi escolhido');
  await assentar(administrador);
  await rolar(administrador, '#campo-nome', 'meio');
  await fotografar(administrador, 'usuario-novo');

  await abrir(administrador, '/auditoria', 'section[aria-labelledby="t-registros"] tbody tr');
  await fotografar(administrador, 'auditoria');

  // A configuração para na confirmação, e nada é gravado.
  await abrir(administrador, '/configuracao', '#campo-top_n');
  const emVigor = await administrador.$eval('#campo-top_n', (el) => el.value);
  await preencher(administrador, '#campo-top_n', String(Number(emVigor) + 5));
  await clicar(administrador, botao('Salvar limiares'));
  await administrador.waitForSelector('.confirmacao', { visible: true, timeout: 10000 });
  await rolar(administrador, '.confirmacao', 'meio');
  await fotografar(administrador, 'configuracao');
  await confirmar(administrador, 'Cancelar');

  const portal = await outraPessoa('parceiro', 'PARCEIRO', 'Parceiro de Exemplo', { parceiro_id: parceiro.id });
  await abrir(portal, '/meu-desempenho', 'section[aria-labelledby="titulo-meu-faturamento"]');
  await fotografar(portal, 'meu-desempenho');

  await abrir(gestor, '/ajuda', '#pode-fazer');
  await fotografar(gestor, 'ajuda');
  await abrir(analista, '/modelo', '.aviso-pagina');
  await exigir(analista, 'não abre esta tela', 'a tela do modelo abriu para a analista');
  await fotografar(analista, 'sem-acesso');
  await abrir(gestor, '/endereco-que-nao-existe', '.aviso-pagina');
  await exigir(gestor, '/endereco-que-nao-existe', 'a página não mostra o endereço');
  await fotografar(gestor, 'pagina-nao-encontrada');
}

async function importacao({ analista, fotografar }) {
  const semana = await proximaSemana(analista);
  const { dados: lista } = await pelaApi(analista, 'GET', '/api/parceiros?ordenar_por=faturamento&descendente=true&tamanho=5');
  const { dados: repetido } = await pelaApi(analista, 'GET', `/api/parceiros?busca=${encodeURIComponent(NOVO)}&tamanho=5`);
  if (repetido.itens.length) throw new Error(`A base já tem "${NOVO}": escolha outro nome para o exemplo.`);
  const reais = (v) => Number(v).toFixed(2).replace('.', ',');
  const linhas = lista.itens.map((p, i) => [
    p.nome, reais(Number(p.desempenho.faturamento) * (1.04 - i * 0.02)), Math.round(p.desempenho.pedidos * (1.03 - i * 0.02)),
  ].join(';'));
  const texto = ['Parceiro;Faturamento;Pedidos', ...linhas, `${NOVO};3480,50;96`, `${lista.itens[0].nome} 2;12 mil;40`].join('\n');

  // 1. Sem o período, o sistema recusa antes de ler o relatório.
  await abrir(analista, '/importacao', '#campo-texto');
  await preencher(analista, '#campo-texto', texto);
  await clicar(analista, botao('Ver a prévia'));
  await analista.waitForSelector('#campo-periodo_inicio-erro', { visible: true, timeout: 15000 });
  await rolar(analista, 'section[aria-labelledby="titulo-novo-relatorio"]');
  await fotografar(analista, 'importacao-sem-periodo');

  // 2. A prévia: o que entra, o parceiro novo e a linha recusada.
  const pedirPrevia = async () => {
    await preencher(analista, '#campo-periodo_inicio', semana.inicio);
    await preencher(analista, '#campo-periodo_fim', semana.fim);
    await clicar(analista, botao('Ver a prévia'));
    await analista.waitForSelector('section[aria-labelledby="titulo-previa"]', { visible: true, timeout: 20000 });
    await assentar(analista);
  };
  await pedirPrevia();
  await exigir(analista, NOVO, 'a prévia não mostra o parceiro novo');
  await exigir(analista, '1 linha rejeitada', 'a prévia não mostra a linha recusada');
  await rolar(analista, 'section[aria-labelledby="titulo-previa"]');
  await fotografar(analista, 'importacao-previa');

  // 3. Gravada.
  const gravar = () => analista.evaluate(() => {
    [...document.querySelectorAll('button')].find((b) => /^Gravar/.test(b.innerText.trim())).click();
  });
  await gravar();
  await exigir(analista, 'Importação gravada', 'a importação não foi gravada');
  await assentar(analista);
  await rolar(analista, 'section[aria-labelledby="titulo-novo-relatorio"]');
  await fotografar(analista, 'importacao-gravada');

  // 4. A mesma semana de novo: o sistema pergunta antes de substituir.
  await abrir(analista, '/importacao', '#campo-texto');
  await preencher(analista, '#campo-texto', texto);
  await pedirPrevia();
  await gravar();
  await analista.waitForSelector('.confirmacao', { visible: true, timeout: 15000 });
  await rolar(analista, '.confirmacao', 'meio');
  await fotografar(analista, 'importacao-periodo-repetido');
  await confirmar(analista, 'Cancelar');

  // 5. O parceiro novo chega com a categoria sugerida pelo nome, e alguém a confirma.
  const { dados: achado } = await pelaApi(analista, 'GET', `/api/parceiros?busca=${encodeURIComponent(NOVO)}&tamanho=1`);
  await abrir(analista, `/parceiros/${achado.itens[0].id}`, '#campo-categoria_id');
  await exigir(analista, 'ainda não confirmada', 'a categoria sugerida não aparece como sugestão');
  await exigir(analista, 'Confirmar a categoria', 'a tela não oferece a confirmação');
  await fotografar(analista, 'parceiro-categoria-sugerida');
}

/** O parceiro novo da importação sai pela API, já sem métricas: é a exclusão que o sistema permite. */
async function excluirNovo(pessoas) {
  const pedir = await sessaoDe(pessoas.ANALISTA.login, pessoas.ANALISTA.senha, 'A analista');
  const r = await pedir('GET', `/api/parceiros?busca=${encodeURIComponent(NOVO)}&tamanho=5`);
  for (const p of (await r.json()).itens.filter((x) => x.nome === NOVO)) {
    const excluido = await pedir('DELETE', `/api/parceiros/${p.id}`);
    if (excluido.status !== 204) throw new Error(`"${NOVO}" não foi excluído (${excluido.status}).`);
    console.log(`"${NOVO}" excluído`);
  }
  await pedir('DELETE', '/api/sessao');
}

const ETAPAS = { otimizacao, acesso, analise, comunicacao, administracao, importacao };

async function main() {
  fs.mkdirSync(SAIDA, { recursive: true });
  const antes = contarBase();
  try {
    await executar(ETAPAS, SAIDA, null, {
      visor: VISOR, qualidade: QUALIDADE, destino: 'docs/manual/telas/', sobrenome: 'de Exemplo', depoisDaLimpeza: excluirNovo,
    });
  } finally {
    const depois = contarBase();
    const mudou = Object.keys({ ...antes, ...depois }).filter((t) => antes[t] !== depois[t]);
    if (mudou.length) {
      console.error(`SOBROU NA BASE: ${mudou.map((t) => `${t} ${antes[t]} → ${depois[t]}`).join(', ')}`);
      process.exitCode = 1;
    } else console.log(`a base está como antes: ${Object.keys(antes).length} contagens iguais (${WEB})`);
  }
}

main().catch((e) => {
  console.error(e.message);
  process.exitCode = 1;
});
