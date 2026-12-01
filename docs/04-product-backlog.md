# 04 — Product Backlog

**Projeto:** Growth Intelligence Hub (GIH)
**Sprint:** 1 — Planejamento e Descoberta
**Versão:** 2.9 — 01/12/2026 · as histórias da Sprint 12 acadêmica e da entrega final (2.8 — 28/11/2026, as histórias da Sprint 11 acadêmica, de documentação e organização, e uma nota sobre os critérios que são da Sprint 1; 2.7 — 25/11/2026, as histórias da Sprint 10 acadêmica, a Release Candidate, e o E9 e o total dos épicos com as da Sprint 09, que a 2.6 não somou; 2.6 — 26/10/2026, as histórias da Sprint 09 acadêmica, de testes e documentação; 2.5 — 22/10/2026, a H103, da interface refeita; 2.4 — 04/10/2026, a H102, do acesso remoto por rede privada; 2.3 — 02/10/2026, as histórias da Sprint 08 acadêmica; 2.2 — 01/10/2026, as da Sprint 07; 2.1 — 30/09/2026, as da Sprint 06; 2.0 — 15/09/2026, sprints semanais)

---

## Convenções

**Formato das histórias:** *Como &lt;perfil&gt;, quero &lt;ação&gt;, para &lt;valor&gt;.*

**Prioridade (MoSCoW)**

| Símbolo | Significado |
|---|---|
| **M** | *Must have* — sem isso não há produto entregável |
| **S** | *Should have* — importante; sai apenas se o prazo apertar |
| **C** | *Could have* — agrega valor, primeiro a ser cortado |

**Estimativa:** story points na sequência de Fibonacci (1, 2, 3, 5, 8, 13). Um ponto equivale
aproximadamente a meia sessão de trabalho de um integrante. Histórias de 13 pontos são candidatas a
quebra durante o planejamento da sprint.

**Velocidade planejada:** ~40 pontos por sprint **semanal** (5 integrantes × ~8 pontos). Referência de
capacidade do planejamento. O plano previa recalibrá-la ao fim da Sprint 3; a velocidade real ficou muito
acima dela ([05 — Cronograma](05-cronograma.md), seção 8).

**Este backlog é vivo.** A versão de referência para execução são as *issues* do GitHub, organizadas por
marcos e etiquetas ([06 — Equipe e processo](06-equipe-e-processo.md), seção 6). Esta tabela começou como o
retrato aprovado na Sprint 1, e cada história que entrou depois veio com a nota da data e do porquê, depois da
tabela da *Distribuição por sprint*.

---

## Épicos

| Épico | Título | Pontos | Sprints |
|---|---|---:|---|
| **E1** | Fundação, planejamento e ambiente | 47 | 1–3 |
| **E2** | Autenticação, perfis e auditoria | 62 | 4–5, S07, S08 |
| **E3** | Ingestão e modelo de dados | 49 | 2–6, S07 |
| **E4** | Inteligência de negócio e segmentação | 70 | 6–9, S06, S07 |
| **E5** | Núcleo preditivo | 40 | 8–9, S06, S07 |
| **E6** | Otimização, paralelismo e GPU | 88 | 3–11, S07 |
| **E7** | Central de comunicação | 26 | 12 |
| **E8** | Assistente analítico | 21 | 12–13 |
| **E9** | Qualidade, documentação e entrega | 148 | 2–13, S06, S08, pós-S08, S09, S10, S11, S12, final |
| | **Total** | **551** | |

---

## E1 — Fundação, planejamento e ambiente

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H01** | Como equipe, quero definir tema, problema e objetivos, para ter um alvo comum e defensável. | M | 5 | 1 | Documento `01-visao-do-produto.md` aprovado na orientação; problema, objetivos e público-alvo escritos e vinculados entre si |
| **H02** | Como equipe, quero levantar requisitos funcionais e não funcionais, para delimitar o escopo. | M | 8 | 1 | 43 RF e 29 RNF documentados; todo RF ligado a um objetivo; RNF com métrica de aceitação verificável |
| **H03** | Como equipe, quero modelar os casos de uso, para descrever o comportamento esperado por ator. | M | 5 | 1 | Diagrama publicado; 6 casos centrais com fluxo principal, alternativos e exceções |
| **H04** | Como equipe, quero um product backlog priorizado, para saber o que construir primeiro. | M | 3 | 1 | Épicos e histórias com prioridade, pontos, sprint e critérios de aceite |
| **H05** | Como equipe, quero um cronograma por sprint até 05/12, para acompanhar o avanço. | M | 3 | 1 | 7 sprints com datas, metas e entregável executável por sprint |
| **H06** | Como equipe, quero o repositório GitHub configurado, para versionar e evidenciar o processo. | M | 3 | 1 | Repositório público, README, `.gitignore`, milestones, labels, board e regra de proteção em `main` |
| **H07** | Como equipe, quero um modelo entidade-relacionamento, para orientar a implementação do banco. | M | 8 | 2 | Diagrama ER com entidades, atributos, chaves e cardinalidades; revisado pela equipe |
| **H08** | Como equipe, quero um protótipo navegável das telas principais, para validar a interface antes de codificar. | **M** | 5 | 3 | Protótipo cobrindo painel, importação, campanha e aprovação; paleta, tipografia e cor por segmento definidas; **aprovado pela equipe antes de existir qualquer CSS** |
| **H09** | Como desenvolvedor, quero o ambiente subindo com um comando, para eliminar divergência entre máquinas. | M | 5 | 2 | `docker compose up` sobe API, banco e interface a partir de um clone limpo |
| **H10** | Como equipe, quero integração contínua no repositório, para não integrar código quebrado. | M | 2 | 2 | Fluxo executa análise estática e testes a cada Pull Request e bloqueia a mesclagem se falhar |

> **Critérios que ficaram como foram aprovados.** Os números da H02, da H03 e da H05 são os da Sprint 1. Hoje
> são 56 RF e 30 RNF ([02](02-requisitos.md)), 16 casos de uso detalhados ([03](03-casos-de-uso.md)) e 13
> sprints semanais ([05](05-cronograma.md)). Da H06, o board parou na Sprint 1, e o acompanhamento é por
> issues e marcos. Da H10, a integração contínua roda em cada Pull Request, mas a proteção da `main` não exige
> que ela passe. As duas coisas estão em [06 — Equipe e processo](06-equipe-e-processo.md).

## E2 — Autenticação, perfis e auditoria

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H11** | Como usuário, quero autenticar com login e senha, para acessar o sistema. | M | 5 | 4 | RF01; senha em hash; sessão criada; teste automatizado cobrindo sucesso e falha |
| **H12** | Como usuário, quero encerrar minha sessão, para proteger o acesso em máquina compartilhada. | M | 2 | 4 | RF02; sessão invalidada no servidor, não apenas no navegador |
| **H13** | Como sistema, quero renovar o identificador de sessão no login, para impedir fixação de sessão. | M | 3 | 4 | RNF10; teste comprova que o identificador anterior deixa de valer |
| **H14** | Como sistema, quero bloquear tentativas repetidas de login, para dificultar ataque por força bruta. | M | 3 | 4 | RNF11; bloqueio após 5 falhas; resposta idêntica para usuário inexistente e senha errada |
| **H15** | Como administrador, quero cadastrar e editar usuários, para controlar quem acessa. | M | 5 | 4 | RF03; criar, editar, desativar e listar, com validação de dados |
| **H16** | Como administrador, quero atribuir perfis, para que cada pessoa veja apenas o que lhe cabe. | M | 5 | 4 | RF04; quatro perfis disponíveis; um perfil por usuário |
| **H17** | Como sistema, quero validar a permissão no servidor a cada requisição, para que a interface não seja a barreira de segurança. | M | 8 | 5 | RNF14; teste automatizado tenta cada endpoint com cada perfil e confirma a negação esperada |
| **H18** | Como administrador, quero consultar a trilha de auditoria, para investigar o que foi feito e por quem. | S | 5 | 4 | RF06, RF08; registro de ações sensíveis com autor, data e parâmetros; filtros funcionando |
| **H19** | Como usuário, quero alterar minha senha, para manter minha conta segura. | S | 3 | 4 | RF07; exige a senha atual; nova senha validada quanto à força mínima |
| **H87** | Como administrador, quero um relatório do que foi feito no sistema, por tipo de ação, por usuário e por dia, para acompanhar o uso e achar o que foge do comum. | S | 3 | S07 | RF47; contagens num intervalo de datas, com filtro por autor e ação; os totais são os da trilha no mesmo recorte |
| **H89** | Como administrador, quero consultar a trilha de auditoria numa tela, filtrando, buscando e exportando, para investigar o que foi feito sem depender da API. | M | 5 | S07 | RF08, RF49; autor, ação em português e resumo de cada operação; filtros, busca por texto, paginação e CSV do recorte — a interface do UC14, que a H18 deixou só na API |
| **H92** | Como usuário de qualquer perfil, quero ver os dados da minha conta e trocar a minha senha pela tela, para manter a conta segura sem depender de ninguém. | M | 3 | S08 | RF07; tela "Minha conta", pelo nome no cabeçalho; a troca exige a senha atual, e a tela diz que as outras sessões foram encerradas |
| **H93** | Como administrador, quero redefinir a senha de um usuário que a esqueceu, para que a pessoa volte a entrar sem que eu crie outra conta. | M | 3 | S08 | RF54; a senha nova passa pela mesma validação de força; todas as sessões da conta caem; o evento entra na trilha, sem a senha |
| **H94** | Como usuário, quero uma explicação quando abro pelo endereço uma tela que o meu perfil não tem, para entender o que aconteceu. | M | 3 | S08 | RF05, RNF14, RNF20; página "Sem acesso" com o que o perfil abre e a volta; a API continua decidindo; o menu e a guarda leem a mesma tabela |
| **H100** | Como equipe, quero demonstrar o controle de permissões com os quatro perfis, para mostrar acessos permitidos e negados conforme as regras. | M | 3 | S08 | RF05, RF26, RN06, RNF14; transcrição contra a aplicação no ar: a matriz do código exercitada, o acesso por objeto, por capacidade e a sessão |
| **H101** | Como administrador, quero criar pela tela a conta de perfil Parceiro, achando o parceiro pelo nome, para dar ao parceiro o acesso ao portal dele. | M | 3 | S08 | RF04, RF56; a busca devolve só o nome e a situação; a tela oferece o perfil Parceiro, com o parceiro obrigatório |

## E3 — Ingestão e modelo de dados

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H20** | Como equipe, quero o esquema do banco versionado por migrações, para evoluir o modelo sem perder dados. | M | 5 | 2 | Migrações aplicam e revertem; esquema recriável do zero |
| **H21** | Como analista, quero importar um relatório colando o texto, para carregar os dados do período. | M | 8 | 5 | RF09; interpreta o formato definido; registros gravados corretamente |
| **H22** | Como analista, quero importar por arquivo CSV, para aproveitar exportações já existentes. | M | 3 | 6 | RF09; aceita CSV com o mesmo conjunto de colunas |
| **H23** | Como sistema, quero recusar importação sem período informado, para não corromper a linha do tempo. | M | 3 | 5 | RF10, RN03; importação sem período é bloqueada com mensagem explicativa; coberto por teste |
| **H24** | Como analista, quero ver uma prévia antes de gravar, para conferir o que será importado. | M | 5 | 5 | RF11; lista reconhecidos, rejeitados com motivo e parceiros novos |
| **H25** | Como analista, quero ser avisado ao reimportar um período já existente, para não duplicar dados. | S | 3 | 6 | RF12; alerta com opção explícita de substituir; padrão é cancelar |
| **H26** | Como analista, quero cadastrar e editar parceiros, para manter a base correta. | M | 5 | 3 | RF14; nome, categoria, status e contato; validações aplicadas |
| **H27** | Como analista, quero que o sistema sugira a categoria pelo nome, para acelerar o cadastro. | S | 5 | 3 | RF15, RN05; sugestão marcada como não confirmada até validação humana |
| **H28** | Como equipe, quero um gerador de dados sintéticos, para demonstrar o sistema e medir o otimizador em escala. | M | 5 | 3 | RF16; gera de 100 a 10.000 parceiros com múltiplos períodos, tendência, sazonalidade e ruído; semente reproduzível |
| **H29** | Como analista, quero consultar o histórico de importações, para auditar a origem dos dados. | M | 2 | 6 | RF13; autor, data, período e total de registros |
| **H77** | Como desenvolvedor, quero um comando que limpe e repovoe o banco, para testar sempre a partir de um estado conhecido. | M | 2 | 3 | Limpa o banco, aplica as migrações e repovoa com o gerador em um comando; pede confirmação antes de apagar |
| **H90** | Como gestor ou analista, quero ver no cadastro do parceiro o que mudou nele, quando e por quem, para entender a história de um cadastro. | S | 3 | S07 | RF50; criação, edição, classificação, desativação e reativação, só do próprio parceiro |

## E4 — Inteligência de negócio e segmentação

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H30** | Como gestor, quero ver os indicadores consolidados do período, para entender o resultado da rede. | M | 5 | 6 | RF17; faturamento, pedidos, ticket médio, parceiros ativos e variação |
| **H31** | Como gestor, quero ver o ranking com a variação de posição, para saber quem subiu e quem caiu. | M | 5 | 6 | RF18; posição atual, posição anterior e variação percentual |
| **H32** | Como gestor, quero ver a série histórica em gráfico, para enxergar tendência e não apenas o retrato. | M | 5 | 6 | RF19; série da unidade e série individual por parceiro |
| **H33** | Como sistema, quero segmentar cada parceiro por regra determinística, para classificar sem ambiguidade. | M | 8 | 7 | RF20, RN01; precedência respeitada; reprocessar produz resultado idêntico; coberto por testes; **recálculo por consulta agregada, sem uma consulta por parceiro** |
| **H34** | Como administrador, quero configurar os limiares da segmentação, para adaptar a regra à operação. | S | 3 | 7 | RF21; alteração sem recompilar e sem alterar código |
| **H35** | Como gestor, quero ver quem entrou e saiu do Top N, para acompanhar a mobilidade do ranking. | M | 5 | 7 | RF22, RN02; cálculo derivado do ranking, não do segmento; coberto por teste que expõe a diferença |
| **H36** | Como analista, quero filtrar e ordenar a lista de parceiros, para chegar rápido ao recorte que me interessa. | M | 5 | 7 | RF23; filtros por categoria e segmento; ordenação por qualquer coluna |
| **H37** | Como analista, quero buscar parceiro por nome, para localizar um caso específico. | M | 2 | 6 | RF24; correspondência parcial e sem sensibilidade a acentuação |
| **H38** | Como analista, quero exportar a visão filtrada em CSV, para trabalhar fora do sistema quando necessário. | S | 3 | 7 | RF25; o arquivo reflete exatamente os filtros aplicados |
| **H39** | Como parceiro, quero consultar meu próprio desempenho, para acompanhar minha evolução. | C | 3 | 12 | RF26; sem acesso a dados de terceiros nem a ranking comparativo; negação validada no servidor |
| **H40** | Como gestor, quero que o painel responda rápido mesmo com base grande, para usar o sistema no dia a dia. | M | 3 | 6 | RNF03, RNF05; até 2 s com 5.000 parceiros; consultas com índice |
| **H81** | Como gestor ou analista, quero passar de um módulo a outro pelos próprios dados, para seguir um parceiro do painel até a campanha sem procurar pelo menu. | S | 5 | S06 | RF22, RF28; ranking e segmentos do painel levam ao parceiro e à lista filtrada; o cadastro mostra a ação do parceiro no último plano, com link para a execução |
| **H82** | Como gestor ou analista, quero escolher o período e a categoria que o painel mostra, para acompanhar um recorte da rede, e não só o período mais recente. | M | 5 | S07 | RF17 a RF20; seletor de período e filtro por categoria, na URL; a posição do ranking continua a global (RN02); sem N+1 (RNF03) |
| **H83** | Como gestor ou analista, quero ver no painel o que o modelo prevê e o que a última campanha decidiu, para acompanhar os três módulos num lugar só. | S | 3 | S07 | RF28, RF30; o previsto ao lado do medido, os parceiros de maior risco e o resumo do último plano, só para quem a API autoriza |
| **H84** | Como gestor ou analista, quero um relatório do desempenho de um período, por categoria e por segmento, para apresentar como a rede foi. | M | 5 | S07 | RF44; faturamento, pedidos, ticket médio derivado (RN04), parceiros e variação; os totais são os do painel |
| **H88** | Como gestor, analista ou administrador, quero exportar cada relatório em CSV e imprimi-lo em PDF, para levá-lo para fora do sistema. | M | 5 | S07 | RF48; o CSV com o recorte da tela e a proteção contra fórmula; a impressão sem menu nem filtros, com o recorte, a data e quem gerou; nenhuma dependência nova |

## E5 — Núcleo preditivo

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H41** | Como equipe, quero definir e extrair as variáveis preditivas do histórico, para alimentar o modelo. | M | 8 | 8 | Conjunto de variáveis documentado; extração reproduzível; separação treino/teste sem vazamento temporal |
| **H42** | Como equipe, quero treinar o modelo de previsão de faturamento, para estimar o próximo período. | M | 8 | 8 | RF27; modelo treinado; MAPE registrado e **inferior ao baseline ingênuo** em conjunto de teste |
| **H43** | Como equipe, quero estimar a probabilidade de queda por parceiro, para alimentar a priorização. | M | 5 | 8 | RF27; probabilidade calibrada; métrica de avaliação documentada |
| **H44** | Como gestor, quero ver previsão e risco na tela do parceiro, para decidir com base no que vem, não só no que passou. | M | 5 | 8 | RF28; valores exibidos com indicação clara de que são estimativas |
| **H45** | Como administrador, quero disparar o retreino do modelo, para incorporar os períodos novos. | S | 5 | 9 | RF27; registra data, volume de dados e métricas obtidas; execução registrada na auditoria |
| **H46** | Como equipe, quero comparar o modelo com baselines estatísticos, para provar que o aprendizado agrega. | M | 3 | 8 | Tabela comparativa com pelo menos dois baselines; resultado publicado na documentação |
| **H80** | Como gestor ou analista, quero ver e ordenar a lista de parceiros pelo risco de queda, para saber em quem investir olhando a rede inteira de uma vez. | S | 3 | S06 | RF23, RF28; a probabilidade da versão em uso na lista e no CSV, ordenável, sem previsão por último; sem N+1 (RNF03) |
| **H85** | Como gestor ou analista, quero um relatório de quem está em risco e de quem o modelo prevê que caia, para decidir a quem dar atenção. | M | 3 | S07 | RF45; segmento, variação, faturamento medido e previsto, risco e a ação no último plano; o risco mínimo é filtro de quem consulta, e não limiar do sistema |

## E6 — Otimização, paralelismo e GPU

> Núcleo do componente avançado. É aqui que a integração com Tópicos Avançados se materializa.

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H47** | Como equipe, quero validar a cadeia de compilação da GPU, para retirar cedo o maior risco técnico. | M | 5 | 3 | *Spike*: kernel mínimo compilado e invocado a partir do Python, com resultado conferido contra a CPU |
| **H48** | Como equipe, quero formalizar o problema de otimização, para ter um alvo matemático explícito. | M | 5 | 9 | Função objetivo, variáveis de decisão e restrições documentadas; instância de teste com ótimo conhecido |
| **H49** | Como equipe, quero implementar o otimizador serial em Python, para estabelecer o baseline de corretude e tempo. | M | 8 | 9 | Encontra o ótimo na instância pequena; tempo medido e registrado |
| **H50** | Como gestor, quero configurar as restrições da campanha, para refletir o orçamento e a capacidade reais. | M | 5 | 9 | RF29; orçamento, número de ações, catálogo com custos e cotas por categoria |
| **H51** | Como gestor, quero executar o otimizador e receber o plano de campanha, para saber onde investir. | M | 8 | 10 | RF30; plano com pares parceiro-ação, uplift esperado, custo e folga por restrição |
| **H52** | Como sistema, quero recusar planos inviáveis, para nunca entregar recomendação que viola restrição. | M | 3 | 9 | RF31, RN07; informa a inviabilidade e aponta a restrição violada; coberto por teste |
| **H53a** | Como equipe, quero portar o otimizador para C++, para ter a base sobre a qual paralelizar. | M | 8 | 10 | Resultado idêntico ao baseline em Python na instância de referência; invocável a partir do Python |
| **H53b** | Como equipe, quero paralelizar as partidas com OpenMP, para reduzir o tempo em CPU. | M | 5 | 10 | Ganho medido sobre a versão serial em C++; qualidade de solução equivalente |
| **H54a** | Como equipe, quero as estruturas de dados na GPU e a transferência host-device, para ter onde o kernel operar. | M | 5 | 11 | População e parâmetros transferidos e recuperados corretamente; tempo de transferência medido |
| **H54b** | Como equipe, quero o kernel CUDA de avaliação da população, para paralelizar a parte cara do laço. | M | 5 | 11 | Resultado do kernel conferido contra o cálculo equivalente em CPU |
| **H54c** | Como equipe, quero o laço completo do otimizador na GPU, para fechar o modo acelerado. | M | 3 | 11 | RNF01, RNF02; cenário de referência em até 5 s; speedup de no mínimo 5x com uplift dentro de 2% do baseline |
| **H55** | Como gestor, quero escolher o modo de execução, para comparar ou forçar um comportamento. | M | 3 | 10 | RF32; seleção automática do modo mais rápido disponível quando não especificado |
| **H56** | Como sistema, quero cair para CPU quando não houver GPU, para funcionar em qualquer máquina. | M | 3 | 10 | RNF06; execução completa sem GPU, com aviso informativo |
| **H57** | Como gestor, quero ver o benchmark comparativo na interface, para enxergar o ganho de forma objetiva. | M | 8 | 11 | RF33; tabela com tempo, desvio, speedup e uplift; gráfico de escalabilidade |
| **H58** | Como gestor, quero consultar o histórico de execuções do otimizador, para retomar e comparar decisões. | S | 3 | 10 | RF34; autor, data, parâmetros, modo, tempo e resultado |
| **H59** | Como gestor, quero comparar dois planos lado a lado, para escolher entre cenários. | C | 5 | 11 | RF35; diferenças destacadas entre os dois planos |
| **H86** | Como gestor ou analista, quero um relatório do plano de uma campanha, por ação, por categoria e por segmento, para apresentar onde a verba foi. | M | 3 | S07 | RF46; parceiros, custo e ganho esperado; sem escolha, vale o último plano viável; os totais somam o plano gravado |
| **H91** | Como gestor, analista ou administrador, quero filtrar o histórico de execuções, buscar um usuário e exportar um plano, para chegar ao registro que procuro. | S | 3 | S07 | RF51, RF52, RF53; execuções por modo, resultado, autor e datas; usuários por nome ou login; o plano em CSV |

## E7 — Central de comunicação

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H60** | Como analista, quero gerar mensagens por segmento e categoria, para me comunicar em escala sem perder personalização. | M | 8 | 12 | RF36; geração a partir do plano de campanha ou de seleção manual |
| **H61** | Como gestor, quero uma fila de mensagens pendentes, para revisar antes de qualquer envio. | M | 5 | 12 | RF37; mensagens nascem no estado pendente |
| **H62** | Como gestor, quero aprovar, editar ou rejeitar cada mensagem, para manter o controle sobre a comunicação. | M | 5 | 12 | RF38; edição preserva a versão original para auditoria |
| **H63** | Como sistema, quero impedir aprovação sem ação humana de um gestor, para proteger a relação com o parceiro. | M | 5 | 12 | RF39, RN06; tentativa por outro perfil é negada no servidor e registrada |
| **H64** | Como gestor, quero consultar o histórico de mensagens decididas, para acompanhar o que foi comunicado. | S | 3 | 12 | RF40; autor da decisão, data e conteúdo final |

## E8 — Assistente analítico

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H65** | Como gestor, quero perguntar sobre os dados em linguagem natural, para consultar sem navegar por telas. | S | 8 | 13 | RF41; responde a um conjunto de perguntas de referência |
| **H66** | Como gestor, quero que a resposta cite o período usado, para confiar no que leio. | M | 5 | 13 | RF42; toda resposta traz a fonte ou declara insuficiência de dados |
| **H67** | Como sistema, quero impedir que o modelo produza números próprios, para eliminar erro numérico inventado. | M | 5 | 13 | RF43, RNF16; números vêm do núcleo determinístico; teste com perguntas-armadilha |
| **H68** | Como gestor, quero que o assistente admita quando não sabe, para não ser induzido ao erro. | M | 3 | 13 | RF42; conjunto de perguntas sem resposta possível resulta em abstenção explícita |

## E9 — Qualidade, documentação e entrega

| ID | História | Pri | Pts | Sprint | Critérios de aceite |
|---|---|:--:|--:|:--:|---|
| **H69** | Como equipe, quero testes automatizados no núcleo de regras, para não regredir a cada mudança. | M | 8 | 7 | RNF24; cobertura de no mínimo 70% em segmentação, ranking, previsão e otimização |
| **H70** | Como equipe, quero testes de segurança automatizados, para validar autorização, injeção e sessão. | M | 5 | 11 | RNF12, RNF13, RNF14; testes cobrindo cada vetor previsto |
| **H71** | Como equipe, quero exigir Pull Request revisado para entrar em `main`, para elevar a qualidade e distribuir o conhecimento. | M | 2 | 2 | RNF25; regra de proteção ativa; nenhum push direto |
| **H78** | Como equipe, quero um teste de ponta a ponta contra a API no ar, para pegar o que o teste unitário não pega. | M | 5 | 5 | Verifica autorização de cada endpoint por perfil, ingestão completa e recálculo da segmentação; escrito em Python, não em `curl` |
| **H72** | Como avaliador, quero conseguir subir o sistema seguindo apenas o README, para verificar o resultado sem ajuda. | M | 5 | 13 | RNF27; validado por um integrante que não escreveu a parte em questão |
| **H73** | Como equipe, quero a documentação técnica final consolidada, para entregar junto ao código. | M | 5 | 13 | Arquitetura, modelo de dados, decisões, resultados do benchmark e do modelo |
| **H74** | Como equipe, quero produzir o vídeo horizontal de apresentação, para cumprir a entrega final. | M | 8 | 13 | Até 10 minutos, formato 16:9, publicado; cobre problema, solução, arquitetura, tecnologias, demonstração, IA, GPU, otimizações e resultados |
| **H75** | Como equipe, quero produzir o vídeo vertical de divulgação, para cumprir a entrega final. | M | 5 | 13 | Formato 9:16, publicado, com as marcações exigidas |
| **H76** | Como equipe, quero validar acessibilidade e responsividade, para atender aos requisitos de interface. | S | 4 | 13 | RNF21, RNF22; contraste conferido por ferramenta; layout funcional a partir de 768 px |
| **H79** | Como gestor ou analista, quero o menu organizado pelos módulos do produto e caminhos claros entre as telas, para chegar ao que preciso sem me perder. | S | 5 | S06 | RNF20; menu agrupado na ordem do fluxo, sem grupo vazio para o perfil; título da aba por tela; página "não encontrada" com a volta, em vez de cair no painel sem aviso |
| **H95** | Como usuário novo, quero uma tela de ajuda que explique os termos do sistema e o que o meu perfil faz, para operar sem treinamento. | S | 3 | S08 | RNF20, RF55; os segmentos na ordem da RN01, o que é estimativa e o que é o ganho esperado; os números das regras vêm da API; o Parceiro recebe só a ajuda do portal dele |
| **H96** | Como usuário que navega pelo teclado ou com leitor de tela, quero chegar ao conteúdo sem atravessar o menu e saber quando a sessão terminou, para usar o sistema com a mesma facilidade de quem usa o mouse. | S | 3 | S08 | RNF20, RNF22; "pular para o conteúdo"; foco no título ao trocar de tela; o login diz que a sessão terminou; mostrar e ocultar a senha |
| **H97** | Como usuário, quero ser avisado antes de sair de um formulário com alterações que não salvei, para não perder o que digitei. | C | 2 | S08 | RNF20; cadastro de parceiro e de usuário, limiares, catálogo de ações e o texto em edição na fila de aprovação; sem alteração, nada pergunta; o botão voltar do navegador não é interceptado |
| **H98** | Como equipe, quero uma matriz que diga, requisito a requisito, onde ele está e como é testado, para afirmar com evidência que as funcionalidades previstas estão implementadas. | M | 5 | S08 | RF01 a RF56 e RNF01 a RNF30 (a RNF30 entrou com a H102); `docs/11-rastreabilidade.md`; teste que reprova se faltar um RF, se uma rota ou um teste citado não existir, ou se os perfis divergirem |
| **H99** | Como equipe, quero revisar cada regra de negócio contra o que o sistema faz, para corrigir o que estiver incoerente antes da entrega final. | M | 5 | S08 | RN01 a RN11; roteiro executável regra a regra; `docs/02` diz onde cada regra está e como é conferida; os limiares de fábrica na RN01 (#59) |
| **H102** | Como integrante da equipe, quero acessar o sistema que roda na máquina de demonstração a partir do meu próprio aparelho, por uma rede privada, para ensaiar e demonstrar fora de casa sem expor o sistema na internet. | C | 3 | pós-S08 | RNF30, RNF07, RNF10; perfil `remoto` do Compose; nenhuma porta fora do `127.0.0.1`; quem chega de fora recebe a interface empacotada, e não o servidor de desenvolvimento; o cookie sai com `Secure`; o link público foi avaliado e recusado (ADR-014) |
| **H103** | Como pessoa que usa o sistema todo dia, quero uma interface que se leia sem esforço e diga em que área estou, para trabalhar sem me perder entre as telas. | C | 8 | pós-S08 | RNF20, RNF21, RNF22; ADR-015; o sistema visual versão 2 (`docs/09`) aprovado pela equipe na issue; os mesmos endereços e as mesmas operações da API; uma suíte de testes por tela citada no `docs/11`; zero avisos do lint; a medição das telas sem rolagem nem violação do axe, nos dois temas |
| **H104** | Como equipe, quero os casos de teste escritos e executados pela tela, com o resultado obtido ao lado do esperado, para demonstrar com evidência que cada funcionalidade faz o que os requisitos dizem. | M | 5 | S09 | Os RF de cada módulo, pela matriz do `docs/11`; RNF24; `docs/12-plano-de-testes.md` com o catálogo; `scripts/testar_na_tela.py`, que recusa rodar com o catálogo e o código divergentes; as contas e os dados de teste marcados e limpos no fim; `--ver`, para demonstrar na orientação |
| **H105** | Como equipe, quero provar pela tela que o sistema recusa dado inválido com mensagem clara, e que cada perfil navega só pelo que pode, para mostrar validação e navegação com evidência. | M | 3 | S09 | RNF08, RNF20, RNF21; os casos de validação e de navegação do `docs/12`; a navegação no Edge e no Chrome; o bloqueio de cinco tentativas fica no teste da API, que pela tela travaria a máquina inteira |
| **H106** | Como banca e equipe, quero a documentação técnica igual ao sistema de hoje, para ler os requisitos, os diagramas, o modelo de dados, a arquitetura e as instruções de execução sem encontrar o sistema de antes. | M | 3 | S09 | RNF27; os documentos de `docs/` revisados, cada um com a versão nova; o diagrama de casos de uso com os UC01 a UC16; o mapa de navegação da interface v2; nenhuma contagem escrita que divirja do que se mede; a documentação técnica consolidada regerada |
| **H107** | Como avaliador, quero cada rota da API documentada — quem pode chamá-la, os parâmetros, o corpo, as respostas, os erros e um exemplo —, para usar e avaliar a API sem ler o código. | M | 5 | S10 | O Swagger em `/api/docs` e o ReDoc em `/api/redoc`; o `docs/13-api.md` e o `docs/api/openapi.json` gerados da própria aplicação; a sessão por cookie e os perfis de cada rota; o 422 no formato real; um teste reprova a rota sem documentação e a cópia velha |
| **H108** | Como banca e equipe, quero o banco de dados final descrito e conferido contra as migrações, para confiar que o documento é o banco. | M | 3 | S10 | O `docs/08` com as 20 tabelas, as cardinalidades da chave e a política de exclusão; `test_modelo_de_dados.py` com o `compare_metadata` e as contagens do catálogo; `scripts/descrever_banco.py`, que descreve o banco no ar |
| **H109** | Como avaliador, quero um README com os nove itens do enunciado, para instalar e usar o sistema sem ajuda. | M | 3 | S10 | Os nove itens, na ordem do enunciado; a tabela de cada variável do `.env`; o que só a equipe usa no `docs/14`; nenhum comando de antes perdido; a validação por quem não o escreveu é a H72 |
| **H110** | Como equipe, quero a versão 1.0.0-rc.1 marcada e verificada do zero, para entregar uma Release Candidate estável. | M | 5 | S10 | A tag e o Release no GitHub; a instalação do zero pelo README num clone novo (`scripts/instalar_do_zero.py`); a persistência; a Parte X do documento, lida das evidências |
| **H111** | Como pessoa que não participou do desenvolvimento, quero um manual com as telas e o passo a passo de cada fluxo, para usar o sistema sem ajuda de quem o construiu. | M | 8 | S11 | RNF20; os itens do enunciado; capturas atuais, em que a imagem mostra o que a legenda diz; um teste na CI compara o manual com as telas, os perfis e as mensagens; alguém que não participou do desenvolvimento segue dois fluxos só com o manual, e o resultado é registrado |
| **H112** | Como pessoa que vai manter o sistema, quero um manual técnico completo, da arquitetura à manutenção, para instalar, operar e continuar o desenvolvimento. | M | 5 | S11 | RNF07, RNF27; os itens do enunciado; as dependências com versão e licença, e nenhuma credencial; o backup e a restauração descritos são os que foram executados; um teste na CI compara o manual com as variáveis, os comandos e as versões |
| **H113** | Como avaliador, quero que os documentos digam o que o sistema faz hoje, para confiar neles. | M | 5 | S11 | Cada contradição e cada trecho vencido corrigido, registrado como pendência ou descartado com o motivo; cada número conferido no código ou nas evidências; ADR com adendo, e não reescrita; links e âncoras válidos |
| **H114** | Como equipe, quero o código revisado, sem sobras, e com os problemas corrigidos, para entregar uma versão final estável. | M | 8 | S11 | RNF09, RNF12, RNF18, RNF19, RNF25; cada defeito corrigido com a sua issue e o seu teste, e o que não foi corrigido, com o motivo; o código sem uso removido; a versão 1.0.0-rc.2 verificada por inteiro e instalada do zero; `docs/17-revisao-do-codigo.md` |
| **H115** | Como avaliador, quero o repositório organizado e sem sobras, para entender, executar e avaliar o projeto. | S | 3 | S11 | RNF25; os direitos autorais e a orientação de segurança em arquivos próprios; o README com os manuais e as entregas em dia; os ramos já mesclados apagados, com a lista salva antes; os marcos concluídos fechados; o processo descrito como ele é |
| **H116** | Como avaliador, quero a versão 1.0.0 corrigida, verificada e congelada, para avaliar um sistema pronto. | M | 5 | S12 | Os defeitos conhecidos corrigidos, ou registrados com o motivo; a tag e o Release; as suítes, a rodada final e a instalação do zero na mesma versão; nada do produto muda depois da tag |
| **H117** | Como equipe, quero ensaiar a demonstração do começo ao fim, com o sistema rodando, para gravar os vídeos sem surpresa. | M | 3 | S12 | A demonstração preparada e conferida por script; o ensaio com o tempo de cada bloco, os papéis e os problemas, registrado por quem participou; nenhum registro escrito por outra pessoa |
| **H118** | Como avaliador, quero um registro final curto, com todos os links, para achar o sistema, os documentos e os vídeos. | M | 3 | Final | O PDF com os itens do enunciado; cada link aberto sem login; os documentos da versão 1.0.0; o código da `main` igual ao da tag. Os vídeos continuam na H74 e na H75 |

---

## Distribuição por sprint

Sprints **semanais**, de segunda a sexta, conforme pedido na avaliação da Sprint 1.
Detalhamento e datas em [05 — Cronograma](05-cronograma.md).

| Sprint | Tema | Histórias | Pontos |
|:--:|---|---|---:|
| **1** | Planejamento e descoberta | H01, H02, H03, H04, H05, H06 | 27 |
| **2** | Modelagem e fundação | H07, H20, H09, H10, H71 | 22 |
| **3** | Dados, protótipo e spike de GPU | H28, H77, H08, H47, H26, H27 | 27 |
| **4** | Autenticação e usuários | H11, H12, H13, H14, H19, H15, H16, H18 | 31 |
| **5** | Autorização e ingestão por texto | H17, H21, H23, H24, H78 | 29 |
| **6** | Ingestão completa e painel | H22, H25, H29, H30, H31, H32, H40, H37 | 28 |
| **7** | Segmentação e mobilidade do Top N | H33, H34, H35, H36, H38, H69 | 32 |
| **8** | Modelo preditivo | H41, H46, H42, H43, H44 | 29 |
| **9** | Otimizador: formalização e baseline | H45, H48, H49, H50, H52 | 26 |
| **10** | Otimizador integrado e CPU paralela | H51, H53a, H53b, H55, H56, H58 | 30 |
| **11** | GPU e benchmark | H54a, H54b, H54c, H57, H70, H59 | 31 |
| **12** | Central de comunicação | H60, H61, H62, H63, H64, H39 | 29 |
| **13** | Assistente e fechamento | H65, H66, H67, H68, H72, H73, H74, H75, H76 | 48 |
| **S06** | Sprint 06 acadêmica — navegação, risco na lista e integração | H79, H80, H81 | 13 |
| **S07** | Sprint 07 acadêmica — painel, relatórios, pesquisa, filtros, exportação e histórico | H82, H83, H84, H85, H86, H87, H88, H89, H90, H91 | 38 |
| **S08** | Sprint 08 acadêmica — conta, permissões, usabilidade e revisão das regras | H92, H93, H94, H95, H96, H97, H98, H99, H100, H101 | 33 |
| **pós-S08** | Depois da Sprint 08 acadêmica — o acesso remoto por rede privada e a interface refeita | H102, H103 | 11 |
| **S09** | Sprint 09 acadêmica — testes funcionais, de validação e de navegação, e a documentação atualizada | H104, H105, H106 | 11 |
| **S10** | Sprint 10 acadêmica — a Release Candidate: a API documentada, o banco final, o README e a versão verificada do zero | H107, H108, H109, H110 | 16 |
| **S11** | Sprint 11 acadêmica — os manuais, a documentação coerente, a revisão do código e o GitHub organizado | H111, H112, H113, H114, H115 | 29 |
| **S12** | Sprint 12 acadêmica — a versão 1.0.0, o congelamento e o ensaio | H116, H117 | 8 |
| **Final** | Entrega final acadêmica — o registro com os links | H118 | 3 |
| | | **Total** | **551** |

> Nas 12 sprints de construção, da 2 à 13, a média planejada é de **30,2 pontos por semana** (362 pontos),
> contra uma capacidade nominal de ~40. A folga é pequena, e a
> Sprint 13 está deliberadamente acima da média — ver a seção *A semana que não fecha* no cronograma.

> **Replanejamento de 27/09/2026.** A H39 não entrou na Sprint 9 e passa para a 12. A H68 vai para a 13,
> com o assistente cuja confiabilidade ela protege: a abstenção só se testa com o catálogo de perguntas
> pronto (ADR-013). O total não muda.

> **Sprint 07 da disciplina, 01/10/2026.** O enunciado pede dashboard, relatórios, pesquisas, filtros,
> exportação e histórico de operações. O levantamento achou o que já existia — o painel, a busca e os filtros
> de parceiros, o CSV, a trilha de auditoria na API — e o que faltava: os relatórios, a tela da auditoria e
> os filtros do painel. As dez histórias novas, H82 a H91, entram com critério de aceite antes do código, e o
> escopo passa de 402 para 440 pontos.

> **Sprint 08 da disciplina, 02/10/2026.** O enunciado pede todas as funcionalidades implementadas, controle de
> permissões, melhorias de usabilidade e revisão das regras de negócio. O levantamento achou três
> funcionalidades previstas que tinham ficado sem tela — trocar a própria senha (RF07, só na API desde a
> Sprint 4), criar a conta de perfil Parceiro (RF04, que a tela não oferecia) — e uma que faltava de fato: quem
> esquecia a senha não tinha como voltar. As dez histórias novas, H92 a H101, cobrem essas lacunas, a página
> "Sem acesso", a ajuda, e as três revisões — rastreabilidade, permissões e regras. O escopo passa de 440 para
> 473 pontos.

> **Depois da Sprint 08, 04/10/2026.** A equipe quis usar o sistema da máquina de demonstração a partir dos
> próprios aparelhos, para ensaiar e demonstrar fora de casa. A H102 entra com uma condição: o sistema não
> fica na internet. O link público foi avaliado e recusado, e o acesso é por rede privada — o porquê está na
> ADR-014. É operação do ambiente, e não funcionalidade do produto: nenhuma tela e nenhuma rota mudam. O
> escopo passa de 473 para 476 pontos.

> **Depois da Sprint 08, 22/10/2026.** A interface funcionava, mas não se lia bem: a letra condensada cansava
> em lista longa, e a pessoa não sabia em que área do sistema estava. A H103 troca a camada visual inteira,
> sem mudar nenhuma tela de lugar nem nenhuma rota da API, e refaz a suíte de testes da interface junto — o
> porquê da escolha está na ADR-015, e o sistema visual novo, no `docs/09`. Entra depois do congelamento, com a
> exceção que a equipe aprovou em 22/10 (`docs/05`). O escopo passa de 476 para 484 pontos.

> **Sprint 09 acadêmica, 26/10/2026.** O enunciado pede a verificação completa do sistema: testes funcionais,
> de validação e de navegação, com o resultado esperado e o obtido, o registro dos bugs e a documentação
> atualizada. Nenhuma das três histórias é funcionalidade nova — o congelamento de 25/10 continua —: a H104 e a
> H105 escrevem os casos (`docs/12`) e os executam pela tela, contra o sistema no ar; a H106 alinha a
> documentação à interface v2 e ao que se mede hoje. O escopo passa de 484 para 495 pontos.

> **Sprint 10 acadêmica, 16/11/2026.** O enunciado pede a Release Candidate: o sistema estável, a interface e o
> banco finais, as APIs documentadas e o README atualizado. As quatro histórias também não são funcionalidade
> nova: a H107 documenta a API que já existe, a H108 confere o banco contra o documento, a H109 reescreve o
> README, e a H110 marca a versão e a instala do zero. A Sprint 09 e a 10 saem no mesmo PDF. O escopo passa de
> 495 para 511 pontos — e a tabela dos épicos, que na 2.6 tinha ficado com o E9 sem as histórias da Sprint 09,
> volta a somar o que as histórias somam.

> **Sprint 11 acadêmica, 28/11/2026.** O enunciado pede os dois manuais, a documentação final coerente com o
> sistema, a revisão completa do código e o GitHub organizado. Nenhuma das cinco histórias traz funcionalidade
> nova: a H114 corrige o que a revisão achou, cada defeito com a sua issue e o seu teste, e o que precisa de
> regra ou traz risco vira pendência no marco da Sprint 13. Os pontos são uma proposta, que a equipe confirma
> na revisão deste documento. Com eles, o escopo passa de 511 para 540 pontos.

> **Sprint 12 acadêmica e entrega final, 30/11/2026.** A Sprint 12 pede a versão final, os defeitos
> corrigidos, o código congelado, o andamento dos dois vídeos e o registro do ensaio. A entrega final pede os
> documentos, os vídeos publicados e um registro curto com os links. Nenhuma das três histórias traz
> funcionalidade nova: a H116 fecha a 1.0.0, com duas regras aprovadas em 30/11 (#307 e #308). Os pontos são
> uma proposta, que a equipe confirma na revisão deste documento. Com eles, o escopo passa de 540 para 551
> pontos.

## Primeiro corte, se o prazo apertar

Ordem de remoção acordada previamente, para que a decisão não seja tomada sob pressão:

1. **H59** comparar planos lado a lado (C)
2. **H39** portal do parceiro (C)
3. **H27** sugestão de categoria (S)
4. **H38** exportação em CSV (S)
5. **H65** perguntas livres ao assistente (S) — mantendo H66, H67 e H68, que protegem a confiabilidade

Nada dos épicos **E6** e **E9** entra nessa lista: são, respectivamente, o diferencial técnico avaliado e a
condição de entrega.
