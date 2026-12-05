# Roteiro do vídeo horizontal (YouTube)

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 1.0 — 05/12/2026 · o vídeo publicado, com os tempos medidos nele · H74 (#166)

| | |
|---|---|
| **Formato** | 16:9, 1920×1080, 30 quadros por segundo, **8min14s**. O limite é de 10 minutos |
| **Publicado** | [No YouTube](https://www.youtube.com/watch?v=SB7pf32hmWs), público, em 05/12/2026 |
| **Ideia** | **Uma apresentação técnica.** O sistema real fica em primeiro plano, com zoom no que a fala cita. As animações explicam só o que a tela não mostra: o caminho dos dados, a arquitetura, o algoritmo genético e o CUDA |
| **Som** | Narração em voz gerada no ElevenLabs, lendo o texto deste roteiro, com uma música calma da Mixkit mais baixa que a voz e efeitos sonoros CC0 discretos. As falas aparecem escritas numa faixa embaixo da tela, e as legendas também foram enviadas ao YouTube |
| **O que mostra** | O sistema na versão 1.0.0, na base de demonstração, com **dados fictícios** |

## O que mudou da versão 0.2

- **15 capítulos, e não 14.** A abertura com a equipe e o problema viraram dois capítulos, para que o problema
  comece num ponto próprio da barra do vídeo.
- **8min14s, e não 9min30s.** A narração saiu mais curta que a estimativa, e nenhum capítulo foi cortado.
- **A narração é uma voz gerada no ElevenLabs**, e não a de um integrante. A equipe decidiu assim em 04/12.
- **Os números são os da gravação horizontal de 03/12**, na versão 1.0.0: o benchmark Nº 4, o plano Nº 4 e o
  treino Nº 2. Não são os do vídeo vertical, que mediu a corrida numa execução própria (o benchmark Nº 5).

## Regras

- **O vídeo não inventa clientes, vendas nem resultados.** O GIH ainda não foi usado por uma rede de verdade.
- **O sistema é real, e os dados são fictícios.** A fala e os créditos dizem isso.
- **Cada número falado é o que aparece na tela**, da mesma execução, com o tamanho do problema.
- **Toda espera cortada leva o aviso "tempo reduzido" na tela.** O começo e o resultado são da mesma execução.
- **"O mesmo plano"** só aparece porque a execução gravada deu o mesmo ganho nas quatro versões, com 0,00% de
  diferença.
- **Quem ganhou a corrida ganha no vídeo:** foi o OpenMP, e não a placa de vídeo.
- **A previsão e o ganho são estimativas.** A fala diz isso, e a tela mostra a etiqueta "Estimativa".
- **Não aparecem** senhas, caminhos do computador, notificações ou dados pessoais. Os nomes dos integrantes só
  aparecem na abertura e nos créditos.

## O resumo

Os tempos são os do vídeo publicado. Cada capítulo é um ponto da lista de capítulos da descrição do YouTube.

| # | Cena | Começa em | Duração |
|--:|---|--:|--:|
| 1 | Abertura | 0:00 | 19 s |
| 2 | O problema | 0:19 | 30 s |
| 3 | A solução | 0:49 | 20 s |
| 4 | A arquitetura e as tecnologias | 1:09 | 39 s |
| 5 | A importação do relatório | 1:48 | 23 s |
| 6 | O painel e os segmentos | 2:11 | 26 s |
| 7 | Um parceiro em risco | 2:37 | 24 s |
| 8 | O modelo preditivo | 3:01 | 31 s |
| 9 | A campanha e o otimizador | 3:32 | 62 s |
| 10 | A comparação de planos | 4:34 | 13 s |
| 11 | O CUDA e o benchmark | 4:47 | 87 s |
| 12 | As mensagens e a aprovação | 6:14 | 33 s |
| 13 | O assistente | 6:47 | 25 s |
| 14 | Os perfis e a auditoria | 7:12 | 16 s |
| 15 | Resultados, diferenciais e créditos | 7:28 | 46 s |
| | **Total** | | **8min14s** |

## As cenas

Cada fala é a da narração, como aparece na legenda.

| Tempo | Na tela | Narração |
|--:|---|---|
| **0:00** | **Abertura.** O GIH e "Grupo 18 · Fábrica de Software + Tópicos Avançados · UNINASSAU 2026.2". Depois, os cinco nomes, com o papel de cada um | Este é o GIH, o Growth Intelligence Hub. Somos o Grupo 18, e este é o nosso projeto integrador de Fábrica de Software e Tópicos Avançados, na UNINASSAU. A seguir, o sistema funcionando, do relatório da semana até a mensagem aprovada. |
| **0:19** | **O problema.** O ranking do painel rola para baixo e passa do 15º lugar. Uma linha marca o fim do Top, com a etiqueta "Cauda longa: 485 de 500" | Numa rede de delivery, o time comercial acompanha de perto os maiores parceiros: o Top 15. Nesta base de demonstração, com dados fictícios, são 500 parceiros. Os outros 485 formam a cauda longa, e podem passar semanas sem atenção. Quando alguém percebe que um deles está caindo, pode ser tarde. E, quando surge uma verba de campanha, fica a pergunta: em quem investir? |
| **0:49** | **A solução.** Uma animação do caminho dos dados: o relatório, o ranking e os segmentos, a previsão (tracejada, com a palavra "Estimativa"), o plano, a mensagem e a aprovação de uma pessoa | O GIH responde a essa pergunta com dados. Ele lê o relatório da semana, ordena e classifica os parceiros, prevê quem pode cair e monta o plano da campanha dentro da verba. Depois, escreve as mensagens para os parceiros escolhidos. E a decisão final é sempre de uma pessoa. |
| **1:09** | **A arquitetura.** O diagrama, montado peça por peça. Duas chaves coloridas separam o que vem de cada disciplina | Por dentro, o GIH junta as duas disciplinas. De Fábrica de Software vêm a interface em React, a API em Python com FastAPI, o banco PostgreSQL, os testes, a integração contínua e a documentação. De Tópicos Avançados vêm a rede neural, treinada por nós com PyTorch, e o otimizador, também nosso, escrito em C++, com OpenMP para os núcleos do processador e CUDA para a placa de vídeo. Um modelo de linguagem, rodando na própria máquina, ajuda com os textos. Tudo sobe com Docker, e nenhum dado sai para serviços de fora. |
| **1:48** | **A importação**, com o perfil Analista. A prévia, e a câmera se aproxima da linha recusada e do motivo | Tudo começa com o relatório da semana. Antes de gravar, o sistema mostra uma prévia: três linhas reconhecidas e uma recusada. Nesta, o faturamento pode ser lido como R$ 59 ou como R$ 59 mil. Em vez de adivinhar, o sistema recusa a linha e explica como corrigir. |
| **2:11** | **O painel**, com o perfil Gestor. Os indicadores, quem entrou e quem saiu do Top e o ranking. Um realce no 1º lugar, com a etiqueta "Em risco" | No painel, a gestora vê 500 parceiros ativos, 104 em risco, e quem entrou e quem saiu do Top 15. No ranking, um detalhe: o primeiro lugar, o Ponto Azul 2, caiu 15%. Por isso, ele aparece como em risco, e não como Top. É de propósito. A regra dá prioridade ao risco, para o time agir antes que o parceiro saia de lá. |
| **2:37** | **Um parceiro em risco.** A lista de parceiros, pelo maior risco. Depois, a ficha do Ponto Dourado: a linha cheia do que foi medido e o trecho tracejado da previsão | Na lista de parceiros, dá para ordenar pelo risco de queda. O primeiro é o Ponto Dourado. Na ficha, o que foi medido aparece em linha cheia. A previsão aparece tracejada, com a palavra Estimativa, para ninguém confundir as duas. Pelo modelo, a chance de ele estar em risco no próximo período é de 65%. |
| **3:01** | **O modelo.** O treino na tela Modelo. Ao lado, um cartão com os erros deste treino: a rede, a média móvel e o último valor | Essa previsão vem de uma rede neural pequena, treinada pela equipe. Ela é testada numa semana que não viu no treino, e só entra em uso se errar menos que as contas simples, no faturamento e no risco. Neste treino, o erro médio do faturamento foi de 9,2%, contra 10% da média móvel. A vantagem é pequena, e a tela mostra isso. O treino levou menos de 2 segundos, e a nova versão entrou em uso. |
| **3:32** | **A campanha.** Os parâmetros, uma animação curta do algoritmo genético e o plano calculado. Depois, a campanha com R$ 900, sem solução | Agora, a parte principal do projeto: a campanha. A gestora define a verba e as regras: R$ 12 mil, até 45 ações, e pelo menos 30% delas na cauda longa. Com só 200 parceiros e 4 tipos de ação, já são mais de 10¹³⁹ planos possíveis. Não dá para testar todos. Por isso, o otimizador usa um algoritmo genético: cria planos, cruza os melhores, faz pequenas mutações e repete, geração após geração. O resultado: 45 ações, R$ 11.940, e 30 ações na cauda longa. O ganho esperado, uma estimativa, passa de R$ 164 mil: mais que o plano simples usado para comparar. E se a conta não fecha? Com R$ 900, o sistema avisa, antes da busca, que nenhum plano é possível, e diz quanto falta: R$ 360. |
| **4:34** | **A comparação** do plano Nº 2 com o Nº 4 | Dois planos também podem ser comparados lado a lado: o ganho, o custo e o que mudou para cada parceiro. O plano mais novo tem 21 ações a mais. |
| **4:47** | **O CUDA e o benchmark.** A animação do CUDA (os blocos, as threads e a população na placa); a gravação do benchmark, com o aviso "tempo reduzido"; a corrida das quatro versões; e o gráfico de escalabilidade | Aqui entra Tópicos Avançados: o processamento paralelo. O mesmo otimizador existe em 4 versões: em Python; em C++, com uma thread; com OpenMP, nos 8 núcleos do processador; e com CUDA, na placa de vídeo. Na placa, cada geração é um único kernel, com 192 blocos: um para cada plano novo. Em cada bloco, 256 threads montam o plano e somam o ganho e o custo. A população nasce na placa e fica lá até o fim. No primeiro teste, quando os planos iam e voltavam a cada geração, a transferência tomava 88% do tempo. No benchmark, com 2.000 parceiros: Python, 25,7 s. C++, 316 ms. OpenMP, 52 ms: o mais rápido, 491 vezes mais rápido que o Python. A GPU levou 206 ms, 198 só para iniciar a placa. A busca em si levou 8,5 ms. E o plano foi o mesmo nas 4 versões: cada sorteio depende da posição, e não da ordem das threads, e o dinheiro é somado em centavos inteiros. Com 10.000 parceiros, a GPU passa à frente, por pouco. Saber quando ela compensa também é um resultado. |
| **6:14** | **As mensagens.** A fila de aprovação, o aviso sobre R$ 999,99, a correção e a mensagem aprovada | O plano vira mensagens para os parceiros. Um modelo de linguagem, rodando na própria máquina, escreve o texto. Mas ele não calcula nenhum número: o código confere cada um contra os dados do parceiro. Aqui, quem editou a mensagem escreveu R$ 999,99, um valor que não está nos dados. O sistema avisa antes da aprovação. Com o valor corrigido, a gestora aprova. Nenhuma mensagem sai sem a aprovação de uma pessoa. |
| **6:47** | **O assistente.** A pergunta sobre o faturamento da rede, a resposta com a fonte e, depois, a pergunta sobre o dólar, com "Sem base para responder" | O assistente responde perguntas sobre os dados. Os números vêm das consultas do sistema, e a resposta mostra a fonte: cerca de R$ 1,84 milhão na última semana, uma queda de 0,12%. E quando a pergunta foge dos dados, como a cotação do dólar, ele não inventa. Diz que não tem base para responder. |
| **7:12** | **Os perfis e a auditoria.** O portal do parceiro (Meu desempenho) e a auditoria, com a conta do administrador | Cada perfil só abre o que pode, e quem confere isso é o servidor. O parceiro, por exemplo, vê apenas os próprios números. E as ações importantes ficam na auditoria: quem fez, o quê e quando. |
| **7:28** | **Os resultados**, cada um com a fonte; os três diferenciais; o limite; e os créditos: os cinco nomes e papéis, os professores, o link do GitHub, a voz e a música | Em números: 2.745 testes, e nenhuma falha. Os 56 requisitos funcionais, implementados. O melhor plano possível em 75 de 75 casos pequenos. E nenhum número inventado em 18 perguntas feitas para o assistente errar. Os nossos diferenciais: um otimizador próprio, em 4 versões que chegam ao mesmo plano; o medido nunca se confunde com o estimado; e a IA escreve, mas não calcula. O limite: os dados são fictícios. Com dados reais, o modelo precisa ser treinado e medido de novo. Somos o Grupo 18. O código e a documentação estão no GitHub. Obrigado! |

## De onde vem cada número

Os números das telas são os da gravação horizontal de 03/12, na base de demonstração da versão 1.0.0. Os do
último capítulo vêm dos registros do projeto, e o cartão do vídeo mostra a fonte de cada um.

| Na fala | De onde vem |
|---|---|
| Top 15 | O limiar do Top na base de demonstração: o painel mostra "Mobilidade Top 15" |
| 500 parceiros; 485 na cauda longa | O painel: 500 parceiros ativos. A cauda longa é quem está fora do Top no ranking ([RN11](../02-requisitos.md)): 500 − 15 = 485 |
| 3 linhas reconhecidas e 1 recusada; R$ 59 ou R$ 59 mil | A prévia da importação: 3 reconhecidas. A recusa diz que "59,808" pode ter casas decimais ou separador de milhar |
| 500 ativos, 104 em risco, quem entrou e saiu | Os indicadores do painel: 500, 104, e 2 entraram e 2 saíram |
| 1º lugar, Ponto Azul 2, caiu 15%, em risco | O ranking: 1º lugar, Em risco, −15,06% ([RN01](../02-requisitos.md): Em Risco vence Top) |
| Ponto Dourado, 65% | O 1º da lista pelo risco: probabilidade 0,6478, da rede-1. A tela mostra 65%. É uma **estimativa** |
| 9,2% contra 10%; menos de 2 s; a nova versão entrou | O treino Nº 2: erro médio da rede 0,0922 e da média móvel 0,0997 (a tela mostra 9,2% e 10,0%); 1,68 s; a rede-2 entrou em uso |
| R$ 12 mil, até 45 ações, 30% | Os parâmetros do plano Nº 4: verba de R$ 12.000,00, no máximo 45 ações, cota de 30% na cauda longa |
| Mais de 10¹³⁹ planos com 200 parceiros e 4 ações | (4 + 1)²⁰⁰ ≈ 6 × 10¹³⁹: cada parceiro recebe uma das 4 ações ou nenhuma ([visão do produto](../01-visao-do-produto.md)) |
| 45 ações, R$ 11.940, 30 na cauda longa, ganho acima de R$ 164 mil, acima do plano simples | O plano Nº 4: 45 ações, custo de R$ 11.940,00, 30 na cauda longa (o mínimo era 14), ganho de R$ 164.274,46 (**estimativa**), contra R$ 160.601,69 do guloso |
| Com R$ 900, faltam R$ 360 | O plano Nº 5: as cotas mínimas exigem pelo menos R$ 1.260,00, acima da verba de R$ 900,00 |
| 21 ações a mais | A comparação: o plano Nº 2 com 24 ações e o Nº 4 com 45 |
| 192 blocos, 256 threads, a população na placa, 88% | O núcleo: 4 partidas × 48 = 192 blocos por geração e 256 threads por bloco ([`busca.cu`](../../nucleo/cpp/busca.cu)). Os 88% são do primeiro teste, em que a população ia e voltava a cada geração ([`RESULTADO.md`](../../nucleo/spike/RESULTADO.md)) |
| 8 núcleos | O ambiente do benchmark Nº 4: 8 threads, uma por núcleo físico |
| 25,7 s; 316 ms; 52 ms; 491 vezes | O benchmark Nº 4 (2.000 parceiros, 5 ações, média de 3 execuções): 25,68 s, 315,7 ms e 52,4 ms. 25,68 s ÷ 52,4 ms = 490,5; a tela mostra 491x |
| GPU 206 ms, 198 de início, 8,5 de busca | O benchmark Nº 4: 206,4 ms, dos quais 197,9 ms para criar o contexto da placa. A tela diz que a busca em si leva 8,5 ms |
| O mesmo plano | O benchmark Nº 4: R$ 202.171,25 nos 4 modos, com 0,00% de diferença |
| Com 10.000 parceiros, a GPU passa à frente | A escalabilidade do benchmark Nº 4: GPU com 223,7 ms e OpenMP com 240,2 ms |
| R$ 999,99 | A fila de aprovação: o aviso "Números que não vieram dos dados: R$ 999,99". Depois da correção, nenhum, e a mensagem foi aprovada |
| Cerca de R$ 1,84 milhão, queda de 0,12% | A resposta do assistente: R$ 1.839.707,96, uma queda de 0,12%. A pergunta do dólar teve abstenção |
| 2.745 testes, nenhuma falha | A rodada de testes da versão 1.0.0: 2.740 passaram, 5 foram pulados e nenhum falhou ([`testes.txt`](../entrega/evidencias/sprint12/testes.txt)) |
| 56 requisitos funcionais | [A rastreabilidade](../11-rastreabilidade.md): 56 de 56 requisitos funcionais implementados |
| 75 de 75 casos pequenos | [A medição do otimizador](../medicoes/otimizador.md): recortes de 8 parceiros, comparados com o ótimo da enumeração |
| Nenhum número inventado em 18 perguntas | [A medição do assistente](../medicoes/assistente.md): 0 em 18 |

## A publicação

| | |
|---|---|
| **Título** | GIH: BI, previsão e otimização com CUDA \| Projeto integrador |
| **Descrição** | O que o GIH faz, os 15 capítulos com os tempos, os números do benchmark com o tamanho do problema, os resultados, o limite, o link do GitHub, a equipe com os papéis, os dois professores e os créditos do som |
| **Legendas** | O arquivo das legendas, em português do Brasil, enviado com a sincronização. As falas também estão na imagem |
| **Miniatura** | Uma capa de 1280×720 com o nome do GIH e a tela do painel, com as cores do sistema |
| **Categoria** | Educação |

**Os capítulos ainda não aparecem na barra do vídeo.** A lista da descrição segue as regras do YouTube: começa
em 0:00, tem 15 tempos em ordem e cada capítulo dura 10 segundos ou mais. Mas os capítulos são um recurso
avançado do canal, que ele ainda não tem. Os tempos da descrição já são clicáveis e levam a cada parte.

## Os créditos do som

| O quê | De onde | Licença |
|---|---|---|
| A narração | Voz gerada no ElevenLabs, a partir do texto deste roteiro | Crédito "Narração: elevenlabs.io", na descrição |
| A música | "Sonor #2", de Eugenio Mininni, na Mixkit | Mixkit Stock Music Free License, que permite o YouTube |
| Os efeitos | "Whoosh", de qubodup; "Classic Click", de adh.dreaming; "Keyboard typing", de Breviceps; "POP SFX Neutral", de ethernel0; e "soft_impact3", de peoplearehappy, todos do Freesound | CC0 1.0 |

A mixagem ficou em −16 LUFS, com pico real de −4,3 dBFS, medidos no arquivo final. A música fica bem abaixo da
voz e abaixa mais quando a voz entra. Os arquivos de som não estão no repositório: a licença da Mixkit não
permite redistribuir a música.

## Antes e depois de publicar

- [x] O arquivo final tem 16:9 e **no máximo 10 minutos**: 8min14s
- [x] Os números falados são os que aparecem na tela, da mesma execução
- [x] As legendas acompanham a fala
- [x] O vídeo está **público** no YouTube, com o processamento em 1080p
- [x] O YouTube mostra as legendas em português do Brasil e a miniatura própria
- [ ] Os capítulos aparecem na barra do vídeo. Falta o recurso avançado do canal
- [ ] O link abre numa janela anônima e em outro aparelho
- [ ] O vídeo não será apagado, trocado nem posto como privado até as notas saírem
