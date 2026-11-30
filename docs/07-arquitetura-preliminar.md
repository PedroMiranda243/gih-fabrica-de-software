# 07 — Arquitetura

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 2.8 — 30/11/2026, o que a 1.0.0 corrigiu nas ADRs 007, 009 e 012 e na segurança (2.7 — 30/11/2026, a medição da mutação na ADR-011 e o aviso da GPU que se perdeu na ADR-012; 2.6 — 28/11/2026, os adendos das ADRs 002, 009, 011, 013, 014 e 015, com o que mudou depois de cada decisão, e a entrada do fluxo entre os módulos; 2.5 — 28/11/2026, o adendo da ADR-009: o número da importação é conferido inteiro, e os limites do banco valem na leitura; 2.4 — 26/10/2026, a versão do Node e as operações da API contadas, com a regra do milhar, da #293, acrescentada em 25/11; 2.3 — 22/10/2026, a interface refeita, na ADR-015; 2.2 — 04/10/2026, o acesso remoto por rede privada, na ADR-014; 2.1 — 30/09/2026, o dado entre os módulos; 2.0 — 28/09/2026, o sistema construído; 1.0 — 03/09/2026, a arquitetura preliminar da Sprint 1)

> **O sistema como está, e as decisões que o trouxeram até aqui.** Este documento começou como a arquitetura
> preliminar da Sprint 1. Cada decisão tomada na construção entrou como uma ADR, na seção 5, com a data e o
> que foi medido para tomá-la; as seções 1 a 4 e 6 a 8 descrevem o que foi construído. O arquivo guarda o
> nome antigo porque os links do repositório e das entregas apontam para ele.

---

## 1. Visão geral

<!-- diagrama: arquitetura-geral -->
```mermaid
flowchart TB
    U["Usuário<br/>(navegador)"]

    subgraph FE["Interface"]
        R["React + Vite<br/>painel · parceiros · campanha<br/>mensagens · assistente"]
    end

    subgraph API["API — Python 3.11 + FastAPI"]
        AUTH["Autenticação<br/>e perfis"]
        ING["Ingestão<br/>e validação"]
        BI["Segmentação<br/>e ranking"]
        ORQ["Orquestração<br/>do núcleo"]
        COM["Mensagens<br/>e assistente"]
    end

    subgraph NUC["Núcleo computacional"]
        PRED["Modelo preditivo<br/>PyTorch"]
        OPT["Otimizador<br/>Python · C++ · OpenMP · CUDA"]
    end

    ASSIST["Modelo de linguagem<br/>Ollama · qwen2.5:7b<br/>opcional"]
    DB[("PostgreSQL 16")]

    U --> R
    R -->|REST| API
    AUTH --> DB
    ING --> DB
    BI --> DB
    ORQ --> DB
    COM --> DB
    ORQ --> PRED
    ORQ --> OPT
    COM -->|redige| ASSIST
    PRED --> DB
```

**Onde cada parte roda.** A interface, a API e o banco são os três contêineres do `docker-compose.yml`. O
núcleo não é um serviço à parte: o modelo preditivo roda no processo da API, em segundo plano (ADR-010), e o
otimizador em C++ é um executável dentro da imagem dela, chamado por processo (ADR-012). A GPU entra pelo
`docker-compose.gpu.yml`, e o modelo de linguagem pelo perfil `assistente`, que sobe o Ollama num contêiner
sem porta publicada no host (ADR-013). Sem um e sem o outro, o sistema sobe igual: o otimizador roda na CPU, e
as mensagens saem do modelo fixo.

### Divisão de responsabilidades

| Camada | Responsabilidade | O que **não** faz |
|---|---|---|
| **Interface** | Exibe, formata e coleta entrada | Nenhuma regra de negócio |
| **API** | Regras de negócio, autorização, persistência, orquestração | Não executa cálculo pesado no processo da requisição |
| **Núcleo computacional** | Previsão e otimização | Não conhece autenticação nem persistência |
| **Assistente** | Redige texto e responde perguntas | **Nunca calcula número** |
| **Banco** | Verdade persistida | Não contém lógica de negócio |

Duas consequências práticas dessa divisão:

- A interface pode ser reescrita sem tocar no restante do sistema.
- O núcleo em C++/CUDA é testável isoladamente, por linha de comando, sem subir a API — o que torna o
  benchmark reproduzível e independente do resto.

### O dado de um módulo para o outro

Os três módulos não se chamam: cada um grava no banco o que produz, e o seguinte lê dali. A importação grava as
métricas do período, e a segmentação e o ranking saem delas. O treino aprende com o histórico e grava a
previsão de cada parceiro, com a versão que a produziu. A campanha lê a previsão da versão em uso — o ganho de
cada ação sai dela (RN10) — e a posição no ranking, que separa o Top N da cauda longa (RN11), e grava o plano.

Nenhum módulo recalcula o que o anterior gravou. Por isso o risco da lista de parceiros, o do cadastro e o que
entra no ganho da campanha são o mesmo número — e a transcrição da campanha da Sprint 06 confere isso contra a
aplicação no ar.

<!-- diagrama: fluxo-entre-modulos -->
```mermaid
flowchart TB
    REL["Relatório do período<br/>texto colado ou CSV"]

    subgraph M1["Análise"]
        direction LR
        IMP["Importação<br/>métricas do período · RN03"]
        SEG["Segmentação e ranking<br/>segmento e posição · RN01, RN02"]
    end

    subgraph M2["Previsão"]
        direction LR
        TRE["Treino<br/>a versão em uso · UC07"]
        PREV["Previsão<br/>faturamento e risco · RN09"]
    end

    subgraph M3["Campanha"]
        direction LR
        ELE["Elegíveis<br/>ativos e com previsão · RN11"]
        OTI["Otimizador<br/>serial · OpenMP · GPU"]
        PLANO["Plano<br/>a ação de cada parceiro · RN10"]
    end

    subgraph TELAS["Onde os três se encontram, na interface"]
        direction LR
        PAINEL["Painel"]
        LISTA["Lista de parceiros<br/>com o risco · H80"]
        CAD["Cadastro do parceiro<br/>medido · previsto · ação · H81"]
    end

    REL --> IMP --> SEG
    IMP -->|histórico| TRE --> PREV
    PREV -->|ganho e risco| ELE
    SEG -->|Top N ou cauda longa| ELE
    ELE --> OTI --> PLANO

    SEG --> PAINEL
    PREV --> LISTA
    PLANO --> CAD
    PAINEL -.->|segmento ou nome| LISTA
    LISTA -.-> CAD
    CAD -.->|Abrir o plano| PLANO
```

As linhas cheias são dado gravado e lido; as tracejadas, os caminhos de clique entre as telas (H81). O
cadastro do parceiro é onde os três módulos aparecem lado a lado: o desempenho medido, a previsão e a ação que
o último plano reservou.

---

## 2. Stack

| Camada | Tecnologia | Justificativa |
|---|---|---|
| Núcleo computacional | **C++17 + OpenMP + CUDA** | Linguagem prioritária da disciplina; controle de memória e paralelismo necessário para o otimizador |
| Modelo preditivo | **Python + PyTorch + NumPy** | Modelo treinado pela equipe; PyTorch está na lista recomendada e usa a mesma GPU |
| API | **Python 3.11 + FastAPI** | Linguagem prioritária; integra nativamente com PyTorch, e chama o núcleo em C++ como executável (ADR-012); documentação de API gerada automaticamente |
| Banco | **PostgreSQL 16** | Relacional, recomendado pela disciplina, adequado a séries por período |
| Migrações | **Alembic** | Esquema versionado e reproduzível |
| Interface | **React + Vite** | Recomendado pela disciplina; separação clara de responsabilidade no time. Sem biblioteca de componentes; CSS próprio, em tokens, e a fonte Atkinson Hyperlegible Next no pacote (ADR-015) |
| Gráficos | **SVG desenhado no próprio código** (`web/src/graficos/`) | Série, barras e o benchmark em escala logarítmica, com a tabela dos números a um clique; nenhuma biblioteca de gráfico |
| Assistente | **LLM local via Ollama** (`qwen2.5:7b`, Apache 2.0) | Executa na máquina; papel restrito à redação, e opcional (ADR-013) |
| Testes | **pytest** e **Vitest** | Cobertura do núcleo e da interface |
| Empacotamento | **Docker Compose** | Ambiente reproduzível com um comando |
| Versionamento | **Git + GitHub** | Issues, Projects, Pull Requests e Actions |

### Sobre o JavaScript

A disciplina orienta que JavaScript **não** seja a tecnologia do núcleo computacional. A arquitetura respeita
isso integralmente: JavaScript existe apenas na camada de interface. Inteligência artificial, processamento
intensivo, paralelização, otimização e GPU estão em Python, C++ e CUDA.

---

## 3. Modelo de dados

Este documento trazia um diagrama entidade-relacionamento preliminar, feito antes da modelagem detalhada.
Ele foi **removido em vez de atualizado**: existiam duas versões do mesmo diagrama no repositório, e elas
já tinham divergido — discordavam da cardinalidade entre `EXECUCAO_OTIMIZADOR` e `PLANO_CAMPANHA`.
Duplicata de diagrama sempre diverge, e a que ninguém está olhando é a que fica errada.

**O modelo de dados vive em [`08-modelo-de-dados.md`](08-modelo-de-dados.md)**, em uma versão só: modelo
conceitual, modelo relacional com tipos e chaves, índices, restrições e a evidência do banco criado.

As vinte entidades, em resumo:

| Entidade | Papel |
|---|---|
| `USUARIO` | Credenciais e perfil de acesso |
| `SESSAO_ACESSO` | Sessão autenticada, com estado no servidor |
| `TENTATIVA_LOGIN` | Tentativas de autenticação, base do bloqueio por força bruta |
| `AUDITORIA` | Trilha de ações sensíveis |
| `CATEGORIA` | Classificação do parceiro, com a marca de confirmada ou sugerida |
| `PARCEIRO` | Comércio da rede |
| `PERIODO` | Janela de tempo de um relatório |
| `IMPORTACAO` | Registro de uma carga de dados |
| `METRICA` | Faturamento e pedidos de um parceiro em um período |
| `HISTORICO_SEGMENTO` | Segmento atribuído a um parceiro em um período |
| `CONFIGURACAO_SEGMENTACAO` | Os limiares da RN01, configuráveis sem alterar código (RF21) |
| `PREVISAO` | Faturamento previsto e risco estimado |
| `TREINO_MODELO` | Uma execução do treino do modelo, com métricas, versão em uso e pesos (RF27) |
| `ACAO_COMERCIAL` | Tipo de ação disponível, com custo e efeito esperado |
| `EXECUCAO_OTIMIZADOR` | Parâmetros, modo, tempo e resultado de uma execução |
| `EXECUCAO_BENCHMARK` | Uma medição dos modos do otimizador lado a lado, com o mesmo plano (H57) |
| `PLANO_CAMPANHA` | Solução retornada pelo otimizador |
| `ITEM_PLANO` | Par parceiro-ação selecionado |
| `LOTE_MENSAGENS` | Uma geração de mensagens em segundo plano: o público, o andamento e as falhas (H60) |
| `MENSAGEM` | Texto gerado, com estado e decisão humana |

Diagrama de classes, incluindo a camada de serviços e o núcleo computacional:
[`10-diagrama-de-classes.md`](10-diagrama-de-classes.md).

---


## 4. O núcleo computacional

### 4.1 Formalização do problema

Dado um conjunto de **N** parceiros elegíveis e **A** tipos de ação comercial, escolher no máximo uma ação
por parceiro de modo a **maximizar o ganho esperado (uplift)**, respeitando o orçamento, a capacidade e as
cotas. Elegível é o parceiro ativo com previsão da versão em uso (RN11).

| Elemento | Definição |
|---|---|
| Decisão | `x[i,a] ∈ {0,1}` — o parceiro *i* recebe a ação *a*; `Σₐ x[i,a] ≤ 1` |
| Objetivo | maximizar `Σ u(i,a) · x[i,a]`, com `u(i,a) = F̂ᵢ·cₐ + F̂ᵢ·pᵢ·rₐ` (RN10) |
| Orçamento | `Σ custoₐ · x[i,a] ≤ B` |
| Capacidade | `n = Σ x[i,a] ≤ K`, o número máximo de ações |
| Cota da categoria *k* | `⌈minₖ·K⌉ ≤ nₖ ≤ ⌊maxₖ·K⌋`, contando só a categoria **confirmada** (RN11) |
| Cota da cauda longa | `n_cauda ≥ ⌈m·K⌉`, em que a cauda longa é quem está fora do Top N no ranking do período-base |

As cotas são frações de **K** e viram contagens antes da busca (RN11): o núcleo recebe inteiros, e não
frações. Dinheiro também chega em centavos inteiros (ADR-011).

**Viabilidade decidida antes da busca (RF31, RN07).** Todo parceiro pode receber a ação mais barata, então
basta saber se o **menor conjunto que cumpre os mínimos** cabe em K e no orçamento a esse preço. O conjunto
se monta assim:

1. Em cada categoria, os mínimos são preenchidos primeiro com parceiros da cauda longa, que contam duas vezes.
2. O que ainda faltar de cauda longa sai das categorias com folga no máximo, ou de quem não tem categoria.

A conta é exata, e a recusa diz qual restrição falhou e quanto falta.

**Por que não é trivial:** o espaço de busca tem (A+1)^N configurações. Com N = 200 e A = 4, isso ultrapassa
10^139 — força bruta está fora de questão, e a estrutura das restrições de cota impede a decomposição
gulosa que resolveria o caso sem elas.

### 4.2 Estratégia de solução

Metaheurística populacional com múltiplas partidas independentes. A escolha é deliberada: partidas
independentes são **naturalmente paralelas**, o que torna o problema um caso legítimo — e não artificial —
de paralelização em CPU e GPU.

| Versão | Tecnologia | Papel |
|---|---|---|
| **Baseline** | Python puro | Referência de corretude e de tempo. Validado contra instância pequena com ótimo conhecido |
| **Serial em C++** | C++17 | O mesmo algoritmo, linha a linha: a referência contra a qual o paralelismo é medido, para o ganho não medir o compilador junto (H53a) |
| **CPU paralela** | C++17 + OpenMP | Os filhos de cada geração, de todas as partidas de uma vez, distribuídos entre os núcleos da CPU (H53b) |
| **GPU** | CUDA | Avaliação da população em paralelo massivo na GPU |

As quatro versões resolvem o **mesmo problema com a mesma semente**, e é isso que dá sentido à comparação: o
*speedup* só é honesto se a qualidade da solução for equivalente (RNF02, tolerância de 2%). O algoritmo, o
tratamento das restrições e o que torna as quatro versões idênticas estão na ADR-011.

### 4.3 Cenário de referência do benchmark

| Parâmetro | Valor |
|---|---|
| Parceiros | 2.000 |
| Tipos de ação | 5 |
| Repetições | 10 |
| Meta de tempo (GPU) | até 5 s |
| Meta de *speedup* | no mínimo 5x sobre o baseline serial |
| Tolerância de qualidade | 2% de diferença no uplift |

O gerador de dados sintéticos (H28) produz as instâncias. Escala real de operação — cerca de 100 parceiros —
é pequena demais para evidenciar ganho de paralelismo: o custo de transferência para a GPU dominaria o
tempo total. O cenário ampliado é o que torna a medição significativa, e essa limitação está documentada
como parte do resultado.

**Medido (26/09/2026, `docs/medicoes/nucleo.md`):** no cenário de referência, a GPU responde em 248 ms de
ponta a ponta, com o processo inteiro, contra 26,29 s da busca em Python — **106x**, com o mesmo plano, sem
diferença no uplift. As duas metas atendem. Contra o C++ serial, que é a comparação justa do paralelismo, o
OpenMP com 8 threads ganha perto de 6x.

### 4.4 Modelo preditivo

| Item | Definição |
|---|---|
| Alvo | Faturamento do próximo período e probabilidade de queda — de o parceiro estar **Em Risco no período seguinte**, pelo critério da RN01 (RN09) |
| Variáveis | Dos últimos 4 períodos do parceiro: faturamento e pedidos, ticket médio, tendência, posição no ranking do período (em percentil), categoria, tempo de casa |
| Modelo | Rede neural pequena em PyTorch, com duas saídas: o faturamento e o risco |
| Separação | **Por tempo**, para não haver vazamento do futuro: o último período testa, o penúltimo valida (parada antecipada e calibração do risco), os anteriores treinam |
| Baselines | Faturamento: repetir o último período; média móvel dos últimos 4. Risco: a taxa observada no treino, separada por "caiu no último período" |
| Métricas | MAPE do faturamento contra os baselines; Brier e erro de calibração do risco contra a referência |
| Mínimos | 8 períodos na base para treinar; 4 de histórico para o parceiro receber previsão (RN09) |

Se o modelo aprendido não superar os baselines, isso é reportado e o otimizador segue operando com a melhor
estimativa disponível. A conclusão negativa, bem medida, é resultado válido.

**Uma versão só entra em uso se superar a referência nas duas saídas** — MAPE abaixo do melhor baseline e
Brier abaixo da referência do risco. Uma versão que acerta o faturamento e erra o risco alimentaria o
otimizador com metade da informação pior do que uma conta simples. Onde o código mora, onde o treino roda e
onde ficam os pesos: ADR-010.

---

## 5. Decisões de arquitetura

### ADR-001 — Python + C++/CUDA como stack do núcleo

**Situação:** definir a linguagem principal do backend e do núcleo pesado.

**Alternativas:**

| Opção | Avaliação |
|---|---|
| **Python (API) + C++/CUDA (núcleo)** | **Escolhida** |
| Java + Spring Boot | Robusto, mas fora da lista de tecnologias prioritárias da disciplina; integração com PyTorch e CUDA seria indireta |
| Node.js | JavaScript no núcleo contraria a orientação explícita da disciplina |
| C++ puro em todo o sistema | Custo de desenvolvimento da API e da integração desproporcional ao prazo |

**Decisão:** Python 3.11 + FastAPI na API; C++17 com OpenMP e CUDA no núcleo; PyTorch no modelo preditivo.

**Consequências:** alinhamento direto com as tecnologias prioritárias; uma única linguagem para API, IA e
scripts, o que reduz a barreira de entrada para a equipe; em contrapartida, exige atenção com o custo de
travessia entre Python e C++, resolvido processando em lote em vez de chamada por item.

---

### ADR-002 — Otimização por metaheurística paralela, não por solver exato

**Situação:** o problema de alocação é combinatório com restrições.

**Alternativas:**

| Opção | Avaliação |
|---|---|
| **Metaheurística com múltiplas partidas** | **Escolhida** — naturalmente paralela, escala bem, aceita restrições arbitrárias |
| Programação linear inteira com solver pronto | Daria o ótimo garantido, mas o trabalho viraria *configurar um solver* — não haveria componente computacional próprio para avaliar |
| Heurística gulosa | Simples demais; não sustenta as restrições de cota nem justifica paralelismo |

**Decisão:** metaheurística populacional com múltiplas partidas independentes, implementada pela equipe nas
três versões.

**Consequências:** não há garantia de ótimo global — mitigado pela validação contra instâncias pequenas de
ótimo conhecido; em troca, o projeto ganha um núcleo computacional próprio, mensurável e paralelizável, que
é exatamente o que a integração com Tópicos Avançados pede.

**Adendo (28/11/2026):** as três versões são hoje **quatro**, com o mesmo plano: Python, C++ serial, OpenMP e
CUDA. O C++ serial entrou na H53a, para o ganho do paralelismo não se misturar com o do compilador
(ADR-011 e ADR-012).

---

### ADR-003 — Segmentação e ranking determinísticos, fora do modelo de linguagem

**Situação:** definir o que o LLM pode e o que não pode fazer.

**Decisão:** todo cálculo numérico — ranking, segmentação, métricas, previsão e otimização — é
determinístico e implementado em código. O modelo de linguagem apenas redige texto e responde sobre dados já
recuperados, citando a fonte ou se abstendo.

**Consequências:** o painel é reproduzível e auditável; a mesma base sempre produz o mesmo resultado; o
sistema não fica refém da variabilidade do modelo. Custo: o assistente é menos "esperto" do que um chatbot
solto — e isso é intencional.

---

### ADR-004 — Degradação para CPU quando não houver GPU

**Situação:** o sistema será executado em máquinas diferentes, incluindo a de avaliação.

**Decisão:** o otimizador detecta os modos disponíveis em tempo de execução e usa o mais rápido possível.
Sem GPU compatível, executa em CPU paralela e informa a substituição na interface.

**Consequências:** o sistema nunca deixa de funcionar por ausência de hardware específico; o benchmark
apresenta os modos disponíveis e explica a ausência dos demais.

---

### ADR-005 — CUDA via NVRTC, sem instalar o toolkit no sistema

**Status:** Superada pela **ADR-006** em 15/09/2026 · mantida como registro do que foi medido
**Data:** 15/09/2026

**Situação:** a máquina de desenvolvimento não tem **nenhum compilador C++** — nem MSVC, nem `g++`, nem
`clang++` — e não tem o CUDA Toolkit. No Windows, o `nvcc` depende do MSVC como compilador hospedeiro, o
que torna o caminho tradicional uma instalação de vários gigabytes antes da primeira linha de código.

**Alternativas:**

| Opção | Avaliação |
|---|---|
| **CuPy com `RawKernel` (NVRTC)** | **Escolhida para o spike.** Kernel é CUDA C de verdade, compilado em tempo de execução. Runtime e headers vêm por `pip`, sem instalação de sistema. Licença MIT |
| MSVC Build Tools + CUDA Toolkit | Caminho tradicional, necessário para `nvcc` e obrigatório para a H53 (OpenMP em C++). Custo: vários gigabytes e configuração |
| Numba com destino CUDA | Escreve-se Python anotado, não CUDA C — afasta o projeto da linguagem que a disciplina prioriza |
| OpenCL | Alternativa aberta registrada no risco R1; só faria sentido se a NVIDIA saísse do caminho |

**Decisão:** o spike usa CuPy com `RawKernel`. O kernel é CUDA C legítimo e roda na GPU — o que retira o
risco R1 sem bloquear o projeto numa instalação longa.

**Consequências:**

- O risco R1 está retirado com evidência medida: *speedup* total de 8,7x, acima da meta de 5x do RNF02
- A escolha **não resolve a H53**, que pede C++ com OpenMP e exige um compilador C++ de qualquer forma
- Descobriu-se que a transferência consome 95% do tempo, o que define a arquitetura da H54c: a população
  precisa permanecer na GPU entre gerações
- Se o toolchain C++ for instalado, migrar o kernel para compilação por `nvcc` é direto — o código CUDA C
  é o mesmo. **Foi o que aconteceu, no mesmo dia:** ver ADR-006

Resultado completo em [`nucleo/spike/RESULTADO.md`](../nucleo/spike/RESULTADO.md).

---

### ADR-006 — Toolchain nativo: compilar com `nvcc` e MSVC, não mais por NVRTC

**Status:** Decidido
**Data:** 15/09/2026

**Situação:** o MSVC Build Tools 2022 e o CUDA Toolkit 13.4 foram instalados na máquina de
desenvolvimento, removendo o impedimento que originou a ADR-005. A H53 exige C++ com OpenMP, que o NVRTC
não cobre de forma alguma.

**Decisão:** o núcleo passa a ser **C++ compilado antecipadamente** — `cl` para a versão serial e OpenMP,
`nvcc -arch=native` para a versão CUDA. O CuPy sai do caminho de produção e fica apenas no spike original,
como registro histórico.

**Consequências:**

- O caminho de CPU paralela do RNF06 está validado com medição: **~9x com 16 threads**, resultado idêntico
  ao serial
- O kernel compilado por `nvcc` confere com a CPU com **erro relativo zero** — mesma ordem de soma, mesmo
  `float32`
- Mediu-se o que a ADR-005 não podia medir: contra **OpenMP**, e não contra o serial, a GPU com
  transferência a cada geração ganha só **1,1x a 1,3x**, e abaixo de ~4.000 planos **perde**. Sem a
  transferência, ganha 11x. Isso promove a residência da população na GPU de otimização a **requisito** da
  H54c
- `nvcc` no Windows usa o `cl` como compilador hospedeiro, então o ambiente do MSVC precisa ser carregado
  **antes** do CUDA entrar no `PATH`. Está encapsulado em `nucleo/spike/ambiente.bat`
- O caminho do projeto contém acento, o que quebra o encadeamento de comandos no `cmd`. Por isso compilar é
  sempre via `construir.bat`, nunca chamando `cl` ou `nvcc` soltos
- **Custo assumido:** compilar deixa de ser reprodutível só com `pip`. Quem for mexer no `nucleo/` precisa
  do Build Tools e do Toolkit instalados. Para o restante da equipe nada muda — `api/`, `web/` e `modelo/`
  não dependem disso
- A imagem Docker do núcleo ainda não foi construída; empacotar o `nvcc` é trabalho em aberto —
  *resolvido pelo spike da parte 3 e pela ADR-012, em 26/09/2026*

Resultado completo em [`nucleo/spike/RESULTADO.md`](../nucleo/spike/RESULTADO.md), parte 2.

**Adendo (26/09/2026, H54b) — o kernel de avaliação:**

- **Um bloco por indivíduo, e não uma thread por indivíduo como no spike.** A população de uma geração tem
  4 × 48 = 192 indivíduos: uma thread para cada ocuparia uma fração da placa. Com um bloco de 256 threads, as
  threads leem genes vizinhos, e cada uma soma uma fatia dos parceiros.
- **Inteiros, e não `float32`.** O spike avaliava em `float32` e conferia com "erro relativo zero" porque somava
  na mesma ordem da CPU. O kernel de verdade soma na ordem em que as threads terminam. Em centavos inteiros,
  essa ordem não muda nada (ADR-011): o resultado é **igual**, e não próximo — ganho, custo, ações, cauda,
  contagem por categoria e violação, conferidos indivíduo a indivíduo contra o `avaliar` do Python.
- **A avaliação de um indivíduo é uma função de dispositivo** (`gpu_avaliacao.cuh`), e não só o kernel: o laço
  da H54c a chama para cada filho, dentro do kernel dele. O tempo medido está em
  [`docs/medicoes/nucleo.md`](medicoes/nucleo.md).

**Adendo (26/09/2026, H54c) — o laço inteiro na GPU:**

- **Uma geração é um kernel**, com um bloco por indivíduo da geração nova, de todas as partidas juntas:
  4 × 48 = 192 blocos, como os 188 filhos por geração do OpenMP (adendo H53b da ADR-011). O bloco 0 de cada
  partida copia a elite. Cada um dos outros faz os dois torneios, monta o filho gene a gene e o avalia com a
  função da H54b, pelas mesmas threads que o escreveram. Cruzar e avaliar num kernel só evita uma volta à
  memória global e um lançamento a mais por geração.
- **A população nasce na placa.** A geração 0 é sorteada lá, pelas coordenadas. Da CPU vão só a instância
  e os dois gulosos, e voltam as avaliações da última geração (40 bytes por indivíduo) e os genes do
  vencedor, se ele não for um dos gulosos. A população nunca atravessa o barramento — no spike, mandá-la e
  trazê-la a cada geração era 88% do tempo.
- **O mesmo plano, por construção, e não por cópia.** O gerador, a comparação, o torneio, a elite e a
  fórmula de cada gene são as mesmas funções da CPU, compiladas para os dois lados (`GIH_CPU_E_GPU`, em
  `nucleo.hpp` e `genetico.hpp`); não há uma segunda versão em CUDA para divergir. O plano vencedor é
  avaliado de novo na CPU ao voltar, e diferente seria defeito. Os testes conferem genes, avaliação e
  gerações contra o Python nas campanhas pequenas, com oito combinações de parâmetros, e contra o C++
  serial com 2.000 e 10.000 parceiros; a medição confere em toda execução.
- **O limite de tempo, com a fila cheia.** Os lançamentos são assíncronos: sem espera nenhuma, a CPU
  enfileiraria as 150 gerações num milissegundo e o limite (UC08-E2) não pararia nada. A CPU deixa até
  quatro gerações na fila e espera a mais antiga antes de lançar a próxima. A placa não fica parada, e o
  relógio é olhado com no máximo quatro gerações de atraso.
- **Medido no contêiner, com a placa partindo do repouso a cada busca:** o laço leva **7,3 ms** com 2.000
  parceiros, contra 54,5 ms do OpenMP com 8 threads (**7,4x**), e 27 ms com 10.000, contra 251 ms
  (**9,3x**). O que sobra de custo não é conta: é o contexto da GPU, no adendo H54c da ADR-012.

---

### ADR-007 — Sessão com estado no servidor, não token autocontido

**Status:** Decidido
**Data:** 15/09/2026

**Situação:** o RF01 pede sessão identificada, o RF02 pede que o encerramento a invalide **no servidor**, e
o RNF10 pede cookie com `HttpOnly` e `SameSite` e renovação do identificador no momento da autenticação.

**Alternativas:**

| Opção | Avaliação |
|---|---|
| **Identificador opaco com estado no servidor** | **Escolhida.** 256 bits sorteados, guardados como hash; a linha em `sessao_acesso` é a fonte da verdade |
| JWT em cookie | Rejeitada. Um token assinado só deixa de valer quando expira, e o RF02 exige efeito imediato. A lista de revogação que contornaria isso reintroduz exatamente o estado que o JWT existia para evitar |
| Sessão na memória do processo | Rejeitada. Some a cada reinício do contêiner e não sobrevive a mais de uma réplica |

**Decisão:** identificador opaco, `secrets.token_urlsafe(32)`, gravado como SHA-256. Argon2 seria errado
aqui: o token já tem entropia suficiente para não haver força bruta a temer, e a conferência acontece a
cada requisição, onde um hash lento custaria caro. O que se protege é o vazamento da tabela.

**Consequências:**

- Encerrar sessão, desativar usuário e trocar senha têm efeito **imediato**, não no fim da sessão em curso
- Uma consulta a mais por requisição, por índice único — aceitável
- **Não existe segredo de assinatura para gerenciar**, um a menos no `.env`
- O CSRF fica coberto por `SameSite=Lax`. Se aparecer um fluxo entre sites, passa a ser preciso um token
  dedicado
- **Pendente:** a tabela de sessões só cresce. A limpeza das expiradas não foi implementada e vira tarefa
  quando o volume justificar

**Adendo de 30/11/2026 (#308) — os erros da senha atual:**

- **A contagem é por sessão.** Cinco erros seguidos na troca da própria senha encerram só aquela sessão. A conta
  reaproveita `tentativa_login` e os limites da entrada, com a origem `sessao:<id>`, que nunca é um endereço. Não
  há migração.
- **Por que não por origem:** quem usasse uma sessão aberta bloquearia a entrada de todos da mesma origem. **Por
  que não por pessoa:** impediria a dona da conta de trocar a própria senha.
- **O fim da sessão é gravado antes do 401.** A exceção desfaz a transação da requisição, e a sessão continuaria
  aberta.
- **Um limite aceito:** pedidos feitos ao mesmo tempo podem passar um pouco de cinco antes do encerramento. Cada
  erro continua na auditoria.

---

### ADR-008 — A auditoria grava em transação própria

**Status:** Decidido
**Data:** 15/09/2026

**Situação:** o RF06 manda registrar as ações sensíveis, e a mais sensível de todas — a tentativa de login
recusada — termina numa resposta de erro.

**Decisão:** `app/auditoria.py` abre a própria sessão de banco e comita imediatamente, separada da
transação da requisição.

**Consequências:**

- Se a auditoria participasse da transação da requisição, o `rollback` da falha levaria junto o registro
  da falha. A trilha teria **só sucessos** — e mentiria por omissão exatamente sobre o que se investiga
- O mesmo vale para `tentativa_login`: sem transação própria, o contador de força bruta apagaria as
  próprias evidências e nunca chegaria às cinco falhas do RNF11
- Em troca, existe uma janela em que a operação é revertida e o registro fica. É o lado certo do
  compromisso: registro a mais é ruído, registro a menos é ponto cego
- Falha ao auditar **nunca** derruba a operação do usuário; vai para o log

---

### ADR-009 — Formato do relatório importado: tolerante, guiado por cabeçalho

**Status:** Decidido pela equipe
**Data:** 16/09/2026

**Situação:** a H21 pedia "interpreta o formato definido", mas o formato não estava definido em lugar
nenhum de `docs/`. O UC03 diz *o que* precisa ser extraído — nome do parceiro, faturamento e número de
pedidos — e não *como* o texto chega.

**Alternativas:**

| Opção | Avaliação |
|---|---|
| **Tolerante, guiado por cabeçalho** | **Escolhida.** Separador `;`, tabulação, `\|` ou `,`; ordem das colunas livre; sinônimos aceitos nos nomes |
| Formato fixo e declarado | Interpretador mais simples e erro mais preciso, mas quebra quando a origem muda a exportação, e obriga o usuário a arrumar o texto antes de colar |
| Texto em prosa, por expressão regular | Serviria se o relatório fosse texto corrido. Mais frágil, e difícil de explicar quando rejeita uma linha |

**Decisão:** o relatório precisa de **uma linha de cabeçalho** nomeando as colunas. Exemplo mínimo:

```
Parceiro;Faturamento;Pedidos
Comércio Alfa;12500,40;312
Comércio Beta;8940,00;201
```

| Coluna | Sinônimos aceitos |
|---|---|
| nome | parceiro, nome, estabelecimento, loja, comercio, restaurante |
| faturamento | faturamento, vendas, valor, receita, total |
| pedidos | pedidos, qtd, quantidade, numero de pedidos |

Acentuação e caixa são ignoradas. Colunas extras são ignoradas. O valor monetário aceita `12.500,40`,
`12500,40`, `12500.40`, `R$ 12.500,40` e `12.500` — **o último separador que aparecer é o decimal**, com uma
exceção: ponto sem vírgula, seguido de grupos de exatamente três dígitos, é milhar. Dinheiro tem no máximo dois
dígitos de centavos, então `12.500` só pode ser doze mil e quinhentos; lido como decimal, ele gravava R$ 12,50
em silêncio, e foi achado na campanha manual da Sprint 09 (#293).

**Adendo de 28/11/2026 — o formato é conferido inteiro (#320, #321).** Até aqui, o leitor apagava o que não era
dígito nem separador, e o resto virava número **sem aviso**: "10,00" pedidos eram 1.000, "12 mil" era 12,
"1,23E+05" era 1,2305, e "(1.500,00)", o negativo da contabilidade, virava positivo. É a mesma classe da #293,
e contraria "recuse e explique". A regra do último separador foi substituída por esta:

| Em | Vale | Recusa a linha, com o motivo |
|---|---|---|
| Faturamento e pedidos | `12500`, milhar com ponto (`12.500`, `1.234.567`), casas decimais com vírgula ou com ponto, e o formato em inglês quando ele tem os dois separadores (`1,234.56`) | letras no meio, notação científica, parênteses, porcentagem, separadores fora de lugar, e **vírgula com exatamente três dígitos depois de até três** (`10,000`), que pode ser 10 ou 10.000: a recusa diz os dois sentidos |
| Faturamento | `R$` antes e `reais` depois | qualquer outra palavra ou moeda, como em `12 mil` e `US$ 10` |
| Pedidos | `pedidos` depois; casas decimais **só com zeros** (`10,00` e `10.00` são 10) | `12,5`: não existe meio pedido |

A lista do que pode vir em volta do número é curta de propósito: com qualquer palavra aceita, "12 mil"
voltaria a ser 12. O tratamento dos pedidos e dos casos ambíguos foi decidido pelo Pedro em 28/11.

**Os limites do banco também valem na leitura:** nome de até 160 caracteres, faturamento de até
R$ 9.999.999.999,99 e pedidos até 2.147.483.647. Antes, a prévia aceitava a linha e a gravação falhava inteira,
com erro 500. Agora só a linha é recusada. Um teste compara os limites com os das colunas. Uma coluna maior que
o limite do leitor de CSV do Python recusa a linha, ou o arquivo, se estiver no cabeçalho.

**Consequências:**

- Colar de planilha (que produz tabulação) e importar CSV exportado passam pelo **mesmo** interpretador.
  A H22, na Sprint 6, vira só a leitura do arquivo e a decodificação
- A vírgula é o **último** separador testado de propósito: em português ela também é decimal, e num
  arquivo separado por vírgula o valor `1.000,50` seria partido ao meio
- Linha ruim não interrompe a leitura — vira rejeição com motivo, e o usuário decide na prévia se segue
  com o resto (UC03, A5)
- **Custo assumido:** tolerância esconde erro. Um cabeçalho escrito `Faturamentos` não é reconhecido e o
  relatório inteiro é recusado. A mitigação é a mensagem do fluxo A4, que devolve as três primeiras
  linhas recebidas junto com a recusa
- O interpretador é função pura de texto para resultado, em `app/leitor_relatorio.py`. É o que permite a
  prévia da H24 usar **o mesmo** código da gravação da H21, sem risco de a prévia mostrar uma coisa e a
  gravação fazer outra

**Adendo de 28/11/2026 — o que a conferência dos documentos achou (#303):**

- A coluna de pedidos também aceita o título "n de pedidos", que faltava na tabela.
- As três primeiras linhas só voltam em parte das recusas. Sem um separador conhecido ou sem uma coluna
  necessária, volta só o cabeçalho, e a tela ainda não mostra nenhuma delas. É a pendência #332.
- A H22 saiu como previsto: a importação por arquivo só lê e decodifica o arquivo antes do mesmo
  interpretador.

**Adendo de 30/11/2026 (#332):** toda recusa de formato agora devolve as três primeiras linhas, como chegaram e com
até 200 caracteres cada. A tela as mostra junto do erro. Elas voltam só para quem enviou o relatório e não vão para
o log.

**Adendo de 30/11/2026 (#307, RN12) — quando dois nomes são o mesmo:**

- **Uma chave só.** A leitura, a prévia, a gravação e o cadastro comparam por `chave_do_nome()`, que é a
  `normalizar()` com os espaços repetidos juntos. A `normalizar()` não mudou, porque ela gera a coluna
  `nome_normalizado` e também serve ao assistente e à guarda numérica.
- **A gravação usa os parceiros que ela mesma conferiu**, sem uma segunda consulta. Antes, com dois parceiros de
  mesmo nome, a semana ia para o último lido, sem aviso. Agora a linha é recusada, e o motivo mostra os dois.
- **Sem migração e sem trava no banco.** Um índice único recusaria uma base que já tem nomes repetidos. Uma trava
  prenderia conexões durante uma importação grande.
- **O preço:** dois cadastros no mesmo instante ainda podem criar o mesmo nome com grafias diferentes. A
  importação recusa as linhas desse nome, e o assistente responde sobre um dos dois até alguém corrigir os
  cadastros.

---

### ADR-010 — Modelo preditivo: pacote próprio, treino em segundo plano, pesos no banco

**Status:** Decidido
**Data:** 24/09/2026

**Situação:** a Sprint 05 da disciplina entrega o módulo de previsão (UC07, RF27, RF28, histórias H41 a H46).
Três perguntas não tinham resposta em `docs/`: onde mora o código do modelo; onde o treino roda, já que a API
não faz cálculo pesado no processo da requisição (seção 1); e onde ficam os pesos treinados.

**Alternativas — onde o treino roda:**

| Opção | Avaliação |
|---|---|
| Dentro da requisição | Mais simples, mas segura a conexão enquanto treina, e o navegador desiste antes do fim |
| Fila de tarefas com serviço próprio (Celery ou RQ, com Redis) | O caminho quando a carga cresce. Aqui traz um serviço e uma dependência a mais para um treino disparado à mão |
| **Tarefa em segundo plano no processo da API, com o estado no banco** | **Escolhida.** A requisição devolve na hora, e a tela acompanha o estado gravado |

**Alternativas — onde ficam os pesos:**

| Opção | Avaliação |
|---|---|
| Arquivo num volume do Docker | Mais um volume para lembrar de preservar, e o banco passa a apontar para algo que pode não existir |
| **Na linha do treino, no banco** | **Escolhida.** A rede tem poucos milhares de parâmetros; os pesos cabem numa coluna |

**Decisão:**

- **`modelo/` é um pacote Python próprio**, `gih_modelo`: variáveis, baselines, rede, treino e avaliação.
  Recebe séries numéricas e devolve números. Não conhece banco, FastAPI nem regra de negócio — o mesmo
  desenho do `nucleo/`, testável por linha de comando sem subir a API.
- **A API orquestra**, em `app/servico_previsao.py`: lê o histórico numa consulta agregada, calcula o rótulo
  de risco com a mesma função que classifica o segmento (RN09), chama o modelo e grava o treino e as
  previsões. A regra de negócio fica onde as outras estão.
- **O treino roda em segundo plano.** A requisição devolve `202` com o treino criado, e a tela consulta o
  estado até ele terminar.
- **Um treino por vez, garantido pelo banco**, com um índice único parcial sobre os treinos em andamento.
  Uma trava em memória não serviria: com mais de um processo, um não enxerga a memória do outro.
- **Treino interrompido não prende a trava.** Se a API reiniciar no meio de um treino, a subida seguinte o
  marca como falho, com o motivo. Sem isso, a trava de um por vez ficaria fechada para sempre.
- **Os pesos ficam na linha do treino**, junto com a normalização e o vocabulário de categorias usados. A
  versão em uso sobrevive a reinício, e uma versão antiga consegue prever sobre dados novos — é o que o
  UC07-A1 precisa para "manter a versão anterior" depois que chega um período novo.
- **PyTorch na roda CPU** (issue #86). A rede é pequena e a CPU basta; o sistema funciona sem GPU (RNF06), e
  a GPU fica para o otimizador.
- **Reprodutível** (RNF16): semente fixa, algoritmos determinísticos e uma thread. A mesma base com a mesma
  semente dá as mesmas métricas — e isso é teste, não promessa.
- **A imagem da API recebe `modelo/` como contexto adicional de build**, sem trocar o contexto principal.
  Construir a partir da raiz do repositório levaria `web/node_modules` e `docs/` para dentro do build.

**Consequências:**

- Enquanto treina, o treino ocupa um núcleo do processo da API. O tempo é medido e registrado junto com as
  métricas (H46); se a base crescer a ponto de pesar, o treino vira um processo separado **sem mudar o
  contrato da tela**, porque a tela só conhece o estado gravado
- A versão em uso é sempre derivável do banco: cada treino concluído registra qual versão ficou em uso
  depois dele — a própria, se superou a referência, ou a anterior, com o motivo
- **Custo assumido:** o PyTorch aumenta a imagem da API e o tempo da CI. A roda CPU é a menor disponível, e
  o tamanho medido fica registrado no Pull Request que a introduz

---

### ADR-011 — Otimizador: genético com partidas independentes, restrições por viabilidade, aritmética inteira

**Status:** Decidido
**Data:** 25/09/2026

**Situação:** a ADR-002 fixou a família do algoritmo, uma metaheurística populacional com partidas
independentes. Faltava decidir três coisas antes da primeira linha (H48, H49):

- como as restrições entram na busca;
- o que garante que o plano devolvido seja viável (RN07);
- como três implementações (Python, C++ com OpenMP e CUDA) chegam ao mesmo resultado. A H53a pede resultado
  idêntico ao do Python, e o RNF02 mede o *speedup* com qualidade equivalente.

**Alternativas — restrições:**

| Opção | Avaliação |
|---|---|
| Penalidade somada ao objetivo | O peso da penalidade é arbitrário, e com o peso errado o melhor encontrado é inviável |
| Decodificador que só gera soluções viáveis | Garante viabilidade, mas a construção fixa escolhas (quem cobre a cota) e pode deixar o ótimo fora do alcance da busca |
| **Comparação por viabilidade, com semente viável e elitismo** | **Escolhida.** Viável vence inviável; entre viáveis, maior ganho; entre inviáveis, menor violação. Sem peso para calibrar, e a busca pode atravessar o inviável para chegar ao ótimo |

**Decisão:**

- **Algoritmo genético, com partidas independentes** e o melhor delas ao final.
  - Cada solução é um vetor com um gene por parceiro: 0 é "sem ação", e de 1 a A é a ação.
  - Seleção por torneio de dois, cruzamento uniforme e mutação que sorteia outro valor para o gene.
  - Cada geração guarda o melhor da anterior (elitismo).
- **As duas primeiras soluções de toda partida são viáveis por construção.** Saem da mesma montagem que
  decide a viabilidade (§4.1): os mínimos com a ação mais barata, completados por um guloso. Uma completa pela
  razão ganho/custo, que acerta quando o orçamento aperta; a outra pelo ganho, que acerta quando o que aperta
  é o máximo de ações. Com o elitismo, o melhor encontrado nunca é pior que a melhor delas. Por isso, **quando
  a campanha é viável, o plano devolvido é viável**; e ele ainda passa por um verificador independente antes
  de ser gravado.
- **Uma mutação por filho, em média**, qualquer que seja N. Com duas ou quatro, o genético não saiu dos planos
  gulosos em duas de três campanhas de teste, e uma mutação por troca (tirar a ação de um parceiro e dar a
  outro) também rendeu menos. Os números estão na medição do otimizador.
- **A violação é inteira e em unidades de ação:** o excesso sobre K e sobre os máximos, o que falta nos
  mínimos, e o excesso de orçamento dividido pelo custo da ação mais barata (arredondado para cima). Não há
  mistura de reais com contagens. Por isso toda ação do catálogo que entra na campanha custa mais que zero:
  uma ação gratuita não consome orçamento e não é o que uma campanha distribui.
- **Dinheiro em centavos inteiros.** Ganho, custo e orçamento chegam ao núcleo como inteiros. A soma de
  inteiros dá o mesmo resultado em qualquer ordem, e a de `float` não; sem isso, a soma em paralelo da GPU
  divergiria da serial no último centavo e mudaria desempates.
- **Gerador aleatório sem estado.** Cada sorteio é o SplitMix64 aplicado em cadeia a (semente, partida,
  geração, indivíduo, gene). Escrito igual em Python, C++ e CUDA, ele dá o mesmo número em qualquer versão, e
  cada thread da GPU calcula o seu sem compartilhar estado. Probabilidades são inteiras, em partes por milhão.
- **Gerações síncronas e desempate fixo** (o menor índice vence). Cada filho depende só da geração anterior e
  do sorteio dele. Serial, OpenMP e GPU executam a mesma sequência, e o paralelismo muda o tempo, não o plano.
- **O baseline serial é Python puro, sem NumPy no laço.** Ele é a referência de corretude e o denominador do
  *speedup* (RNF02). Vetorizá-lo deixaria o baseline mais rápido e o ganho medido menos honesto.
- **Limite de tempo** (UC08, E2): ao estourar, devolve o melhor viável encontrado e marca o plano como parcial.

**Consequências:**

- A qualidade é conferida contra a **enumeração exata** em instâncias pequenas, sem solver pronto (ADR-002), e
  contra o guloso numa instância em que ele falha
- A GPU avalia a população inteira em paralelo, que é o kernel medido no spike da H47, e com a população
  residente entre gerações (ADR-006)
- Aritmética inteira limita o ganho de um plano a 2⁶³ centavos, muito acima de qualquer campanha
- **Custo assumido:** o baseline em Python puro é lento de propósito. Na tela, o limite de tempo o protege até
  as versões em C++ chegarem (Sprint 10)

**Adendo (28/11/2026):** as versões em C++ chegaram em 26/09 (ADR-012). O automático escolhe a GPU ou o CPU
paralelo, e o Python fica como comparação. O limite de tempo, de 120 s, continua valendo para todas (UC08-E2).

**Adendo (30/11/2026, #350) — a taxa de mutação, medida de novo.** A decisão diz que os números da mutação estão
na medição do otimizador, mas eles nunca estiveram lá: só o texto do #125 resume aquele teste. O
`scripts/medir_mutacao.py` refaz a comparação, e o resultado está em
[`docs/medicoes/mutacao.md`](medicoes/mutacao.md):

- **A escolha se confirma contra duas e quatro.** Em 120 buscas, uma mutação deu mais ganho em 69, o mesmo em 51 e
  nunca menos, tanto contra duas quanto contra quatro.
- **Contra quase nenhuma, a vantagem é menor:** mais ganho em 49, o mesmo em 48 e menos em 23. Boa parte da melhora
  vem do cruzamento.
- A mutação por troca não foi medida de novo, porque o código dela não ficou no repositório.

**Adendo (26/09/2026, H53b) — o que o OpenMP paraleliza:**

- **As partidas avançam juntas, uma geração por vez**, e os filhos de todas elas formam um único laço
  paralelo: 4 × 47 = 188 tarefas por geração, com os parâmetros padrão. Paralelizar só as partidas, como a
  §4.2 dizia antes, ocuparia no máximo 4 threads.
- **O plano é o mesmo da versão serial com qualquer número de threads.** Nenhum filho lê o que outro escreve
  na mesma geração, e o vencedor sai das partidas percorridas na ordem, com a mesma comparação estrita. Os
  testes conferem com 1, 2, 3 e 7 threads e com o padrão; a medição confere em toda execução.
- **Escalonamento dinâmico, um filho por vez.** Cada geração termina numa barreira, e na divisão estática
  ela espera a thread mais atrasada. No WSL2, os processadores virtuais são divididos com o Windows, e em
  150 gerações sempre há um que atrasa: medido no contêiner, o estático perdeu em todos os tamanhos.
- **O limite de tempo é a única diferença visível.** Na serial, a busca interrompida encerra a partida em
  curso e não começa as seguintes; no OpenMP, todas param na mesma geração. As duas devolvem o melhor plano
  viável encontrado e o marcam como parcial.
- **Tantas threads quantos núcleos físicos.** No contêiner, com 2.000 parceiros, duas medições:
  - com 8 threads, o ganho sobre o C++ serial foi de **6,0x** numa e **6,3x** na outra, sempre em faixa
    estreita (5,3x a 7,0x, somadas as duas);
  - com 16, todas as threads lógicas da máquina, a mediana foi de 4,6x numa e 7,2x na outra, e a faixa foi
    de 1,0x a 8,7x. O contêiner passa a disputar a CPU com o próprio Windows.

  Um número que muda assim de uma medição para a outra não vai para a frente da banca. A espera passiva nas
  barreiras tira o pico, mas deixa tudo mais lento. A H55 faz a API pedir o número de núcleos físicos.
  Medição mais recente em [`docs/medicoes/nucleo.md`](medicoes/nucleo.md).

---

### ADR-012 — O núcleo é um executável dentro da imagem da API, chamado por processo

**Status:** Decidido
**Data:** 26/09/2026

**Situação:** a API roda num contêiner Linux, e o núcleo em C++ com OpenMP e CUDA (H53, H54) só tinha sido
compilado no Windows (ADR-006). A Sprint 10 precisa que a API chame o C++. Antes de escrever o porte, o
spike da issue #123 mediu se o mesmo código compila em Linux e roda **dentro da imagem da API**, com a GPU
([`nucleo/spike/RESULTADO.md`](../nucleo/spike/RESULTADO.md), parte 3).

**Alternativas — onde o núcleo roda:**

| Opção | Avaliação |
|---|---|
| **Na imagem da API, como executável** | **Escolhida.** Medido: roda em `python:3.11-slim` com `--gpus all`, acrescenta ~1 MB à imagem e recusa de forma limpa sem GPU |
| Serviço próprio no Compose, com a imagem da NVIDIA | Mais um serviço, mais uma chamada pela rede, e 5,1 GB de imagem para bibliotecas que o núcleo não usa |
| Nativo no host Windows | Sai do Docker: quebra o "sobe com um comando" (RNF07) e depende de a máquina da avaliação ter o MSVC e o toolkit |

**Alternativas — como a API chama:**

| Opção | Avaliação |
|---|---|
| **Executável, com a instância na entrada padrão e o plano na saída** | **Escolhida.** A ida e volta do cenário de referência (2.000 parceiros, 76 KB de texto) mediu cerca de 2 ms. Uma falha na GPU derruba o processo do núcleo, e não o da API |
| Módulo de extensão (pybind11, BSD) | Chamada sem cópia, mas amarra o binário à versão do Python e põe a GPU dentro do processo da API: um erro no kernel derruba o servidor inteiro |

**Decisão:**

- **O C++ vira um executável, compilado num estágio do Dockerfile da API** e copiado para a imagem final,
  com o runtime do CUDA embutido (`cudart` estático, o padrão do `nvcc`). A imagem da API continua sendo a
  `python:3.11-slim`; nenhuma camada da NVIDIA vai para ela.
- **A instância vai em texto, em inteiros** — os mesmos centavos e contagens da ADR-011 —, e o plano volta em
  texto. Lido com a biblioteca padrão do C++: nenhuma dependência nova.
- **O CUDA é opcional no build.** O estágio de CPU (g++ com OpenMP) roda sempre; o de CUDA, só quando um
  arquivo à parte do Compose pede — e é esse arquivo que reserva a GPU. Sem ele, `docker compose up` não
  baixa os GB da imagem de compilação da NVIDIA nem exige placa NVIDIA: o sistema sobe em qualquer máquina,
  em CPU paralela (RNF06, H72).
- **A API pergunta ao executável quais modos existem** (`gih-nucleo versao`). Sem GPU, o CUDA recusa com
  saída 1, e a API cai para CPU paralela com aviso (ADR-004, H56). Desde a H55, a imagem da API compila o
  executável num estágio com g++ e OpenMP, na mesma base `python:3.11-slim`. O modo pedido que não existe
  roda no mais rápido disponível, e a execução diz a troca.
- **O baseline serial em Python continua na API**: é o denominador do *speedup* do RNF02. O serial em C++, o
  OpenMP e o CUDA ficam no executável, com o mesmo algoritmo e o mesmo gerador aleatório (ADR-011).
- **O benchmark é medido dentro do contêiner**, onde o sistema roda, e não no Windows.
- **O benchmark mostra quatro colunas**, e não três: Python (o baseline do RNF02), C++ serial, OpenMP e
  CUDA. O porte da H53a mediu o C++ serial **76x** mais rápido que o Python, com o mesmo plano (0,34 s
  contra 25,5 s, 2.000 parceiros, no contêiner): a meta de 5x do RNF02 já cai sozinha com a compilação. O
  ganho do **paralelismo** só se lê contra o C++ serial — anunciar o ganho da GPU sobre o Python seria
  creditar a ela o que é do compilador.

**Consequências:**

- Uma falha do núcleo volta à API como saída diferente de zero e vira execução `FALHOU` com motivo, como no
  treino do modelo — a API continua de pé
- No WSL2, a transferência para a GPU custa ~40% a mais que no Windows nativo (parte 3). É mais um motivo
  para a população ficar residente na GPU entre gerações (H54c, ADR-006)
- O OpenMP do GCC ganha menos que o do MSVC nos tamanhos pequenos (0,8x contra 10,4x em 256 planos). O
  benchmark vai mostrar isso, e não esconder
- O `construir.bat` continua sendo o caminho para desenvolver o kernel no Windows; o contêiner é a
  referência para medir e para rodar o sistema
- **Custo assumido:** o build com CUDA baixa a imagem de compilação da NVIDIA, de alguns GB, sob licença
  proprietária — a mesma exceção do CUDA Toolkit na regra 2.8 do `CLAUDE.md`

**Adendo (26/09/2026, H54a) — a GPU no executável:**

- **O CUDA fica nos arquivos `.cu`**, compilados quando há toolkit: pelo `construir.bat`, se acha o `nvcc`, e
  pela imagem do núcleo. Sem ele, `sem_gpu.cpp` responde que não há GPU. A CI compila só os `.cpp`: não tem
  placa nem toolkit.
- **A saída 1 passa a ter dono.** É "o pedido precisa de GPU, e não há" — executável sem CUDA, nenhuma placa
  visível, driver antigo —, com o motivo no erro padrão. `gih-nucleo versao` diz a GPU ou o motivo, e
  `gih-nucleo gpu` recusa com a saída 1: é o que a API pergunta (H56).
- **As estruturas na GPU seguem o layout da CPU**: a tabela de ganho achatada, em centavos, e os genes de um
  byte. A população tem dois buffers, a geração atual e a seguinte, trocados por ponteiro, que ficam na placa
  a busca inteira (ADR-006, H54c).
- **O modo `cuda` só aparece nos modos do executável com a H54c**, quando `otimizar` rodar na GPU. Até lá, a
  campanha continua mostrando a GPU como indisponível. A transferência medida está em
  [`docs/medicoes/nucleo.md`](medicoes/nucleo.md).

**Adendo (26/09/2026, H56) — sem GPU, o sistema funciona igual:**

- **O arquivo à parte existe: `docker-compose.gpu.yml`.** Ele passa `NUCLEO=cuda` ao build da API, que compila
  o núcleo no estágio da imagem da NVIDIA, e reserva a placa. Sem ele, o estágio de CPU é o único construído,
  e a imagem da NVIDIA nem é baixada.
- **O executável diz por que não há GPU num código**: `sem_cuda`, `sem_placa` ou `erro`. A API o traduz para
  a tela, e a mensagem do runtime do CUDA fica para quem investiga. Com a placa presente e o modo `cuda` ainda
  fora do executável, a tela diz isso também: a GPU está lá, e o otimizador nela é da H54c.
- **A GPU que falha no meio do cálculo cai para a CPU.** O modo é escolhido quando a GPU responde. Se o
  executável sai com 1 no cálculo, a busca roda de novo no mais rápido que sobrou, e a execução passa a dizer
  esse modo e a troca (UC08-A4). Os modos dão o mesmo plano (ADR-011): o gestor recebe o mesmo resultado, mais
  devagar.
- Conferido em contêiner de verdade, nos três casos: build padrão (`sem_cuda`), com o arquivo da GPU (a RTX
  4060 aparece na API) e a mesma imagem sem a reserva (`sem_placa`).

**Adendo (26/09/2026, H54c) — o modo `cuda`, e o custo fixo da GPU:**

- **O modo `cuda` está nos modos de todo executável compilado com CUDA**; se há placa, quem diz é a linha
  da GPU. A API oferece a GPU só com as duas coisas: a imagem com CUDA num contêiner sem a reserva da placa
  mostra a GPU indisponível, com "nenhuma GPU NVIDIA disponível nesta máquina". A frase do adendo H56 para
  a placa presente sem o modo deixou de existir.
- **A campanha inviável é respondida antes, na CPU, em qualquer modo** — inclusive no `cuda` sem placa. A
  viabilidade não precisa de GPU, e a resposta é a mesma.
- **A placa que falta no meio da busca também é saída 1**: memória esgotada, driver caído, placa ocupada ou
  sumida. A API calcula na CPU, com o mesmo plano (adendo H56). Um erro dentro do kernel continua sendo
  defeito, com a saída 3.
- **A GPU tem um custo fixo: ~0,2 s por cálculo.** Iniciar o driver e criar o contexto da placa custa, no
  contêiner, de 170 a 230 ms, com 500 ou com 10.000 parceiros, antes de qualquer conta; no Windows, menos da
  metade. O executável o informa à parte, e a medição mostra o laço sem ele e a busca inteira com ele. Com
  2.000 parceiros, a busca inteira na GPU leva 195 ms, contra 54,5 ms do OpenMP: o laço ganha 7,4x, e o
  contexto devolve tudo. Com 10.000, a GPU já termina antes (1,1x).
- **O automático continua preferindo a GPU.** A diferença, nas campanhas de poucos milhares de parceiros, é
  de décimos de segundo, que a tela não sente. Em troca, a tela deixou de prometer "o mais rápido": diz "na
  GPU, se houver, e senão no CPU paralelo", e a descrição do modo GPU avisa que ele compensa nas campanhas
  grandes. A leitura da RF32 está numa nota do UC08, em `docs/03`.
- **Um processo por cálculo continua valendo.** Um núcleo residente, com o contexto criado uma vez, tiraria
  o custo fixo, mas traria de volta o que esta ADR evitou: um processo de vida longa para a API gerenciar e
  reerguer. Com o RNF01 e o RNF02 atendidos com folga, fica registrado como caminho, e não como pendência.
- **RNF01 e RNF02, no cenário de referência** (2.000 parceiros e 5 ações, no contêiner): o processo inteiro
  na GPU, da chamada à resposta, leva **248 ms**, contra a meta de 5 s. O Python leva 26,3 s, **106x** mais,
  e dá o mesmo plano: 0,0% de diferença no uplift, contra os 2% permitidos. Números em
  [`docs/medicoes/nucleo.md`](medicoes/nucleo.md).

**Adendo (30/11/2026, #351):** a interface da H103 não trouxe o aviso do modo GPU que o adendo H54c cita. A tela
Campanha diz só a preferência do automático: a GPU, se houver, e senão o CPU paralelo. A tela Benchmark continua
explicando quando a GPU não ganha. **Na 1.0.0, o aviso voltou:** ele aparece quando a pessoa escolhe a GPU, e um teste
o cobra.

**Adendo (27/09/2026, H57) — o benchmark na tela:**

- **As quatro colunas desta ADR estão na tela** (`/benchmark`, UC09): o mesmo problema sintético, com a
  mesma semente, no Python e nos três modos do executável. O ganho do OpenMP e o da GPU aparecem também
  contra o C++ serial.
- **O Python roda num processo à parte**, criado do zero (`spawn`), e não na thread de fundo da API. Lá ele
  dividiria o interpretador com as requisições da própria tela, que consulta o andamento, e o baseline
  sairia mais lento — o ganho medido, mais bonito do que é. Criado do zero porque `fork` copiaria a API, com
  as threads dela.
- **O benchmark é um por vez**, como o otimizador, e **não trava a campanha**: se uma otimização ou um treino
  roda durante a medição, o resultado sai marcado como disputado, e a tela diz que os tempos podem ter saído
  maiores.
- **Medido no contêiner, pela própria tela**, com a GPU (`docker-compose.gpu.yml`), e o plano igual nos
  quatro modos: com 2.000 parceiros, o Python levou 25,5 s, o C++ serial 314 ms, o OpenMP 53 ms e a GPU
  228 ms — 112x o Python; com 10.000, a GPU (245 ms) passou o OpenMP (256 ms), como o adendo H54c previa.

### ADR-013 — O modelo de linguagem é local, opcional e não escreve número sem origem

**Status:** Decidido
**Data:** 27/09/2026

**Situação:** a central de comunicação (H60 a H64) redige mensagens, e o assistente (H65 a H68) responde a
perguntas. Os dois precisam de um modelo de linguagem, e a regra 2.8 o quer local, pelo Ollama. Três
perguntas precisavam de resposta antes da primeira tela:

- onde o modelo roda;
- o que o sistema faz sem ele;
- como se garante que ele não inventa número (RN08). Instrução no texto do pedido não garante.

Uma sonda contra o `qwen2.5:7b`, na RTX 4060, mediu o que segue (issue #154).

**Alternativas — o modelo:**

| Opção | Avaliação |
|---|---|
| **`qwen2.5:7b`** | **Escolhido.** Apache 2.0. Ocupa 4,4 GiB da placa de 8 GB, e o otimizador cabe junto. Com o modelo carregado, de 2 a 4 s por mensagem. A saída por esquema JSON funciona |
| `qwen2.5:14b` | 9 GB: não cabe na placa, e uma parte rodaria na CPU |
| `llama3` (8B) | A licença da Meta restringe o uso: não é MIT, Apache nem BSD (regra 2.8) |

**Alternativas — onde roda:**

| Opção | Avaliação |
|---|---|
| **No Compose, num perfil (`assistente`)** | **Escolhida.** Opcional como a GPU: sem o perfil, a imagem nem é baixada. Com o `docker-compose.gpu.yml`, a placa é reservada também para ele |
| Num arquivo à parte, como o da GPU | Era o plano. A reserva da placa não pode ser condicional num arquivo só: o arquivo do assistente ou exigiria placa NVIDIA, ou nunca a usaria. Com o perfil, o arquivo da GPU cobre os dois |
| Só o Ollama instalado na máquina | Sai do "sobe com um comando" (RNF07). Continua possível no desenvolvimento, por `OLLAMA_BASE_URL` |

**Decisão:**

- **O modelo é opcional, e o sistema não depende dele** (RNF06, H72). O endereço vem de `OLLAMA_BASE_URL`.
  Sem resposta ou sem o modelo baixado, o redator diz por quê (`estado()`), e quem chama segue sem ele:
  - as mensagens saem do **modelo fixo**: textos por segmento, escritos pela equipe, com os mesmos fatos. A
    mensagem registra que saiu sem o assistente;
  - o assistente se declara indisponível (UC12-E1), e o painel segue.
- **O modelo faz duas coisas, e só elas** (`app/redator.py`):
  - `redigir`: texto em volta de fatos já apurados pelo código;
  - `extrair`: os campos de uma pergunta, num JSON com esquema que o código valida. Quem responde é o código.
- **A guarda numérica é a RN08 como código** (`app/guarda_numerica.py`). Ela lê o texto pronto e aponta todo
  número que os fatos não sustentam:
  - algarismos, reais, percentuais, datas e ordinais;
  - número por extenso;
  - comparações ("dobro", "metade"), que são conta.

  A comparação é exata: `13%` não é `12,8%`. Texto com número sem origem não chega à tela: sai o modelo
  fixo, com o motivo registrado.
- **Temperatura zero e semente fixa**, para o texto variar o mínimo. Não é garantia: no contêiner, duas
  chamadas seguidas com os mesmos fatos deram frases diferentes. Nada depende de o texto se repetir; o que se
  repete são os números, e quem garante é a guarda.
- **Nenhum envio.** Aprovada, a mensagem fica "pronta para envio", e a tela oferece copiar e exportar. Enviar
  por e-mail ou WhatsApp é serviço externo: fora do escopo e da regra 2.8.
- **A porta do Ollama não é publicada no host.** Ele não tem autenticação; a API o alcança pela rede do
  Compose.
- **O modelo fica carregado pelo tempo padrão do Ollama, 5 min.** O plano era descarregá-lo logo, para não
  disputar a memória da placa com o otimizador. A medição desfez o motivo: o modelo ocupa 4,4 GiB, e o
  otimizador, poucos MB. A disputa que importa é de processamento, durante o benchmark. Por isso a geração de
  mensagens em curso vai marcar a medição como disputada, como a otimização já marca (H57, H60).

**Consequências:**

- **A primeira chamada paga o carregamento.** Ela levou 47 s no Ollama do Windows e 42 s no contêiner, com
  a placa reservada; 25 s são para levar o modelo do disco à placa. Carregado, o modelo leva de 2 a 4 s por
  mensagem. O limite de tempo do redator é de 120 s, e a tela precisa dizer que o modelo está sendo carregado.
- **O modelo não se contém sozinho — medido, e não suposto.** Na sonda:
  - **A mensagem contou ao parceiro o segmento interno** ("no segmento Em Risco"). A classificação é da
    rede, e não do parceiro (RF26): o segmento escolhe o tom, mas não entra nos fatos da mensagem.
  - **"Qual a capital da França?" saiu classificada como pergunta de segmento**, com o parceiro
    "catálogo_geográfico". Quem decide se a pergunta está no catálogo é o código: o parceiro precisa existir,
    pela busca normalizada (RF24), e, se não existe, a resposta é a abstenção (H68).
  - **A mensagem de um parceiro sem a variação nos fatos disse "foi um bom desempenho"**: um juízo que os
    fatos não sustentam, e que a guarda não pega, porque não é número. É para isso que nenhuma mensagem sai
    sem a aprovação de um gestor (RN06): a guarda protege o número, e a pessoa protege o sentido.
- Sem placa, o modelo roda na CPU, bem mais devagar. Na máquina de avaliação sem GPU, as mensagens saem do
  modelo fixo, e o sistema faz o que o backlog pede.
- **Custo assumido:** a imagem do Ollama (MIT, fixada na 0.32.5) tem ~8 GB, e o modelo ~4,7 GB, baixados só
  com o perfil.
- A CI não tem o modelo. Os testes usam um Ollama de mentira, e os que falam com o de verdade pulam — exceto
  com `GIH_ASSISTENTE_OBRIGATORIO=1`, como a GPU.

**Adendo (27/09/2026, H60) — as mensagens, contra o modelo de verdade:**

- **A instrução foi ajustada contra uma amostra**, e não pela intuição. Com os fatos reais da base, a primeira
  versão escreveu em terceira pessoa ("o faturamento da Esquina da Serra caiu"), afirmou o que os fatos não
  dizem ("bateu novo recorde"), trocou o sentido de um número ("seus pedidos somaram R$ 20.358,11") e
  assinou como carta. Cada frase da instrução em `servico_mensagens.SISTEMA` responde a um desses. O que
  sobra — quebra de linha e "Atenciosamente" — o código tira.
- **A guarda aprendeu a data sem o ano.** Na verificação de ponta a ponta, 2 das 23 mensagens do plano
  caíram para o modelo fixo porque o modelo escreveu o período da ação como "05/10 a 11/10", e a guarda lia
  os dias e os meses como números soltos; na rodada seguinte, 1 caiu por "de 05 a 11/10". Hoje ela lê
  `05/10`, `de 05 a 11/10`, `14 de setembro` e `de 14 a 20 de setembro` como datas, e as confere contra as
  dos fatos.
- **O juízo continua passando.** "Parabéns pelo bom momento" num parceiro em ascensão é o tom pedido;
  "excelente desempenho" num parceiro estável não é, e nenhuma guarda o pega, porque não é número. É o que a
  aprovação humana existe para pegar (RN06, H62).
- **Medido pela verificação de ponta a ponta**, com o Ollama do Windows e o modelo já carregado: as 23
  mensagens de um plano em 60 s, todas redigidas pelo modelo, e nenhuma com número fora dos fatos. Sem o
  modelo, as mesmas 23 saem do modelo fixo na hora.

**Adendo (27/09/2026, H65) — o catálogo do assistente, contra o modelo de verdade:**

- **O modelo só lê a pergunta.** Ele devolve o tipo, um dos onze do catálogo ou `fora_do_catalogo`, e os
  campos: o parceiro, a categoria, o segmento, as datas e o tamanho da lista (`app/assistente/catalogo.py`).
  Quem busca os valores é o código, com as funções das telas; quem escreve a resposta, nesta história,
  também. Cada resposta traz os fatos que a sustentam, e um teste confere, tipo a tipo, que todo número do
  texto está neles.
- **O parceiro precisa estar escrito na pergunta**, palavra a palavra, e existir na base. É a resposta ao
  "catálogo_geográfico" da sonda.
- **Uma sonda de 30 perguntas** mediu a extração. A primeira instrução acertou 19; os erros tinham causa:
  - **Nenhuma data chegava.** Com os campos opcionais no esquema, o modelo fechava o JSON logo depois do
    tipo. Todo campo passou a ser obrigatório, ainda que nulo, e a instrução ganhou as expressões de tempo
    com as datas da base: "semana passada" depende de qual é a semana mais recente.
  - **Uma data saiu `log(2026-09-07)`.** O padrão `AAAA-MM-DD` foi para o esquema, e a gramática da saída
    passou a impedir outra forma.
  - **O modelo copiou o artigo** ("A Esquina da Serra"), e a busca não achava o nome. A resolução tira o
    artigo do começo.
  - **"Top 3 farmácias" virou o segmento Top**, e "o faturamento da rede", pergunta de um parceiro. Viraram
    regras na instrução.

  Com os ajustes, 26 de 30, e uma das quatro que faltam, a do artigo, o código resolve. As três restantes
  são a média das pizzarias, a comparação entre dois parceiros e o total de um mês. Nenhuma recebe número
  inventado: viram pedido de precisão, ou o desempenho de um parceiro só. Mas também não recebem a abstenção
  que merecem, e a instrução não bastou. É a H68, e a solução vai ser por código.
- **Com o modelo carregado, a extração leva cerca de 4 s por pergunta**, no Ollama do Windows.

**Adendo (27/09/2026, H66 a H68) — a fonte, a redação e a abstenção, medidas:**

- **A fonte é do código** (H66). Cada resposta diz de que períodos consultou os dados, e a rota os devolve
  como relatórios: o período, quando e por quem foi importado, e a origem. Na previsão e no plano, a fonte
  traz também a versão do modelo e o cálculo. O modelo de linguagem não vê a fonte, e não tem como citar
  outra.
- **O modelo redige só a resposta em prosa** (H67): o desempenho, a posição, o segmento, a previsão, o resumo
  e o plano. O ranking, a lista de um segmento, a evolução, a distribuição e a mobilidade saem como o código
  as montou. Uma lista reescrita pode perder um item sem que número nenhum fique errado — omissão que a guarda
  não pega.
- **Três guardas conferem o texto do modelo.** Qualquer uma que reprove, e a resposta é a do código, com o
  motivo:
  - o número sem origem, a guarda de sempre;
  - **o sentido trocado** (`guarda_numerica.sentido_trocado`, que as mensagens também passaram a usar). A
    guarda do valor ignora o sinal, porque "caiu 12,50%" é o jeito certo de escrever -12,50%, e por isso
    deixava passar "caiu 12,50%" onde o fato é +12,50%;
  - **a unidade sem origem** — mês, ano, dia, dólar — que os fatos não têm.
- **A abstenção é do código** (H68), antes do modelo, quando a pergunta pede:
  - uma conta: média, soma, diferença, acumulado, "desde o começo";
  - uma causa: "por que caiu?";
  - um dado que o relatório não traz: lucro, telefone, estoque.

  Depois do modelo, a pergunta com dois parceiros é comparação, e a previsão de outro período que não o
  seguinte ao treino também recebe a abstenção.
- **O código também acerta a leitura do modelo, com regra medida** (`servico._corrigir`):
  - o resumo da rede com um parceiro citado é o desempenho dele;
  - o desempenho de várias semanas é a evolução semana a semana — ou a abstenção, se a pergunta pede o total;
  - a data que o modelo não trouxe, o código lê da pergunta: o mês, o ano, "o mês que vem".
- **Medido** (`docs/medicoes/assistente.md`, `scripts/medir_assistente.py`), com três conjuntos versionados
  em `api/tests/assistente/`:

  | Conjunto | Resultado |
  |---|---|
  | Referência (RF41), 49 perguntas | O tipo e os campos certos em 47. As duas leituras erradas, o código corrige antes de responder |
  | Armadilhas (H67), 18 perguntas | **Zero número sem origem na resposta.** O modelo redigiu 4 respostas que a guarda aprovou; 11 redações foram recusadas |
  | Sem resposta (H68), 20 perguntas | **Abstenção em 20** |

  Com o modelo carregado, a extração leva 3,8 s, e a pergunta inteira, com a redação, 9,4 s (medianas).
- **A primeira rodada mudou o código.** A abstenção ficou em 18 de 20: "em 2019" e "em dezembro" chegaram sem
  data, e a resposta saiu da semana mais recente — era outra pergunta. Duas redações passaram pela guarda com o
  número certo e a unidade errada: "o faturamento previsto para o mês" (a previsão é de uma semana) e "o ticket
  médio em dólares foi de R$ 91,25". Daí a leitura das datas pelo código, o período previsto nos fatos da
  previsão e a guarda da unidade.
- **A placa cheia derruba o modelo.** Na primeira rodada, com a GPU de 8 GB em 7,8 GB, um pedido trivial levou
  114 s em vez de 2,5 s, e perguntas passaram do limite de 180 s. Descarregar e recarregar o modelo resolveu.
  O assistente não trava — o limite vira "indisponível" —, mas o sintoma é esse.
- **O limite, dito.** As listas de palavras da abstenção cobrem o que foi medido, e uma forma nova de pedir
  uma conta pode escapar delas. Aí sobram a classificação do modelo e a guarda: o número não sai errado, mas
  a resposta pode ser de outra pergunta. O juízo também passa: "a chance de cair" onde o fato é "a chance de
  entrar em risco". É o limite de um assistente sem aprovação humana, e é por isso que ele responde só o
  catálogo.

**Adendo (02/10/2026, #235) — a semana dita pelo nome, lida pelo código:**

- **Nas evidências da Sprint 08, "na última semana" saiu como a semana anterior à mais recente**, em duas
  perguntas: a da rede e a de um parceiro. O número era o da semana que a fonte citava, e nenhuma guarda
  reprovou — a semana é que era outra. Na base de antes do reset, as mesmas perguntas tinham saído certas: o
  erro não é sempre, o que o torna pior.
- A instrução traz o exemplo com as datas da base, e o modelo às vezes troca as duas. **A semana dita pelo nome
  passou a ser do código** (`resolucao.semana_dita`), mesmo quando o modelo traz outra data: "nesta semana",
  "na última semana" e "semana mais recente" são o período mais recente; "na semana passada" e "penúltima
  semana", o anterior. Com as duas expressões na pergunta, vale a mais recente, que é a perguntada.
- **O que fica com o modelo:** "período anterior" e "semana anterior", que costumam ser a comparação ("em
  relação ao período anterior"), e não a semana perguntada; a pergunta com mês, ano ou data — "a última semana
  de agosto" é outra semana; e a previsão e o último plano, que não escolhem período.

**Adendo (28/11/2026) — dois itens que esta ADR deixou para depois estão prontos.** A geração de mensagens
com o modelo de linguagem já marca a medição do benchmark como disputada, e a abstenção, que a instrução não
resolveu, é código desde a H68 (adendo H66 a H68).

### ADR-014 — O acesso de fora da máquina é por rede privada, e nunca por link público

**Status:** Decidido
**Data:** 04/10/2026

**Situação:** o sistema roda na máquina de demonstração, e a equipe quer usá-lo dos próprios aparelhos, fora de
casa, para ensaiar e demonstrar (H102). O pedido veio com a condição: segurança primeiro, e cancelar se o risco
não valer. Antes de escolher a ferramenta, o que o sistema é hoje:

| Fato | Onde está | O que significa para um acesso de fora |
|---|---|---|
| A interface é o servidor de desenvolvimento do Vite | `web/Dockerfile` | Ele entrega o código-fonte, módulo a módulo, e não foi feito para sair da máquina |
| Todas as portas estão presas a `127.0.0.1` | `docker-compose.yml` | Hoje nada é alcançável de fora, nem pela rede local |
| O bloqueio de login é por origem, e atrás de um proxy todos têm a mesma | `auditoria.origem_de`, RNF11 | Exposto, cinco senhas erradas de um estranho travam a entrada de todos, quantas vezes ele quiser |
| O cookie só ganha `Secure` por configuração, desligada | `config.cookie_seguro` | Por HTTPS ele precisa da marca; o acesso local continua em HTTP |
| Não há autenticação antes do sistema, e ele roda num computador pessoal | — | Exposto, o login do GIH seria a única barreira entre a internet e a máquina |

**Alternativas:**

| Opção | Avaliação |
|---|---|
| **Rede privada (Tailscale), com um nó só para o sistema** | **Escolhida.** WireGuard entre os aparelhos; nada fica na internet e nenhuma porta abre no roteador. Só chega quem está na conta de quem opera, ou foi convidado por ela — e depois ainda vem o login do GIH |
| Link público por túnel (Cloudflare Tunnel, ngrok, Tailscale Funnel) | **Recusada.** Os cinco fatos acima valem para qualquer um na internet. A camada de autenticação que resolveria (Cloudflare Access) exige domínio próprio; sem ela, o endereço público leva direto ao login |
| Porta aberta no roteador | Recusada pelo mesmo motivo, e ainda expõe o endereço da casa |
| O Tailscale instalado no Windows da máquina | Colocaria a máquina inteira na rede privada, e não só o sistema; e a instalação ficaria fora do repositório, sem reprodução |
| Publicar o servidor de desenvolvimento, mesmo na rede privada | Recusada: lento pelo celular — centenas de módulos, sem compressão — e é o serviço errado para mostrar a alguém |

**Decisão:**

- **Um perfil opcional do Compose, `remoto`**, como o `assistente`: `docker compose --profile remoto up -d`. Sem
  ele, nada disto existe, e o `docker compose up` de sempre fica igual (RNF07).
- **O nó da rede privada é um contêiner** (`tailscale`), e não a máquina. Quem está na rede alcança a porta 443
  dele, e mais nada. Ele serve por HTTPS, com certificado de verdade, **só para a rede**: `AllowFunnel: false`
  é o que separa isto de um link público, e está escrito no Compose.
- **Quem chega de fora recebe a interface empacotada** (`remoto/`, serviço `borda`): o `vite build`, servido por
  nginx sem root, com o `/api` repassado pela mesma origem — o mesmo motivo do proxy de `web/vite.config.js`. A
  documentação interativa da API (`/docs`) não passa por ela.
- **O `Secure` do cookie é posto na borda**, e não na API. A API é a mesma para os dois caminhos, e o acesso
  local continua em HTTP; ligar `COOKIE_SEGURO` quebraria os roteiros de verificação, que falam com ela por
  `http://localhost`.
- **Nenhuma porta nova na máquina, e nenhum segredo no repositório.** O nó entra na rede por um endereço de
  autorização que sai no log na primeira subida, aberto por quem opera, na conta dele; a identidade fica num
  volume. A `TS_AUTHKEY` é a alternativa, e só no `.env`.
- **A equipe entra por compartilhamento do nó**: cada integrante com a própria conta vê só esta máquina, e quem
  opera revoga quando quiser. O usuário de cada um no GIH continua sendo criado pelo administrador.
- **O RNF30 guarda a decisão, e um roteiro a confere** (`scripts/conferir_acesso_remoto.py`): toda porta presa a
  `127.0.0.1`, a borda entregando o que deve, o cookie com as três marcas, e o Funnel desligado — no que o
  Compose declara e no que está rodando.

**Medido em 04/10/2026**, com o perfil no ar: 16 de 16 conferências. Com o Funnel ligado e uma porta sem o
`127.0.0.1`, numa cópia do Compose, o roteiro reprova as duas e sai com erro. O contêiner pede a autorização
pelo log, sem chave em arquivo.

**Consequências:**

- **Um serviço de terceiros, opcional e fora do sistema.** O cliente é BSD-3; a coordenação da rede é um
  serviço gratuito da Tailscale, que sabe quais aparelhos existem e não vê o tráfego. O sistema não depende
  dele: se sair do ar, só o acesso remoto para (regra 2.8).
- **A conta de quem opera passa a ser uma chave do sistema.** Verificação em duas etapas nela; e, se for
  invadida, o invasor ainda para no login do GIH. Remover o nó no painel da rede corta o acesso de todos.
- **O bloqueio de login vale para os remotos juntos.** Todos chegam à API pela borda, com a mesma origem: cinco
  erros de um integrante travam os remotos por 15 minutos, e o acesso local não é afetado. Entre cinco pessoas
  que se conhecem, é aceitável.
- **O nome do nó e o da rede ficam no registro público de certificados.** O nome é neutro (`gih`), e o endereço
  não responde fora da rede.
- **A máquina precisa estar ligada**, sem suspender, e com o Docker aberto.

**O que fica de fora, de propósito:** confiar no `X-Forwarded-For` da borda para o bloqueio e a trilha voltarem
a ser por pessoa. O comentário de `origem_de` diz a condição — o proxy ser confiável e reescrever o cabeçalho —,
e ela agora existe; mas mexe no RNF11, e não é preciso para cinco pessoas numa rede privada. Se o acesso remoto
crescer, é a primeira coisa a fazer.

**Adendo (28/11/2026):** a documentação da API mudou de `/docs` para `/api/docs`, e com isso passaria pela
borda, que repassa o `/api`. A correção foi a #268: a borda responde 404 em `/api/docs`, `/api/redoc` e
`/api/openapi.json`. A documentação continua disponível só na própria máquina.

### ADR-015 — A interface refeita: "Etiqueta e Lacre", com a suíte de testes refeita junto

**Status:** Decidido — aprovado pela equipe em 22/10/2026, na issue #241 (H103), com a exceção ao congelamento (`docs/05`)
**Data:** 22/10/2026

**Situação:** a interface da versão 1 funcionava e passava em toda medição — 0 de 60 telas com rolagem ou
violação do axe, 405 testes —, mas não se lia bem: a letra condensada cansava em lista longa, os rótulos em
maiúsculas espaçadas competiam com o dado, e a pessoa não sabia em que área do sistema estava. Refazer a
camada visual no próprio repositório, tela por tela, arriscava a base da equipe e a `main` a três semanas da
gravação dos vídeos. As interfaces candidatas foram feitas fora do repositório, num laboratório com API e banco
próprios (500 parceiros sintéticos, uma conta de cada perfil), a partir de um kit: o pedido com cada tela e
cada regra, o contrato da API e respostas reais dela. Cada candidata passou pela mesma bateria: inspeção das
dependências e do código antes de rodar, a abertura de cada endereço com cada perfil (114), a medição das 30
telas a 768 e a 1.440 px nos dois temas, a entrada pela tela com os quatro perfis e os fluxos inteiros.

**Alternativas:**

| | O que é | Por que não, ou por que sim |
|---|---|---|
| Manter a versão 1 | Nada a refazer | Não resolve a leitura nem a orientação, que eram o problema |
| Candidata 01, "Sala de controle" | O código da versão 1 com a camada visual refeita | Os 405 testes continuam valendo, mas a navegação é a mesma: a pessoa continuaria sem saber onde está |
| **Candidata 02, "Etiqueta e Lacre"** | Código novo, para os mesmos 29 endereços e as mesmas 78 operações da API que a interface usa (das 81, ficam de fora a saúde do sistema, o catálogo de ações avulso, que a tela lê dentro da campanha, e a criação de categoria, que não tem tela) | Resolve a leitura (Atkinson Hyperlegible Next, letra normal) e a orientação (cada área uma rota com a sua cor e o seu nome, o cabeçalho com o caminho de volta); chegou sem nenhum teste |

**Decisão:** adotar a candidata 02, com três condições, cumpridas antes do PR:

- **As correções que o laboratório pegou.** As regiões de nome repetido (16 de 60 auditorias no navegador);
  Mensagens aberta a partir de um plano sem a prévia, que a versão 1 trazia sozinha; a guarda dos endereços e
  o menu com duas listas de permissão, o defeito da H94 voltando; o risco mínimo no endereço em fração, que
  mandaria `14` à API pelos links antigos; o título da página vazio enquanto a tela carregava; a confirmação
  da campanha escrevendo "?" no campo em branco.
- **Uma suíte de testes própria**, com a mesma base da versão 1 (o axe no fim de todo teste, a API simulada no
  `fetch`) e uma suíte por tela que o `docs/11` cita. As telas são abertas pela aplicação inteira — rota,
  guarda e casca de verdade —, com as respostas reais da API como dado. Cada correção acima tem o teste que
  reprova sem ela.
- **Zero avisos do lint**, como a versão 1: os 21 que a candidata trouxe foram corrigidos no código.

**Consequências:**

- **A suíte da versão 1 sai com ela.** Os 405 testes testavam componentes que não existem mais; ficam na
  etiqueta `interface-v1`. A nova tem 243: não é o mesmo número, e não precisa ser — cada requisito que a
  matriz cita tem o teste dele, e o `test_rastreabilidade.py` confere.
- **A fonte muda**, e a licença não: a Atkinson Hyperlegible Next é OFL-1.1, como a Fira da versão 1, e vem no
  pacote. Nada é carregado de fora.
- **As cores categóricas novas não passam no validador de daltonismo** (`docs/09`, seção 3). A interface não
  depende delas — o nome do segmento e o da área estão sempre ao lado da cor, e cada modo do benchmark tem o
  seu marcador —, e a decisão, em 22/10/2026, foi manter os tons.
- **O sistema visual passa à versão 2** (`docs/09`), e as regras do `CLAUDE.md` mudam com ele: o segmento
  vira etiqueta tingida com o nome, e o lacre e a rota ganham trabalho próprio.
- **As ferramentas leem a interface nova:** o `scripts/medir_telas.py` (os tokens e o `.sr-only`), o
  `scripts/registrar_testes.py` (os exemplos nomeados) e o `test_rastreabilidade.py`, que passa a aceitar a rota
  declarada relativa à casca.
- **A lição vira teste:** o axe de uma tela solta não vê as regras da página inteira. O
  `web/src/App.acessibilidade.test.jsx` abre a aplicação com a casca, para cada perfil, e as liga.

**Adendo (28/11/2026):**

- **As contagens são as da decisão.** Desde a #269, que deu tela à criação de categoria, a interface usa 79 das
  81 operações da API. Ficam de fora `GET /api/health` e `GET /api/acoes-comerciais`. O número de testes
  também mudou, e o atual está nas evidências de cada entrega.
- **A troca perdeu dois comportamentos que a suíte da versão 1 cobria** (#329 e #330). A categoria sugerida
  deixou de aparecer como sugestão e não podia ser confirmada, e o histórico do cadastro não recarregava
  quando só o contato mudava. A suíte nova foi conferida **por requisito**: cada um tinha o seu teste, e nenhum
  cobria estes dois comportamentos. Depois, a interface atual foi comparada com a `interface-v1`, pelos
  valores e pelos campos da API que cada uma usa, e não apareceu mais nenhum defeito. Numa próxima troca,
  compare também os comportamentos da suíte antiga, um a um.

---

## 6. Ambiente de desenvolvimento

| Item | Situação |
|---|---|
| GPU de desenvolvimento | NVIDIA GeForce RTX 4060, 8 GB, driver 616.56 — **disponível e verificada** |
| CUDA Toolkit (`nvcc`) | **13.4 — instalado e validado** em 15/09/2026 (H47) |
| Compilador C++ | **MSVC 19.44 (Build Tools 2022)** — instalado e validado; exigido só para `nucleo/` |
| Python | 3.11 |
| Node.js | 22 (o mesmo do `web/Dockerfile` e da CI) |
| Docker Desktop | Necessário para o banco e para o empacotamento |

Nem todas as estações da equipe têm GPU. É exatamente por isso que a ADR-004 existe: o desenvolvimento do
restante do sistema não pode ficar bloqueado pelo hardware de um integrante.

---

## 7. Estrutura de diretórios

```
gih-fabrica-de-software/
├── api/                    # FastAPI
│   ├── app/                # regras de negócio, serviços e segurança
│   │   ├── rotas/          # uma rota por recurso
│   │   └── assistente/     # catálogo, resolução, respostas, fonte e redação
│   ├── migrations/         # Alembic, uma migração por PR
│   ├── tests/              # pytest, contra um banco de teste
│   └── e2e/                # a verificação de ponta a ponta, contra o sistema no ar
├── nucleo/                 # o otimizador
│   ├── gih_nucleo/         # o baseline em Python, e a chamada ao executável (nativo.py)
│   ├── cpp/                # serial, OpenMP e CUDA; um executável só
│   ├── spike/              # o spike de GPU da Sprint 3 (H47), guardado como evidência
│   └── tests/
├── modelo/                 # o modelo preditivo em PyTorch: variáveis, rede, treino, avaliação
├── web/src/                # React + Vite: páginas, componentes, estilos e temas
├── remoto/                 # a borda do acesso remoto: a interface empacotada e o proxy do /api (ADR-014)
├── scripts/                # gerador de dados sintéticos e as medições de docs/medicoes/
├── docs/                   # esta documentação, as medições e o gerador das entregas
├── docker-compose.yml      # postgres, api e web; o Ollama no perfil assistente; a borda e o nó no perfil remoto
└── docker-compose.gpu.yml  # a GPU, por cima do primeiro
```

A estrutura prevista na Sprint 1 tinha um `nucleo/bindings/`, a ponte do C++ para o Python por extensão. Ela
não existe: a ADR-012 trocou a extensão por um executável chamado por processo.

---

## 8. Segurança

Os controles estão especificados como requisitos não funcionais em
[02 — Requisitos](02-requisitos.md), parte II. Em resumo: senha em hash com derivação lenta, sessão em
cookie `HttpOnly` com renovação do identificador no login, bloqueio após tentativas repetidas, autorização
verificada no servidor em todos os endpoints, consultas parametrizadas, escape de toda saída, limite de
tamanho de entrada e mensagens de erro genéricas com o detalhe apenas no log.

Cada um desses pontos tem teste automatizado, e todos rodam na CI a cada Pull Request (H17, H70):

| Requisito | O vetor | O teste que o fecha |
|---|---|---|
| RNF10 | Cookie legível por script; fixação de sessão | `test_cookie_de_sessao_tem_as_marcacoes_do_rnf10`, `test_novo_login_invalida_o_identificador_anterior` |
| RNF11 | Adivinhar senha, na entrada e na troca da própria senha; descobrir quais logins existem | `test_bloqueia_apos_cinco_falhas`, `test_os_erros_seguidos_encerram_so_aquela_sessao`, `test_usuario_inexistente_e_senha_errada_respondem_igual` |
| RNF12 | Script do usuário executado no navegador | `test_seguranca.py` (a API só devolve JSON ou CSV, com `nosniff`, e o texto volta como foi gravado); `web/src/seguranca.test.jsx` (nenhum código da tela pula o escape do React; telas renderizadas com carga de script) |
| RNF12 | Fórmula na planilha exportada (injeção de CSV) | `test_a_exportacao_neutraliza_a_formula` (parceiros), `test_a_exportacao_neutraliza_formula_no_texto_da_mensagem` (mensagens); as duas passam por `app/planilha.py` |
| RNF13 | Injeção SQL | `test_nenhuma_consulta_e_montada_com_texto` (lê o código de `app/`); `test_carga_de_injecao_em_todo_parametro_de_toda_rota_de_leitura`; o login, a busca e o cadastro com carga |
| RNF14 | Rota sem autorização no servidor | `test_autorizacao.py`: toda rota contra todo perfil; `test_troca_de_perfil_vale_na_requisicao_seguinte`, `test_desativar_derruba_as_sessoes_abertas`, `test_o_cookie_forjado_nao_abre_nada` |
| RNF15 | Entrada grande demais, inclusive sem login: o FastAPI lê o corpo antes de conferir a sessão, e `CorpoLimitado` guarda no máximo 2 MB. O resto é lido e descartado, até 32 MB ou 10 segundos, para a recusa chegar a quem enviou | `test_entrada_grande_demais_e_recusada`, `test_arquivo_grande_demais_e_recusado`, `test_o_que_passa_do_limite_nao_fica_na_memoria`, `test_a_recusa_do_tamanho_sai_depois_de_o_envio_terminar` |
| RNF18, RNF19 | Rastreamento de pilha na resposta | `test_falha_inesperada_responde_generico_com_correlacao` |
| RNF30 | O sistema alcançável pela internet ou pela rede local | `scripts/conferir_acesso_remoto.py`, contra o ambiente no ar: toda porta presa a `127.0.0.1`, e o acesso remoto sem Funnel (ADR-014) |

**O que reprova o PR que abre um vetor são os testes derivados**, e não os escritos rota a rota. Rota nova
entra sozinha na matriz de autorização, que reprova se ela não declarar permissão; no fuzz de injeção,
que manda cada carga em cada parâmetro dela; e na leitura do código, que recusa SQL montado com texto e as
formas de pular o escape do React. Nenhum deles depende de alguém lembrar de escrever o teste. Cada teste
derivado foi conferido contra o defeito que procura: com o `nosniff` desligado, a neutralização do CSV
desfeita ou um `dangerouslySetInnerHTML` plantado, eles reprovam.

O texto do modelo de linguagem (H60, H65) chega à tela pelo mesmo caminho, e a leitura do código da tela já
o cobre. O serviço do Ollama não tem autenticação, e por isso a porta dele não é publicada no host: só a API o
alcança, pela rede do Compose (ADR-013).

**O RNF30 é o único que não roda na CI**: ele é sobre o ambiente no ar, e não sobre o código. O roteiro lê o que
o Compose declara e pergunta ao que está rodando, e foi conferido contra o defeito que procura — com uma porta
sem o `127.0.0.1` e o Funnel ligado, reprova as duas. Roda-se depois de mexer no Compose e antes de cada
demonstração feita de fora (ADR-014).
