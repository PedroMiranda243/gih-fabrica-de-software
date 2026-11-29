# 06 — Equipe e Processo

**Projeto:** Growth Intelligence Hub (GIH)
**Sprint:** 1 — Planejamento e Descoberta
**Versão:** 2.3 — 29/11/2026 · sete Pull Requests de setembro entraram sem revisão pedida (2.2 — 28/11/2026, o processo como ele é: o que a proteção da `main` exige, como os Pull Requests entram, as revisões que faltam e o acompanhamento por issues e marcos; 2.1 — 26/10/2026, a estratégia de testes no `docs/12`, e a trilha do núcleo como de fato andou; 2.0 — 15/09/2026)

---

## 1. Composição da equipe

**Turma:** CC8MB

Equipe de **5 integrantes**, dentro do limite de 3 a 5 estabelecido pela disciplina.

| Integrante | Matrícula | GitHub | Papel |
|---|---|---|---|
| Ingryd Vitoria de Araújo Barbosa | 01642893 | [@ingrydaraujob](https://github.com/ingrydaraujob) | Desenvolvedora Frontend |
| João Pedro Nunes de França | 01626444 | [@joaopfranca04](https://github.com/joaopfranca04) | Banco de Dados, Documentação e Testes |
| Marcio Maycom | 01607574 | [@mihaeldatoman](https://github.com/mihaeldatoman) | Product Owner |
| Pedro Miranda | 01607408 | [@PedroMiranda243](https://github.com/PedroMiranda243) | Desenvolvedor Backend / Núcleo Computacional |
| Thiago José Falcão de Freitas | 01597267 | [@ThiagojFalcao](https://github.com/ThiagojFalcao) | Scrum Master |

As responsabilidades de cada papel estão descritas na seção 2. Os papéis organizam o trabalho; **todos os
integrantes contribuem com código** e aparecem no histórico de commits.

### Trilha do núcleo computacional

A equipe decidiu que [@PedroMiranda243](https://github.com/PedroMiranda243) conduz o núcleo sozinho. É o
risco **R4** do [cronograma](05-cronograma.md), assumido conscientemente: 116 pontos entre modelo
preditivo e otimizador, na parte mais difícil e menos familiar, com a máquina de GPU concentrada numa
pessoa.

Como não há par para diluir o conhecimento, valem três compromissos:

1. Decisões do núcleo registradas em ADR, não apenas em comentário de código
2. Apresentação do código do núcleo à equipe, até que outro integrante consiga explicar o funcionamento do
   kernel. O plano era fazê-la nas revisões das Sprints 10 e 11; as duas fecharam em 26 e 27/09, antes dela, e
   ela foi remarcada para antes da gravação dos vídeos, junto com as perguntas prováveis da banca em
   `docs/banca.md` (R4, `docs/05`)
3. Se o spike de GPU da Sprint 3 revelasse dificuldade maior que a prevista, a decisão de reforçar a trilha
   voltaria à mesa na hora. Não foi preciso: o spike retirou o risco em 15/09 (R1, `docs/05`)

> **Os papéis organizam; não isolam.** Todos os integrantes contribuem com código e todos aparecem no
> histórico de commits. A disciplina avalia participação individual, e a ausência de participação de um
> integrante impacta a nota dele.

---

## 2. Responsabilidades

### Scrum Master
Conduz as cerimônias, mantém as issues e os marcos em dia e acompanha o avanço contra o cronograma. Remove
impedimentos e é quem levanta a mão quando a velocidade real não sustenta a carga planejada. Garante que
cada orientação tenha algo executável para mostrar.

### Product Owner
Dono do backlog: escreve e refina histórias, define critérios de aceite e prioriza. É quem decide o que sai
quando o prazo aperta, seguindo a ordem de corte acordada. Valida a entrega contra os critérios antes de
considerar uma história concluída.

### Desenvolvedor Backend / Núcleo Computacional
Implementa a API, as regras de negócio e — principalmente — o **núcleo em C++/CUDA e o modelo preditivo**.
É a trilha mais especializada e a mais pesada: os épicos E5 e E6 somam 116 pontos sob um único
responsável. Por decisão da equipe não há par nessa trilha, o que torna obrigatória a disciplina de
registrar decisões e apresentar o código do núcleo nas revisões — ver o risco R4 do cronograma.

### Desenvolvedor Frontend
Constrói as telas, o painel, os gráficos e os formulários. Responsável pela responsividade e pela
acessibilidade. Trabalha contra a API acordada, e não contra a implementação dela.

### Banco de Dados, Documentação e Testes
Modela o banco, escreve e mantém as migrações, cuida da suíte de testes automatizados e da documentação
técnica. É quem verifica, ao fim do semestre, se um terceiro consegue subir o sistema seguindo apenas o
README.

### Substituição
O combinado é definir, no início de cada sprint, um substituto para cada papel (risco R6 do
[cronograma](05-cronograma.md)). A exceção é a trilha do núcleo, que tem um responsável único por decisão da
equipe. Nela, a mitigação é a transferência do conhecimento (R4).

---

## 3. Definition of Done

Uma história só é considerada concluída quando **todos** os itens abaixo forem verdadeiros:

- [ ] Os critérios de aceite da história foram atendidos
- [ ] O código está em um Pull Request revisado e aprovado por outro integrante
- [ ] A integração contínua passou: análise estática e testes verdes
- [ ] Há teste automatizado cobrindo o comportamento novo, quando se trata de regra de negócio
- [ ] A autorização por perfil foi verificada no servidor, quando a história expõe um endpoint
- [ ] A documentação afetada foi atualizada no mesmo Pull Request
- [ ] A funcionalidade foi demonstrada rodando, e não apenas descrita
- [ ] A *issue* correspondente foi fechada, com o Pull Request que a entregou

> **O que falta cumprir.** Até 28/11, 116 dos 123 Pull Requests mesclados tiveram revisão pedida, mas **nenhum
> tem a aprovação de outro integrante registrada no GitHub**. Sete, de setembro, entraram sem o pedido:
> #45, #46, #61, #67, #72, #76 e #114. A regra continua valendo, e a pendência está no
> RNF25 ([11 — Rastreabilidade](11-rastreabilidade.md)). O documento de cada entrega traz os números
> daquele momento.

---

## 4. Fluxo de trabalho no Git

### Ramos

| Ramo | Uso |
|---|---|
| `main` | Sempre estável e executável. **Protegido**: a regra pede Pull Request com uma aprovação e descarta a aprovação dada antes de um commit novo. Ela não exige a integração contínua verde nem vale para os administradores do repositório. |
| `feat/<numero-issue>-<descricao-curta>` | Nova funcionalidade |
| `fix/<numero-issue>-<descricao-curta>` | Correção |
| `docs/<descricao-curta>` | Somente documentação |
| `test/<descricao-curta>` | Somente testes |
| `chore/<descricao-curta>` | Organização do repositório e tarefas de apoio |
| `spike/<descricao-curta>` | Investigação técnica sem compromisso de mesclagem |

Exemplo: `feat/54-otimizador-cuda`

### Commits

Formato: `<tipo>: <o que mudou e por quê>`, com a área entre parênteses quando ajuda, como em `fix(api): …`.

Tipos: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `chore`, `ci`, `build` e `spike`

```
feat: recusar importação sem período informado

Sem o período, as métricas ficam órfãs na linha do tempo e a segmentação
por tendência classifica errado sem emitir erro. Melhor falhar na entrada.
```

Mensagens em português, explicando **o porquê** e não apenas o quê. O "o quê" já está no diff.

### Pull Requests

- Título no formato do commit, com a história ou a issue quando couber, como em `docs: o README com os nove
  itens do enunciado (H109)`
- Descrição preenchendo o modelo do repositório: o que muda, a issue, como testar e o que ficou de fora
- **Revisão pedida** a quem não é o autor. O `.github/CODEOWNERS` também convida o dono de cada pasta alterada
- CI verde antes da mesclagem. É combinado da equipe: a proteção da `main` não a exige
- Mesclagem com **commit de merge**, que preserva cada commit e a autoria de cada um. Os 123 Pull Requests
  mesclados até 28/11 entraram assim

---

## 5. Cerimônias

Sprints **semanais**, de segunda a sexta.

| Cerimônia | Quando | Duração | Participantes |
|---|---|---|---|
| Planejamento da sprint | Segunda, início da sprint | 30 min | Toda a equipe |
| Acompanhamento | Quarta | 15 min | Toda a equipe |
| Orientação | Conforme a disciplina | — | Equipe + professora |
| Revisão e retrospectiva | Sexta, fim da sprint | 40 min | Toda a equipe |

Com ciclo de uma semana o planejamento encurta e a revisão ganha peso: é nela que a velocidade real é
medida e o plano da semana seguinte é recalibrado.

### O que levar para cada orientação

A disciplina é explícita: não são aceitas orientações baseadas apenas em slides ou em ideias sem
implementação. Toda reunião apresenta **evolução prática**. O roteiro fixo:

1. Repositório atualizado, aberto na tela
2. Funcionalidades desenvolvidas na semana, **rodando**
3. Dificuldades encontradas e o que foi tentado
4. Planejamento da próxima sprint

---

## 6. Organização no GitHub

| Recurso | Uso |
|---|---|
| **Issues** | Uma por história do backlog, com critérios de aceite no corpo |
| **Labels** | Épico (`E1`…`E9`), prioridade (`must`, `should`, `could`), tipo (`feat`, `fix`, `docs`, `test`, `spike`) |
| **Milestones** | Um por sprint semanal e, a partir da Sprint 06, um por sprint da disciplina |
| **Project (board)** | Usado só no começo: tem 16 itens, e a última mudança foi em 21/09 |
| **Pull Requests** | Toda alteração em `main`, com revisão pedida (seção 4) |
| **Actions** | Análise estática e testes a cada Pull Request, em cinco verificações |

**As issues e os marcos são a fonte da verdade sobre o andamento**: cada história e cada defeito tem a sua
issue, e o marco diz de que sprint ela é. O documento
[04 — Product Backlog](04-product-backlog.md) começou como o retrato aprovado na Sprint 1 e recebe cada
história nova.

---

## 7. Comunicação

| Canal | Uso |
|---|---|
| Grupo de mensagens da equipe | Coordenação do dia a dia e acompanhamentos |
| Issues e Pull Requests | **Toda decisão técnica** — para ficar registrada e rastreável |
| Documentos em `docs/` | Decisões estruturais, requisitos e arquitetura |

Regra: decisão técnica discutida por mensagem só vale depois de registrada na issue ou no Pull Request
correspondente. O que não está escrito no repositório não aconteceu.

---

## 8. Qualidade

| Prática | Compromisso |
|---|---|
| Testes automatizados | Cobertura de no mínimo 70% no núcleo de regras (RNF24), conferida pela CI |
| Testes do sistema no ar | Antes de cada entrega: os roteiros de ponta a ponta da API (`api/e2e/`) e os casos pela tela (`scripts/testar_na_tela.py`), com o catálogo e a estratégia em [`12-plano-de-testes.md`](12-plano-de-testes.md) |
| Testes de segurança | Autorização, injeção e sessão cobertos por teste (RNF12, RNF13, RNF14) |
| Análise estática | Executada na CI a cada Pull Request |
| Revisão por par | É a regra, com a aprovação registrada no GitHub (RNF25). Até 28/11, nenhuma aprovação foi registrada, e isso é uma pendência (seção 3) |
| Programação em par | Prevista para as histórias do núcleo em C++/CUDA, e não aconteceu: o núcleo ficou com uma pessoa só (seção 2, R4). A revisão por PR e a apresentação à equipe fazem esse papel |
| Reprodutibilidade | O script `scripts/instalar_do_zero.py` segue o README num clone novo e confere a instalação. A validação por um integrante que não escreveu a parte (RNF27) é a H72, e ainda falta |

---

## 9. Regras de confidencialidade e dados

O repositório é **público**. Valem, sem exceção:

1. **Nenhum dado real** de nenhuma operação entra no repositório. Toda massa de demonstração é gerada por
   `scripts/gerar_dados_sinteticos.py`.
2. **Nenhum segredo** versionado: senhas, tokens e cadeias de conexão ficam em `.env`, bloqueado pelo
   `.gitignore`. O repositório contém apenas o `.env.example`, com valores fictícios.
3. **Nenhum nome de organização, pessoa ou parceiro real** aparece em código, documentação ou dados de
   exemplo.
4. Antes de cada entrega, é executada uma verificação de conteúdo sensível no repositório.

O projeto é acadêmico e os direitos são reservados aos autores. Repositório público significa visível para
avaliação e portfólio — não licenciado para uso, cópia ou redistribuição.
