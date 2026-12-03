# Preparação da banca

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 1.1 — 03/12/2026 · os testes da versão 1.0.0 e a pergunta sobre a cota (1.0 — 30/11/2026) · risco R4 do [cronograma](05-cronograma.md) e issue [#350](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/350)

A banca pode perguntar qualquer coisa a qualquer integrante. Aqui estão as perguntas prováveis, uma resposta
curta para cada uma e **onde mostrar**. Mais da metade é sobre o núcleo, que uma pessoa só escreveu.

**Como usar:**

- **Entenda, não decore.** Explique com as suas palavras e abra o arquivo indicado em **Mostre**.
- **Diga de onde vem cada número** e qual era o tamanho do problema. "106x" sozinho não explica nada.
- **Os tempos mudam com a máquina e com o momento.** Na demonstração, use os da tela, que podem ser diferentes
  dos que estão aqui. O plano é que não muda.
- **Se não souber, diga que não sabe.** Se não há uma medição, diga isso. Nunca invente um número.

---

## 1. O projeto em um minuto

> O time comercial de uma rede de delivery acompanha de perto os maiores parceiros e quase não vê os outros. O GIH
> recebe o relatório semanal da rede e mostra quem cresce e quem cai. Uma rede neural treinada pela equipe prevê o
> faturamento e o risco de cada parceiro. Com essa previsão, um otimizador escolhe quem recebe cada ação da
> campanha, dentro do orçamento e das cotas. Ele roda em CPU paralela ou em GPU e dá o mesmo plano nas duas. Um
> modelo de linguagem, que roda na própria máquina, escreve textos e entende as perguntas feitas ao assistente, mas
> não calcula nenhum número.

**O caminho dos dados:** relatório → segmentos e ranking → previsão → plano da campanha → mensagens, que esperam a
aprovação de um gestor. Cada etapa grava o resultado no banco, e a seguinte lê dali.

## 2. Os números principais

Os tempos foram medidos no contêiner, num Ryzen 7 5700X (8 núcleos) com uma RTX 4060. O **cenário de referência**
tem 2.000 parceiros e 5 ações. "OpenMP" aqui é sempre com 8 threads.

| Número | O que é | De onde vem |
|---|---|---|
| **248 ms** | O cálculo inteiro na GPU, no cenário de referência. A meta é de até 5 s (RNF01) | [núcleo](medicoes/nucleo.md) |
| **106x** | O mesmo cálculo contra o Python, com o mesmo plano. A meta é de 5x (RNF02) | [núcleo](medicoes/nucleo.md) |
| **5,9x** | O OpenMP contra o C++ serial, no cenário de referência: o ganho só do paralelismo | [núcleo](medicoes/nucleo.md) |
| **7,4x** | **Só o laço** da GPU contra o OpenMP (7,3 ms contra 54,5 ms), no cenário de referência | [núcleo](medicoes/nucleo.md) |
| **cerca de 0,2 s** | O que a GPU gasta para começar, em todo cálculo, com qualquer tamanho | [núcleo](medicoes/nucleo.md) |
| **1,1x** | **A busca inteira** na GPU contra o OpenMP, com 10.000 parceiros. Com 500 e com 2.000, o OpenMP termina antes | [núcleo](medicoes/nucleo.md) |
| **75 de 75** | Recortes de 8 parceiros em que o genético achou o ótimo exato. O resultado foi o mesmo com as duas bases, de 500 e de 2.000 parceiros | [otimizador](medicoes/otimizador.md) |
| **0% a 5,4%** | Quanto o genético ganhou a mais que o melhor plano guloso. Muitas vezes, empatou | [otimizador](medicoes/otimizador.md) |
| **9,8% e 10,2%** | O erro médio do faturamento (MAPE) da rede e o da melhor conta simples, com 500 parceiros | [modelo](medicoes/modelo.md) |
| **15 de 15** | Treinos em que a rede superou as contas simples nas duas saídas, com 500 e com 5.000 parceiros | [modelo](medicoes/modelo.md) |
| **0 em 18** | Respostas do assistente com número inventado, em 18 perguntas feitas para ele errar | [assistente](medicoes/assistente.md) |
| **2.745** | Testes da versão 1.0.0: 2.740 passaram, 5 foram pulados e nenhum falhou | [registro](entrega/evidencias/sprint12/testes.txt) |

## 3. A apresentação do núcleo à equipe

São cerca de 40 minutos, com o código aberto, **antes da gravação dos vídeos**. O objetivo é que alguém além do
autor consiga explicar o que o kernel faz e por quê.

| # | Assunto | O que abrir | Tempo |
|--:|---|---|--:|
| 1 | O problema e as restrições | A tela **Campanha** e a [seção 4.1 da arquitetura](07-arquitetura-preliminar.md#41-formalização-do-problema) | 5 min |
| 2 | O genético, na versão mais fácil de ler | [`serial.py`](../nucleo/gih_nucleo/serial.py): `otimizar`, `_torneio` e `_filho`; e `melhor`, em [`problema.py`](../nucleo/gih_nucleo/problema.py) | 10 min |
| 3 | Por que as quatro versões dão o mesmo plano | [`aleatorio.py`](../nucleo/gih_nucleo/aleatorio.py) e [`genetico.hpp`](../nucleo/cpp/genetico.hpp) | 5 min |
| 4 | O que o OpenMP divide entre as threads | [`openmp.cpp`](../nucleo/cpp/openmp.cpp): os dois `#pragma omp parallel for` | 5 min |
| 5 | O kernel da GPU | [`busca.cu`](../nucleo/cpp/busca.cu): `gerar_geracao`; e `avaliar_no_bloco`, em [`gpu_avaliacao.cuh`](../nucleo/cpp/gpu_avaliacao.cuh) | 10 min |
| 6 | O benchmark e o que ele mostra | A tela **Benchmark** e a [medição do núcleo](medicoes/nucleo.md) | 5 min |

**Como saber se funcionou.** Depois da apresentação, outro integrante responde com o código aberto, sem ler as
respostas deste documento:

1. O que é um gene, e o que é um indivíduo?
2. O que acontece de uma geração para a outra?
3. O que cada bloco da GPU faz numa geração?
4. Por que a população não volta para a CPU a cada geração?
5. Por que o plano é o mesmo nas quatro versões?
6. Quando a GPU ganha do OpenMP, e quando perde? Por quê?

Quem apresentou e quem respondeu registram na [#350](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/350),
cada pessoa pela própria conta, o que foi feito e o que ficou confuso.

**As palavras que aparecem nas respostas:**

| Palavra | O que quer dizer |
|---|---|
| **Gene e indivíduo** | O gene é a decisão para um parceiro: 0 é nenhuma ação, e os outros números são as ações. O indivíduo é um plano inteiro, com um gene por parceiro |
| **População e geração** | A população são os 48 planos de uma partida. A cada geração, ela é trocada por outra, feita a partir da anterior |
| **Partida** | Uma busca independente. São 4, e vale o melhor plano entre elas |
| **Torneio** | Dois planos são sorteados, e o melhor vira pai ou mãe. Cada filho sai de dois torneios |
| **Cruzamento** | Cada gene do filho vem do pai ou da mãe, por sorteio |
| **Mutação** | Um gene é sorteado de novo. Em média, é um por filho |
| **Elitismo** | O melhor plano da geração passa para a seguinte sem mudar |
| **Guloso** | O plano que escolhe sempre a melhor opção do momento, sem voltar atrás |
| **Cauda longa** | Os parceiros fora do Top N no ranking |
| **Kernel** | A função que roda na GPU |
| **Bloco e warp** | O bloco é um grupo de threads da GPU que divide uma memória rápida. Aqui são 256. O warp é um grupo de 32 threads do bloco que executam juntas |
| **Contexto** | O que o programa precisa criar na GPU antes de usá-la |

---

## 4. O problema e o algoritmo

### Que problema o otimizador resolve?

Escolher no máximo **uma ação para cada parceiro** com o maior ganho esperado, sem passar do orçamento nem do
número de ações e respeitando as cotas. As cotas são por categoria e para a cauda longa.

**Mostre:** a tela **Campanha** e a [seção 4.1 da arquitetura](07-arquitetura-preliminar.md#41-formalização-do-problema).

### De onde vem o ganho esperado?

Da RN10. Ele soma o **crescimento** que a ação pode trazer e a **perda** que ela pode evitar. O faturamento previsto
e o risco vêm da rede neural. O efeito de cada ação está no catálogo, que o gestor edita.

**O limite:** na demonstração, os efeitos das ações são **dados sintéticos**. Eles não foram medidos em campanhas
reais, e o ganho é uma estimativa.

**Mostre:** a [RN10](02-requisitos.md#rn10--o-ganho-esperado-de-uma-ação-soma-crescimento-e-perda-evitada) e
`ganho_em_centavos`, em [`servico_otimizacao.py`](../api/app/servico_otimizacao.py).

### Por que não testar todas as combinações?

Porque são muitas: cada parceiro pode receber uma das A ações ou nenhuma, o que dá (A+1)^N planos. Com 200
parceiros e 4 ações, são mais de 10^139. A equipe só testa todas nas campanhas muito pequenas, para conferir o
algoritmo.

**Mostre:** [`exaustivo.py`](../nucleo/gih_nucleo/exaustivo.py).

### Por que um algoritmo genético, e não um solver pronto?

Um solver de programação inteira pode **provar** que achou o ótimo, e o genético, não. A equipe assumiu essa troca
porque a disciplina avalia um núcleo próprio, que possa ser paralelizado e medido. Com um solver pronto, o trabalho
seria configurá-lo. Para diminuir o risco, o plano é comparado com o ótimo exato nos casos pequenos e com um teto
nos grandes.

**Mostre:** a [ADR-002](07-arquitetura-preliminar.md#adr-002--otimização-por-metaheurística-paralela-não-por-solver-exato).

### Como o genético funciona?

1. Cada partida começa com **48 planos**: os dois gulosos, que respeitam todas as restrições, e 46 sorteados.
2. Em cada uma das **150 gerações**, o melhor plano passa direto. Os outros 47 são filhos.
3. Para cada filho, dois torneios escolhem o pai e a mãe. Cada gene vem de um deles e pode sofrer mutação.
4. São **4 partidas** independentes, e vale o melhor plano entre elas.

**Mostre:** `otimizar`, em [`serial.py`](../nucleo/gih_nucleo/serial.py).

### Como ele respeita as restrições?

Pela forma de **comparar dois planos**. Um plano que cumpre tudo sempre vence um que não cumpre. Entre dois que
cumprem, vence o de maior ganho. Entre dois que não cumprem, vence o que está mais perto de cumprir. Não há uma
multa somada ao ganho. O peso dela seria arbitrário e, com o peso errado, o melhor plano poderia estourar o
orçamento.

Os dois gulosos cumprem as restrições, e o melhor plano nunca é perdido. Por isso, **se a campanha é possível, o
plano final respeita tudo**. Antes de gravar, a API confere as restrições de novo com outro código, que não usa a
conta da busca.

**Mostre:** `melhor` e `verificar_plano`, em [`problema.py`](../nucleo/gih_nucleo/problema.py), e a
[ADR-011](07-arquitetura-preliminar.md#adr-011--otimizador-genético-com-partidas-independentes-restrições-por-viabilidade-aritmética-inteira).

### E se as restrições não couberem juntas?

O sistema descobre **antes da busca**, com uma conta exata. Ele monta o menor conjunto de parceiros que cumpre as
cotas, todos com a ação mais barata. Se esse conjunto não cabe, nenhum plano cabe. A tela diz qual restrição
falhou e quanto falta, e nenhum plano é gerado (RN07).

Nos testes, essa conta dá a mesma resposta que testar todas as combinações, em 150 campanhas pequenas.

**Mostre:** [`viabilidade.py`](../nucleo/gih_nucleo/viabilidade.py) e `test_a_verificacao_e_exata`, em
[`test_viabilidade.py`](../nucleo/tests/test_viabilidade.py).

### Como vocês sabem que o plano é bom?

De três formas:

- **Nos casos pequenos**, o plano é comparado com o ótimo, achado ao testar todas as combinações. O genético
  chegou a ele em 75 de 75 recortes de 8 parceiros, nas duas bases medidas, e nas 40 campanhas dos testes.
- **Nos grandes**, o ótimo não é conhecido. A medição calcula um **teto**, um valor que nenhum plano passa. Na
  mediana, o plano ficou no máximo 5% abaixo dele. O pior caso ficou 17,7% abaixo. Isso não quer dizer que faltaram
  17,7%: o ótimo está em algum ponto entre o plano e o teto.
- **Sempre**, ele é pelo menos tão bom quanto os dois gulosos.

**Mostre:** a [medição do otimizador](medicoes/otimizador.md) e `test_o_genetico_chega_ao_otimo_da_enumeracao`, em
[`test_otimizador.py`](../nucleo/tests/test_otimizador.py).

### Um plano com uma cota a mais ganhou mais. Isso é um erro?

**Não é erro de conta, mas mostra um limite do genético.** Na base da demonstração, um plano com uma cota a mais teve
ganho esperado de R$ 164.429,38, e o mesmo plano sem ela, de R$ 164.274,44: R$ 154,94 a mais, ou 0,09%. Uma
restrição a mais nunca aumenta o melhor plano possível. Então, sem a cota, existia um plano melhor que a busca não
achou.

Isso pode acontecer porque **o algoritmo genético não garante o melhor plano possível**. Ele procura um plano bom
num tempo curto. Nos recortes pequenos, em que dá para conferir todas as combinações, ele achou o ótimo em 75 de 75.
Nos grandes, ficou na mediana até 5% abaixo do teto. Os dois planos cumprem todas as restrições, e outro código
conferiu o ganho de cada um.

**Mostre:** a comparação dos dois planos, na tela **Execuções**, e a pergunta anterior.

### Ele é muito melhor que um plano guloso?

**Depende das restrições, e às vezes empata.** Na medição com a base gerada, o ganho extra foi de 0% a 5,4%:

- Quando só o número máximo de ações apertava, houve **empate em todas as buscas**. O guloso já tinha chegado ao
  teto, e não dava para melhorar.
- Com cotas, o ganho extra foi de 0% a 4,0%.
- Quando só o orçamento apertava, foi de 0% a 5,4%.

Os dois gulosos erram em casos diferentes. No exemplo dos testes, o que escolhe por **ganho/custo** chega a 115, e o
ótimo é 195. O que escolhe só pelo **ganho** acerta esse exemplo, mas pode gastar o orçamento com poucas ações
caras. O genético começa com os dois e tenta melhorar.

**Mostre:** a [medição do otimizador](medicoes/otimizador.md) e `mochila`, em
[`conftest.py`](../nucleo/tests/conftest.py).

### Por que uma mutação por filho?

Porque, nos testes, uma foi melhor que duas ou quatro. Foram 120 buscas para cada taxa, em oito campanhas
sintéticas. Com uma mutação, o ganho foi **maior que com duas em 69 e igual em 51**. Contra quatro, o resultado foi
o mesmo. **Nenhuma busca foi pior** em nenhuma das duas comparações. Com quatro, a maioria das buscas não saiu do
plano guloso.

**Quase sem mutação, a diferença é menor.** Uma mutação foi melhor em 49 buscas, igual em 48 e **pior em 23**. Isso
mostra que boa parte da melhora vem do cruzamento.

**Mostre:** a [medição da mutação](medicoes/mutacao.md). Com as mesmas sementes, o resultado se repete.

### E por que 48 planos, 150 gerações e 4 partidas?

**O repositório não tem uma comparação com outros valores para esses três.** Só a mutação foi comparada. Com os
valores atuais, o otimizador cumpre as metas do RNF01 e do RNF02. Comparar os outros, um por vez, seria um próximo
passo.

**Mostre:** as constantes em [`serial.py`](../nucleo/gih_nucleo/serial.py).

---

## 5. O mesmo plano em quatro versões

### Como as quatro versões chegam ao mesmo plano?

Python, C++ serial, OpenMP e CUDA fazem **as mesmas contas sobre os mesmos dados**. Três escolhas garantem isso:

1. **O sorteio depende da posição, e não da ordem.** Cada número sai da semente, da partida, da geração, do
   indivíduo e do gene. Não importa qual thread calcula primeiro.
2. **As contas usam números inteiros.** O dinheiro está em centavos. Somar inteiros dá o mesmo resultado em
   qualquer ordem.
3. **Cada filho lê só a geração anterior**, e os empates são sempre decididos do mesmo jeito.

A CPU e a GPU ainda usam **as mesmas funções** de sorteio, torneio e comparação, compiladas para as duas. A
avaliação do plano é a exceção: na GPU, ela é dividida entre as threads. Por isso, os testes comparam a avaliação da
GPU com a do Python, plano a plano.

**Mostre:** `GIH_CPU_E_GPU`, em [`nucleo.hpp`](../nucleo/cpp/nucleo.hpp), e as funções de
[`genetico.hpp`](../nucleo/cpp/genetico.hpp).

### Por que não usar números com vírgula?

Porque, com eles, a ordem das somas pode mudar o resultado. Na GPU, as threads terminam em ordens diferentes. Uma
diferença mínima poderia mudar quem vence uma comparação e, com isso, o plano inteiro.

**Mostre:** a [ADR-011](07-arquitetura-preliminar.md#adr-011--otimizador-genético-com-partidas-independentes-restrições-por-viabilidade-aritmética-inteira).

### Como sortear em paralelo sem as threads se atrapalharem?

Um gerador comum guarda o último número para calcular o próximo. As threads teriam de se revezar, e a ordem mudaria
o sorteio. Aqui não há nada guardado: o **SplitMix64**, um gerador publicado, é aplicado à posição de cada sorteio.
Cada thread calcula o seu sem esperar as outras. Os testes comparam o gerador com os valores publicados e o C++ com
o Python.

**Mostre:** [`aleatorio.py`](../nucleo/gih_nucleo/aleatorio.py) e
[`test_aleatorio.py`](../nucleo/tests/test_aleatorio.py).

### Como isso é testado?

Os testes comparam **os genes, a avaliação e o número de gerações**, e não só o ganho:

- **C++ serial e OpenMP** contra o Python. O OpenMP é testado com vários números de threads.
- **GPU** contra o Python, com vários parâmetros, e contra o C++ serial, com 2.000 e 10.000 parceiros.

Os testes da GPU precisam de uma placa, e a CI não tem uma. Eles rodaram numa máquina da equipe, com a RTX 4060, e
estão no registro dos testes da versão 1.0.0. Quando o sistema está em uso, a CPU avalia de novo o plano que volta da
GPU, e o Python avalia o que volta do C++. Se algo não bater, o cálculo falha e nenhum plano é gravado.

**Mostre:** [`test_nativo.py`](../nucleo/tests/test_nativo.py), [`test_gpu.py`](../nucleo/tests/test_gpu.py) e
`_ler`, em [`nativo.py`](../nucleo/gih_nucleo/nativo.py).

---

## 6. OpenMP e GPU

### O que o OpenMP divide entre as threads?

**O cálculo dos filhos de uma geração.** As 4 partidas avançam juntas, e cada uma tem 47 filhos novos. São **188
tarefas independentes por geração**. Dividir só as partidas usaria no máximo 4 threads.

Cada thread que termina pega o próximo filho. É o `schedule(dynamic, 1)`. Na medição, ele foi melhor que dividir
tudo antes, porque uma thread atrasada não segura as outras.

**Mostre:** os dois `#pragma omp parallel for` de [`openmp.cpp`](../nucleo/cpp/openmp.cpp) e o adendo H53b da
[ADR-011](07-arquitetura-preliminar.md#adr-011--otimizador-genético-com-partidas-independentes-restrições-por-viabilidade-aritmética-inteira).

### Por que 8 threads não deixam tudo 8 vezes mais rápido?

Porque **nem tudo roda em paralelo**, e coordenar as threads também leva tempo. A cada geração, uma parte do código
copia o melhor plano de cada partida sozinha. Depois, todas as threads esperam a última terminar. É o que diz a
**lei de Amdahl**: a parte que não é paralela limita o ganho. As threads também dividem a memória do processador.

No cenário de referência, o ganho sobre o C++ serial foi de:

| Threads | Ganho | Ganho por thread |
|--:|--:|--:|
| 2 | 1,9x | 94% |
| 4 | 3,6x | 90% |
| 8 | **5,9x** | 74% |

**A medição não separa quanto cada causa pesa.**

**Mostre:** a coluna "Ganho por thread" da [medição do núcleo](medicoes/nucleo.md) e o laço das gerações, em
[`openmp.cpp`](../nucleo/cpp/openmp.cpp).

### Por que 8 threads, se o processador tem 16?

Ele tem **8 núcleos físicos**, e cada um atende duas threads. Com 16, o contêiner disputa a CPU com o Windows, e o
tempo varia muito. No cenário de referência, o ganho com 8 ficou entre 4,2x e 6,8x. Com 16, variou de **1,0x a
7,8x**. Com 10.000 parceiros, 16 foi mais rápido na mediana (8,4x contra 6,4x), mas também variou mais. A API usa
uma thread por núcleo físico, porque o tempo fica mais previsível.

**Mostre:** as tabelas da [medição do núcleo](medicoes/nucleo.md).

### O que o kernel da GPU faz?

Ele calcula **uma geração inteira**. Cada um dos 192 planos (4 partidas × 48) fica com um **bloco de 256 threads**:

1. **O bloco 0 de cada partida** copia o melhor plano da geração anterior.
2. Nos outros, **uma thread** faz os dois torneios e guarda o pai e a mãe na memória do bloco. As outras esperam.
3. **As 256 threads** montam o filho juntas. A thread 0 calcula os genes 0, 256, 512 e assim por diante; a thread 1,
   os genes 1, 257, 513...
4. **As mesmas threads avaliam o filho.** Cada uma soma a sua parte, e o bloco junta as somas.

A geração seguinte lê o que esta gravou. A CPU só manda executar uma geração depois da outra.

**Mostre:** `gerar_geracao`, em [`busca.cu`](../nucleo/cpp/busca.cu).

### Por que um bloco inteiro para cada plano?

Porque são só 192 planos por geração. Com uma thread para cada um, a maior parte da GPU ficaria parada. Com um
bloco, várias threads trabalham no mesmo plano e leem **genes vizinhos** na memória, o que é mais rápido.

O 256 é múltiplo de 32, o tamanho do warp, e a soma depende disso. **Não há uma medição com outros tamanhos de
bloco.**

**Mostre:** o adendo H54b da
[ADR-006](07-arquitetura-preliminar.md#adr-006--toolchain-nativo-compilar-com-nvcc-e-msvc-não-mais-por-nvrtc).

### Como 256 threads somam sem errar o resultado?

A soma tem duas etapas. Dentro de cada warp, as 32 threads juntam os valores entre si, com `__shfl_down_sync`.
Depois, os resultados dos 8 warps passam pela memória do bloco e são somados. Entre uma etapa e outra,
`__syncthreads` faz todas esperarem. A contagem por categoria usa `atomicAdd`, para duas threads não perderem uma
soma ao mexer no mesmo contador.

**Mostre:** `somar_no_bloco` e `avaliar_no_bloco`, em
[`gpu_avaliacao.cuh`](../nucleo/cpp/gpu_avaliacao.cuh).

### Por que a população fica na GPU?

Porque transferi-la custa caro. No primeiro teste em C++ com a GPU (H47), com 65.536 planos, a transferência
tomava **88% do tempo**. Agora ela é criada na GPU e fica lá. A CPU envia a campanha e os dois planos gulosos. De
volta, vêm as avaliações da última geração e o plano vencedor, se ele não for um dos gulosos.

São duas áreas de memória: uma com a geração atual e outra com a seguinte. No fim de cada geração, elas trocam de
papel sem copiar nada.

**Mostre:** `otimizar_na_gpu`, em [`busca.cu`](../nucleo/cpp/busca.cu), e a
[ADR-006](07-arquitetura-preliminar.md#adr-006--toolchain-nativo-compilar-com-nvcc-e-msvc-não-mais-por-nvrtc).

### Como a busca para no limite de tempo se a GPU trabalha sozinha?

A CPU manda a geração executar e continua sem esperar o resultado. Sem controle, mandaria as 150 de uma vez, e o
limite de 120 segundos não funcionaria. Por isso, ficam **no máximo quatro gerações na fila**. Antes de enviar
outra, a CPU espera a mais antiga terminar e olha o relógio. Se o tempo acabou, o sistema entrega o melhor plano até
ali, marcado como parcial.

**Mostre:** `NA_FILA` e `Marcos`, em [`busca.cu`](../nucleo/cpp/busca.cu).

### E se o computador não tiver GPU, ou ela falhar?

O sistema funciona igual, só muda o tempo. Antes de calcular, a API pergunta ao executável quais modos existem. Se
não há GPU, ela usa o CPU paralelo, e a tela diz por quê. Se a GPU falha no meio do cálculo, a API refaz tudo na CPU
e avisa. **O plano é o mesmo** (RNF06), desde que o cálculo termine dentro do limite de tempo.

**Mostre:** `escolher` e `_buscar`, em [`servico_otimizacao.py`](../api/app/servico_otimizacao.py).

### Por que o C++ é um programa separado, e não parte da API?

Porque uma falha grave na GPU derruba só o cálculo, e a API continua funcionando. A campanha entra como texto e o
plano volta como texto, o que leva cerca de 2 ms no cenário de referência. O custo dessa escolha é **iniciar a GPU
de novo em todo cálculo** (cerca de 0,2 s). Um processo sempre aberto evitaria isso, mas a API teria de cuidar dele.

**Mostre:** a [ADR-012](07-arquitetura-preliminar.md#adr-012--o-núcleo-é-um-executável-dentro-da-imagem-da-api-chamado-por-processo).

---

## 7. O benchmark

### Vale a pena usar a GPU?

**Depende do tamanho da campanha.** Só o laço da busca é sempre mais rápido na GPU. Mas ela gasta cerca de 0,2 s
para começar, e isso pesa nas campanhas menores:

| Parceiros | OpenMP | GPU, só o laço | GPU, a busca inteira | Quem termina antes |
|--:|--:|--:|--:|---|
| 500 | 14,3 ms | 4,8 ms | 190 ms | OpenMP |
| 2.000 | 54,5 ms | 7,3 ms | 195 ms | OpenMP |
| 10.000 | 251 ms | 27,0 ms | 231 ms | GPU, por pouco (1,1x) |

**Contra o C++ serial**, a busca inteira na GPU foi de 0,4x com 500 parceiros (mais lenta), 1,6x com 2.000 e 6,9x com
10.000.

**Na escala prevista para a operação, de cerca de 100 parceiros, a CPU basta.** O cenário grande serve para estudar o
paralelismo, como a seção 4.3 da arquitetura explica. Cumprir a meta do RNF02 (106x contra o Python) **não quer
dizer** que a GPU seja sempre a melhor opção.

**Mostre:** a seção "A busca inteira na GPU" da [medição do núcleo](medicoes/nucleo.md) e a
[seção 4.3 da arquitetura](07-arquitetura-preliminar.md#43-cenário-de-referência-do-benchmark).

### Então por que o modo automático escolhe a GPU?

Porque a diferença é de décimos de segundo, que quase não se percebe na tela, e a GPU compensa nas campanhas
maiores. **O automático não promete o mais rápido.** A tela **Campanha** diz só que ele usa a GPU, se houver, e senão o
CPU paralelo. O gestor pode escolher outro modo e, se escolher a GPU, vê o aviso de que ela compensa nas campanhas
grandes. A tela **Benchmark** explica quando a GPU não ganha e por quê.

**Mostre:** `ORDEM`, em [`servico_otimizacao.py`](../api/app/servico_otimizacao.py), e o adendo H54c da
[ADR-012](07-arquitetura-preliminar.md#adr-012--o-núcleo-é-um-executável-dentro-da-imagem-da-api-chamado-por-processo).

### Por que comparar também com o C++ serial?

Porque os 106x juntam **duas coisas**: a troca de Python por C++ e o uso da GPU. Só passar para C++, sem
paralelismo, já deixou o cálculo **76x** mais rápido na medição da H53a. Para ver só o ganho do paralelismo, a
comparação justa é com o C++ serial. Por isso, o benchmark mostra as duas.

**Mostre:** as quatro colunas da tela **Benchmark** e a
[ADR-012](07-arquitetura-preliminar.md#adr-012--o-núcleo-é-um-executável-dentro-da-imagem-da-api-chamado-por-processo).

### O Python é lento de propósito?

Ele usa Python puro, **por decisão da equipe**, e segue o algoritmo passo a passo. É a referência para conferir as
outras versões. Com o NumPy, parte das contas rodaria em código já compilado. Essa versão provavelmente seria mais
rápida, e o ganho contra o Python seria menor, mas **não há uma medição dela**. Os ganhos contra o C++ serial não
dependem dessa escolha.

**Mostre:** o começo de [`serial.py`](../nucleo/gih_nucleo/serial.py).

### Como vocês mediram?

Na medição do núcleo:

- **No contêiner**, que é onde o sistema roda.
- **Uma rodada de aquecimento**, que não conta, e depois 15 rodadas, com os modos se alternando. Se a máquina
  oscilar, isso afeta todos.
- **Mediana e faixa**, e não só o melhor tempo.
- **O plano é comparado em toda rodada.** Se algum for diferente, o relatório não é gravado.

Na tela **Benchmark**, quem usa escolhe de 1 a 10 repetições, e o padrão são 3. Ela mostra a **média e o desvio
padrão**. O Python roda num processo separado, para a API não deixá-lo mais lento. Se outro cálculo rodar ao mesmo
tempo, a tela avisa.

**Mostre:** o começo de [`medir_nucleo.py`](../scripts/medir_nucleo.py) e
[`servico_benchmark.py`](../api/app/servico_benchmark.py).

### Por que os números da tela são diferentes dos do documento?

Os tempos mudam com a máquina, com o momento e com o que mais está rodando. Além disso, a tela mostra a média, e o
documento, a mediana. Os **248 ms** incluem abrir o programa e conferir o plano. A tela mostra só o tempo da busca,
que na GPU inclui o início da placa. **O ganho do plano tem de ser o mesmo nos quatro modos**, e a tela avisa se
houver uma diferença de mais de 2%.

**Mostre:** as linhas **Uplift do plano** e **Diferença para o Python**, na tabela da tela **Benchmark**. *Uplift* é
o ganho esperado.

---

## 8. O modelo preditivo

### O que a rede prevê, e com quais dados?

Ela tem **duas saídas**: o faturamento da próxima semana e a chance de o parceiro estar em risco nela. Para isso,
usa as **últimas quatro semanas** do parceiro: faturamento, pedidos, ticket médio, tendência, posição no ranking,
categoria e tempo na rede.

"Em risco" segue a mesma regra dos segmentos (RN09). Assim, a rede e o painel nunca usam ideias diferentes de queda.

**Mostre:** `NUMERICAS`, em [`variaveis.py`](../modelo/gih_modelo/variaveis.py).

### Por que uma rede tão pequena?

Porque há poucos dados. Com 500 parceiros e 12 semanas, são alguns milhares de exemplos, e uma rede grande poderia
decorar o treino. São duas camadas de 32 neurônios. Em até 300 épocas, o treino para quando passa 20 sem melhorar
na validação. **Não há uma medição com outros tamanhos de rede.**

**Mostre:** [`rede.py`](../modelo/gih_modelo/rede.py) e as constantes de [`treino.py`](../modelo/gih_modelo/treino.py).

### Como vocês garantem que ela não vê o futuro?

Os dados são separados **por data, e não por sorteio**. A semana mais recente testa, a anterior valida e as outras
treinam. A média e o desvio das variáveis também saem só do treino. Um teste muda os dados da última semana e
confere que os exemplos anteriores continuam iguais.

**Mostre:** `test_nenhuma_amostra_anterior_enxerga_o_periodo_seguinte`, em
[`test_variaveis.py`](../modelo/tests/test_variaveis.py).

### Ela é melhor que uma conta simples?

**Sim, por pouco no faturamento.** No teste com 500 parceiros (a mediana de 15 treinos):

| O que se mede | Rede | Melhor conta simples |
|---|--:|--:|
| Erro médio do faturamento (MAPE) | **9,8%** | 10,2% |
| Erro da chance de risco (Brier) | **0,105** | 0,122 |
| Erro de calibração | 0,042 | **0,003** |

Nas duas primeiras linhas, que decidem se a rede entra em uso, ela venceu em **15 de 15 treinos**. A vantagem
mediana no faturamento foi de 0,6 ponto percentual. **Na calibração, ela perdeu.** As chances que ela dá ficam mais
longe da proporção real, mas separam melhor quem fica em risco de quem não fica. Com 5.000 parceiros, o erro de
calibração dela caiu para 0,010, e o da conta simples foi de 0,001.

**Mostre:** a [medição do modelo](medicoes/modelo.md) e a tela **Modelo**.

### E se a rede for pior que a conta simples?

**Ela não entra em uso.** A rede nova só entra se vencer nas **duas** saídas: no faturamento e no risco. Se não
vencer, a versão anterior continua. Se não houver uma anterior, as previsões usam a melhor conta simples, e a tela
informa isso. Quando a versão nova não entra em uso, o resultado do treino mostra o motivo.

**Mostre:** a [RN09](02-requisitos.md#rn09--queda-prevista-é-entrar-em-risco-e-o-modelo-exige-histórico) e a tela
**Modelo**.

### Os dados são sintéticos. O que o resultado prova?

Prova que **o processo funciona**: a rede aprende os padrões da base, a separação por data evita usar o futuro e a
comparação com as contas simples é justa. **Não prova que ela acertaria numa rede real.** O gerador cria parceiros
em alta, em queda, estáveis, instáveis e novos, com sazonalidade e variação. Numa rede real, o comportamento pode
ser outro, e seria preciso treinar e medir de novo. A equipe usa dados sintéticos para não expor dados reais.

**Mostre:** o começo de [`gerar_dados_sinteticos.py`](../scripts/gerar_dados_sinteticos.py).

### Por que treinar na CPU, se há GPU?

Porque a rede é pequena. Com 500 parceiros, o treino leva cerca de **1 segundo** numa thread e, com 5.000, cerca
de 7,5. Na CPU, ele também se repete: os mesmos dados e a mesma semente dão as mesmas métricas. Além disso, o
sistema precisa funcionar sem GPU.

**Mostre:** a [ADR-010](07-arquitetura-preliminar.md#adr-010--modelo-preditivo-pacote-próprio-treino-em-segundo-plano-pesos-no-banco)
e `test_mesma_base_e_mesma_semente_dao_as_mesmas_metricas`, em [`test_treino.py`](../modelo/tests/test_treino.py).

---

## 9. O assistente e as mensagens

### O que o modelo de linguagem faz?

Ele escreve o texto das mensagens, entende de que assunto é a pergunta e pode reescrever a resposta em texto
corrido. **Ele não calcula nada.** Os números vêm da API, das mesmas contas usadas nas telas (RN08).

**Mostre:** a [ADR-013](07-arquitetura-preliminar.md#adr-013--o-modelo-de-linguagem-é-local-opcional-e-não-escreve-número-sem-origem)
e [`redator.py`](../api/app/redator.py).

### Por que um modelo local?

Porque os dados não saem da máquina, não há custo por uso, e a avaliação não depende de um serviço de fora. O
`qwen2.5:7b` tem licença Apache 2.0 e cabe na placa de 8 GB junto com o otimizador. Com ele já carregado, uma
resposta levou cerca de 9 s na medição. Ele não foi comparado com serviços pagos, que as regras do projeto não
permitem.

**Mostre:** as alternativas da
[ADR-013](07-arquitetura-preliminar.md#adr-013--o-modelo-de-linguagem-é-local-opcional-e-não-escreve-número-sem-origem).

### Como vocês impedem que ele invente um número?

**Não basta pedir no texto: quem garante é o código.** A API compara cada número escrito pelo modelo com os dados
enviados a ele. Também confere se "subiu" e "caiu" estão certos e, no assistente, se a unidade existe nos dados. Se
algo não bate, o texto é descartado e entra o que o código montou, com os números certos.

Nas 18 perguntas feitas para ele errar, **11 textos foram recusados**, e nenhuma resposta saiu com número
inventado.

**Mostre:** [`guarda_numerica.py`](../api/app/guarda_numerica.py) e a
[medição do assistente](medicoes/assistente.md).

### E se a pergunta não tiver resposta no sistema?

O assistente diz que não tem base para responder. Isso inclui contas novas, causas ("por que caiu?") e dados que o
relatório não traz, como lucro. Na medição, ele se recusou a responder a **20 de 20** perguntas desse tipo. Uma
pergunta escrita de uma forma que a equipe não previu ainda pode escapar e receber a resposta de outra pergunta.
Mesmo assim, os números vêm dos dados.

**Mostre:** a [medição do assistente](medicoes/assistente.md).

### O que ele ainda pode errar?

**O sentido de uma frase que não tem número.** O modelo pode escrever "bom desempenho" para um parceiro estável, e
a conferência dos números não percebe. Por isso, **nenhuma mensagem é liberada sem a aprovação de um gestor**
(RN06). O assistente não tem essa aprovação: ele só responde perguntas de um catálogo fechado.

**Mostre:** a tela **Aprovação** e a
[RN06](02-requisitos.md#rn06--nenhuma-mensagem-sai-sem-aprovação-humana).

### O sistema funciona sem ele?

Sim. Ele é opcional e só sobe com o perfil `assistente`. Sem ele, as mensagens usam textos fixos escritos pela
equipe, com os mesmos dados. A tela **Assistente** informa que ele está indisponível, e o resto do sistema funciona
normalmente.

**Mostre:** [`docker-compose.yml`](../docker-compose.yml), no serviço `ollama`.

---

## 10. Sistema, segurança e testes

### Por que essas tecnologias?

- **C++, OpenMP e CUDA** no núcleo, porque ali o desempenho e o controle da memória importam.
- **Python** na API, na IA e nos scripts. FastAPI cria a documentação da API a partir do código, e PyTorch treina a
  rede.
- **PostgreSQL** guarda o histórico e garante regras como a de um só otimizador por vez.
- **React** fica só na interface. A disciplina pede que o núcleo não seja em JavaScript.

**Mostre:** a [seção 2 da arquitetura](07-arquitetura-preliminar.md#2-stack).

### Quem decide o que cada perfil pode fazer?

**Sempre o servidor.** Esconder um botão não protege nada, porque quem acessa o sistema pode chamar a API direto. Toda
rota diz quem pode usá-la, e um teste chama **todas as rotas com todos os perfis**. Uma rota nova sem permissão
definida reprova os testes.

**Mostre:** [`test_autorizacao.py`](../api/tests/test_autorizacao.py).

### Como as senhas e as sessões são protegidas?

- **Senhas:** o banco guarda só o hash, feito com Argon2, que é lento de propósito para dificultar a adivinhação.
- **Tentativas:** depois de 5 falhas da mesma origem, o login fica bloqueado por um tempo. A resposta é a mesma para
  um usuário que não existe e para uma senha errada.
- **Sessões:** o navegador guarda um código aleatório, e o banco, só o hash dele. Sair encerra a sessão na hora.
  Trocar a senha encerra as **outras** sessões da pessoa, e desativar a conta encerra todas. Com um token JWT comum, o
  acesso só acabaria quando ele vencesse.
- **Troca da própria senha:** cada senha atual errada fica na auditoria. Cinco erros seguidos encerram só aquela
  sessão, e ninguém mais é bloqueado.
- **Envios grandes:** a API guarda no máximo 2 MB de cada envio, mesmo sem login. O resto é descartado.

**Mostre:** a [ADR-007](07-arquitetura-preliminar.md#adr-007--sessão-com-estado-no-servidor-não-token-autocontido)
e a [seção 8 da arquitetura](07-arquitetura-preliminar.md#8-segurança).

### Quantos parceiros o painel aguenta?

A carga máxima do RNF04 é de **10.000 parceiros e 52 semanas**, e ela foi testada em duas partes:

- **A importação:** as 52 semanas entraram pela API, uma de cada vez. Os **489.510 registros** ficaram iguais aos da
  origem, e cada semana levou uns 3 segundos.
- **As consultas:** todas as consultas medidas do painel, dos relatórios, da lista e da busca terminaram bem antes da
  meta de 2 s. A mais lenta levou **116 ms**, na mediana.

**O limite:** as medições usam a API e o banco, mas **não contam a rede nem o tempo do navegador**. Elas também
foram feitas uma chamada de cada vez, e não com muitas pessoas ao mesmo tempo.

**Mostre:** a [medição da importação](medicoes/importacao-10000-52.md), a
[das consultas](medicoes/painel-10000-52.md) e o RNF04, na [rastreabilidade](11-rastreabilidade.md).

### O que os testes cobrem?

Na versão 1.0.0, são **2.745 testes** da API, do modelo, do otimizador e da interface. Os 5 pulados precisam
do modelo de linguagem de verdade, que as suítes não usam. Ele foi conferido na rodada final e é medido à parte, na
[medição do assistente](medicoes/assistente.md). Além deles, há 78 casos executados pela tela, testes de ponta a
ponta e a instalação do zero. A cada Pull Request, a CI roda os testes que não precisam de GPU nem do modelo de
linguagem.

**Nenhum conjunto de testes prova que não há defeitos.** Alguns só apareceram na tela, depois que todos os testes
tinham passado. As correções da revisão da Sprint 11 estão registradas.

**Mostre:** o [registro dos testes](entrega/evidencias/sprint12/testes.txt), o [plano de testes](12-plano-de-testes.md)
e a [revisão do código](17-revisao-do-codigo.md).

### O que ainda não está pronto?

As limitações da 1.0.0, cada uma com o motivo, estão no
[Manual Técnico](16-manual-tecnico.md#limitações-conhecidas). Dos 30
requisitos não funcionais, **24 estão atendidos, 5 em parte e 1 em aberto** (a instalação por outro integrante). A
[rastreabilidade](11-rastreabilidade.md) diz o que falta em cada um. Entre as limitações do sistema:

- Dois cadastros feitos no mesmo instante ainda podem criar o mesmo nome com grafias diferentes. Nesse caso, a
  importação recusa as linhas desse nome, em vez de escolher um dos dois (RN12).
- O sistema tem uma só instância da API, e não é possível rodar várias ao mesmo tempo. Os cálculos em segundo
  plano dependem dela.
- O sistema não envia as mensagens nem busca dados nos aplicativos de delivery. Isso ficou fora do escopo.

---

## 11. O trabalho da equipe

Aqui, responda **com o que aconteceu de verdade**. Confira a situação na véspera, porque ela pode mudar.

### Como vocês dividiram o trabalho?

Cada pessoa tem um papel e é responsável por algumas pastas, e o GitHub pede a revisão dela quando algo muda ali. **O
núcleo ficou com uma pessoa só.** A equipe registrou esse risco (R4) no cronograma. As decisões estão nas ADRs, e a
apresentação da seção 3 serve para os outros integrantes também entenderem o núcleo.

**Mostre:** a [equipe e os papéis](06-equipe-e-processo.md), o [cronograma](05-cronograma.md) e o
[`CODEOWNERS`](../.github/CODEOWNERS).

### Os Pull Requests foram revisados por outra pessoa?

O pedido de revisão foi feito na maioria deles. **Quando este documento foi escrito, em 30/11, nenhum tinha a
aprovação de outro integrante registrada no GitHub.** A regra do projeto pede essa aprovação (RNF25), e a pendência
está registrada. A proteção da `main` pede uma aprovação, mas não vale para administradores.

**Mostre:** a seção "O que falta cumprir" de [`docs/06`](06-equipe-e-processo.md#3-definition-of-done) e o RNF25, na
[rastreabilidade](11-rastreabilidade.md). Antes, confira a situação atual no GitHub.

### Vocês usaram IA para programar?

**Sim, e o projeto diz isso abertamente.** O [`CLAUDE.md`](../CLAUDE.md) traz as regras do projeto, que valem para
pessoas e para assistentes de IA. Quem assina o commit precisa ler e entender o que enviou. Conte **como você
usou**, com um exemplo, o que conferiu e o que precisou corrigir. Esse uso é diferente do assistente do sistema, que
roda na própria máquina.

**Mostre:** o começo e a seção 6 do [`CLAUDE.md`](../CLAUDE.md).

### O que você fez?

Cada integrante prepara a **própria** resposta:

1. Escolha **duas contribuições** suas e separe o link do commit, do Pull Request ou da issue.
2. Explique que problema cada uma resolve e **por que foi feita assim**.
3. Diga **como você conferiu** que funcionava.
4. Conte algo que deu errado e o que você aprendeu.

Fale só do que você fez e consegue explicar. Se a contribuição foi em conjunto, diga qual foi a sua parte.

### O que vocês fariam diferente?

Cada pessoa pode ter a sua resposta. O repositório mostra três atrasos que a equipe pode comentar:

- **A revisão por colegas** foi pedida, mas até 30/11 nenhuma aprovação tinha sido registrada.
- **A apresentação do núcleo** estava prevista para as sprints semanais 10 e 11, que terminaram em setembro. Ela foi
  remarcada para antes dos vídeos.
- **A instalação por outro integrante** (H72) e **o teste do manual por alguém de fora** (RNF20) ficaram para o fim.

---

## 12. Na véspera

- [ ] O núcleo foi apresentado, e outro integrante respondeu às seis perguntas da seção 3 sem ler as respostas
- [ ] Cada integrante preparou as duas contribuições da seção 11
- [ ] A equipe combinou quem começa a resposta de cada assunto, mas todos leram as outras seções
- [ ] O sistema está no ar com a GPU e o assistente, e os links da seção 2 abrem
- [ ] A equipe conferiu de novo a situação das revisões, da H72 (#164) e do teste do manual (#301)
- [ ] Quem vai mostrar o benchmark já o executou nessa máquina e sabe explicar o resultado
