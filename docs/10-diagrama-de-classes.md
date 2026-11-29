# 10 — Diagrama de Classes

**Projeto:** Growth Intelligence Hub (GIH)
**Entrega:** Sprint 02 acadêmica — arquitetura e modelagem
**Versão:** 2.2 — 28/11/2026, o plano com zero ou mais itens, quem registra as tentativas de entrada, as quatro versões do núcleo e o que está implementado (2.1 — 26/10/2026, os serviços e as rotas dos relatórios, da auditoria e da ajuda, e as tabelas contadas; 2.0 — 28/09/2026, o sistema construído; 1.0 — 16/09/2026, a entrega da Sprint 02)

> **Por que nove diagramas e não um.** O sistema tem três camadas com naturezas diferentes: entidades de
> domínio (dados), serviços (regra de negócio) e núcleo computacional (C++/CUDA). Espremer as três num
> desenho só produziria uma figura de oitenta caixas, ilegível impressa — que é exatamente o critério de
> aceite da entrega. Cada diagrama abaixo se lê sozinho, e o **primeiro** mostra como eles se ligam.

---

## 1. Visão de integração

Onde cada camada vive e o que atravessa a fronteira entre elas. É esta figura que responde ao item 1 da
entrega — *"a arquitetura deverá contemplar a integração entre o software e o componente computacional
avançado"*.

<!-- diagrama: classes-integracao -->
```mermaid
classDiagram
    direction TB

    class Interface {
        <<React + Vite>>
        +exibir()
        +coletar()
    }

    class API {
        <<Python + FastAPI>>
        +autorizar()
        +aplicarRegras()
        +persistir()
        +orquestrar()
    }

    class Dominio {
        <<SQLAlchemy>>
        +20 entidades
    }

    class Nucleo {
        <<C++17 + OpenMP + CUDA>>
        +otimizar()
    }

    class Modelo {
        <<PyTorch · gih_modelo>>
        +treinar()
        +prever()
    }

    class Assistente {
        <<LLM local via Ollama>>
        +redigir()
    }

    Interface --> API : REST /api
    API --> Dominio : lê e grava
    API --> Nucleo : cenário e restrições
    API --> Modelo : série histórica
    API --> Assistente : fatos já calculados
    Nucleo --> API : plano e tempo de execução
    Modelo --> API : faturamento previsto e risco
    Assistente --> API : texto
```

Três fronteiras que não se atravessam, e o motivo de cada uma:

- **A interface não conhece regra de negócio.** Ela exibe e coleta; a API decide. Um `if` sobre valor de
  negócio no React está no lugar errado.
- **O núcleo não conhece autenticação nem banco.** Recebe um cenário e devolve um plano. Isso é o que
  permite compilá-lo e medi-lo fora da aplicação — foi assim que o spike da GPU rodou oito semanas antes
  do resto existir.
- **O assistente não calcula número.** Recebe fatos já apurados e redige texto em volta deles (RN08). Se
  ele somasse, o número deixaria de ser reproduzível, e a reprodutibilidade é critério de avaliação.

---

## 2. Domínio — acesso, sessões e auditoria

Quem entra, por quanto tempo, e o rastro que fica.

<!-- diagrama: classes-dominio-acesso -->
```mermaid
classDiagram
    direction LR

    class Usuario {
        +int id
        +str login
        +str nome
        +str senha_hash
        +Perfil perfil
        +bool ativo
        +int parceiro_id
        +datetime criado_em
    }

    class SessaoAcesso {
        +int id
        +str token_hash
        +int usuario_id
        +datetime criada_em
        +datetime expira_em
        +datetime revogada_em
        +str motivo_revogacao
        +str origem
        +str agente
    }

    class TentativaLogin {
        +int id
        +str login
        +str origem
        +bool sucesso
        +datetime ocorrido_em
    }

    class Auditoria {
        +int id
        +int usuario_id
        +str acao
        +dict detalhes
        +str origem
        +datetime ocorrido_em
    }

    Usuario "1" --> "0..*" SessaoAcesso : abre
    Usuario "1" --> "0..*" Auditoria : registra
```

**`SessaoAcesso` guarda o hash do identificador, nunca ele próprio.** Quem conseguir ler esta tabela não
consegue se passar por ninguém. E a sessão é **revogada**, não apagada: "esta sessão caiu por troca de
senha" é informação de investigação, e some se a linha for removida.

**`TentativaLogin` não se liga a `Usuario`, e isso é deliberado.** O login é texto livre, não chave
estrangeira: tentativa contra usuário inexistente também precisa ser contada, senão a defesa contra força
bruta só protege quem já existe — e é justamente o login desconhecido que o ataque por dicionário usa
(RNF11).

**`Auditoria.usuario_id` é opcional** pelo mesmo motivo: a tentativa de login com usuário inexistente
precisa ser registrada, e nesse caso não há usuário para apontar.

---

## 3. Domínio — parceiros e dados de desempenho

O núcleo informacional do produto: quem são os parceiros, o que faturaram em cada período, e como foram
classificados.

<!-- diagrama: classes-dominio-desempenho -->
```mermaid
classDiagram
    direction TB

    class Usuario {
        +int id
    }

    class Categoria {
        +int id
        +str nome
        +bool ativa
    }

    class Parceiro {
        +int id
        +str nome
        +str nome_normalizado
        +int categoria_id
        +OrigemCategoria origem_categoria
        +StatusComercial status
        +str contato
        +bool ativo
        +datetime criado_em
    }

    class Periodo {
        +int id
        +date data_inicio
        +date data_fim
    }

    class Importacao {
        +int id
        +int periodo_id
        +int usuario_id
        +OrigemImportacao origem
        +int total_gravado
        +int total_rejeitado
        +datetime enviado_em
    }

    class Metrica {
        +int id
        +int parceiro_id
        +int periodo_id
        +int importacao_id
        +Decimal faturamento
        +int pedidos
        +Decimal projecao
    }

    class HistoricoSegmento {
        +int id
        +int parceiro_id
        +int periodo_id
        +Segmento segmento
        +datetime calculado_em
    }

    class ConfiguracaoSegmentacao {
        +int id = 1
        +int top_n
        +int periodos_tendencia
        +int periodos_novato
        +datetime atualizado_em
        +int atualizado_por_id
    }

    Usuario "1" --> "0..*" Importacao : realiza
    Categoria "0..1" --> "0..*" Parceiro : classifica
    Periodo "1" --> "0..*" Importacao : cobre
    Importacao "1" --> "0..*" Metrica : origina
    Parceiro "1" --> "0..*" Metrica : tem
    Parceiro "1" --> "0..*" HistoricoSegmento : recebe
    Periodo "1" --> "0..*" HistoricoSegmento : delimita
    Usuario "0..1" --> "0..1" ConfiguracaoSegmentacao : ajusta
    ConfiguracaoSegmentacao ..> HistoricoSegmento : limiares de
```

*`Usuario` aparece reduzido ao identificador: o detalhe dele está no diagrama anterior.*

**Há um vínculo a mais, omitido do desenho para não cruzá-lo de ponta a ponta:** `Usuario.parceiro_id`
aponta para `Parceiro`, e **só o perfil `PARCEIRO` o usa** — é o que restringe aquele usuário a consultar
o próprio desempenho (RF26). O banco cobra isso por `CHECK`: ter vínculo e ser do perfil Parceiro são a
mesma condição.

**`Metrica` não tem `ticket_medio`.** Ele é faturamento dividido por pedidos, calculado na consulta
(RN04). Como atributo, divergiria das parcelas que o originam na primeira correção de dado.

**`Metrica` é única por (parceiro, período).** É essa restrição que impede uma reimportação de duplicar a
série e corromper a segmentação por tendência.

**`Periodo` é obrigatório e não tem valor padrão.** O relatório de origem não carrega datas; sem o período
informado, as métricas ficam órfãs na linha do tempo e a segmentação classifica errado **sem emitir erro**
(RN03). Já aconteceu num projeto anterior do mesmo domínio.

**`ConfiguracaoSegmentacao` entrou na Sprint 7** (H34, RF21): os três limiares de RN01 saíram do código e
passaram a mudar sem alteração de código. **Uma instância só** — o banco cobra `id = 1` —, e a seta
tracejada até `HistoricoSegmento` é dependência, não associação: os limiares decidem o segmento que é
gravado, mas nenhum histórico aponta para a configuração que o produziu.

**`Parceiro.nome_normalizado` entrou na Sprint 6** (H37): o nome sem acento e sem caixa, gravado pela
aplicação, que é o que permite a busca sem acento usar índice.

**`HistoricoSegmento` guarda o segmento já resolvido pela precedência de RN01.** Por isso a mobilidade do
Top N **não** pode ser derivada dele: um parceiro entre os N maiores mas em queda fica gravado como
`EM_RISCO`, e lê-lo daqui faria o painel anunciar que ele saiu do Top N enquanto continua lá (RN02).

---


## 4. Domínio — núcleo computacional e comunicação

<!-- diagrama: classes-dominio-nucleo -->
```mermaid
classDiagram
    direction TB

    class Previsao {
        +int id
        +int parceiro_id
        +int periodo_base_id
        +Decimal faturamento_previsto
        +float probabilidade_queda
        +str modelo_versao
        +datetime gerada_em
    }

    class TreinoModelo {
        +int id
        +SituacaoTreino situacao
        +int usuario_id
        +int periodo_base_id
        +int semente
        +int parceiros
        +int periodos
        +float mape_modelo
        +float mape_media_movel
        +float brier_modelo
        +bool promovido
        +str versao_em_uso
        +str motivo
        +bytes pesos
        +versao() str
    }

    class AcaoComercial {
        +int id
        +str nome
        +Decimal custo_unitario
        +Decimal efeito_crescimento
        +Decimal efeito_retencao
        +bool ativa
    }

    class ExecucaoOtimizador {
        +int id
        +SituacaoExecucao situacao
        +int usuario_id
        +ModoExecucao modo
        +dict parametros
        +int periodo_base_id
        +str modelo_versao
        +int semente
        +bool viavel
        +str restricao_violada
        +Decimal uplift_total
        +Decimal custo_total
        +int tempo_ms
        +bool parcial
        +str motivo
    }

    class PlanoCampanha {
        +int id
        +int execucao_id
        +date aplicacao_inicio
        +date aplicacao_fim
    }

    class ItemPlano {
        +int id
        +int plano_id
        +int parceiro_id
        +int acao_id
        +Decimal uplift_esperado
        +Decimal custo
    }

    class LoteMensagens {
        +int id
        +SituacaoExecucao situacao
        +int usuario_id
        +dict publico
        +list alvos
        +list falhas
        +str modelo
    }

    class Mensagem {
        +int id
        +int parceiro_id
        +int item_plano_id
        +int lote_id
        +Segmento segmento
        +list fatos
        +RedatorMensagem redator
        +str texto_gerado
        +str texto_final
        +EstadoMensagem estado
        +int decidida_por_id
        +str motivo_rejeicao
        +datetime gerada_em
        +datetime decidida_em
    }

    ExecucaoOtimizador "1" --> "0..1" PlanoCampanha : produz
    PlanoCampanha "1" *-- "0..*" ItemPlano : compõe
    AcaoComercial "1" --> "0..*" ItemPlano : é alocada em
    ItemPlano "0..1" --> "0..*" Mensagem : justifica
    LoteMensagens "0..1" --> "0..*" Mensagem : gera
    TreinoModelo "1" ..> "0..*" Previsao : versão que as gerou
```

**`ExecucaoOtimizador` existe mesmo quando não há plano.** A cardinalidade `0..1` é RN07: ou o plano
respeita **todas** as restrições, ou não existe plano. A execução inviável fica registrada com
`restricao_violada` preenchido, porque explicar por que não deu é mais útil que sumir com a tentativa. Ela
guarda também a versão do modelo, o período das previsões e a semente: com os três e os mesmos parâmetros,
sai o mesmo plano (ADR-011).

**`AcaoComercial` tem os dois efeitos da RN10.** O ganho de aplicá-la a um parceiro é o que ela acrescenta
ao faturamento previsto mais a parte da perda que evita quando ele cairia — por isso uma ação de retenção
vale mais para quem está em risco.

**`PlanoCampanha` compõe `ItemPlano` (losango cheio).** Item sem plano não tem significado. A composição é do
modelo, e não uma exclusão automática: nenhuma chave apaga em cascata, e a aplicação não apaga planos
([`docs/08`](08-modelo-de-dados.md), seção 5.1). Um plano também pode não ter itens: é o plano
viável em que nenhuma ação cabe no orçamento com ganho.

**`TreinoModelo` liga-se à `Previsao` pela versão, e não por chave (seta tracejada).** `rede-7` é a rede
do treino 7; `referencia-7`, as contas simples medidas nele, que valem enquanto nenhuma rede superou as
referências (UC07-A1). O treino guarda a métrica da rede ao lado da de cada referência — o atributo listado
é uma amostra; o modelo de dados tem todas.

**`Mensagem` separa `texto_gerado` de `texto_final`.** Se o Gestor editar antes de aprovar, o original
permanece — é o que permite responder depois *"o que foi redigido, e o que de fato foi aprovado?"*, e
medir se o modelo está acertando o tom. Ela guarda também os `fatos` que o código entregou para a redação e
quem a redigiu — o modelo de linguagem ou o modelo fixo, com o motivo (ADR-013).

**`LoteMensagens` grava o público resolvido.** Quem entra fica em `alvos` no momento do pedido: o que a
prévia mostrou é o que se gera. Quem falha fica em `falhas`, com o motivo, e não some (UC10-A2).

---

## 5. Camada de serviços — acesso e segurança

O domínio das seções 2 a 4 é **anêmico de propósito**: as entidades carregam dados e restrições, e a regra
de negócio vive nos serviços. A razão é testabilidade — a regra fica exercitável sem instanciar entidade,
e o interpretador do relatório, por exemplo, é função pura de texto para resultado.

Todos os módulos estão marcados **implementado**: existem em `api/app/` e estão cobertos por teste. A
`RotaDeEntrada` (`rotas/autenticacao.py`) entra no desenho porque é ela que junta os serviços no login.

<!-- diagrama: servicos-acesso -->
```mermaid
classDiagram
    direction TB

    class Dependencias {
        <<implementado>>
        +banco() Session
        +sessao_atual() SessaoAcesso
        +usuario_atual() Usuario
        +exigir(perfis) Callable
    }

    class Sessoes {
        <<implementado>>
        +criar(usuario, origem, agente) tuple
        +validar(token) SessaoAcesso
        +revogar(sessao, motivo)
        +revogar_do_usuario(id, motivo) int
    }

    class Seguranca {
        <<implementado>>
        +gerar_hash(senha) str
        +conferir_senha(senha, hash) bool
        +gastar_tempo_de_conferencia()
        +gerar_token() str
        +hash_token(token) str
        +validar_forca(senha, login)
    }

    class Bloqueio {
        <<implementado>>
        +registrar_tentativa(login, origem, sucesso)
        +esta_bloqueada(origem) bool
    }

    class Auditoria {
        <<implementado>>
        +registrar(acao, usuario_id, detalhes, origem)
        +origem_de(request) str
    }

    class RotaDeEntrada {
        <<rota>>
        +entrar(credenciais) SessaoResposta
    }

    Dependencias --> Sessoes : valida a sessão
    Dependencias --> Auditoria : registra acesso negado
    Sessoes --> Seguranca : gera e confere o token
    RotaDeEntrada --> Bloqueio : consulta e grava a tentativa
    RotaDeEntrada --> Seguranca : confere a senha
    RotaDeEntrada --> Sessoes : cria a sessão
    RotaDeEntrada --> Auditoria : registra a entrada, a recusa e o bloqueio
```

Duas decisões desta camada que valem registro:

- **A autorização é dependência declarada na rota, não `if` no corpo da função.** Esquecer um `if` é
  silencioso; esquecer a dependência reprova o teste que percorre cada endpoint contra cada perfil
  (RNF14).
- **`Auditoria` e `Bloqueio` gravam em transação própria.** Se participassem da transação da requisição,
  o `rollback` de uma falha de login levaria junto o registro da falha — a trilha teria só sucessos, e o
  contador de força bruta apagaria as próprias evidências antes de chegar às cinco tentativas (ADR-008).

---

## 6. Camada de serviços — ingestão, análise e comunicação

<!-- diagrama: servicos-negocio -->
```mermaid
classDiagram
    direction TB

    class ServicoImportacao {
        <<implementado>>
        +analisar(texto, inicio, fim) Analise
        +gravar(texto, inicio, fim, autor) Importacao
    }

    class LeitorRelatorio {
        <<implementado>>
        +interpretar(texto) Leitura
        +detectar_separador(cabecalho) str
        +mapear_colunas(cabecalho) dict
        +ler_decimal(bruto) Decimal
        +ler_inteiro(bruto) int
    }

    class Segmentador {
        <<implementado>>
        +classificar(status, periodos, faturamentos, posicao) Segmento
        +criterio_em_risco(faturamentos, limiares) bool
        +reprocessar(periodo) Counter
        +reprocessar_tudo() int
    }

    class Ranking {
        <<implementado>>
        +posicoes(periodo) Select
    }

    class ServicoPrevisao {
        <<implementado>>
        +historico() Historico
        +iniciar(usuario) TreinoModelo
        +executar(treino)
        +previsao_do_parceiro(parceiro) PrevisaoLida
    }

    class ServicoOtimizacao {
        <<implementado>>
        +elegiveis(periodo, versao) list
        +excluidos(periodo, versao) dict
        +montar(execucao) Montagem
        +iniciar(parametros, usuario) ExecucaoOtimizador
        +executar(execucao)
    }

    ServicoImportacao --> LeitorRelatorio : interpreta o texto
    ServicoImportacao --> Segmentador : dispara o recálculo
    Segmentador --> Ranking : usa a ordenação
    ServicoPrevisao --> Segmentador : rotula o risco pelo mesmo critério (RN09)
    ServicoOtimizacao --> Ranking : cauda longa pelo ranking (RN11)
    ServicoOtimizacao --> ServicoPrevisao : previsões da versão em uso (RN10)
```

**`LeitorRelatorio` não toca no banco.** É função pura de texto para resultado, e é isso que permite a
prévia da importação usar exatamente o mesmo código da gravação — sem risco de a prévia mostrar uma coisa
e a gravação fazer outra.

**`ServicoPrevisao` rotula o treino com o critério do `Segmentador`.** A queda que o modelo aprende a
prever é entrar em Em Risco no período seguinte (RN09), e o rótulo sai de `criterio_em_risco` — a mesma
função que classifica o segmento. O modelo em si mora fora da API, no pacote `gih_modelo` (ADR-010): recebe
séries e devolve números, e quem decide se uma versão entra em uso é este serviço.

**`ServicoOtimizacao` traduz a campanha para o núcleo, e o núcleo não sabe o que é campanha.** Aqui ficam
a regra de negócio e o texto: o ganho da RN10 em centavos, quem é elegível, as cotas em contagem, a cauda
longa pelo ranking (a leitura da RN02) e a recusa com o nome da categoria e o valor em reais. O pacote
`gih_nucleo` recebe inteiros e devolve o plano (ADR-011).

### A comunicação e o assistente

Os serviços que falam com o modelo de linguagem, e a aprovação das mensagens. O `Ranking` e o
`ServicoPrevisao` entram só com o nome: estão no diagrama anterior.

<!-- diagrama: servicos-comunicacao -->
```mermaid
classDiagram
    direction LR

    class ServicoMensagens {
        <<implementado>>
        +resolver(publico) Previa
        +fatos_do_parceiro(...) list
        +redigir(redator, segmento, fatos) Redacao
        +iniciar(publico, usuario) LoteMensagens
        +executar(lote)
        +refazer(lote) LoteMensagens
    }

    class Assistente {
        <<implementado>>
        +instrucao(categorias, periodos) str
        +abstencao_pelo_codigo(pergunta) str
        +perguntar(pergunta, redator) Resultado
        +resolver(extracao) Contexto
        +responder(contexto) Resposta
        +redigir(redator, pergunta, resposta) Redacao
        +fonte(resposta) FonteResposta
    }

    class Redator {
        <<implementado>>
        +estado() Estado
        +redigir(sistema, pedido) str
        +extrair(sistema, pergunta, esquema) BaseModel
    }

    class GuardaNumerica {
        <<implementado>>
        +numeros(texto) list
        +numeros_sem_origem(texto, fatos) list
        +sentido_trocado(texto, fatos) list
    }

    class ServicoAprovacao {
        <<implementado>>
        +aprovar(mensagem, gestor) Mensagem
        +editar(mensagem, texto) Mensagem
        +rejeitar(mensagem, gestor, motivo) Mensagem
        +aprovar_em_lote(ids, gestor) ResultadoEmLote
    }

    class Ranking

    class ServicoPrevisao

    ServicoMensagens --> Ranking : desempenho do período, pela consulta da lista
    ServicoMensagens --> Redator : redige com os fatos
    ServicoMensagens --> GuardaNumerica : confere o texto (RN08)
    Assistente --> Ranking : posições, pelas funções do painel
    Assistente --> ServicoPrevisao : a previsão do parceiro
    Assistente --> Redator : lê a pergunta e redige a resposta
    Assistente --> GuardaNumerica : confere o texto (RN08, H67)
```

**O `Assistente` responde com as funções das telas, e o modelo só lê a pergunta** (ADR-013, H65). O
`Redator` devolve o tipo da pergunta, de um catálogo fechado, e os campos dela; a resolução confere os campos
contra a base — o parceiro pela busca da lista de parceiros —, e cada tipo responde com a função que a tela
usa: o ranking, a mobilidade, os indicadores e a previsão. Cada resposta traz os fatos que a sustentam e a fonte, que o
código monta e o modelo não vê (H66). O modelo reescreve a resposta em prosa, e a `GuardaNumerica` confere o
texto dele: número fora dos fatos ou variação no sentido contrário, e fica a resposta do código (H67). A
pergunta que pede conta, causa ou dado que o relatório não traz recebe a abstenção antes de chegar ao modelo
(H68). Se o modelo somasse, contasse ou comparasse, o número deixaria de ser reproduzível (RN08).

**O `Redator` não sabe o que é parceiro, e a `GuardaNumerica` não sabe o que é modelo** (ADR-013). O
`Redator` fala com o Ollama: devolve texto para um pedido, ou os campos de uma pergunta num esquema, e diz
por que está fora do ar quando está. A `GuardaNumerica` recebe o texto pronto e os fatos, e aponta os números
do texto que os fatos não sustentam. Quem monta os fatos, e quem troca o texto reprovado pelo modelo fixo, é
o serviço que usa os dois.

**`ServicoMensagens` monta os fatos, e o segmento fica de fora deles.** O desempenho do parceiro sai da
mesma consulta da lista de parceiros (`app/desempenho.py`), para a mensagem não dizer um número que a tela
não mostra. O segmento escolhe o tom e não entra no texto: a classificação é da rede, e não do parceiro
(RF26). O texto do modelo passa pela guarda numérica e por uma lista de termos internos; reprovado, ou com o
modelo fora do ar, sai o modelo fixo da equipe.

---


## 7. Núcleo computacional — as estruturas

A parte avaliada pela disciplina de **Tópicos Avançados**. O otimizador resolve um problema combinatório:
dados *N* parceiros e *A* ações possíveis, escolher no máximo uma ação por parceiro maximizando o ganho
esperado sem violar orçamento, máximo de ações e cotas. O espaço de busca é `(A+1)^N`. A formulação está na
`docs/07` §4.1, e a versão serial, no pacote `nucleo/gih_nucleo` (Sprint 9 interna).

O que entra, o que sai, e quem avalia um candidato:

<!-- diagrama: nucleo-estruturas -->
```mermaid
classDiagram
    direction LR

    class Instancia {
        +int[][] ganho
        +int[] custo
        +int orcamento
        +int maximo_acoes
        +int[] categoria
        +bool[] cauda
        +int[] minimo_categoria
        +int[] maximo_categoria
        +int minimo_cauda
    }

    class Avaliacao {
        +int ganho
        +int custo
        +int acoes
        +int violacao
        +viavel() bool
    }

    class Inviabilidade {
        +str restricao
        +int exigido
        +int disponivel
        +falta() int
    }

    class Problema {
        <<módulo>>
        +avaliar(instancia, genes) Avaliacao
        +melhor(a, b) bool
        +verificar_plano(instancia, genes) list
    }

    Problema --> Instancia : lê
    Problema --> Avaliacao : produz
    Instancia ..> Inviabilidade : verificar_viabilidade
```

**Nenhuma dessas estruturas conhece banco, sessão ou HTTP.** O núcleo recebe uma instância já montada, em
**inteiros** — ganho e custo em centavos, cotas em contagem — e devolve o plano. Foi o que permitiu medir o
kernel oito semanas antes de o resto do sistema existir, e é o que permite testá-lo sem subir a aplicação.

**A violação é um número, e não um "inviável" que zera a aptidão.** Um plano inviável compete pela
violação — em unidades de ação — contra outro inviável, e perde para qualquer viável (`melhor`, ADR-011).
Assim a busca pode atravessar o inviável para chegar ao ótimo; e o plano devolvido ainda passa por
`verificar_plano`, escrito sem reaproveitar `avaliar` (RN07).

**`Inviabilidade` é decidida antes da busca, com exatidão.** Com as cotas em contagem, basta ver se o menor
conjunto que as cumpre cabe no máximo de ações e no orçamento pagando a ação mais barata (`docs/07` §4.1).

---

## 8. Núcleo computacional — as quatro versões

Quatro versões do **mesmo** algoritmo — Python, C++ serial, OpenMP e CUDA —, para que o benchmark compare o que
é comparável (RF32 a RF34). No diagrama, as duas seriais aparecem juntas. Todas recebem a `Instancia` e a semente e devolvem o mesmo plano — o sorteio é por coordenadas e a
aritmética é inteira (ADR-011). A serial existe em Python (Sprint 9 interna) e em C++ (H53a), e a OpenMP em
C++ (H53b), todas com plano **idêntico** conferido por teste a cada PR. O executável é chamado pela API por
processo (ADR-012). Na tela de campanha, o modo **serial** é o de Python, e o **CPU paralelo** é o OpenMP
(H55). O C++ serial aparece só no benchmark (H57), que roda o mesmo problema nas quatro — o Python, o C++
serial, o OpenMP e a CUDA — e compara o tempo e o plano.

<!-- diagrama: nucleo-otimizadores -->
```mermaid
classDiagram
    direction TB

    class Otimizador {
        <<abstract>>
        +otimizar(instancia, semente) Resultado
        +modo() string
        #evoluir(populacao) void
    }

    class OtimizadorSerial {
        <<implementado: Python e C++>>
        +otimizar(instancia, semente) Resultado
        +modo() string
    }

    class OtimizadorOpenMP {
        <<implementado: C++>>
        +int threads
        +otimizar(instancia, semente) Resultado
        +modo() string
    }

    class OtimizadorCuda {
        <<implementado: C++ e CUDA (H54a a H54c)>>
        +int blocos
        +int threads_por_bloco
        +otimizar(instancia, semente) Resultado
        +modo() string
        -manter_populacao_na_gpu() void
    }

    Otimizador <|-- OtimizadorSerial
    Otimizador <|-- OtimizadorOpenMP
    Otimizador <|-- OtimizadorCuda
```

**`manter_populacao_na_gpu()` é privado e não é detalhe de implementação — é o que justifica a classe
existir.** O spike da história H47 mediu: com transferência a cada geração, a GPU ganha apenas **1,1x a
1,3x** do OpenMP, e abaixo de ~4.000 planos candidatos **perde**. Sem a transferência, o kernel ganha
**11x**. A residência da população entre gerações deixou de ser otimização e virou o requisito que
sustenta o caminho CUDA. Medições completas em [`nucleo/spike/RESULTADO.md`](../nucleo/spike/RESULTADO.md).
Na H54c, com a população residente, o laço inteiro na GPU ganha **7,4x** do OpenMP com 2.000 parceiros; o
custo que sobrou é o contexto da placa, cerca de 0,2 s por cálculo ([`docs/medicoes/nucleo.md`](medicoes/nucleo.md),
ADR-012).

**`Otimizador` é abstrato e a escolha do modo é em tempo de execução.** Sem GPU compatível, o sistema cai
para CPU paralela e avisa na interface (RNF06, ADR-004). Nunca se assume CUDA disponível.

---


## 9. O que está implementado

Um diagrama que promete código inexistente é pior que diagrama nenhum, porque ninguém reconfere. Na entrega da
Sprint 02, esta tabela separava o implementado do previsto. Hoje nada está previsto: tudo o que os diagramas
mostram existe no repositório.

| Camada | Implementado |
|---|---|
| Domínio | **as 20 entidades**, com restrições `CHECK` no banco |
| Serviços | `seguranca`, `sessoes`, `bloqueio`, `auditoria`, `dependencias`, `leitor_relatorio`, `servico_importacao`, `servico_segmentacao`, `ranking`, `calculos`, `sugestao_categoria`, `servico_previsao`, `servico_otimizacao`, `servico_comparacao`, `servico_benchmark`, `desempenho`, `redator`, `guarda_numerica`, `servico_mensagens`, `servico_aprovacao`, `assistente`, `servico_relatorios`, `servico_auditoria`, `texto`, `formato`, `planilha`, `rotulos`, `erros`, `registro` |
| Rotas | `/api/sessao`, `/api/usuarios`, `/api/importacoes`, `/api/parceiros`, `/api/categorias`, `/api/painel`, `/api/configuracao`, `/api/modelo`, `/api/campanha`, `/api/otimizacoes`, `/api/acoes-comerciais`, `/api/benchmark`, `/api/benchmarks`, `/api/mensagens`, `/api/meu-desempenho`, `/api/assistente`, `/api/auditoria`, `/api/relatorios`, `/api/ajuda`, `/api/health` — 81 operações em 20 grupos |
| Núcleo | pacote `gih_nucleo`: instância, viabilidade exata, gulosos e o genético serial (H48, H49, H52); o mesmo genético em C++, idêntico ao Python (H53a), com OpenMP (H53b) e inteiro na GPU (H54a a H54c), com o mesmo plano nos quatro |
| Modelo preditivo | pacote `gih_modelo`: variáveis, referências, rede e treino (H41 a H43, H46) |

As suítes ficam em `api/tests`, `web/src`, `nucleo/tests` e `modelo/tests`. O número de testes muda a cada
entrega, e o resultado de cada uma fica em `docs/entrega/evidencias/`. Na 1.0.0-rc.1, em 27/11/2026, foram
1.825 testes na API, 262 na interface, 277 no núcleo e 31 no modelo, sem falha e com 5 pulados
(`sprint10/testes.txt`). O sistema no ar se testa à parte, com o catálogo do
[`12-plano-de-testes.md`](12-plano-de-testes.md).

---

## 10. Como conferir este diagrama contra o código

Diagrama que diverge do código é pior que diagrama ausente. As três verificações que valem:

1. **Entidades e atributos** — [`api/app/modelos.py`](../api/app/modelos.py). Cada classe das seções 2 a 4
   corresponde a uma `class` desse arquivo, com os mesmos atributos.
2. **Serviços e assinaturas** — os módulos de [`api/app/`](../api/app/). Os métodos listados nas seções 5 e 6
   são as funções públicas de cada um.
3. **Tabelas realmente criadas** — `docker compose exec postgres psql -U gih -d gih -c "\dt"`. São 20
   tabelas de domínio — as 20 entidades da seção 9 — mais a `alembic_version`, de controle das migrações.

Modelo de dados detalhado, com tipos, chaves e índices, em
[`08-modelo-de-dados.md`](08-modelo-de-dados.md).
