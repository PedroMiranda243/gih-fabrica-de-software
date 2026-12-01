# 08 — Modelo de Dados

**Projeto:** Growth Intelligence Hub (GIH)
**Entrega:** Sprint 02 acadêmica — itens 3 (MER), 4 (modelo relacional) e 6 (banco criado)
**Versão:** 3.4 — 30/11/2026, o que `tentativa_login` guarda na troca da senha e o que o nome único do parceiro garante (3.3 — 28/11/2026, o motivo da redefinição de senha, o que cada índice atende, o nome do índice de trigrama e os campos que o sistema não usa; 3.2 — 16/11/2026, a versão final do banco conferida por teste: as cardinalidades, a entidade do lote de mensagens e a integridade; 3.1 — 01/10/2026, os índices da trilha de auditoria; 3.0 — 28/09/2026, o banco construído)

> **Como o esquema cresceu.** A versão 1.0 tinha 14 tabelas; a 2.0, da entrega da Sprint 02, **16**: a
> autenticação acrescentou `sessao_acesso` e `tentativa_login`. A construção trouxe mais quatro, cada uma
> com a história que a pediu: `configuracao_segmentacao` (H34), `treino_modelo` (H42),
> `execucao_benchmark` (H57) e `lote_mensagens` (H60). São **20**. A contagem vem de consulta ao banco, e
> não de memória — a evidência está na seção 6.

Este documento apresenta **dois modelos**, na ordem em que a modelagem acontece:

1. **Modelo conceitual (MER)** — entidades, atributos e relacionamentos, na linguagem do negócio
2. **Modelo relacional** — as tabelas, com tipos, chaves primárias, chaves estrangeiras e restrições

O primeiro responde *"o que o sistema precisa saber"*. O segundo, *"como isso vira tabela"*.

---

## 1. Modelo conceitual (MER)

<!-- diagrama: mer-conceitual -->
```mermaid
erDiagram
    USUARIO ||--o{ SESSAO_ACESSO : abre
    USUARIO |o--o{ AUDITORIA : gera
    USUARIO ||--o{ IMPORTACAO : realiza
    USUARIO |o--o{ EXECUCAO_OTIMIZADOR : dispara
    USUARIO |o--o{ MENSAGEM : decide
    USUARIO }o--o| PARCEIRO : representa
    USUARIO |o--o| CONFIGURACAO_SEGMENTACAO : ajusta
    USUARIO |o--o{ TREINO_MODELO : dispara
    USUARIO |o--o{ EXECUCAO_BENCHMARK : dispara
    USUARIO |o--o{ LOTE_MENSAGENS : pede

    CATEGORIA |o--o{ PARCEIRO : classifica

    PERIODO ||--o{ IMPORTACAO : cobre
    PERIODO ||--o{ METRICA : delimita
    PERIODO ||--o{ HISTORICO_SEGMENTO : delimita
    PERIODO ||--o{ PREVISAO : baseia
    PERIODO ||--o{ TREINO_MODELO : baseia
    PERIODO ||--o{ EXECUCAO_OTIMIZADOR : baseia

    IMPORTACAO ||--o{ METRICA : origina

    PARCEIRO ||--o{ METRICA : possui
    PARCEIRO ||--o{ HISTORICO_SEGMENTO : recebe
    PARCEIRO ||--o{ PREVISAO : recebe
    PARCEIRO ||--o{ ITEM_PLANO : e_alvo_de
    PARCEIRO ||--o{ MENSAGEM : recebe

    EXECUCAO_OTIMIZADOR ||--o| PLANO_CAMPANHA : produz
    PLANO_CAMPANHA ||--o{ ITEM_PLANO : compoe
    ACAO_COMERCIAL ||--o{ ITEM_PLANO : e_alocada_em
    ITEM_PLANO |o--o{ MENSAGEM : justifica
    LOTE_MENSAGENS |o--o{ MENSAGEM : gera
```

**`TENTATIVA_LOGIN` não aparece no diagrama porque não se relaciona com nada.** É deliberado: ela registra
tentativas de autenticação inclusive contra logins que não existem, e por isso **não** pode ter chave
estrangeira para `USUARIO`. Ligá-la quebraria justamente o caso que ela existe para cobrir — o ataque por
dicionário usa login desconhecido (RNF11).

**Impresso, o MER inteiro fica pequeno demais para ler.** No repositório, o GitHub o mostra em tamanho real;
no papel, cada parte da seção 2 abre com o recorte dela — o acesso, os parceiros e o desempenho, a campanha
e a comunicação —, e o treino e as previsões têm o seu na 2.4.

Os atributos de cada entidade estão na tabela abaixo, e não dentro das caixas do desenho: com vinte
entidades e mais de cem atributos, a figura ficaria ilegível impressa, que é critério de aceite da entrega.

### Entidades e atributos, na linguagem do negócio

| Entidade | O que representa | Atributos |
|---|---|---|
| **Usuario** | Quem acessa o sistema | login, nome, senha (armazenada só como hash), perfil, situação, data de cadastro |
| **SessaoAcesso** | Uma sessão autenticada em curso | identificador da sessão, início, expiração, revogação e motivo, origem, navegador |
| **TentativaLogin** | Uma tentativa de autenticação, bem ou malsucedida | login tentado, origem, resultado, momento |
| **Auditoria** | Uma ação sensível praticada no sistema | autor, ação, parâmetros, origem, momento |
| **Categoria** | Ramo de atuação do parceiro | nome, situação |
| **Parceiro** | Comércio da rede | nome, categoria, origem da categoria, status comercial, contato, situação |
| **Periodo** | Janela de tempo de um relatório | data inicial, data final |
| **Importacao** | Uma carga de relatório | período coberto, autor, origem, total gravado, total rejeitado, momento |
| **Metrica** | Desempenho de um parceiro em um período | faturamento, número de pedidos, projeção |
| **HistoricoSegmento** | Classificação de um parceiro em um período | segmento, momento do cálculo |
| **ConfiguracaoSegmentacao** | Os limiares de RN01, configuráveis (RF21) | tamanho do Top N, períodos de tendência, períodos para ser recém-chegado, quem alterou e quando |
| **Previsao** | Estimativa do modelo para um parceiro | faturamento previsto, probabilidade de queda, versão do modelo |
| **TreinoModelo** | Uma execução do treino do modelo preditivo (RF27) | autor, situação, período-base, volume de dados, métricas lado a lado com as referências, se entrou em uso, versão em uso depois dele, motivo, pesos |
| **AcaoComercial** | Tipo de ação que a campanha pode alocar | nome, custo unitário, efeito de crescimento, efeito de retenção (RN10), situação |
| **ExecucaoOtimizador** | Uma rodada do otimizador (UC08) | autor, situação, modo, parâmetros, período e versão das previsões usadas, semente, início e fim, viabilidade, restrição violada e motivo, ganho, custo, tempo, se foi parcial |
| **PlanoCampanha** | O plano resultante de uma execução viável | janela de aplicação |
| **ItemPlano** | Par (parceiro, ação) escolhido pelo otimizador | uplift esperado, custo |
| **ExecucaoBenchmark** | Uma medição do benchmark (UC09): o mesmo problema sintético em cada modo | autor, situação, parceiros, tipos de ação, repetições, semente, início e fim, andamento, as medidas cruas de cada modo, onde mediu, se outro cálculo disputou a máquina, motivo |
| **LoteMensagens** | Um pedido de geração de mensagens (UC10) | quem pediu, situação, o público como foi pedido, quem entra, quem falhou e por quê, o modelo de linguagem usado, início e fim, motivo |
| **Mensagem** | Comunicação gerada para um parceiro | o lote que a gerou, o item do plano que a justifica, o segmento e os fatos que o texto usou, quem a redigiu (o modelo de linguagem, ou o modelo fixo e por quê), texto gerado, texto final, estado, autor da decisão, motivo da rejeição, quando foi gerada e decidida |

### Quatro relacionamentos que carregam regra de negócio

- **Metrica é única por (Parceiro, Periodo).** Não é detalhe técnico: é o que impede uma reimportação de
  duplicar a série e corromper a segmentação por tendência.
- **ExecucaoOtimizador produz *zero ou um* PlanoCampanha.** RN07: ou o plano respeita todas as restrições,
  ou não existe plano. A execução inviável fica registrada com o motivo.
- **PlanoCampanha compõe *zero ou mais* ItemPlano**, e no máximo um por parceiro. Item sem plano não tem
  significado; plano sem item tem: é o plano viável em que nenhuma ação cabe no orçamento com ganho, e a tela
  diz isso (até a versão 3.1, este documento dizia "um ou mais", o que nada no banco garante).
- **Usuario representa *zero ou um* Parceiro.** Só o perfil `PARCEIRO` usa esse vínculo, e é ele que
  restringe aquele usuário a consultar o próprio desempenho (RF26).

---

## 2. Modelo relacional

Notação: **sublinhado** é chave primária, `*` marca chave estrangeira.

```
usuario(id, login, nome, senha_hash, perfil, ativo, parceiro_id*, criado_em)
sessao_acesso(id, token_hash, usuario_id*, criada_em, expira_em, revogada_em, motivo_revogacao,
              origem, agente)
tentativa_login(id, login, origem, sucesso, ocorrido_em)
auditoria(id, usuario_id*, acao, detalhes, origem, ocorrido_em)

categoria(id, nome, ativa)
parceiro(id, nome, nome_normalizado, categoria_id*, origem_categoria, status, contato, ativo,
         criado_em)

periodo(id, data_inicio, data_fim)
importacao(id, periodo_id*, usuario_id*, origem, total_gravado, total_rejeitado, enviado_em)
metrica(id, parceiro_id*, periodo_id*, importacao_id*, faturamento, pedidos, projecao)
historico_segmento(id, parceiro_id*, periodo_id*, segmento, calculado_em)
configuracao_segmentacao(id, top_n, periodos_tendencia, periodos_novato, atualizado_em,
                         atualizado_por_id*)

previsao(id, parceiro_id*, periodo_base_id*, faturamento_previsto, probabilidade_queda,
         modelo_versao, gerada_em)
treino_modelo(id, situacao, usuario_id*, periodo_base_id*, semente, iniciado_em, concluido_em,
              parceiros, periodos, amostras_treino, amostras_validacao, amostras_teste,
              mape_modelo, mape_ultimo, mape_media_movel, brier_modelo, brier_referencia,
              calibracao_modelo, calibracao_referencia, detalhes, promovido, versao_em_uso,
              motivo, pesos)
acao_comercial(id, nome, custo_unitario, efeito_crescimento, efeito_retencao, ativa)
execucao_otimizador(id, situacao, usuario_id*, modo, parametros, periodo_base_id*, modelo_versao,
                    semente, iniciada_em, concluida_em, viavel, restricao_violada, uplift_total,
                    custo_total, tempo_ms, parcial, motivo, detalhes)
plano_campanha(id, execucao_id*, aplicacao_inicio, aplicacao_fim)
item_plano(id, plano_id*, parceiro_id*, acao_id*, uplift_esperado, custo)
execucao_benchmark(id, situacao, usuario_id*, parceiros, acoes, repeticoes, semente, iniciada_em,
                   concluida_em, progresso, resultados, ambiente, disputada, motivo)

lote_mensagens(id, situacao, usuario_id*, publico, alvos, falhas, modelo, iniciado_em,
               concluido_em, motivo)
mensagem(id, parceiro_id*, item_plano_id*, lote_id*, segmento, fatos, redator, modelo,
         motivo_redator, texto_gerado, texto_final, estado, decidida_por_id*, motivo_rejeicao,
         gerada_em, decidida_em)
```

Toda tabela tem chave primária `id` inteira e sequencial. A escolha por chave substituta, e não por chave
natural composta, é o que mantém as chaves estrangeiras com uma coluna só — e o que permite corrigir um
nome de parceiro sem reescrever as métricas dele.

### 2.1 Acesso e auditoria

O recorte do acesso: o usuário, a sessão, a trilha, o parceiro que ele representa e os limiares que ajusta.

<!-- diagrama: mer-acesso -->
```mermaid
erDiagram
    USUARIO ||--o{ SESSAO_ACESSO : abre
    USUARIO |o--o{ AUDITORIA : gera
    USUARIO }o--o| PARCEIRO : representa
    USUARIO |o--o| CONFIGURACAO_SEGMENTACAO : ajusta
```

**usuario**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| login | varchar(60) | | **único** |
| nome | varchar(120) | | |
| senha_hash | varchar(255) | | somente hash Argon2id (RNF09) |
| perfil | enum | | ADMINISTRADOR, GESTOR, ANALISTA, PARCEIRO |
| ativo | boolean | | padrão verdadeiro |
| parceiro_id | integer | **FK** → parceiro | nulo, exceto no perfil PARCEIRO |
| criado_em | timestamptz | | padrão `now()` |

`CHECK (perfil = 'PARCEIRO') = (parceiro_id IS NOT NULL)` — ter vínculo e ser do perfil Parceiro são a
mesma condição, nos dois sentidos.

**sessao_acesso**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| token_hash | varchar(64) | | **único** — SHA-256 do identificador, nunca ele próprio |
| usuario_id | integer | **FK** → usuario | |
| criada_em | timestamptz | | padrão `now()` |
| expira_em | timestamptz | | |
| revogada_em | timestamptz | | nulo enquanto a sessão vale |
| motivo_revogacao | varchar(40) | | LOGOUT, NOVO_LOGIN, SENHA_ALTERADA, SENHA_REDEFINIDA, SENHA_ATUAL_INCORRETA, USUARIO_DESATIVADO |
| origem | varchar(45) | | cabe IPv6 |
| agente | varchar(255) | | |

**tentativa_login**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| login | varchar(60) | | **texto livre, não FK** — ver seção 1 |
| origem | varchar(45) | | o endereço, na entrada; `sessao:<id>`, quando a senha atual é conferida na troca da própria senha (#308) |
| sucesso | boolean | | |
| ocorrido_em | timestamptz | | padrão `now()` |

**auditoria**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| usuario_id | integer | **FK** → usuario | **nulo** quando o login tentado não existe |
| acao | varchar(60) | | |
| detalhes | jsonb | | nunca senha nem identificador de sessão |
| origem | varchar(45) | | |
| ocorrido_em | timestamptz | | padrão `now()` |

### 2.2 Parceiros

O recorte dos parceiros e dos dados de desempenho, que as seções 2.2 e 2.3 detalham:

<!-- diagrama: mer-desempenho -->
```mermaid
erDiagram
    USUARIO ||--o{ IMPORTACAO : realiza
    PERIODO ||--o{ IMPORTACAO : cobre
    IMPORTACAO ||--o{ METRICA : origina
    PERIODO ||--o{ METRICA : delimita
    PARCEIRO ||--o{ METRICA : possui
    PERIODO ||--o{ HISTORICO_SEGMENTO : delimita
    PARCEIRO ||--o{ HISTORICO_SEGMENTO : recebe
    CATEGORIA |o--o{ PARCEIRO : classifica
```

**categoria**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| nome | varchar(60) | | **único** |
| ativa | boolean | | padrão verdadeiro |

**parceiro**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| nome | varchar(160) | | **único**, indexado |
| nome_normalizado | varchar(160) | | sem acento e sem caixa; índice de trigrama (RF24) |
| categoria_id | integer | **FK** → categoria | nulo permitido |
| origem_categoria | enum | | INFERIDA, SUGERIDA_IA, MANUAL; o sistema nunca grava `SUGERIDA_IA`, e só `MANUAL` é categoria confirmada (RN05) |
| status | enum | | ATIVO, INATIVO, PROSPECCAO |
| contato | varchar(120) | | |
| ativo | boolean | | padrão verdadeiro |
| criado_em | timestamptz | | padrão `now()` |

`CHECK (categoria_id IS NULL) = (origem_categoria IS NULL)` — categoria sem origem seria uma classificação
sem procedência, e RN05 depende de saber se ela foi confirmada por alguém.

**`nome_normalizado` entrou na Sprint 6** (H37). `unaccent(lower(nome))` na consulta resolveria o acento e
impediria qualquer índice de servir, porque a função é aplicada linha a linha. A forma normalizada é coluna,
gravada pela aplicação a cada alteração do nome, e o índice GIN de trigrama é o único que faz
`LIKE '%termo%'` usar índice em qualquer posição do nome.

**O banco só impede a mesma grafia.** Quem confere se dois nomes com grafias diferentes são o mesmo é a API
(RN12), que também junta os espaços repetidos. A coluna `nome_normalizado` não os junta e aceita repetição.

### 2.3 Dados de desempenho

**periodo**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| data_inicio | date | | **único em conjunto** com data_fim |
| data_fim | date | | `CHECK data_fim >= data_inicio` |

**importacao**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| periodo_id | integer | **FK** → periodo | |
| usuario_id | integer | **FK** → usuario | autor da carga (RF13) |
| origem | enum | | TEXTO, CSV |
| total_gravado | integer | | padrão 0 |
| total_rejeitado | integer | | padrão 0 |
| enviado_em | timestamptz | | padrão `now()` |

**metrica** — a tabela central do sistema

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| parceiro_id | integer | **FK** → parceiro | **único em conjunto** com periodo_id |
| periodo_id | integer | **FK** → periodo | |
| importacao_id | integer | **FK** → importacao | de qual carga o registro veio |
| faturamento | numeric(12,2) | | `CHECK >= 0` |
| pedidos | integer | | `CHECK >= 0` |
| projecao | numeric(12,2) | | nulo permitido; só o gerador de dados sintéticos preenche, e o sistema não lê. A previsão fica em `previsao` |

**Não existe coluna `ticket_medio`.** Ele é faturamento dividido por pedidos, calculado na consulta (RN04).
Como coluna, divergiria das parcelas que o originam na primeira correção de dado.

**historico_segmento**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| parceiro_id | integer | **FK** → parceiro | **único em conjunto** com periodo_id |
| periodo_id | integer | **FK** → periodo | |
| segmento | enum | | TOP, EM_ASCENSAO, EM_RISCO, RECEM_CHEGADO, ESTAVEL, PROSPECCAO |
| calculado_em | timestamptz | | padrão `now()` |

**configuracao_segmentacao** — entrou na Sprint 7 (H34)

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | integer | **PK** | `CHECK id = 1` — uma linha só |
| top_n | integer | | `CHECK >= 1` |
| periodos_tendencia | integer | | `CHECK >= 1` |
| periodos_novato | integer | | `CHECK >= 1` |
| atualizado_em | timestamptz | | padrão `now()` |
| atualizado_por_id | integer | **FK** → usuario | nulo nos valores de fábrica |

**Uma linha só, garantida pelo banco.** Configuração global sem essa trava vira duas linhas na primeira
gravação concorrente, e a regra passa a depender de qual delas o `SELECT` devolver primeiro. A linha nasce
com a migração, com os valores de RN01: Top 15, 2 períodos de tendência, 3 períodos para ser recém-chegado.
Este último só entrou na RN01 em 02/10/2026, na H99 (issue #59).

### 2.4 Núcleo computacional

**previsao**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| parceiro_id | integer | **FK** → parceiro | **único em conjunto** com periodo_base_id e modelo_versao |
| periodo_base_id | integer | **FK** → periodo | |
| faturamento_previsto | numeric(12,2) | | |
| probabilidade_queda | double | | `CHECK entre 0 e 1` |
| modelo_versao | varchar(40) | | versionar é o que permite comparar modelos |
| gerada_em | timestamptz | | padrão `now()` |

**Previsão e treino se ligam pela versão, não por chave estrangeira.** `modelo_versao` é `rede-7` quando a
previsão saiu da rede treinada no treino 7, e `referencia-7` quando saiu das contas simples medidas nele —
o que vale enquanto nenhuma versão da rede superou as referências (UC07-A1, RN09). O nome carrega a origem,
e é o que a tela mostra ao lado da estimativa.

**treino_modelo** — entrou na Sprint 05 da disciplina (H42 a H45, ADR-010)

O recorte do modelo que o módulo de previsão usa — o MER inteiro, na seção 1, fica ilegível impresso na
largura de uma página:

<!-- diagrama: mer-previsao -->
```mermaid
erDiagram
    USUARIO |o--o{ TREINO_MODELO : dispara
    PERIODO ||--o{ TREINO_MODELO : "é a base de"
    PERIODO ||--o{ METRICA : delimita
    PARCEIRO ||--o{ METRICA : possui
    PERIODO ||--o{ PREVISAO : "é a base de"
    PARCEIRO ||--o{ PREVISAO : recebe
    TREINO_MODELO ||..o{ PREVISAO : "versão que as gerou"

    TREINO_MODELO {
        int id PK
        enum situacao "um só EM_ANDAMENTO"
        int usuario_id FK
        int periodo_base_id FK
        float mape_modelo
        float mape_media_movel
        float brier_modelo
        bool promovido
        string versao_em_uso
        bytea pesos
    }
    PREVISAO {
        int id PK
        int parceiro_id FK
        int periodo_base_id FK
        numeric faturamento_previsto
        float probabilidade_queda "entre 0 e 1"
        string modelo_versao "rede-N ou referencia-N"
    }
```

A ligação entre treino e previsão é **tracejada** porque não é chave estrangeira: vem da versão, pelo nome
(`rede-7` saiu do treino 7).

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| situacao | enum | | EM_ANDAMENTO, CONCLUIDO, FALHOU — **um só em andamento**, por índice único parcial |
| usuario_id | integer | **FK** → usuario | nulo quando o treino veio do terminal |
| periodo_base_id | integer | **FK** → periodo | o período mais recente com dado — de onde as previsões partem |
| semente | integer | | a do treino, para que ele possa ser refeito (RNF16) |
| iniciado_em, concluido_em | timestamptz | | a data do treino que o RF27 pede |
| parceiros, periodos, amostras_treino, amostras_validacao, amostras_teste | integer | | o volume de dados (RF27) |
| mape_modelo, mape_ultimo, mape_media_movel | double | | faturamento: a rede e as duas referências (H42, H46) |
| brier_modelo, brier_referencia, calibracao_modelo, calibracao_referencia | double | | risco: a rede e a taxa observada (H43) |
| detalhes | jsonb | | curva de calibração, épocas, temperatura, duração, taxas da referência |
| promovido | boolean | | a versão treinada entrou em uso (UC07-A1) |
| versao_em_uso | varchar(40) | | a que ficou valendo **depois** deste treino |
| motivo | text | | por que não entrou em uso, ou por que falhou |
| pesos | bytea | | a rede treinada, com a normalização — poucos KB (ADR-010) |

`CHECK` que exige versão em uso de todo treino concluído, e motivo de todo treino que falhou. **A versão em
uso não fica em configuração à parte**: é o que o último treino concluído registra. Duas fontes para a
mesma resposta acabariam discordando.

O recorte da campanha: a execução do otimizador, o plano, os itens, as ações e o benchmark.

<!-- diagrama: mer-campanha -->
```mermaid
erDiagram
    USUARIO |o--o{ EXECUCAO_OTIMIZADOR : dispara
    PERIODO ||--o{ EXECUCAO_OTIMIZADOR : baseia
    EXECUCAO_OTIMIZADOR ||--o| PLANO_CAMPANHA : produz
    PLANO_CAMPANHA ||--o{ ITEM_PLANO : compoe
    ACAO_COMERCIAL ||--o{ ITEM_PLANO : e_alocada_em
    PARCEIRO ||--o{ ITEM_PLANO : e_alvo_de
    USUARIO |o--o{ EXECUCAO_BENCHMARK : dispara
```

**acao_comercial** — os efeitos entraram na Sprint 9 interna (RN10, issue #117)

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| nome | varchar(80) | | **único** |
| custo_unitario | numeric(10,2) | | `CHECK > 0` — a violação de orçamento é medida em ações da mais barata (ADR-011) |
| efeito_crescimento | numeric(5,4) | | fração do faturamento previsto que a ação acrescenta; `CHECK entre 0 e 1` |
| efeito_retencao | numeric(5,4) | | fração que ela preserva quando o parceiro cairia; `CHECK entre 0 e 1` |
| ativa | boolean | | padrão verdadeiro; a inativa não entra na campanha |

Os efeitos são `numeric`, e não `double`: o ganho de cada ação é calculado em **centavos inteiros**, e
`float` mudaria o último centavo conforme o arredondamento binário.

**execucao_otimizador** — passou a registrar a busca em segundo plano na Sprint 9 interna (H49 a H52, ADR-011)

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| situacao | enum | | EM_ANDAMENTO, CONCLUIDA, FALHOU — **uma só em andamento**, por índice único parcial |
| usuario_id | integer | **FK** → usuario | nulo quando a execução veio do terminal |
| modo | enum | | SERIAL, CPU_PARALELO, GPU |
| parametros | jsonb | | as restrições da rodada: orçamento, máximo de ações, cotas, período de aplicação |
| periodo_base_id | integer | **FK** → periodo | o período das previsões que deram o ganho |
| modelo_versao | varchar(40) | | a versão das previsões — com a semente, o que torna o plano reproduzível |
| semente | integer | | |
| iniciada_em, concluida_em | timestamptz | | |
| viavel | boolean | | nulo enquanto roda |
| restricao_violada | varchar(120) | | o código da restrição que tornou a campanha inviável |
| uplift_total | numeric(12,2) | | nulo quando inviável |
| custo_total | numeric(12,2) | | nulo quando inviável |
| tempo_ms | integer | | base do benchmark (RF33, RF34); nulo enquanto roda |
| parcial | boolean | | o limite de tempo interrompeu a busca (UC08-E2) |
| motivo | text | | por que é inviável, ou por que falhou, em texto para a pessoa |
| detalhes | jsonb | | elegíveis e excluídos por motivo, cotas em contagem, folgas, ganho do guloso |

`CHECK (viavel AND restricao_violada IS NULL) OR (NOT viavel AND restricao_violada IS NOT NULL)` — é RN07
no banco: execução inviável **tem** que dizer o que violou. E mais dois, no molde do treino: execução
concluída tem resultado e tempo; execução que falhou tem motivo.

**plano_campanha**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| execucao_id | integer | **FK** → execucao_otimizador | **único** — um plano por execução |
| aplicacao_inicio | date | | |
| aplicacao_fim | date | | |

**item_plano**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| plano_id | integer | **FK** → plano_campanha | **único em conjunto** com parceiro_id |
| parceiro_id | integer | **FK** → parceiro | no máximo uma ação por parceiro |
| acao_id | integer | **FK** → acao_comercial | |
| uplift_esperado | numeric(12,2) | | |
| custo | numeric(10,2) | | |

**execucao_benchmark** — Sprint 11 interna (H57, UC09, RF33)

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| situacao | enum | | o mesmo `situacaoexecucao` do otimizador — **um só em andamento**, por índice único parcial |
| usuario_id | integer | **FK** → usuario | nulo quando o benchmark veio do terminal |
| parceiros | integer | | entre 100 e 10.000, a faixa do gerador (RF16) |
| acoes | integer | | entre 1 e 10 |
| repeticoes | integer | | entre 1 e 10 |
| semente | integer | | a da busca; a do problema sintético fica em `ambiente` |
| iniciada_em, concluida_em | timestamptz | | |
| progresso | jsonb | | enquanto roda: o passo, o total e o que está medindo |
| resultados | jsonb | | um item por modo — medido, com o tempo e o ganho de **cada repetição**; indisponível ou falho, com o motivo |
| ambiente | jsonb | | onde mediu: as threads do OpenMP, a GPU, o compilador |
| disputada | boolean | | uma otimização ou um treino rodou junto, e os tempos podem ter saído maiores |
| motivo | text | | por que falhou |

**As medidas cruas, e não só a média.** A média, o desvio e os ganhos se calculam delas, na leitura; e o
gráfico de escalabilidade junta execuções de tamanhos diferentes (UC09, passo 7). O problema medido é
sintético (`gih_nucleo.cenario`), e por isso a tabela não aponta para parceiro nem período: o benchmark
mede a máquina, e não a campanha.

### 2.5 Comunicação

O recorte da comunicação: o lote, a mensagem, quem a decide e o item do plano que a justifica.

<!-- diagrama: mer-comunicacao -->
```mermaid
erDiagram
    USUARIO |o--o{ LOTE_MENSAGENS : pede
    LOTE_MENSAGENS |o--o{ MENSAGEM : gera
    USUARIO |o--o{ MENSAGEM : decide
    PARCEIRO ||--o{ MENSAGEM : recebe
    ITEM_PLANO |o--o{ MENSAGEM : justifica
```

**lote_mensagens** — Sprint 12 interna (H60, UC10, RF36; ADR-013)

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| situacao | enum | | o mesmo `situacaoexecucao` do otimizador — **um só em andamento**, por índice único parcial |
| usuario_id | integer | **FK** → usuario | quem pediu; vazio quando o pedido não veio de uma pessoa |
| publico | jsonb | | o pedido, como a pessoa o fez: segmento e categoria, plano ou seleção; e a descrição |
| alvos | jsonb | | quem entra, **resolvido no pedido**: um por parceiro, com o item do plano quando há |
| falhas | jsonb | | quem falhou, com o motivo (UC10-A2) |
| modelo | varchar(60) | | o modelo de linguagem, se algum texto saiu dele |
| iniciado_em, concluido_em | timestamptz | | |
| motivo | text | | por que o lote inteiro parou; obrigatório quando falhou |

**O público fica gravado como foi resolvido.** O que a prévia mostrou é o que se gera, mesmo que um
parceiro mude de segmento no meio; e o parceiro que falha fica em `falhas`, e não some (UC10-A2). O lote
não aponta para o plano: os itens do plano estão em `alvos`, e cada mensagem aponta para o item dela.

**mensagem**

| Coluna | Tipo | Chave | Restrição |
|---|---|---|---|
| id | serial | **PK** | |
| parceiro_id | integer | **FK** → parceiro | |
| item_plano_id | integer | **FK** → item_plano | nulo: nem toda mensagem vem de um plano |
| lote_id | integer | **FK** → lote_mensagens | a geração que a criou (H60) |
| segmento | enum | | o do parceiro quando foi gerada: deu o tom, e a fila filtra por ele (H61) |
| fatos | jsonb | | o que o código calculou e entregou para a redação: os números que o texto pode ter (RN08) |
| redator | enum | | MODELO ou MODELO_FIXO (ADR-013) |
| modelo | varchar(60) | | o modelo de linguagem, quando foi ele |
| motivo_redator | text | | por que saiu do modelo fixo: o modelo fora do ar, ou o texto dele reprovado |
| texto_gerado | text | | o que foi redigido — pelo modelo ou pelo modelo fixo |
| texto_final | text | | o que o Gestor deixou; na aprovação, o texto que vale, editado ou não (RF40) |
| estado | enum | | PENDENTE, APROVADA, REJEITADA |
| decidida_por_id | integer | **FK** → usuario | |
| motivo_rejeicao | varchar(240) | | |
| gerada_em | timestamptz | | padrão `now()` |
| decidida_em | timestamptz | | |

`CHECK` que impede estado diferente de `PENDENTE` sem autor e data de decisão. É **RN06 no banco**: nenhuma
mensagem sai do estado pendente sem um humano registrado. Guardar `texto_gerado` e `texto_final` separados
é o que permite responder depois *"o que foi redigido, e o que de fato foi aprovado?"*. O sistema não envia
nada (ADR-013).

Outro `CHECK` exige que a mensagem diga quem a redigiu: a do modelo de linguagem diz qual modelo; a do
modelo fixo, por quê. Com `fatos`, isso responde à auditoria *"de onde veio cada número deste texto?"*.

---

## 3. Índices

Cada índice existe por causa de uma consulta concreta, não por precaução (RNF05).

| Índice | Tabela | Colunas | Serve a |
|---|---|---|---|
| `ix_parceiro_nome` | parceiro | nome | Casamento de nome na importação |
| `ix_parceiro_nome_normalizado_trgm` | parceiro | nome_normalizado (GIN, trigrama) | Busca sem acento em qualquer posição do nome (RF24) |
| `ix_metrica_periodo_faturamento` | metrica | periodo_id, faturamento | Ranking do período sem varrer a tabela (RF18) |
| `ix_segmento_periodo_segmento` | historico_segmento | periodo_id, segmento | A distribuição por segmento no painel e o filtro da lista de parceiros (RF20, RF23) |
| `ix_auditoria_ocorrido_em` | auditoria | ocorrido_em | Consulta da trilha por intervalo (RF08) |
| `ix_auditoria_acao` | auditoria | acao, ocorrido_em | Filtro da trilha por tipo de ação, na ordem da lista (RF08, H89) |
| `ix_auditoria_usuario` | auditoria | usuario_id, ocorrido_em | Filtro da trilha por quem fez (RF08, H89) |
| `ix_auditoria_alvo` | auditoria | `detalhes->>'alvo'` (expressão) | O histórico de um cadastro de parceiro, lido da trilha (RF50, H90) |
| `ix_sessao_acesso_usuario` | sessao_acesso | usuario_id | Derrubar as sessões de um usuário de uma vez |
| `ix_tentativa_origem_ocorrido` | tentativa_login | origem, ocorrido_em | Contagem de falhas na janela do bloqueio (RNF11) |
| `ix_mensagem_estado` | mensagem | estado | Fila de aprovação (RF37) |
| `ix_previsao_periodo_versao` | previsao | periodo_base_id, modelo_versao | As previsões de uma versão sobre um período, para a rede toda |
| `uq_treino_um_em_andamento` | treino_modelo | situacao, só onde é `EM_ANDAMENTO` (único, parcial) | Um treino por vez, travado pelo banco e não pela memória do processo (ADR-010) |
| `uq_execucao_uma_em_andamento` | execucao_otimizador | situacao, só onde é `EM_ANDAMENTO` (único, parcial) | Um otimizador por vez, pelo mesmo motivo (ADR-011) |
| `uq_benchmark_um_em_andamento` | execucao_benchmark | situacao, só onde é `EM_ANDAMENTO` (único, parcial) | Um benchmark por vez: dois dividiriam a máquina e mediriam a disputa (H57) |
| `uq_lote_mensagens_um_em_andamento` | lote_mensagens | situacao, só onde é `EM_ANDAMENTO` (único, parcial) | Uma geração de mensagens por vez (H60) |
| `ix_mensagem_lote` | mensagem | lote_id | As mensagens de um lote, que a tela consulta enquanto ele gera (UC10-A1) |

---

## 4. Tipos enumerados

Dez tipos `ENUM` do PostgreSQL, em vez de texto livre. O banco recusa valor fora da lista, o que é mais
forte que uma validação de aplicação que alguém pode esquecer de chamar.

| Tipo | Valores |
|---|---|
| `perfil` | ADMINISTRADOR, GESTOR, ANALISTA, PARCEIRO |
| `segmento` | TOP, EM_ASCENSAO, EM_RISCO, RECEM_CHEGADO, ESTAVEL, PROSPECCAO |
| `origemcategoria` | INFERIDA, SUGERIDA_IA, MANUAL |
| `statuscomercial` | ATIVO, INATIVO, PROSPECCAO |
| `origemimportacao` | TEXTO, CSV |
| `modoexecucao` | SERIAL, CPU_PARALELO, GPU |
| `estadomensagem` | PENDENTE, APROVADA, REJEITADA |
| `situacaotreino` | EM_ANDAMENTO, CONCLUIDO, FALHOU |
| `situacaoexecucao` | EM_ANDAMENTO, CONCLUIDA, FALHOU |
| `redatormensagem` | MODELO, MODELO_FIXO |

> **Armadilha registrada:** o `autogenerate` do Alembic **não** remove tipos ENUM no `downgrade` — só
> derruba as tabelas. Sem acrescentar `DROP TYPE` à mão, reverter e reaplicar falha com *type already
> exists*, e o erro só aparece na segunda execução. Toda migração que cria enum precisa derrubá-lo.

---

## 5. O que o banco garante sozinho

Vinte e uma restrições `CHECK` que impedem estado inválido independentemente do código da aplicação. É a diferença
entre uma regra que vale e uma regra que valeria se ninguém esquecesse de chamá-la.

| Restrição | Garante |
|---|---|
| `ck_usuario_parceiro_apenas_perfil_parceiro` | Vínculo com parceiro **se e somente se** o perfil for PARCEIRO |
| `ck_parceiro_categoria_com_origem` | Categoria sempre acompanhada da procedência (RN05) |
| `ck_periodo_ordem` | Data final nunca anterior à inicial |
| `ck_metrica_faturamento_nao_negativo` | Faturamento ≥ 0 |
| `ck_metrica_pedidos_nao_negativo` | Pedidos ≥ 0 |
| `ck_previsao_probabilidade` | Probabilidade entre 0 e 1 |
| `ck_acao_custo_positivo` | Custo de ação > 0 — a violação de orçamento é medida em ações da mais barata (ADR-011) |
| `ck_acao_efeitos_entre_0_e_1` | Os dois efeitos da ação são frações (RN10) |
| `ck_execucao_inviavel_tem_motivo` | Execução inviável **tem** motivo registrado (RN07) |
| `ck_execucao_concluida_tem_resultado` | Execução concluída **diz** se é viável, e quanto tempo levou |
| `ck_execucao_falha_tem_motivo` | Execução que falhou **diz** por quê |
| `ck_mensagem_decisao_tem_autor` | Mensagem decidida **tem** autor e data (RN06) |
| `ck_treino_concluido_tem_versao` | Treino concluído **diz** qual versão ficou em uso (UC07-A1) |
| `ck_treino_falho_tem_motivo` | Treino que falhou **diz** por quê |
| `ck_benchmark_parceiros`, `ck_benchmark_acoes`, `ck_benchmark_repeticoes` | O cenário do benchmark fica na faixa do gerador e da tela (UC09) |
| `ck_benchmark_concluido_tem_resultado` | Benchmark concluído **tem** as medidas |
| `ck_benchmark_falha_tem_motivo` | Benchmark que falhou **diz** por quê |
| `ck_lote_mensagens_falha_tem_motivo` | Geração de mensagens que parou **diz** por quê |
| `ck_mensagem_redator_explicado` | Mensagem diz quem a redigiu: o modelo, com o nome dele, ou o modelo fixo, com o motivo (ADR-013) |

### 5.1 Integridade e exclusão

**O que se apaga, e o que não se apaga.** Nenhuma chave estrangeira apaga em cascata: as 28 são `NO ACTION`,
o padrão do PostgreSQL, e o banco recusa apagar uma linha para a qual outra aponta. É de propósito — o
histórico de um período fechado, a trilha de auditoria e as decisões sobre as mensagens não se apagam por
efeito colateral:

- **Usuário não se apaga, desativa** (`ativo`). A trilha de auditoria e as decisões apontam para ele.
- **Sessão não se apaga, revoga** (`revogada_em`, com o motivo).
- **Parceiro com histórico não se apaga** — a API recusa, e o banco recusaria também; desativa (`ativo`). Só o
  parceiro sem nenhuma métrica, previsão ou mensagem pode ser excluído (UC04-A4).
- **Período e importação não se apagam pela API**: substituir um período troca o conteúdo e mantém o rastro.
- **O `TRUNCATE … CASCADE` existe só nas ferramentas de desenvolvimento** — o gerador de dados com `--limpar`,
  o `resetar_banco.py` e a limpeza da verificação de ponta a ponta —, nunca na aplicação. Ele leva os usuários
  junto, e por isso as três ferramentas recriam o administrador no fim (`CLAUDE.md`, seção 7).

**Onze chaves estrangeiras aceitam nulo, e cada uma tem o seu motivo.** O diagrama as desenha como "zero ou
um":

- a categoria do parceiro — melhor vazia que palpite gravado (RN05);
- o parceiro do usuário — só o perfil Parceiro tem;
- o item do plano da mensagem — a mensagem de um público por segmento ou escolhido à mão não vem de um plano;
- o lote da mensagem — a coluna entrou depois da tabela, e as mensagens de antes dela não têm lote;
- quem decidiu a mensagem — vazio até alguém decidir, e obrigatório depois (`ck_mensagem_decisao_tem_autor`);
- o autor de seis registros, quando não há uma pessoa na tela por trás: a auditoria de uma entrada recusada;
  o treino, a execução do otimizador, o benchmark e o lote de mensagens pedidos pelo terminal ou pelos scripts
  de medição; e a configuração dos limiares, que nasce com os valores de fábrica, sem autor.

**A busca do parceiro pelo nome** usa a extensão `pg_trgm` do PostgreSQL, criada pela migração do nome
normalizado: o índice de trigrama (`ix_parceiro_nome_normalizado_trgm`) responde à busca por trecho do nome
sem varrer a tabela (RF24, RNF05).

---

## 6. O banco criado — evidência

O esquema não está só desenhado: está aplicado e em uso. O ambiente sobe com um comando
(`docker compose up`), e o `entrypoint` aplica as migrações antes de servir a API.

**Migração aplicada:**

```
$ docker compose exec api alembic current
5b2e9d47a1c8 (head)
```

**Tabelas criadas** (`docker compose exec postgres psql -U gih -d gih -c "\dt"`):

```
 Schema |           Name           | Type  | Owner 
--------+--------------------------+-------+-------
 public | acao_comercial           | table | gih
 public | alembic_version          | table | gih
 public | auditoria                | table | gih
 public | categoria                | table | gih
 public | configuracao_segmentacao | table | gih
 public | execucao_benchmark       | table | gih
 public | execucao_otimizador      | table | gih
 public | historico_segmento       | table | gih
 public | importacao               | table | gih
 public | item_plano               | table | gih
 public | lote_mensagens           | table | gih
 public | mensagem                 | table | gih
 public | metrica                  | table | gih
 public | parceiro                 | table | gih
 public | periodo                  | table | gih
 public | plano_campanha           | table | gih
 public | previsao                 | table | gih
 public | sessao_acesso            | table | gih
 public | tentativa_login          | table | gih
 public | treino_modelo            | table | gih
 public | usuario                  | table | gih
(21 rows)
```

São as 20 tabelas de domínio mais `alembic_version`, que é da própria ferramenta de migração e registra
qual versão do esquema está aplicada.

**Contagem por consulta ao catálogo do PostgreSQL:**

| Objeto | Quantidade |
|---|---|
| Tabelas de domínio | 20 |
| Chaves primárias | 20 |
| Chaves estrangeiras | 28 |
| Restrições `UNIQUE` | 11 |
| Restrições `CHECK` declaradas | 25 |
| Índices | 48 |
| Tipos `ENUM` | 10 |

Medido em 01/10/2026, contra o banco no ar, sem a tabela do Alembic, e **conferido a cada Pull Request desde
16/11/2026** pelo `api/tests/test_modelo_de_dados.py` (seção 7): a versão final do banco é esta, sem nenhuma
migração desde 01/10. Desde a medição de 27/09 (20, 20, 28,
11, 25, 45 e 10) entraram só os três índices da trilha de auditoria (H89 e H90, Sprint 07 da disciplina):
nenhuma tabela, coluna ou restrição mudou. Entre a medição de 26/09 (18, 18, 25, 11, 18, 40 e 9) e a de
27/09 tinham entrado o benchmark (H57: +1 tabela, +1 chave estrangeira, +5 `CHECK`, +2 índices) e o
lote de mensagens (H60: +1 tabela, +2 chaves estrangeiras, +2 `CHECK`, +3 índices, +1 enum). A contagem
de `CHECK` do catálogo inclui as quatro da configuração da segmentação, que a seção 5 não repete.
**Na Sprint 02 eram 16, 16, 21, 11, 9, 34 e 7**, e a diferença até 26/09 é
de quatro migrações: o nome normalizado do parceiro com o índice de trigrama (Sprint 6, +1 índice), a
configuração da segmentação (Sprint 7, +1 tabela, +1 chave estrangeira, +4 `CHECK`, +1 índice), o treino
do modelo (Sprint 05 da disciplina, +1 tabela, +2 chaves estrangeiras, +2 `CHECK`, +3 índices contando o da
chave primária, +1 enum) e a campanha (Sprint 9 interna: +1 chave estrangeira, o período-base da execução;
+3 `CHECK`, contando o custo positivo que substituiu o não negativo; +1 índice; +1 enum). Os índices únicos
parciais do treino e da execução não aparecem entre as restrições `UNIQUE`: são índices, e não restrições —
o PostgreSQL só aceita condição (`WHERE`) em índice.

**O esquema é gerado por migração versionada, não por script solto.** Isso é o que permite qualquer
integrante chegar ao mesmo estado a partir de um clone limpo, e é o que torna a evolução do banco
auditável no histórico do repositório.

---

## 7. Verificação

O ciclo de reverter e reaplicar foi testado **duas vezes**, e não uma: a falha de ENUM da seção 4 só
aparece na segunda execução. A migração do treino do modelo, que cria o enum `situacaotreino`, passou pelo
mesmo ciclo em 24/09/2026, num banco descartável.

A da campanha, que cria o enum `situacaoexecucao`, passou em 26/09/2026 — e com uma execução do otimizador
gravada antes de cada reversão, **sem autor e falha**, que o esquema anterior não representa. O downgrade
apaga essas execuções antes de exigir de novo autor, resultado e tempo; sem isso, o `resetar_banco.py`, que
reverte tudo até a base, quebraria no primeiro banco que tivesse uma otimização interrompida.

A do lote de mensagens, que cria o enum `redatormensagem`, passou pelo ciclo duas vezes em 27/09/2026, no
banco de teste.

```bash
alembic upgrade head     # aplica
alembic downgrade base   # reverte tudo
alembic upgrade head     # reaplica — é aqui que o erro apareceria
```

Além disso, a suíte de testes da API cria um banco `gih_teste` separado e aplica **as mesmas migrações**
nele, em vez de montar o esquema com `create_all`. Custa alguns segundos a mais por execução.

**E este documento é conferido contra esse banco, a cada Pull Request** (`api/tests/test_modelo_de_dados.py`,
desde a versão 3.2):

- **as migrações criam o que os modelos descrevem** — o `compare_metadata` do Alembic, contra o banco migrado,
  sem nenhuma diferença de tabela, coluna, tipo, nulo, índice ou chave. Antes, a suíte só pegava a divergência
  nas colunas que algum teste tocava;
- **toda tabela e toda coluna do modelo relacional (seção 2) existem no banco**, e o banco não tem nenhuma a
  mais; as colunas marcadas com `*` são exatamente as chaves estrangeiras;
- **toda tabela tem a sua entidade** na tabela de entidades e no MER (a tentativa de login, que não se liga a
  nada, fica fora do desenho de propósito);
- **a cardinalidade de cada diagrama é a da chave**: "zero ou um" onde a chave aceita nulo, "exatamente um"
  onde é obrigatória, e nenhum "um ou mais", que o banco não garante;
- **as contagens da seção 6** são as do catálogo do PostgreSQL.

Foi esse teste que achou os erros que a versão 3.1 tinha: a entidade do lote de mensagens fora da tabela de
entidades, e oito ligações em cinco diagramas com a cardinalidade errada.

---

## 8. Onde está a implementação

| Preciso de… | Está em |
|---|---|
| As entidades em código | [`api/app/modelos.py`](../api/app/modelos.py) |
| A migração que cria o esquema | [`api/migrations/versions/`](../api/migrations/versions/) |
| Diagrama de classes, incluindo serviços e núcleo | [`10-diagrama-de-classes.md`](10-diagrama-de-classes.md) |
| Decisões de arquitetura (ADR-001 a ADR-015) | [`07-arquitetura-preliminar.md`](07-arquitetura-preliminar.md) |
| Massa de demonstração sintética | [`scripts/gerar_dados_sinteticos.py`](../scripts/gerar_dados_sinteticos.py) |
