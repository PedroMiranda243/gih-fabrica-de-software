/**
 * Gera o documento de entrega do GIH.
 *
 * A disciplina pede um PDF acumulado: cada entrega traz todas as sprints
 * anteriores mais a atual. Por isso o documento é montado a partir de módulos —
 * um por sprint — e não reescrito a cada vez.
 *
 * Uso:
 *   node docs/entrega/renderizar_diagramas.js     # os diagramas, a partir do markdown
 *   node docs/entrega/capturar_prototipo.js       # as telas do protótipo
 *   node docs/entrega/capturar_evidencias.js      # a documentação da API, com ela no ar
 *   node docs/entrega/gerar.js                    # este arquivo
 *
 * As evidências de execução (`evidencias/<sprint>/*.txt`) vêm dos scripts de
 * `api/e2e/`, e são geradas com a API no ar. Ver o README. A pasta de cada
 * sprint é retrato da entrega: não se regera a de uma sprint já entregue.
 *
 * Depois, converter para PDF pelo Word (Arquivo > Exportar > Criar PDF).
 */
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, AlignmentType,
  Footer, PageNumber, convertMillimetersToTwip,
} = require('docx');

const { p, rich, h1, espaco, quebra, AZUL } = require('./comum/estilos');
const sprint01 = require('./secoes/sprint01');
const sprint02 = require('./secoes/sprint02');
const sprint03 = require('./secoes/sprint03');
const sprint04 = require('./secoes/sprint04');
const sprint05 = require('./secoes/sprint05');
const sprint06 = require('./secoes/sprint06');
const sprint07 = require('./secoes/sprint07');
const sprint08 = require('./secoes/sprint08');
const sprint09 = require('./secoes/sprint09');
const sprint10 = require('./secoes/sprint10');
const sprint11 = require('./secoes/sprint11');
const sprint12 = require('./secoes/sprint12');

const GRUPO = '18';
const PROJETO = 'GROWTH INTELLIGENCE HUB (GIH)';

// A sprint corrente da disciplina. O documento é acumulado: cada entrega traz
// as anteriores e a atual, então acrescentar uma sprint é acrescentar um módulo
// em `secoes/` e uma linha aqui.
const SPRINT = {
  numero: '12',
  titulo: 'VERSÃO FINAL E CODE FREEZE',
  anteriores: 'Documento acumulado: inclui as Sprints 01 a 11',
};
const SAIDA = path.join(
  __dirname, '..', 'entregas', `GRUPO-${GRUPO}-GIH-SPRINT-${SPRINT.numero}.docx`,
);

// Ordem alfabética por nome, como consta na documentação da equipe.
const EQUIPE = [
  ['Ingryd Vitoria de Araújo Barbosa', '01642893'],
  ['João Pedro Nunes de França', '01626444'],
  ['Marcio Maycom', '01607574'],
  ['Pedro Miranda', '01607408'],
  ['Thiago José Falcão de Freitas', '01597267'],
];

// Com nove itens, o sumário ganha uma página, e as partes já entregues mudam de lugar.
const ITENS_DA_PARTE_XI = [
  '1. Manual do Usuário', '2. Manual Técnico', '3. Documentação final', '4. Revisão do código',
  '5. Organização do GitHub', '6. Correções e melhorias', '7. Repositório',
  '8. Pendências e próximos passos',
];
if (ITENS_DA_PARTE_XI.length > 8) throw new Error('O sumário da Parte XI só comporta 8 itens.');

const ITENS_DA_PARTE_XII = [
  '1. A versão final do sistema', '2. Os módulos em funcionamento', '3. A correção dos bugs',
  '4. O código congelado (Code Freeze)', '5. O repositório', '6. Os dois vídeos',
  '7. O ensaio do vídeo horizontal', '8. Os ajustes finais',
];
if (ITENS_DA_PARTE_XII.length > 10) throw new Error('O sumário da Parte XII só comporta 10 itens.');

// Com a Parte XII, o sumário só cabe em três páginas com os itens mais juntos. Os títulos
// das partes não mudam. Testado no Word: a Parte I continua na página 5.
const ITEM = { size: 20, after: 30, indent: { left: 280 } };

function capa() {
  const c = [];
  c.push(espaco(1000));
  c.push(p('CENTRO UNIVERSITÁRIO MAURÍCIO DE NASSAU', { align: AlignmentType.CENTER, bold: true, size: 22, color: AZUL }));
  c.push(p('Bacharelado em Ciência da Computação', { align: AlignmentType.CENTER, size: 20 }));
  c.push(espaco(500));

  c.push(p(`GRUPO ${GRUPO}`, { align: AlignmentType.CENTER, bold: true, size: 26, color: '2C5B8F', after: 240 }));

  c.push(p(PROJETO, { align: AlignmentType.CENTER, bold: true, size: 44, color: AZUL, after: 100 }));
  c.push(p('Plataforma de inteligência de crescimento para redes de parceiros', { align: AlignmentType.CENTER, size: 24, after: 40 }));
  c.push(p('em marketplaces regionais de delivery', { align: AlignmentType.CENTER, size: 24 }));
  c.push(espaco(420));

  c.push(p(`SPRINT ${SPRINT.numero} — ${SPRINT.titulo}`, { align: AlignmentType.CENTER, bold: true, size: 24, color: '2C5B8F', after: 60 }));
  c.push(p(SPRINT.anteriores, { align: AlignmentType.CENTER, size: 19, color: '5A6B7E' }));
  c.push(espaco(480));

  c.push(p('EQUIPE', { align: AlignmentType.CENTER, bold: true, size: 20, color: '5A6B7E', after: 100 }));
  EQUIPE.forEach(([nome, matricula]) => c.push(
    p(`${nome}  —  ${matricula}`, { align: AlignmentType.CENTER, size: 20, after: 50 }),
  ));
  c.push(espaco(420));

  c.push(p('Projeto Integrador', { align: AlignmentType.CENTER, bold: true, size: 21, after: 60 }));
  c.push(p('Fábrica de Software  ·  Prof.ª Pryscilla Gonçalves', { align: AlignmentType.CENTER, size: 20, after: 40 }));
  c.push(p('Tópicos Avançados  ·  Prof. Antenor Parnaíba', { align: AlignmentType.CENTER, size: 20 }));
  c.push(espaco(420));

  c.push(p('2026.2', { align: AlignmentType.CENTER, bold: true, size: 22 }));
  c.push(p('Entrega final da disciplina: 05 de dezembro de 2026', { align: AlignmentType.CENTER, size: 18, color: '5A6B7E' }));
  c.push(quebra());
  return c;
}

function sumario() {
  const c = [];
  c.push(h1('Sumário'));

  c.push(p('PARTE I — SPRINT 01 · PLANEJAMENTO E DESCOBERTA', { bold: true, size: 21, color: '2C5B8F', before: 120, after: 100 }));
  [
    '1. Identificação da equipe', '2. Tema', '3. Definição do problema', '4. Objetivos do sistema',
    '5. Público-alvo', '6. Requisitos Funcionais', '7. Requisitos Não Funcionais',
    '8. Casos de Uso', '9. Product Backlog', '10. Cronograma inicial', '11. Repositório GitHub',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE II — SPRINT 02 · ARQUITETURA E MODELAGEM', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. Arquitetura do sistema', '2. Diagrama de classes', '3. Modelo Entidade-Relacionamento',
    '4. Modelo relacional', '5. Protótipo das telas principais', '6. Banco de dados criado',
    '7. Projeto estruturado no GitHub',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE III — SPRINT 03 · ESTRUTURA INICIAL FUNCIONANDO', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. A estrutura implementada', '2. Banco de dados conectado', '3. Login funcional',
    '4. Cadastro de usuários', '5. Controle de perfis', '6. CRUD principal',
    '7. Execução local', '8. Repositório', '9. Dificuldades encontradas',
    '10. Ajustes no planejamento', '11. Próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE IV — SPRINT 04 · PRIMEIRO MÓDULO COMPLETO', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. O módulo e suas funcionalidades', '2. O módulo funcionando', '3. Persistência',
    '4. Validações', '5. Mensagens de erro', '6. Navegação entre telas',
    '7. Repositório e commits', '8. Execução e roteiro de demonstração',
    '9. Dificuldades encontradas', '10. Ajustes no planejamento, na arquitetura e na modelagem',
    '11. Próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE V — SPRINT 05 · SEGUNDO MÓDULO FUNCIONANDO', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. O segundo módulo: Previsão', '2. O módulo funcionando', '3. Integração com o banco',
    '4. Regras de negócio implementadas e atualizadas', '5. Testes realizados e resultados',
    '6. Bugs identificados e correções', '7. Repositório e commits',
    '8. Execução e roteiro de demonstração', '9. Dificuldades encontradas',
    '10. Ajustes no planejamento, na arquitetura e na modelagem', '11. Próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE VI — SPRINT 06 · APRIMORAMENTO DO SISTEMA', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. Correções apontadas na Pré-Banca', '2. O terceiro módulo: Campanha e otimizador',
    '3. O módulo funcionando', '4. A integração entre os módulos', '5. Melhorias na interface',
    '6. Ajustes de navegação', '7. Testes e bugs', '8. Repositório, commits e revisões',
    '9. Execução e roteiro de demonstração', '10. Dificuldades encontradas',
    '11. Ajustes no planejamento, na arquitetura e na modelagem', '12. Próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE VII — SPRINT 07 · SISTEMA QUASE COMPLETO', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. Dashboard', '2. Relatórios', '3. Pesquisas e filtros', '4. Exportação',
    '5. Logs e histórico de operações', '6. Integração com os módulos anteriores',
    '7. Testes e bugs', '8. Repositório, commits e revisões',
    '9. Execução e roteiro de demonstração', '10. Dificuldades encontradas',
    '11. Ajustes no planejamento, na arquitetura e na modelagem', '12. Próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE VIII — SPRINT 08 · FUNCIONALIDADES CONCLUÍDAS', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. Funcionalidades concluídas', '2. Os principais fluxos em funcionamento',
    '3. Controle de permissões', '4. Melhorias de usabilidade',
    '5. Revisão geral das regras de negócio', '6. Alterações no escopo, e a justificativa de cada uma',
    '7. Testes e bugs', '8. Repositório, commits e revisões',
    '9. Execução e roteiro de demonstração', '10. Dificuldades encontradas',
    '11. Ajustes no planejamento, na arquitetura e na modelagem', '12. Próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE IX — SPRINT 09 · TESTES E CORREÇÕES', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. O plano de testes', '2. Testes funcionais', '3. Testes de validação', '4. Testes de navegação',
    '5. Registro de bugs e correções', '6. Atualização da documentação', '7. Repositório, commits e revisões',
    '8. Como executar e demonstrar os testes', '9. Dificuldades encontradas', '10. Pendências e próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE X — SPRINT 10 · RELEASE CANDIDATE', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  [
    '1. A versão Release Candidate', '2. O sistema estável', '3. A interface final', '4. O banco de dados final',
    '5. As APIs documentadas', '6. O README', '7. Correções e ajustes', '8. Repositório, commits e revisões',
    '9. Pendências e próximos passos',
  ].forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE XI — SPRINT 11 · DOCUMENTAÇÃO E ORGANIZAÇÃO', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  ITENS_DA_PARTE_XI.forEach((t) => c.push(p(t, ITEM)));

  c.push(p('PARTE XII — SPRINT 12 · VERSÃO FINAL E CODE FREEZE', { bold: true, size: 21, color: '2C5B8F', before: 260, after: 100 }));
  ITENS_DA_PARTE_XII.forEach((t) => c.push(p(t, ITEM)));

  c.push(espaco(300));
  c.push(rich([
    { t: 'Documentação completa e versionada em: ', s: 19, c: '5A6B7E' },
    { t: 'github.com/PedroMiranda243/gih-fabrica-de-software', s: 19, b: true, c: '2C5B8F' },
  ]));
  c.push(quebra());
  return c;
}

function main() {
  const children = [
    ...capa(),
    ...sumario(),
    ...sprint01.montar(),
    ...sprint02.montar(),
    ...sprint03.montar(),
    ...sprint04.montar(),
    ...sprint05.montar(),
    ...sprint06.montar(),
    ...sprint07.montar(),
    ...sprint08.montar(),
    ...sprint09.montar(),
    ...sprint10.montar(),
    ...sprint11.montar(),
    ...sprint12.montar(),
  ];

  const doc = new Document({
    creator: `Grupo ${GRUPO} — Equipe GIH`,
    title: `Sprint ${SPRINT.numero} — ${PROJETO}`,
    description:
      `Entregáveis até a Sprint ${SPRINT.numero} — Fábrica de Software e Tópicos Avançados, 2026.2`,
    styles: { default: { document: { run: { font: 'Calibri', size: 20 } } } },
    sections: [{
      properties: {
        page: {
          margin: {
            top: convertMillimetersToTwip(20), bottom: convertMillimetersToTwip(20),
            left: convertMillimetersToTwip(20), right: convertMillimetersToTwip(20),
          },
        },
      },
      footers: {
        default: new Footer({
          children: [new Paragraph({
            alignment: AlignmentType.CENTER,
            children: [new TextRun({
              children: [
                `Growth Intelligence Hub · Grupo ${GRUPO} · Sprint ${SPRINT.numero} · `,
                PageNumber.CURRENT,
              ],
              size: 16, color: '8A97A8', font: 'Calibri',
            })],
          })],
        }),
      },
      children,
    }],
  });

  fs.mkdirSync(path.dirname(SAIDA), { recursive: true });
  Packer.toBuffer(doc).then((buf) => {
    fs.writeFileSync(SAIDA, buf);
    console.log(`gerado: ${path.relative(path.join(__dirname, '..', '..'), SAIDA)}`);
    console.log(`        ${(buf.length / 1024).toFixed(0)} KB · ${children.length} blocos`);
  });
}

main();
