# 03 — Casos de Uso

**Projeto:** Growth Intelligence Hub (GIH)
**Sprint:** 1 — Planejamento e Descoberta
**Versão:** 2.7 — 30/11/2026 · a senha atual errada na troca (UC01, A4), o nome escrito de outro jeito (UC03, A3, e UC04, E1), as primeiras linhas recebidas (UC03, A4) e o registro da consulta demorada (UC05, E1) (2.6 — 28/11/2026, os fluxos conferidos no sistema, um a um: quem só lê cada caso de uso, o bloqueio por tentativas, a importação, a categoria sugerida, o painel, a mobilidade, a configuração dos limiares e a campanha; 2.5 — 16/11/2026, a categoria nova pelo cadastro, no UC04; 2.4 — 26/10/2026, o diagrama com os dezesseis casos de uso, e as telas pela interface v2, na H103; 2.3 — 02/10/2026, como a matriz de permissões é conferida, na H100; 2.2 — 02/10/2026, o UC16 e os fluxos de senha; 2.1 — 01/10/2026, o UC15; 2.0 — 16/09/2026)

---

## 1. Atores

| Ator | Tipo | Descrição |
|---|---|---|
| **Administrador** | Primário | Responsável técnico da operação. Gerencia usuários, perfis e parâmetros do sistema; audita as ações registradas. Não participa da operação comercial. |
| **Gestor** | Primário | Responsável pela unidade. É quem decide: executa o otimizador, aprova mensagens e acompanha a mobilidade do ranking. Tem acesso a tudo que é operacional. |
| **Analista** | Primário | Executa o relacionamento no dia a dia. Importa relatórios, analisa parceiros e redige mensagens — mas **não aprova** envio nem executa o otimizador. |
| **Parceiro** | Primário | Comércio da rede. Acesso restrito ao próprio desempenho histórico. |
| **Modelo de Linguagem Local** | Secundário (sistema) | Serviço interno que redige textos e responde ao assistente. Nunca calcula números. |

> A separação entre **Gestor** e **Analista** é o que materializa a exigência de *diferentes perfis de
> usuários*: os dois enxergam o mesmo painel, mas apenas o Gestor pode comprometer recursos (executar
> campanha) e comprometer a relação com o parceiro (aprovar mensagem).

---

## 2. Diagrama de casos de uso

![Diagrama de casos de uso do GIH, da Sprint 1](diagramas/casos-de-uso.svg)

> A figura acima é a da Sprint 1, com os quatorze casos de então, e é a que foi entregue. O diagrama de hoje,
> com os dezesseis — o UC15, consultar e exportar relatórios, entrou na Sprint 07 da disciplina, e o UC16,
> consultar a ajuda, na Sprint 08 —, é o de baixo, com os casos agrupados pelas áreas do menu. Uma linha até a
> área quer dizer todos os casos dela, e a linha tracejada quer dizer somente leitura; o detalhe de quem faz o
> quê está na matriz de permissões da seção 3.

<!-- diagrama: casos-de-uso-atual -->
```mermaid
flowchart LR
    ADM(("Administrador"))
    GES(("Gestor"))
    ANL(("Analista"))
    PAR(("Parceiro"))

    subgraph ACESSO["Acesso — todos os perfis"]
        UC01(["UC01 Autenticar no sistema"])
        UC16(["UC16 Consultar a ajuda"])
    end
    subgraph ANALISE["Análise"]
        UC03(["UC03 Importar relatório"])
        UC04(["UC04 Gerenciar parceiros e categorias"])
        UC05(["UC05 Consultar painel e ranking"])
        UC06(["UC06 Analisar mobilidade do Top N"])
        UC12(["UC12 Consultar o assistente"])
        UC15(["UC15 Consultar e exportar relatórios"])
    end
    subgraph OTIMIZACAO["Previsão e otimização"]
        UC07(["UC07 Treinar o modelo"])
        UC08(["UC08 Executar a otimização da campanha"])
        UC09(["UC09 Comparar serial, paralelo e GPU"])
    end
    subgraph COMUNICACAO["Comunicação"]
        UC10(["UC10 Gerar mensagens"])
        UC11(["UC11 Aprovar ou rejeitar mensagem"])
    end
    subgraph ADMINISTRACAO["Administração"]
        UC02(["UC02 Gerenciar usuários e perfis"])
        UC14(["UC14 Auditar ações do sistema"])
    end
    subgraph PORTAL["Portal do parceiro"]
        UC13(["UC13 Consultar meu desempenho"])
    end

    ADM --- ACESSO
    GES --- ACESSO
    ANL --- ACESSO
    PAR --- ACESSO
    GES --- ANALISE
    ANL --- ANALISE
    GES --- UC07 & UC08 & UC09
    ADM --- UC07 & UC09
    GES --- COMUNICACAO
    ANL --- UC10
    ADM --- ADMINISTRACAO
    PAR --- PORTAL
    ADM -.- UC03 & UC05 & UC06 & UC15
    ANL -.- UC08 & UC11
```

---

## 3. Visão geral dos casos de uso

| ID | Caso de uso | Ator principal | Requisitos cobertos |
|---|---|---|---|
| **UC01** | Autenticar no sistema | Todos | RF01, RF02, RF07 |
| **UC02** | Gerenciar usuários e perfis | Administrador | RF03, RF04, RF05, RF52, RF54, RF56 |
| **UC03** | Importar relatório de desempenho | Analista, Gestor | RF09, RF10, RF11, RF12, RF13 |
| **UC04** | Gerenciar parceiros e categorias | Analista, Gestor | RF14, RF15, RF16, RF50 |
| **UC05** | Consultar painel e ranking | Gestor, Analista | RF17, RF18, RF19, RF20, RF21, RF23, RF24, RF25 |
| **UC06** | Analisar mobilidade do Top N | Gestor, Analista | RF21, RF22 |
| **UC07** | Treinar modelo de previsão | Administrador, Gestor | RF27, RF28 |
| **UC08** | Configurar e executar otimização de campanha | Gestor | RF29, RF30, RF31, RF35, RF53 |
| **UC09** | Comparar desempenho serial, paralelo e GPU | Gestor, Administrador | RF32, RF33, RF34, RF51 |
| **UC10** | Gerar mensagens por segmento | Analista, Gestor | RF36, RF37 |
| **UC11** | Aprovar ou rejeitar mensagem | Gestor | RF38, RF39, RF40 |
| **UC12** | Consultar assistente analítico | Gestor, Analista | RF41, RF42, RF43 |
| **UC13** | Consultar meu desempenho | Parceiro | RF19, RF26 |
| **UC14** | Auditar ações do sistema | Administrador | RF06, RF08, RF49 |
| **UC15** | Consultar e exportar relatórios | Gestor, Analista, Administrador | RF44, RF45, RF46, RF47, RF48 |
| **UC16** | Consultar a ajuda | Todos | RF55 |

### Matriz de permissões

| Caso de uso | ADM | GES | ANL | PAR |
|---|:--:|:--:|:--:|:--:|
| UC01 Autenticar | ● | ● | ● | ● |
| UC02 Gerenciar usuários | ● | — | — | — |
| UC03 Importar relatório | ○ | ● | ● | — |
| UC04 Gerenciar parceiros | — | ● | ● | — |
| UC05 Painel e ranking | ○ | ● | ● | — |
| UC06 Mobilidade do Top N | ○ | ● | ● | — |
| UC07 Treinar modelo | ● | ● | — | — |
| UC08 Executar otimização | — | ● | ○ | — |
| UC09 Benchmark | ● | ● | — | — |
| UC10 Gerar mensagens | — | ● | ● | — |
| UC11 Aprovar mensagem | — | ● | ○ | — |
| UC12 Assistente | — | ● | ● | — |
| UC13 Meu desempenho | — | — | — | ● |
| UC14 Auditoria | ● | — | — | — |
| UC15 Relatórios | ○ | ● | ● | — |
| UC16 Ajuda | ● | ● | ● | ● |

● executa · ○ somente leitura · — sem acesso

No UC03, o "somente leitura" do Administrador é o **histórico das importações** — quem trouxe cada
período, quando e quanto — que o RF13 lhe atribui. Importar continua sendo de Gestor e Analista. A matriz
dizia "sem acesso" e contradizia o RF13; o RF13 é o que vale.

No UC05, o Administrador lê o painel. A lista de parceiros, com filtros, busca e CSV (RF23 a RF25), é do
Gestor e do Analista. Os limiares da segmentação (RF21) são o contrário: só o Administrador os vê e muda, na
tela Configuração (UC05, A6).

No UC08, o "sem acesso" do Administrador tem a mesma exceção. O RF34 lhe dá o **histórico das execuções
do otimizador**: quem calculou, quando, com que parâmetros, em que modo, em quanto tempo e com que
resultado. O plano de cada execução, parceiro a parceiro, continua sendo da campanha, e só o Gestor e o
Analista o abrem. Decisão de 26/09/2026, na H58.

No UC11, o Analista lê a fila de mensagens e o histórico das decisões (RF37 e RF40), mas não aprova, não
edita e não rejeita (RN06). Até a versão 2.5 a matriz dizia "sem acesso", o que contradizia os dois
requisitos e as rotas, que já davam a ele essa leitura.

No UC15, o Administrador abre só o **relatório de operações**, que sai da trilha de auditoria dele (UC14). Os
de desempenho, de risco e de campanha mostram dados de parceiros, e são do Gestor e do Analista.

No UC04, o "sem acesso" do Administrador ganha uma exceção estreita, da Sprint 08: para criar a conta de
perfil Parceiro, ele **acha o parceiro pelo nome** (RF56). A busca devolve só o nome e a situação — sem
desempenho, segmento, categoria ou contato —, e o cadastro e a lista de parceiros continuam fora do alcance
dele. Sem ela, a conta do parceiro só se criava pela API. Decisão de 02/10/2026, na H101.

No UC16, a ajuda do Parceiro fala só do portal dele: o que os segmentos significam e os limiares da rede são
da operação interna, e não chegam a ele (RF26).

**Como a matriz é conferida.** De três jeitos, que não dependem um do outro:

1. `api/tests/test_autorizacao.py` traz esta matriz transcrita à mão, rota a rota, e tenta cada rota com cada
   perfil no banco de testes. Rota nova sem permissão declarada reprova a suíte (RNF14).
2. A matriz de [11 — Rastreabilidade](11-rastreabilidade.md) cruza a coluna Perfis de cada requisito com os
   perfis que as rotas dele aceitam.
3. `api/e2e/transcricao_permissoes.py` entra com os quatro perfis na aplicação no ar e exercita cada
   combinação: a negada responde 403, a leitura permitida passa, e sem sessão a resposta é 401. Mostra também
   um acesso permitido e um negado por caso de uso, o acesso por objeto — um parceiro não vê o outro — e a
   sessão que cai com a troca de senha, com a redefinição e com a desativação. No fim, conta na trilha de
   auditoria um registro para cada acesso negado (RF06).

---

## 4. Especificação detalhada

Os **dezesseis** casos de uso, cada um com ator principal, objetivo, pré e pós-condições, requisitos
cobertos, fluxo principal, fluxos alternativos e exceções.

Os fluxos alternativos e as exceções recebem o mesmo peso do fluxo principal, e por um motivo prático: é
neles que mora o comportamento que o sistema erra em silêncio. Importação sem período, mobilidade lida do
segmento errado, mensagem que falha para parte do lote — os três já causaram defeito real em um projeto
anterior do mesmo domínio, e nenhum dos três aparece no caminho feliz.

---

### UC01 — Autenticar no sistema

| | |
|---|---|
| **Ator principal** | Todos os perfis |
| **Objetivo** | Obter acesso ao sistema conforme o perfil atribuído |
| **Pré-condições** | O usuário possui credenciais válidas e está ativo |
| **Pós-condições** | Sessão criada, identificador de sessão renovado e evento registrado na auditoria |
| **Requisitos** | RF01, RF02, RF05, RF06, RF07, RNF09, RNF10, RNF11 |

**Fluxo principal**

1. O usuário acessa o sistema e recebe a tela de autenticação.
2. Informa login e senha.
3. O sistema valida as credenciais contra o hash armazenado.
4. O sistema **renova o identificador de sessão** e cria a sessão com o perfil do usuário.
5. O sistema registra o evento na trilha de auditoria.
6. O sistema apresenta a área inicial correspondente ao perfil.

**Fluxos alternativos**

- **A1 — Credenciais inválidas.** No passo 3, o sistema retorna mensagem genérica de falha, **idêntica** para
  usuário inexistente e para senha incorreta, e incrementa o contador de tentativas da origem. Retorna ao
  passo 2.
- **A2 — Origem bloqueada.** O sistema conta as falhas da mesma origem nos últimos 15 minutos, depois da última
  entrada certa. Com 5 falhas, recusa novas tentativas, até com a senha certa, e responde: "Muitas
  tentativas. Aguarde alguns minutos antes de tentar de novo." A janela anda com o tempo: a entrada volta
  quando restarem menos de 5 falhas nos últimos 15 minutos. O bloqueio é por origem, e não por conta, para que
  ninguém trave a conta de outra pessoa.
- **A3 — Usuário desativado.** O sistema responde com a mesma mensagem genérica de A1, sem revelar o estado
  da conta.
- **A4 — Troca da própria senha** (RF07). Já autenticado, o usuário abre **Minha conta**, pelo nome dele no
  cabeçalho, e informa a senha atual e a nova. O sistema confere a atual, valida a força da nova, grava o
  hash e **encerra as outras sessões** da conta — a que fez a troca continua. A tela diz isso. O evento entra
  na auditoria. Cada senha atual errada também entra, sem a senha digitada. Cinco erros seguidos na mesma
  sessão, em até 15 minutos, **encerram só essa sessão** (RNF11), e o sistema leva ao login, como em A5. A
  conta não é bloqueada, e acertar a senha atual zera a contagem.
- **A5 — Sessão encerrada no meio do uso.** Se a sessão expirar ou for revogada com a tela aberta, a
  requisição seguinte é recusada, e o sistema leva ao login **dizendo que a sessão terminou**; depois de
  entrar, a pessoa volta para onde estava.

**Exceções**

- **E1 — Serviço de dados indisponível.** O sistema exibe mensagem genérica de indisponibilidade e registra o
  erro com identificador de correlação no log do servidor.

---

### UC02 — Gerenciar usuários e perfis

| | |
|---|---|
| **Ator principal** | Administrador |
| **Objetivo** | Controlar quem acessa o sistema e o que cada pessoa pode fazer |
| **Pré-condições** | Usuário autenticado com perfil Administrador |
| **Pós-condições** | Usuário criado, editado ou desativado; alteração registrada na auditoria |
| **Requisitos** | RF03, RF04, RF05, RF52, RF54, RF56; RNF09, RNF14 |

**Fluxo principal**

1. O Administrador abre a tela de usuários.
2. O sistema lista os usuários com nome, login, perfil e situação, permitindo filtrar por perfil e por situação.
3. O Administrador cria um usuário informando login, nome, senha inicial e **exatamente um** perfil.
4. O sistema valida o login, confere a força mínima da senha e a armazena apenas como hash (RNF09).
5. O sistema registra a criação na auditoria, com autor, data e o perfil atribuído.
6. O usuário criado já consegue autenticar e enxerga apenas o que o perfil dele permite.

**Fluxos alternativos**

- **A1 — Alteração de perfil.** O Administrador troca o perfil de um usuário. A mudança vale **na
  requisição seguinte**, porque a permissão é lida do usuário a cada requisição, não congelada no login.
  A auditoria guarda o valor anterior e o novo.
- **A2 — Desativação.** Desativar **encerra as sessões abertas** daquele usuário imediatamente. O registro
  não é apagado: a trilha de auditoria referencia o autor de cada ação, e remover a linha deixaria o
  histórico apontando para o nada.
- **A3 — Perfil Parceiro.** Só esse perfil aceita vínculo com um parceiro, e ele é obrigatório nesse caso.
  O banco garante a condição nos dois sentidos. Na tela, ao escolher o perfil Parceiro, o Administrador
  **acha o parceiro pelo nome** (RF56): a busca devolve só o nome e a situação, e o cadastro e a lista de
  parceiros continuam fora do alcance dele. Até a Sprint 07 a tela não oferecia esse perfil, e a conta só se
  criava pela API.
- **A4 — Tentativa por perfil não autorizado.** Gestor, Analista ou Parceiro que chame a rota diretamente
  recebem recusa do servidor, independentemente do que a interface exiba (RNF14), e a tentativa entra na
  auditoria.
- **A5 — Redefinição de senha** (RF54). Para quem esqueceu a senha, o Administrador informa uma nova no
  cadastro do usuário e confirma. O sistema valida a força, grava o hash, **encerra todas as sessões** da
  conta e registra o evento na auditoria, sem a senha. A própria senha ele não redefine por aqui: troca pela
  Minha conta (UC01, A4), que exige a atual.

**Exceções**

- **E1 — Login já existente.** O sistema recusa e informa. A unicidade é garantida pelo banco, e não por
  uma consulta prévia, que deixaria uma janela entre a checagem e a gravação.
- **E2 — Último administrador ativo.** O sistema impede desativar ou rebaixar a última conta de
  Administrador ativa: sem ela, ninguém mais conseguiria gerenciar usuários e o RF03 ficaria impossível de
  cumprir sem intervenção direta no banco. O aval da equipe para esta trava e para a desativação que encerra
  as sessões na hora (A2) foi pedido na issue #21, e ainda não foi dado.

---

### UC03 — Importar relatório de desempenho

| | |
|---|---|
| **Ator principal** | Analista (também Gestor) |
| **Objetivo** | Incorporar ao sistema os dados de desempenho de um período |
| **Pré-condições** | Usuário autenticado com perfil Gestor ou Analista; relatório disponível em texto ou CSV |
| **Pós-condições** | Métricas do período gravadas, segmentação recalculada e importação registrada no histórico |
| **Requisitos** | RF09, RF10, RF11, RF12, RF13, RF20; regras RN03, RN04 e RN12 |

**Fluxo principal**

1. O usuário abre a tela de importação.
2. Informa **a data inicial e a data final do período** — campos obrigatórios.
3. Cola o texto do relatório ou seleciona um arquivo CSV, e pede a prévia.
4. O sistema analisa o conteúdo e identifica, por parceiro, o faturamento e o número de pedidos.
5. O sistema apresenta uma **prévia** com: registros reconhecidos, registros rejeitados e o motivo de cada
   rejeição, além dos parceiros ainda não cadastrados.
6. O usuário confere a prévia e confirma.
7. O sistema grava as métricas, cadastra os parceiros novos e recalcula a segmentação do período importado e
   dos posteriores a ele.
8. O sistema registra a importação no histórico com autor, data e período, e registra o evento na auditoria.
9. O sistema exibe o resumo: total gravado, total rejeitado e o caminho para o painel, que abre no período
   mais recente.

**Fluxos alternativos**

- **A1 — Período não informado.** No passo 2, o sistema **recusa** o avanço e explica que sem o período as
  métricas não podem ser posicionadas na linha do tempo (RN03). Não há valor padrão.
- **A2 — Período já importado.** No passo 5, a prévia avisa que o período já existe. Ao gravar, o sistema diz
  quantos registros seriam apagados, quem os importou e quando, e oferece duas opções explícitas: substituir
  ou cancelar. Sem a escolha da pessoa, nada muda.
- **A3 — Parceiros novos detectados.** No passo 5, a prévia marca como "novo" cada nome ainda não cadastrado.
  Ao gravar, se o nome aponta uma categoria só, ela entra como **sugestão não confirmada** (RN05); se não, o
  parceiro fica sem categoria. Confirmar, corrigir ou deixar em branco é no cadastro do parceiro (UC04, A3).
  Maiúsculas, acentos e espaços a mais não criam outro parceiro. Se o nome já for de mais de um, a linha é
  rejeitada e mostra quais (RN12).
- **A4 — Formato não reconhecido.** Se o conteúdo estiver vazio, sem um separador conhecido, sem as colunas
  necessárias ou sem nenhuma linha de dados, o sistema diz o que não reconheceu e o que o relatório precisa
  ter. Ele também mostra as três primeiras linhas recebidas, sem contar as que estão em branco. Cada uma
  aparece como chegou, com até 200 caracteres. O conteúdo vazio não tem o que mostrar.
- **A5 — Rejeição parcial.** Se parte dos registros falhar na validação, o usuário pode prosseguir com os
  válidos. A prévia lista cada linha rejeitada, com o motivo; depois de gravar, o resumo e o histórico trazem
  só a quantidade. Corrigir é importar o período de novo, com a substituição (A2).

**Exceções**

- **E1 — Entrada excede o limite.** O sistema recusa o conteúdo acima do tamanho máximo configurado e informa
  o limite (RNF15).
- **E2 — Falha durante a gravação.** A operação é revertida integralmente: ou o período inteiro entra, ou
  nada entra. O usuário recebe mensagem genérica e o erro vai para o log.

---

### UC04 — Gerenciar parceiros e categorias

| | |
|---|---|
| **Ator principal** | Analista (também Gestor) |
| **Objetivo** | Manter o cadastro da rede e a classificação por ramo de atuação |
| **Pré-condições** | Usuário autenticado com perfil Gestor ou Analista |
| **Pós-condições** | Parceiro cadastrado, editado ou desativado; categoria confirmada quando aplicável |
| **Requisitos** | RF14, RF15, RF16; regras RN05 e RN12 |

**Fluxo principal**

1. O usuário abre a lista de parceiros, com busca por nome e filtros por categoria, segmento, status e situação.
2. Seleciona um parceiro ou inicia um cadastro novo.
3. Informa nome, categoria, status comercial e dados de contato.
4. O sistema grava e passa a considerar o parceiro nas consultas do período corrente.

**Fluxos alternativos**

- **A1 — Parceiro criado pela importação.** Parceiro novo detectado em um relatório entra com a categoria
  sugerida pelo nome ou sem categoria (UC03, A3). Na lista, a categoria não confirmada tem o selo
  "sugerida", e quem está sem categoria aparece com um travessão. Os dois são pendentes de classificação (RN05).
- **A2 — Sugestão de categoria.** O sistema sugere uma categoria a partir do nome e a apresenta
  explicitamente como **sugestão não confirmada** (RF15). Enquanto ninguém confirmar, ela não conta para
  ação comercial por categoria — é RN05, e existe para que um parceiro classificado por engano não entre
  numa campanha à qual não pertence.
- **A3 — Confirmação ou correção.** O usuário confirma a sugestão, corrige para outra categoria ou deixa em
  branco. Se nada mais mudou no cadastro, o botão é "Confirmar a categoria"; se algo mudou, salvar também a
  confirma, e o campo avisa isso antes. Confirmar e trocar ficam no histórico do cadastro, com autor e data
  (RF50). Categoria em branco é resultado aceitável: melhor vazio que palpite gravado como se fosse decisão.
- **A4 — Desativação.** Parceiro desativado deixa de entrar em novas campanhas, mas o histórico de métricas
  dele permanece — apagá-lo falsearia as séries dos períodos já fechados.
- **A5 — Massa de demonstração.** O Administrador gera uma rede sintética de 100 a 10.000 parceiros com
  múltiplos períodos (RF16), para demonstração. É pelo terminal, sem tela (nota 3 de
  [11 — Rastreabilidade](11-rastreabilidade.md)); o benchmark do otimizador monta o próprio problema
  (UC09). **Nenhum dado real de operação entra no sistema por esse caminho.**
- **A6 — Categoria nova.** Nenhuma das categorias serve: o usuário cria uma no próprio cadastro ("Nova
  categoria"), e ela já fica escolhida — o parceiro continua por salvar. O nome repetido é recusado embaixo
  do campo (#269).

**Exceções**

- **E1 — Nome já cadastrado.** O sistema recusa a duplicata e mostra o parceiro existente, para o usuário
  decidir entre corrigir o nome e editar o registro que já existe. O nome que só muda em maiúsculas, acentos ou
  espaços a mais também é duplicata (RN12). Corrigir a escrita do próprio nome é permitido.

---

### UC05 — Consultar painel e ranking

| | |
|---|---|
| **Ator principal** | Gestor (também Analista) |
| **Objetivo** | Entender o desempenho da rede no período e identificar quem merece atenção |
| **Pré-condições** | Usuário autenticado; existe ao menos um período importado |
| **Pós-condições** | Nenhuma alteração de estado — caso de uso de consulta |
| **Requisitos** | RF17, RF18, RF19, RF20, RF21, RF23, RF24, RF25, RF28, RF30; regras RN01, RN02, RN04 |

**Fluxo principal**

1. O usuário acessa o painel.
2. O sistema apresenta os indicadores consolidados do período mais recente: faturamento total, número de
   pedidos, ticket médio, parceiros ativos e a variação de cada um em relação ao período anterior.
3. O sistema apresenta o gráfico da série histórica da unidade.
4. O sistema apresenta o ranking de parceiros com posição, posição anterior, faturamento, pedidos, ticket
   médio, variação e **segmento**.
5. No painel, o usuário escolhe o período e a categoria (A4). Para filtrar por segmento, status e situação,
   ordenar pelo nome ou pelas colunas de desempenho e de risco, ou buscar por nome, ele abre a lista de
   parceiros.
6. O sistema atualiza o painel ou a lista conforme os critérios.
7. O usuário seleciona um parceiro e o sistema exibe a série histórica individual.

**Fluxos alternativos**

- **A1 — Base vazia.** No passo 2, se não houver período importado, o sistema exibe um estado inicial
  orientando o usuário a importar o primeiro relatório, com atalho para UC03.
- **A2 — Período único.** Com apenas um período, não há comparação possível: o sistema exibe os valores
  absolutos e informa que variação e segmentação por tendência exigem histórico.
- **A3 — Exportação.** Na lista de parceiros, o usuário solicita a exportação e o sistema gera um CSV contendo
  exatamente a visão filtrada em tela (RF25).
- **A4 — Outro período, ou uma categoria.** No passo 2, o usuário escolhe um período entre os importados,
  uma categoria, ou os dois. Os indicadores, a série, a distribuição por segmento e o ranking passam a ser
  os do recorte, e a variação é contra o período anterior ao escolhido, dentro da mesma categoria. A série
  vai até o período escolhido. **A posição no ranking continua a da rede inteira** — a categoria escolhe
  quem aparece, e não renumera —, e a mobilidade do Top N não se filtra por categoria (RN02): o painel diz
  as duas coisas. O recorte fica no endereço da página. Fora do período mais recente, o segmento e o
  indicador de Em risco não levam à lista de parceiros, que mostra o segmento do período mais recente.
- **A5 — A previsão e a campanha no painel.** Para o Gestor e o Analista, o painel traz também o que os
  outros dois módulos dizem: o faturamento previsto para o próximo período ao lado do medido nos mesmos
  parceiros, marcado como estimativa (RF28); os parceiros de maior risco de queda, que é uma ordenação e
  não um limiar; e o resumo do último plano de campanha viável — ações, custo e ganho esperado (RF30) —,
  com o caminho para o cadastro e para o plano. A previsão parte do período em que o modelo foi treinado,
  e não acompanha o período escolhido no A4; a categoria, sim. Sem modelo treinado ou sem plano, o bloco
  diz o que falta. O Administrador, que não abre a campanha, não o vê.
- **A6 — Os limiares da segmentação** (RF21). O Administrador abre a **Configuração** (`/configuracao`), vê os
  três limiares em vigor — o tamanho do Top, os períodos de tendência e os de recém-chegado (RN01) — e quem
  os mudou por último. Ele muda os valores, e a tela pede a confirmação, dizendo o efeito. O sistema grava,
  registra na auditoria o valor de antes e o novo e **reclassifica o período mais recente** na mesma
  operação. A tela avisa que os períodos anteriores mantêm a classificação que tinham; para reclassificá-los,
  há o comando `reprocessar-segmentos` ([14 — Guia de operação](14-guia-de-operacao.md)). Sem período
  importado, os valores valem a partir da próxima importação. Um valor fora dos limites é recusado embaixo
  do campo.

**Exceções**

- **E1 — Consulta acima do limite de tempo.** O ranking e a lista de parceiros são sempre paginados, e o RNF03
  é conferido por medição ([`docs/medicoes`](medicoes/README.md)). Uma consulta do painel ou dos parceiros que
  passe de 2 segundos fica no log da API, para análise de desempenho. O registro traz só a rota e o tempo,
  sem a busca nem quem foi consultado.

---

### UC06 — Analisar mobilidade do Top N

| | |
|---|---|
| **Ator principal** | Gestor (também Analista) |
| **Objetivo** | Saber quem entrou e quem saiu do grupo dos maiores entre dois períodos |
| **Pré-condições** | Usuário autenticado; existem **pelo menos dois** períodos importados |
| **Pós-condições** | Nenhuma alteração de estado — caso de uso de consulta |
| **Requisitos** | RF21, RF22; regra RN02 |

**Fluxo principal**

1. O usuário abre o painel e, se quiser, escolhe o período; sem escolha, vale o mais recente. A comparação é
   com o período imediatamente anterior.
2. O sistema calcula o **ranking por faturamento** de cada um dos dois períodos.
3. O sistema compara as duas listas de posições e apura quem entrou no Top N e quem saiu.
4. O sistema mostra quantos entraram e quantos saíram. Com um clique, mostra os nomes, com a posição anterior
   e a atual de cada um. Quem saiu e não vendeu no período aparece como "sem faturamento".

**Fluxos alternativos**

- **A1 — Top N configurável.** O tamanho do Top N vem da configuração da segmentação (RF21; UC05, A6), não de
  um valor fixo em código.
- **A2 — Sem movimentação.** Se ninguém entrou nem saiu, o sistema mostra "0 entraram · 0 saíram", sem listas.

**Exceções**

- **E1 — Sem período anterior.** Mobilidade exige comparação. Se o período é o primeiro, o sistema mostra "Sem
  período anterior para comparar", e não zero.

> **O que mudou na versão 2.6.** Este caso de uso previa também escolher o período de comparação, listar quem
> se manteve no Top e, sem período anterior, oferecer o caminho para a importação. A tela não faz essas três
> coisas. O RF22 pede quem entrou e quem saiu entre dois períodos, e isso a tela mostra.

> **A armadilha deste caso de uso.** A mobilidade **tem que ser lida do ranking**, nunca do segmento
> armazenado. Como *Em Risco* tem precedência sobre *Top* (RN01), um parceiro que está entre os N maiores
> **e** em queda fica gravado como `EM_RISCO`. Derivar a mobilidade do segmento faria o sistema anunciar que
> ele saiu do Top N enquanto ele continua lá — erro que passa despercebido porque a tela continua parecendo
> correta. É o conteúdo de RN02, e o teste que cobre isso precisa incluir exatamente esse parceiro.

---

### UC07 — Treinar modelo de previsão

| | |
|---|---|
| **Ator principal** | Administrador (também Gestor) |
| **Objetivo** | Produzir previsões de faturamento e de risco a partir do histórico já armazenado |
| **Pré-condições** | Usuário autenticado com perfil Administrador ou Gestor; histórico com períodos suficientes (8, RN09) |
| **Pós-condições** | Modelo treinado e versionado; previsões disponíveis para consulta |
| **Requisitos** | RF27, RF28; RNF16; RN09 |

**Fluxo principal**

1. O usuário abre a tela do modelo preditivo e vê o treino mais recente: data, volume de dados e métricas.
2. Dispara um treino novo.
3. O sistema separa o histórico em treino e validação **respeitando a ordem temporal** — embaralhar séries
   temporais vazaria o futuro para dentro do treino e produziria uma métrica boa e falsa.
4. O sistema treina, avalia contra os baselines já implementados e registra as métricas obtidas.
5. O sistema grava a versão do modelo e gera as previsões por parceiro: faturamento do próximo período e
   probabilidade de queda.
6. As previsões passam a alimentar o painel e o otimizador.

**Fluxos alternativos**

- **A1 — Modelo pior que o baseline.** Se o modelo treinado não superar a estimativa simples, o sistema
  **mantém a versão anterior** e reporta a comparação. Resultado negativo bem explicado é conteúdo técnico
  legítimo; substituir por um modelo pior não é.
- **A2 — Versões coexistem.** Previsões são únicas por parceiro, período-base e **versão do modelo**. É o
  que permite comparar duas versões sobre o mesmo histórico em vez de confiar na memória de quem treinou.

**Exceções**

- **E1 — Histórico insuficiente.** Abaixo do mínimo de períodos — 8, pela RN09 —, o sistema recusa o treino
  e diz quantos períodos faltam. Treinar com pouco dado produz um número com aparência de previsão e sem
  valor preditivo.

> **Na interface (Sprint 05 da disciplina).** A tela **Modelo** (`/modelo`) mostra a versão em uso, com as
> métricas lado a lado com as referências; dispara o treino com confirmação e acompanha o andamento até o
> resultado — entrou em uso, ficou a anterior com o motivo (A1), ou falhou. O treino roda fora da
> requisição, um por vez (ADR-010). As previsões aparecem no **cadastro do parceiro**, marcadas como
> estimativa, com o período-base e a versão; sem previsão, o motivo da RN09. As previsões da versão em uso
> também alimentam o otimizador (passo 6; UC08).

---

### UC08 — Configurar e executar otimização de campanha

| | |
|---|---|
| **Ator principal** | Gestor |
| **Objetivo** | Obter o plano de ações comerciais que maximiza o retorno esperado dentro das restrições reais |
| **Pré-condições** | Usuário autenticado com perfil Gestor; modelo de previsão treinado (UC07); ao menos um período importado |
| **Pós-condições** | Plano de campanha gerado e persistido; execução registrada no histórico e na auditoria |
| **Requisitos** | RF29, RF30, RF31, RF32, RF34, RF35; regras RN07, RN10 e RN11 |

**Fluxo principal**

1. O usuário abre a tela de campanha.
2. Informa os parâmetros: orçamento total, número máximo de ações e período de aplicação. O catálogo, com o
   custo e o efeito de cada ação, fica na mesma tela, e o Gestor o edita.
3. Opcionalmente define a cota mínima da cauda longa — por exemplo, ao menos 30% das ações — e cotas mínimas
   e máximas por categoria. São campos separados (RN11).
4. Opcionalmente escolhe o modo de execução; se não escolher, o sistema seleciona o modo disponível mais
   rápido (RF32).
5. O usuário dispara a otimização.
6. O sistema recupera, para cada parceiro elegível, o faturamento previsto e o risco de queda (UC07).
7. O sistema executa o otimizador, exibindo indicador de progresso.
8. O sistema apresenta o **plano de campanha**: a lista de pares parceiro-ação selecionados, o uplift total
   esperado, o custo total, a folga em relação a cada restrição e o tempo de execução.
9. O usuário pode exportar o plano ou encaminhá-lo para a geração de mensagens (UC10).
10. O sistema registra a execução com autor, parâmetros, modo, tempo e resultado.

**Fluxos alternativos**

- **A1 — Restrições inviáveis.** No passo 7, se as restrições forem mutuamente incompatíveis — por exemplo,
  cota mínima por categoria que excede o orçamento —, o sistema **não retorna plano parcial** (RN07):
  informa a inviabilidade e aponta qual restrição foi violada.
- **A2 — Orçamento superior ao necessário.** Se o plano não usar todo o orçamento ou todas as ações
  permitidas, o sistema mostra a **folga** de cada um. A sugestão de ampliar o catálogo, prevista até a versão
  2.5, não foi feita, e nenhum requisito a pede.
- **A3 — Comparação de cenários.** O usuário executa uma segunda otimização com parâmetros diferentes e
  solicita a comparação lado a lado dos dois planos (RF35).
- **A4 — GPU indisponível.** Se o modo GPU for solicitado sem placa compatível, o sistema executa em CPU
  paralelo e informa a substituição, sem interromper a operação (RNF06). Vale também para a GPU que responde
  quando o cálculo começa e falha nele: a busca roda de novo no CPU paralelo, e a execução diz a troca (H56).

**Exceções**

- **E1 — Modelo não treinado.** No passo 6, se não houver modelo treinado, o sistema interrompe e direciona
  o usuário para UC07.
- **E2 — Execução excede o tempo limite.** Depois de 120 s, a busca para e devolve o melhor plano viável que
  encontrou até ali. O plano e o histórico dizem que o resultado é parcial.

> **Na interface (Sprint 9 interna).** A tela **Campanha** (`/campanha`) diz, antes de qualquer campo,
> quantos parceiros entram e quantos ficam fora, e por quê (RN11). O Gestor informa orçamento, máximo de
> ações, cota da cauda longa, cotas por categoria e período de aplicação, confirma, e a tela acompanha o
> cálculo até o resultado — o plano, com as cotas cumpridas, as folgas e a comparação com o plano guloso; ou
> a campanha inviável, com a restrição e quanto falta (A1). O Analista consulta o plano e o catálogo. O
> cálculo roda fora da requisição, um por vez (ADR-011).
>
> **A comparação de cenários (A3, RF35, Sprint 11 interna, H59).** No histórico das execuções, quem abre o
> plano — o Gestor e o Analista — marca dois planos calculados e viáveis e pede a comparação
> (`/execucoes/comparar`). O mais antigo é o plano A, e o mais novo, o B: a diferença é do que veio depois
> para o que veio antes. A tela mostra, de cima para baixo, os parâmetros dos dois com os que mudaram
> marcados, o ganho, o custo e as ações de cada um com a diferença, e os parceiros que mudaram de ação ou
> que só estão num dos planos — os que ficaram iguais, a um clique. Se os dois partiram de previsões
> diferentes — o modelo treinado de novo entre um e outro —, a tela avisa: o ganho de um mesmo parceiro
> pode ter mudado por causa da previsão, e não dos parâmetros. O Administrador, que não abre o plano, não
> compara.
>
> **O modo de execução (passo 4, Sprint 10 interna, H55).** O campo "Modo de execução" oferece o
> automático, o serial, o CPU paralelo e a GPU. Quais existem nesta instalação quem diz é o executável do
> núcleo, que a API consulta (ADR-012). O que falta fica desabilitado, e o porquê aparece embaixo do campo.
>
> - **Sem escolha**, roda a GPU, se houver, e senão o CPU paralelo. Na base de demonstração, o CPU paralelo
>   calcula o plano em cerca de 50 ms, contra cerca de 6 s do serial, e **o plano é o mesmo** (ADR-011).
> - **O serial** é o baseline em Python, e existe para comparar.
> - **Um modo pedido que não existe** — pela API, já que a tela não o oferece — não é recusado. O cálculo
>   roda no primeiro disponível, nessa ordem, e a execução diz a troca: "Pedido em GPU, calculado em CPU
>   paralelo: nenhuma GPU NVIDIA disponível nesta máquina." É o A4, que vale do mesmo jeito para o CPU
>   paralelo numa instalação sem o núcleo em C++.
>
> O plano mostra o modo usado, as threads (no CPU paralelo) e o tempo, e a execução registra o modo pedido
> e o usado.
>
> **A GPU (Sprint 11 interna, H54c).** Ela fica disponível quando o núcleo foi compilado com CUDA e a
> máquina tem a placa — o `docker-compose.gpu.yml` faz as duas coisas (ADR-012). O plano é o mesmo dos
> outros modos.
>
> **Nota sobre a RF32 — "o modo disponível mais rápido".** A RF32 é lida como **o modo de laço mais
> rápido**: GPU, depois CPU paralelo, depois serial. A H54c mediu que o laço na GPU é o mais rápido dos três
> (7x o do CPU paralelo com 2.000 parceiros, no contêiner), mas cada cálculo paga cerca de 0,2 s para
> iniciar o driver e criar o contexto da placa. Em campanhas de poucos milhares de parceiros, o CPU paralelo
> termina antes de ponta a ponta. A diferença é de décimos de segundo, que a tela não sente. Decisão de
> 26/09/2026, na H54c: **o automático continua preferindo a GPU**, e a tela não promete "o mais rápido" —
> diz "na GPU, se houver, e senão no CPU paralelo". Os números estão em
> [`docs/medicoes/nucleo.md`](medicoes/nucleo.md) e no adendo H54c da ADR-012.
>
> **O histórico (passo 10, Sprint 10 interna, H58).** A tela **Execuções** (`/execucoes`) lista cada
> execução com autor, data, parâmetros, modo, tempo e resultado (RF34), da mais recente para a mais antiga.
> O Gestor e o Analista abrem uma execução antiga e veem o que foi pedido e o plano que saiu, do mesmo jeito
> que a Campanha o mostrou. O Administrador vê a lista, mas não abre o plano (nota da matriz, na seção 3).

---

### UC09 — Comparar desempenho serial, paralelo e GPU

| | |
|---|---|
| **Ator principal** | Gestor (também Administrador) |
| **Objetivo** | Evidenciar, com medição, o ganho obtido pela paralelização e pela aceleração em GPU |
| **Pré-condições** | Usuário autenticado com perfil Gestor ou Administrador; cenário de dados carregado |
| **Pós-condições** | Resultados do benchmark persistidos e disponíveis para consulta |
| **Requisitos** | RF32, RF33, RF34; RNF01, RNF02, RNF06 |

**Fluxo principal**

1. O usuário abre a tela de benchmark.
2. Escolhe o cenário: número de parceiros, número de tipos de ação e número de repetições.
3. O sistema detecta os modos de execução disponíveis na máquina e apresenta a lista.
4. O usuário dispara o benchmark.
5. O sistema executa o **mesmo problema** em cada modo disponível, com a mesma semente aleatória.
6. O sistema apresenta a tabela comparativa: modo, tempo médio, desvio, *speedup* sobre o baseline serial e
   uplift da solução encontrada.
7. O sistema apresenta o gráfico de escalabilidade — tempo por modo em função do número de parceiros.
8. O sistema registra a execução no histórico.

**Fluxos alternativos**

- **A1 — Sem GPU.** No passo 3, o sistema informa que não há placa compatível e executa apenas os modos
  serial e CPU paralelo, mantendo o comparativo válido para os modos disponíveis.
- **A2 — Cenário pequeno demais.** Se o cenário for pequeno a ponto de o custo de transferência para a GPU
  dominar o tempo total, o sistema apresenta o resultado e **explica** que o ganho da GPU só aparece a partir
  de determinada escala — o resultado negativo é informação legítima, não erro.
- **A3 — Divergência de qualidade.** Se o uplift obtido por um modo divergir do baseline além da tolerância
  de 2% (RNF02), o sistema destaca a divergência como possível defeito de implementação.

**Exceções**

- **E1 — Falha no dispositivo de GPU.** O sistema captura o erro, marca o modo como indisponível para aquela
  execução, prossegue com os demais e registra o detalhe no log.

> **Na interface (Sprint 11 interna, H57).** A tela **Benchmark** (`/benchmark`) é do Gestor e do
> Administrador, pela matriz. O Gestor escolhe parceiros (100 a 10.000, a faixa do RF16), tipos de ação (1 a
> 10) e repetições (1 a 10), vê os modos que a máquina tem e por que falta cada um (A1), e dispara. A
> medição roda no servidor, uma por vez, e a tela acompanha o passo e o total. As quatro colunas são as da
> ADR-012 — Python, C++ serial, OpenMP e GPU —, e o resultado traz, para cada uma, tempo médio, desvio,
> ganho sobre o Python (o baseline do RNF02), ganho sobre o C++ serial (para o OpenMP e a GPU), o início da
> GPU e o uplift do plano, com a diferença para o do Python (A3). A GPU que perde ganha a explicação, com o
> custo fixo medido e, quando já houver, o tamanho em que ela passa a ganhar (A2). A GPU que falha no meio
> sai daquela execução, e os outros modos terminam (E1).
>
> **O que o UC09 deixava em aberto, e como ficou:**
>
> - **O problema é sintético** (`gih_nucleo.cenario`), montado do tamanho pedido com a mesma forma de uma
>   campanha — ganho pela RN10, cotas pela RN11. A base de trabalho tem a escala da operação, pequena demais
>   para medir paralelismo (`docs/07` §4.3). Com cinco ações, é o mesmo problema da medição do núcleo.
> - **O gráfico de escalabilidade (passo 7) junta execuções**, e não roda vários tamanhos numa só: de cada
>   tamanho medido com o mesmo número de ações, a mais recente. Medir 10.000 parceiros em Python leva mais de
>   dois minutos por repetição, e o gráfico de uma execução só obrigaria o gestor a esperar todos os tamanhos
>   de uma vez.
> - **O histórico (passo 8) é o dos benchmarks**, na própria tela, e não o das execuções da campanha (RF34):
>   um benchmark roda o otimizador dezenas de vezes num problema que não é campanha, e misturá-lo às
>   execuções com plano poluiria o histórico da campanha. A auditoria registra cada benchmark.
> - **A medição é honesta por construção**: o Python roda num processo à parte, para não dividir o
>   interpretador com a API; os modos se intercalam em cada repetição; e se uma otimização ou um treino
>   rodou durante a medição, o resultado diz que os tempos podem ter saído maiores.

---

### UC10 — Gerar mensagens por segmento

| | |
|---|---|
| **Ator principal** | Analista (também Gestor) |
| **Objetivo** | Produzir comunicação personalizada em escala, sem perder a individualidade de cada parceiro |
| **Pré-condições** | Usuário autenticado com perfil Gestor ou Analista; segmentação calculada |
| **Pós-condições** | Mensagens criadas no estado **pendente**, aguardando decisão humana |
| **Requisitos** | RF36, RF37; regras RN06, RN08 |

**Fluxo principal**

1. O usuário escolhe o público: um segmento, uma categoria, um plano de campanha ou uma seleção manual.
2. O sistema resolve a lista de parceiros-alvo e a exibe **antes** de gerar qualquer coisa.
3. Para cada parceiro, o sistema monta um bloco de contexto **factual** a partir das métricas já apuradas.
4. O assistente redige o texto a partir desse contexto e do tom correspondente ao público.
5. Cada mensagem é gravada no estado pendente assim que fica pronta, e aparece na fila individualmente.
6. Concluída a geração, o sistema informa quantas foram criadas e encaminha para a fila de aprovação (UC11).

**Fluxos alternativos**

- **A1 — Revelação progressiva.** As mensagens aparecem uma a uma, conforme ficam prontas, e não todas ao
  final. O progresso mostrado corresponde a trabalho de fato concluído — a diferença entre uma animação que
  *reporta* processamento e uma que o *finge*.
- **A2 — Falha em parte do lote.** Se a geração falhar para alguns parceiros, os demais continuam. **Os que
  falharam são mostrados com o motivo e a opção de tentar de novo** — nunca descartados em silêncio. Num
  projeto anterior do mesmo domínio esse foi o defeito mais grave da funcionalidade: parceiros deixavam de
  receber contato e ninguém ficava sabendo, num produto que existe justamente para não abandonar ninguém.

**Exceções**

- **E1 — Público vazio.** Nenhum parceiro no critério escolhido: o sistema informa e não cria nada.

> **O texto é redigido pelo modelo; os números, não.** O contexto entregue ao assistente já vem calculado
> pelo núcleo determinístico, e ele é proibido de produzir valor que não recebeu (RN08, RF43). Um modelo que
> soma tira a reprodutibilidade do resultado — e reprodutibilidade é critério de avaliação.
>
> **Na API (Sprint 12 interna, H60).** A geração é do Analista e do Gestor, pela matriz, e roda no servidor,
> um lote por vez. A tela acompanha o lote e recebe as mensagens prontas até ali (A1). O parceiro que falha
> fica no lote com o motivo, e "tentar de novo" gera só os que faltaram (A2) — inclusive os que ficaram de
> fora quando a API reiniciou no meio.
>
> **O que o UC10 deixava em aberto, e como ficou:**
>
> - **O público** é um segmento, uma categoria, os dois juntos ("Em risco, em Mercado"), um plano de campanha
>   calculado e viável — cada parceiro com a ação dele — ou uma seleção manual. A categoria só conta
>   confirmada (RN05), e o parceiro desativado fica de fora; a prévia diz quantos saíram, e por quê. Um lote
>   gera até 500 mensagens: com o modelo, cada uma leva segundos (RNF15).
> - **O contexto factual (passo 3) é só do parceiro**: o nome, o desempenho do período mais recente —
>   faturamento, pedidos, ticket médio e variação, pela mesma consulta da lista de parceiros — e a ação do
>   plano, com o período dela. **O segmento, a posição no ranking e a previsão não entram**: são informação
>   da rede, e não do parceiro (RF26). O segmento escolhe o tom (passo 4) — reaproximação para Em risco,
>   reconhecimento para Em ascensão, agradecimento para o Top, boas-vindas para o Recém-chegado, relacionamento
>   para o Estável —, mas não aparece no texto.
> - **O texto que chega à fila passou por duas guardas.** A numérica recusa número que não veio dos fatos
>   (RN08); a outra recusa o termo interno ("em risco", "segmento", "ranking"). Reprovado, ou com o modelo
>   fora do ar, o texto sai do **modelo fixo** da equipe, com os mesmos fatos, e a mensagem guarda o motivo.
>   A fila funciona em qualquer máquina, com ou sem o modelo (ADR-013).
> - **Nenhuma mensagem é enviada.** Toda nasce pendente (RF37), e aprovar é do Gestor (UC11, RN06).
>
> **Na interface (Sprint 12 interna, H60).** A tela **Mensagens** (`/mensagens`) segue os passos do caso de
> uso. O público se escolhe entre segmento e categoria, plano de campanha ou parceiros escolhidos pelo nome;
> "Ver quem entra" traz a prévia, com quem ficou de fora e por quê, e o botão diz quantas mensagens vão ser
> geradas. Gerando, a tela conta as prontas e as mostra conforme chegam (A1), no cartão de mensagem da
> aprovação: o parceiro, o segmento, a ação, quem redigiu — o assistente ou o modelo fixo, com o motivo — e,
> num clique, os dados que o texto usou. Quem falhou aparece com o motivo e "Tentar de novo" (A2). Sem o
> assistente, a tela diz por quê no topo, e gera igual. Da Campanha e da execução, "Gerar mensagens para este
> plano" abre a tela com o plano escolhido e a prévia pronta.

---

### UC11 — Aprovar ou rejeitar mensagem

| | |
|---|---|
| **Ator principal** | Gestor (o Analista só lê a fila e o histórico) |
| **Objetivo** | Garantir que nenhuma comunicação chegue ao parceiro sem revisão humana |
| **Pré-condições** | Usuário autenticado com perfil Gestor; existem mensagens pendentes (UC10) |
| **Pós-condições** | Mensagem no estado aprovado ou rejeitado, com autor e data registrados |
| **Requisitos** | RF37, RF38, RF39, RF40; regra RN06 |

**Fluxo principal**

1. O Gestor abre a fila de aprovação.
2. O sistema lista as mensagens pendentes com o parceiro de destino, o segmento, a ação associada e o texto.
3. O Gestor seleciona uma mensagem e a revisa.
4. O Gestor aprova, edita ou rejeita.
5. O sistema registra a decisão com autor, data e conteúdo final, e move a mensagem para o histórico.
6. O sistema apresenta a próxima mensagem pendente.

**Fluxos alternativos**

- **A1 — Edição antes da aprovação.** No passo 4, o Gestor altera o texto; o sistema guarda a versão final
  editada, preservando a versão original gerada para efeito de auditoria.
- **A2 — Rejeição com motivo.** Ao rejeitar, o Gestor pode registrar o motivo, que fica disponível no
  histórico e serve de insumo para ajustar a geração.
- **A3 — Aprovação em lote.** O Gestor seleciona várias mensagens do mesmo segmento e aprova em conjunto —
  ainda assim é **ação humana explícita** e cada mensagem registra a decisão individualmente (RN06).
- **A4 — Tentativa por perfil não autorizado.** Se um Analista tentar aprovar, o servidor nega a operação
  independentemente do que a interface exiba (RNF14), e a tentativa é registrada na auditoria.

**Exceções**

- **E1 — Mensagem já decidida.** Se a mensagem tiver sido decidida por outro usuário nesse intervalo, o
  sistema informa a decisão já registrada e recarrega a fila, evitando sobrescrita.

> **Na API (Sprint 12 interna, H61 a H63).** A fila (`GET /api/mensagens`) é do Gestor e do Analista, com as
> pendentes da mais antiga para a mais nova, filtráveis por segmento e por geração. Aprovar, editar,
> rejeitar e aprovar em lote são só do Gestor, verificado no servidor: o Analista recebe 403, e a tentativa
> entra na auditoria (A4). Cada decisão e cada edição também entram, com a mensagem e o parceiro.
>
> **O que o UC11 deixava em aberto, e como ficou:**
>
> - **Editar não aprova.** A edição troca o texto e deixa a mensagem pendente; aprovar é outro clique (A1).
>   O texto redigido fica em `texto_gerado`, e o final em `texto_final`, que a aprovação sempre preenche:
>   o histórico mostra o conteúdo final sem precisar adivinhar (RF40).
> - **O número que o Gestor escreve não é recusado, mas é apontado.** A RN08 trata do modelo de linguagem; a
>   pessoa pode escrever "20% de desconto". A fila diz quais números do texto editado não vieram dos dados,
>   para quem aprova ver antes.
> - **A aprovação em lote não exige o mesmo segmento.** O passo A3 descreve o uso comum — filtrar a fila por
>   segmento e aprovar as selecionadas —; a API aprova as mensagens que a pessoa marcou, até 200, e registra
>   a decisão de cada uma. A que outra pessoa decidiu no meio fica como estava, e a resposta diz qual.
> - **A decisão concorrente é recusada pelo banco**, e não por uma consulta feita antes: a mudança só vale
>   sobre a mensagem pendente, e quem chegou depois recebe a decisão registrada, com o autor (E1).
> - **Nada é enviado.** Aprovada é "pronta para envio" (ADR-013).
>
> **Na interface (Sprint 12 interna, H61 a H63).** A tela **Aprovação** (`/aprovacao`) é a fila, no cartão de
> mensagem do sistema visual 2 (`docs/09`, H103): o parceiro, o segmento, a categoria, a ação, o texto e, embaixo, Aprovar,
> Editar e Rejeitar. Decidir tira a mensagem da fila, e o foco vai para a próxima, com a decisão e o nome
> do próximo parceiro anunciados ao leitor de tela (passo 6). Editar abre o texto no próprio cartão e avisa
> que salvar não aprova; o número novo aparece apontado. Rejeitar pede o motivo, opcional (A2). A seleção
> aprova em lote, com uma confirmação que diz quantas (A3). A decisão que chegou tarde mostra quem decidiu,
> e a fila se atualiza (E1). O Analista vê a mesma fila, sem caixa de seleção e sem botão (A4). A geração
> leva à fila só das mensagens dela, e a fila vazia leva de volta à geração.
>
> **O histórico (RF40, Sprint 12 interna, H64)** é a mesma tela, nas vistas **Aprovadas** e **Rejeitadas**:
> quem decidiu, quando, o conteúdo final, o texto redigido quando houve edição e o motivo da rejeição, da
> decisão mais recente para a mais antiga, filtráveis por segmento e pelo dia da decisão. É do Gestor e do
> Analista, como a matriz do RF40 pede. As aprovadas estão **prontas para envio, e quem envia é uma pessoa**
> (ADR-013): cada uma traz o contato do parceiro e "Copiar texto", e a exportação em CSV leva as aprovadas do
> recorte, com o contato, o texto final, quem aprovou e quando. Todo texto do arquivo passa pela proteção
> contra fórmula (H70) — o do modelo e o do gestor também.

---

### UC12 — Consultar assistente analítico

| | |
|---|---|
| **Ator principal** | Gestor (também Analista) |
| **Objetivo** | Perguntar sobre os dados em linguagem natural e receber resposta rastreável |
| **Pré-condições** | Usuário autenticado; existe ao menos um período importado |
| **Pós-condições** | Nenhuma alteração de estado — consulta |
| **Requisitos** | RF41, RF42, RF43; regra RN08 |

**Fluxo principal**

1. O usuário escreve a pergunta.
2. O sistema identifica de quais dados a pergunta depende e **recupera os valores já calculados** pelo
   núcleo determinístico.
3. O assistente redige a resposta **apenas** sobre os valores recuperados.
4. O sistema exibe a resposta **citando o período e a origem dos dados** usados (RF42).

**Fluxos alternativos**

- **A1 — Pergunta fora do alcance dos dados.** O sistema **declara a insuficiência** em vez de produzir uma
  resposta especulativa. Dizer "não há base para responder isso" é resposta correta; inventar não é.
- **A2 — Pergunta ambígua.** O sistema pede a precisão que falta — qual período, qual parceiro — em vez de
  escolher sozinho e responder com confiança sobre a interpretação errada.

**Exceções**

- **E1 — Assistente indisponível.** Com o modelo local fora do ar, o sistema informa e mantém o restante do
  painel funcionando. O assistente é acessório; o painel é o produto.
- **E2 — Entrada acima do limite.** Perguntas acima do tamanho máximo configurado são recusadas com o
  limite informado (RNF15).

> **A fronteira que define este caso de uso:** o modelo de linguagem **redige**; ele não conta, não soma,
> não compara e não classifica por valor. Isso é código determinístico, e reprocessar a mesma base precisa
> produzir o mesmo resultado (RNF16).
>
> **Na API (Sprint 13 interna, H65).** O assistente responde a um **catálogo fechado** de onze tipos de
> pergunta (ADR-013): o desempenho, a evolução, a posição, o segmento e a previsão de um parceiro; o ranking
> da rede ou de uma categoria; os parceiros de um segmento; quem entrou e quem saiu do Top; o resumo da
> rede; a distribuição dos segmentos; e o último plano de campanha. A rota é `POST /api/assistente/perguntas`,
> do Gestor e do Analista.
>
> O passo 2 se divide em dois. O modelo **só identifica** o tipo da pergunta e copia os campos dela — o
> parceiro, a categoria, o segmento, as datas. O código confere os campos contra a base e busca os valores
> com as **mesmas funções das telas**: a resposta traz o número que o painel mostra. O parceiro é achado pela
> busca da lista de parceiros (RF24), e o que não está escrito na pergunta não é aceito, mesmo que exista.
>
> Os fluxos alternativos e as exceções viram situações da resposta, e não erros:
>
> - **A1:** fora do catálogo, sem dados no período ou com o parceiro que não existe, a resposta é a
>   **abstenção**;
> - **A2:** com vários parceiros no nome, sem o segmento ou com um mês numa pergunta de uma semana só, a
>   resposta **pede a precisão** e oferece as opções. Os dados são semanais: somar as semanas de agosto
>   seria conta que o catálogo não faz, e escolher uma delas seria responder outra pergunta;
> - **E1:** sem o modelo no ar, o assistente se diz **indisponível**, com o motivo, e o resto do sistema
>   segue;
> - **E2:** a pergunta acima de 1.000 caracteres é recusada com o limite.
>
> **O passo 3 e o passo 4 (Sprint 13 interna, H66 a H68).**
>
> - **A fonte é do código** (H66). Toda resposta com números traz os relatórios de que os dados vieram —
>   o período, quando e por quem foi importado — e, na previsão e no plano, a versão do modelo e o
>   cálculo. O modelo de linguagem não a vê, e não tem como citar outra.
> - **O modelo redige, e a guarda confere** (H67). A resposta em prosa passa pelo modelo, que a reescreve
>   para responder direto ao que foi perguntado. Com número que não veio dos fatos, ou com a variação no
>   sentido contrário — "caiu 12,50%" onde o fato é +12,50% —, a resposta volta a ser a do código, e diz
>   por quê. As listas não passam pelo modelo: uma lista reescrita pode perder um item sem que número
>   nenhum fique errado.
> - **A abstenção também é do código** (H68). A pergunta que pede conta — soma, média, diferença, total de
>   várias semanas —, a causa ("por que caiu?") ou um dado que o relatório não traz (lucro, telefone) é
>   reconhecida antes do modelo. A pergunta com dois parceiros é comparação, e a previsão de outro
>   período que não o seguinte ao treino também recebe a abstenção.
>
> **Na interface (Sprint 13 interna, H65 a H68).** A tela **Assistente** (`/assistente`), do Gestor e do
> Analista:
>
> - **A pergunta e os exemplos.** O campo tem o limite à vista (E2), e os exemplos do catálogo, que vêm da
>   API, perguntam com um clique.
> - **As respostas da visita, a mais recente em cima.** Cada uma traz a pergunta, o texto — as listas como
>   listas — e, embaixo, **a fonte, sempre à vista** (H66). Diz também quem redigiu: o modelo, ou o sistema e
>   por quê (H67). Os números da resposta ficam a um clique.
> - **A abstenção, a precisão e a indisponibilidade são respostas, e não erros** (A1, A2, E1): o mesmo cartão,
>   com uma barra neutra. A precisão traz as opções, e a escolhida vai junto da pergunta.
> - **A espera longa é explicada.** A tela conta os segundos e, passado o normal, diz que o modelo deve estar
>   sendo carregado — a primeira pergunta depois de uma pausa leva perto de 45 s.

---

### UC13 — Consultar meu desempenho

| | |
|---|---|
| **Ator principal** | Parceiro |
| **Objetivo** | Acompanhar o próprio histórico sem enxergar dados de terceiros |
| **Pré-condições** | Usuário autenticado com perfil Parceiro e vínculo a um parceiro |
| **Pós-condições** | Nenhuma alteração de estado — consulta |
| **Requisitos** | RF19, RF26; RNF14 |

**Fluxo principal**

1. O Parceiro autentica e o sistema identifica, pelo vínculo do usuário, a qual comércio ele corresponde.
2. O sistema exibe **apenas** o histórico daquele parceiro: faturamento, pedidos e ticket médio por período.
3. O sistema exibe a série histórica em gráfico.

**Fluxos alternativos**

- **A1 — Sem histórico ainda.** Parceiro recém-cadastrado vê um estado vazio que explica que os dados
  aparecem após a primeira importação que o incluir.

**Exceções**

- **E1 — Tentativa de acessar outro parceiro.** Qualquer requisição a dados de terceiros é negada **no
  servidor**, mesmo que a interface não ofereça o caminho (RNF14), e a tentativa entra na auditoria.

> **Este perfil não vê ranking nem comparativo, e isso é requisito, não simplificação.** O parceiro enxerga
> a própria série; posição relativa e desempenho alheio são informação da rede, não dele (RF26).
>
> **Na API e na interface (Sprint 12 interna, H39).** A rota `GET /api/meu-desempenho` é só do perfil Parceiro
> e **não recebe identificador de parceiro**: ele sai do vínculo do usuário da sessão, e não há parâmetro que se
> possa trocar para pedir o de outro (E1). Qualquer rota da rede — outro parceiro, a série do painel, o
> ranking, as mensagens — recusa o Parceiro no servidor, e a tentativa entra na auditoria.
>
> A tela **Meu desempenho** (`/meu-desempenho`) é a página inicial dele: quem entra pela raiz vai direto a ela,
> e o menu tem só esse item. Mostra o faturamento, os pedidos e o ticket médio do período mais recente, contra o
> período anterior **dele**, e a série em gráfico, com a tabela a um clique — a mesma consulta e os mesmos
> componentes do painel. A série começa na primeira medição do parceiro: antes de ele chegar à rede, não havia
> o que medir, e mostrar esses períodos como lacuna diria que ele deixou de vender. O período em que ele faltou
> no meio continua lacuna, e o relatório mais recente sem ele deixa os indicadores vazios, com o aviso. Sem
> nenhuma medição ainda, a tela diz que os números chegam com a primeira importação que o incluir (A1).

---

### UC14 — Auditar ações do sistema

| | |
|---|---|
| **Ator principal** | Administrador |
| **Objetivo** | Investigar o que foi feito, por quem e quando |
| **Pré-condições** | Usuário autenticado com perfil Administrador |
| **Pós-condições** | Nenhuma alteração de estado — consulta |
| **Requisitos** | RF06, RF08, RF49 |

**Fluxo principal**

1. O Administrador abre a trilha de auditoria.
2. O sistema exibe os eventos do mais recente para o mais antigo, paginados.
3. O Administrador filtra por autor, tipo de ação e intervalo de datas, e busca por texto — o nome de um
   parceiro, um login.
4. O sistema exibe cada evento com autor, ação, um resumo do que aconteceu, origem e momento; a linha abre os
   parâmetros gravados.
5. O Administrador exporta em CSV o recorte que está vendo.

**Fluxos alternativos**

- **A1 — Autor ausente.** Tentativa de autenticação com login inexistente é registrada **sem autor**, porque
  não há usuário para apontar. O login tentado fica nos parâmetros do evento.
- **A2 — Lista de ações possíveis.** O filtro oferece todas as ações que o sistema pode registrar, e não só
  as que já ocorreram — o caso mais interessante de procurar costuma ser justamente o que nunca aconteceu.

**Exceções**

- **E1 — Intervalo sem eventos.** O sistema informa que não houve registro no período, em vez de exibir uma
  lista vazia sem explicação.

> **A trilha grava em transação própria, separada da operação auditada.** Se participasse da mesma
> transação, o `rollback` de uma falha levaria junto o registro da falha — e a trilha teria **só sucessos**,
> mentindo por omissão exatamente sobre o que alguém abre a auditoria para investigar. Nenhum dado sensível
> entra nos parâmetros: senha e identificador de sessão são filtrados antes da gravação.

---

### UC15 — Consultar e exportar relatórios

| | |
|---|---|
| **Ator principal** | Gestor, Analista; Administrador, no relatório de operações |
| **Objetivo** | Apresentar, de forma organizada, como a rede foi, quem está em risco, onde a verba da campanha foi e o que foi feito no sistema |
| **Pré-condições** | Usuário autenticado; base com ao menos um período importado |
| **Pós-condições** | Nenhuma alteração de estado — consulta |
| **Requisitos** | RF44, RF45, RF46, RF47, RF48 |

**Fluxo principal**

1. O usuário abre Relatórios e escolhe um deles: desempenho por período, parceiros em risco, campanha ou
   operações.
2. O sistema exibe o relatório do recorte padrão — o período mais recente, o último plano, os últimos trinta
   dias —, com os totais.
3. O usuário ajusta os filtros do relatório: período, categoria e segmento; risco mínimo; execução; datas,
   autor e tipo de ação.
4. O sistema refaz o relatório, e o recorte fica no endereço da página.
5. O usuário exporta em CSV, ou imprime e salva em PDF: a página impressa traz o título, o recorte aplicado, a
   data e quem gerou.

**Fluxos alternativos**

- **A1 — Sem previsão.** No relatório de risco, parceiro sem previsão aparece com o motivo, e não com zero
  (RN09). Sem modelo treinado, o relatório diz o que falta.
- **A2 — Sem plano.** Sem plano de campanha calculado, o relatório da campanha leva à tela da Campanha.
- **A3 — Estimativa.** Faturamento previsto, risco e ganho esperado aparecem marcados como estimativa, com a
  versão do modelo e até quando ela tem dados (RN09, RN10).

**Exceções**

- **E1 — Recorte sem dado.** O sistema diz que não há registro no recorte, em vez de exibir uma tabela vazia.
- **E2 — Perfil sem acesso.** O Administrador que abre um relatório de parceiros, ou o Gestor que abre o de
  operações, é recusado pelo servidor.

> **Os relatórios não calculam regra nova.** Eles leem o que os outros módulos gravam, pelas mesmas consultas
> do painel, da previsão e do plano: o total do relatório de desempenho é o do painel no mesmo período, o
> risco é o da previsão, e o custo é o do plano. O ticket médio continua derivado das parcelas (RN04).

---

### UC16 — Consultar a ajuda

| | |
|---|---|
| **Ator principal** | Todos os perfis |
| **Objetivo** | Entender os termos que o sistema usa e o que o próprio perfil pode fazer, sem treinamento |
| **Pré-condições** | Usuário autenticado |
| **Pós-condições** | Nenhuma alteração de estado — consulta |
| **Requisitos** | RF55; RNF20 |

**Fluxo principal**

1. O usuário abre a Ajuda, pelo cabeçalho, ou segue um dos caminhos que as telas oferecem — "O que é cada
   segmento?", ao lado dos segmentos, e "O que é estimativa?", ao lado de uma marca de estimativa.
2. O sistema mostra o que o perfil dele pode fazer, a partir das telas que o servidor lhe dá.
3. O sistema explica cada segmento, na ordem de precedência da RN01, com os limiares **em vigor** — o
   tamanho do Top, os períodos de tendência e os de recém-chegado —, que vêm da configuração, e não do texto
   da tela.
4. O sistema explica o que é estimativa: de onde vêm o faturamento previsto e a chance de queda (RN09), e
   como se chega ao ganho esperado de uma ação (RN10).

**Fluxos alternativos**

- **A1 — Parceiro.** A ajuda do perfil Parceiro fala só do portal dele: o que ele vê e de onde vêm os
  números. Os segmentos e os limiares da rede não aparecem, e a rota que os devolve lhe é negada (RF26).
- **A2 — Sem modelo treinado.** A explicação da previsão diz que ainda não há modelo em uso, em vez de
  descrever números que a base não tem.

---

## 5. Cobertura

Os **dezesseis** casos de uso estão especificados: ator, objetivo, pré e pós-condições, requisitos cobertos,
fluxo principal, fluxos alternativos e exceções.

| Requisito funcional | Caso de uso |
|---|---|
| RF01, RF02, RF07 | UC01 |
| RF03, RF04, RF05, RF52, RF54, RF56 | UC02 |
| RF06, RF08, RF49 | UC14 |
| RF09 a RF13 | UC03 |
| RF14, RF15, RF16, RF50 | UC04 |
| RF17 a RF20, RF23 a RF25 | UC05 |
| RF21 | UC05, UC06 (configuração da segmentação) |
| RF22 | UC06 |
| RF26 | UC13 |
| RF27, RF28 | UC07 |
| RF29 a RF31, RF35, RF53 | UC08 |
| RF32, RF33, RF34, RF51 | UC09 |
| RF36, RF37 | UC10 |
| RF38, RF39, RF40 | UC11 |
| RF41, RF42, RF43 | UC12 |
| RF44 a RF48 | UC15 |
| RF55 | UC16 |

Nenhum requisito funcional ficou órfão de caso de uso, e nenhum caso de uso existe sem requisito que o
justifique. A matriz completa — requisito, caso de uso, rota, tela e teste — está em
[11 — Rastreabilidade](11-rastreabilidade.md), e um teste a confere.
