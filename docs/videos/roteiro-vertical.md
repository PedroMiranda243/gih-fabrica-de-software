# Roteiro do vídeo vertical (Instagram)

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 1.1 — 05/12/2026 · o vídeo publicado no Instagram · H75 (#167)

| | |
|---|---|
| **Formato** | 9:16, 1080×1920, 30 quadros por segundo, **68 segundos** |
| **Publicado** | [No Instagram](https://www.instagram.com/reel/DgjccHWyFAq/), como Reel, pelo perfil público gih.grupo18, em 05/12/2026 |
| **Ideia** | **A divulgação de um produto:** o parceiro que ninguém via (o problema), o GIH (a solução), a corrida das quatro versões (a prova) e os três diferenciais |
| **Som** | Narração em voz gerada no ElevenLabs, lendo o texto deste roteiro, com música da Mixkit mais baixa que a voz e sete efeitos sonoros CC0. As falas aparecem escritas na tela, e por isso o vídeo também funciona **sem som** |
| **Marcações obrigatórias** | **@pryscillabgoncalves** e **@antenorparnaiba**, no último quadro do vídeo e na publicação |

## Regras

- **O vídeo não inventa clientes, vendas nem resultados.** O GIH ainda não foi usado por uma rede de verdade.
- **O sistema é real, e os dados são fictícios.** O ranking e o último quadro dizem isso.
- **O parceiro foi escolhido na base.** Ele precisava estar **fora do Top, em risco e no plano calculado**. O
  Ponto Central 3 cumpre as três condições.
- **Os tempos da corrida vêm de uma única execução do Benchmark**, com 2.000 parceiros. O tamanho do problema aparece
  na tela, e a animação avisa que o tempo foi ajustado para caber no vídeo e que os valores são os medidos.
- **"O mesmo plano"** só aparece porque essa execução deu o mesmo ganho nas quatro versões, com 0% de diferença para
  o Python.
- **Quem ganhou a corrida ganha no vídeo:** foi o OpenMP, e não a placa de vídeo.
- **A chance de risco e o ganho são estimativas**, e a palavra "Estimativa" aparece junto deles.
- **Os textos ficam no centro da tela**, longe do topo, da base e dos botões da direita.
- **Não aparecem** senhas, dados pessoais, caminhos do computador ou notificações.

## As cenas

Os tempos são os do arquivo final, e cada fala é a da narração.

| Tempo | Na tela | Narração |
|--:|---|---|
| **0–5 s** | **O problema:** o ranking da base de demonstração, com o selo do Top 15. A câmera desce abaixo do corte | Todo mundo olha pro Top 15. Mas quem está caindo lá embaixo? |
| **5–14 s** | A linha do Ponto Central 3 vira a ficha dele. A posição rola de 19º para 29º, e a gravação da ficha marca os 35% com a etiqueta "Estimativa" | Esse é o Ponto Central 3. Semana passada, era o 19º. Agora… 29º. O modelo estima: 35% de chance de seguir em risco. |
| **14–16 s** | O amarelo do lacre cobre a tela, e o nome GIH aparece | Conheça o GIH. |
| **16–26 s** | **A solução:** a gravação da importação, e três cartões. Depois, a verba e o plano: 45 ações, R$ 11.940,00 de R$ 12.000,00 | Importou o relatório da semana? Ele ranqueia, segmenta e prevê quem pode cair. Diga a verba, e o otimizador monta o plano: 45 ações, dentro de 12 mil reais. |
| **26–28 s** | A lista do plano corre e para no Ponto Central 3, com o ganho estimado | E o Ponto Central 3? Entrou! |
| **28–38 s** | **A prova:** a corrida das quatro versões, com 2.000 parceiros e o aviso do tempo ajustado. O Python cruza com 25,2 s, e o C++ com 0,31 s | Agora, a corrida: o mesmo otimizador, em 4 versões. 2.000 parceiros. Valendo! Python: 25 segundos. C++: 3 décimos de segundo. |
| **38–44 s** | O final em câmera lenta: a GPU gasta o tempo de iniciar a placa, e o OpenMP termina primeiro, com 53 ms | A GPU ainda está ligando a placa… e a CPU paralela vence: 53 milissegundos! |
| **44–52 s** | O mesmo ganho nas quatro versões, e 472 vezes mais rápido que o Python. Com 10.000 parceiros, as linhas da GPU e do OpenMP se cruzam | Mesmo plano. 470 vezes mais rápido que o Python. E com 10 mil parceiros? A GPU vira o jogo. |
| **52–55 s** | **Os diferenciais:** o valor medido, lacrado, ao lado da estimativa, tracejada | Aqui, medido é medido. Estimativa é estimativa. |
| **55–59 s** | Uma mensagem é escrita, e a gravação mostra a guarda marcando um valor que não veio dos dados | A IA local escreve as mensagens, e o sistema confere cada número. |
| **59–61 s** | A gravação do clique em **Aprovar** | E quem aprova… é sempre uma pessoa. |
| **61–68 s** | O selo final e o último quadro: o nome, a frase, o curso, as duas marcações e "sistema real · dados fictícios · Grupo 18" | GIH. Dados pra decidir em quem investir. |

## De onde vem cada número

Todos foram conferidos na base de demonstração da versão 1.0.0, em 03/12 e 04/12.

| Na fala | Na base |
|---|---|
| Top 15 | o limiar do Top no painel |
| 19º → 29º | `/api/painel/ranking`: posição anterior 19, posição atual 29 |
| 35% de chance | a previsão da rede neural para o Ponto Central 3. É uma **estimativa**, e a tela diz isso |
| 45 ações, 12 mil reais | o plano Nº 6: 45 ações, R$ 11.940,00 de R$ 12.000,00 |
| Entrou | o plano Nº 6 tem uma Visita de relacionamento, de R$ 90, para ele |
| 2.000 parceiros, Python 25 s, C++ 0,31 s, OpenMP 53 ms, GPU 210 ms | o Benchmark Nº 5, gravado em 03/12 |
| A GPU "ligando a placa" | o próprio sistema mostra: 203 ms para iniciar o driver e criar o contexto da placa |
| Mesmo plano, 470 vezes | as quatro versões deram R$ 202.171,25, com diferença 0. 25,19 s ÷ 53,4 ms = 472 |
| Com 10 mil parceiros, a GPU vira o jogo | a escalabilidade na tela do Benchmark: GPU 224 ms contra OpenMP 240 ms. A medição do núcleo dá o mesmo resultado, 231 ms contra 251 ms ([docs/medicoes/nucleo.md](../medicoes/nucleo.md)) |
| A IA local, o sistema confere cada número | o modelo roda no Ollama, na própria máquina, e a guarda numérica marca o número que não veio dos dados |

## A legenda da publicação

A equipe pode mudar o texto, mas **as duas marcações e os créditos ficam**:

> Todo mundo olha pro Top 15. Mas quem está caindo lá embaixo?
>
> O GIH (Growth Intelligence Hub) importa o relatório da semana, ranqueia e segmenta os parceiros, estima quem pode
> cair e monta um plano de ações dentro da verba.
>
> O mesmo otimizador roda em 4 versões: Python, C++, OpenMP (CPU paralela) e CUDA (GPU). Com 2.000 parceiros, a CPU
> paralela venceu: 53 ms, 472 vezes mais rápido que o Python, com o mesmo plano. Com 10.000 parceiros, a GPU passou à
> frente.
>
> Medido é medido, estimativa é estimativa. A IA local escreve as mensagens, o sistema confere cada número, e quem
> aprova é sempre uma pessoa.
>
> Projeto integrador de Fábrica de Software + Tópicos Avançados
> Ciência da Computação · UNINASSAU · 2026.2 · Grupo 18
> Sistema real, dados fictícios.
>
> @pryscillabgoncalves @antenorparnaiba
>
> Narração: elevenlabs.io
> Música: "Tech House vibes", de Alejandro Magaña (Mixkit)
>
> #GIH #FabricaDeSoftware #TopicosAvancados #CienciaDaComputacao #UNINASSAU #ProjetoIntegrador #CUDA #OpenMP

## Os créditos do som

| O quê | De onde | Licença |
|---|---|---|
| A narração | Voz gerada no ElevenLabs, no plano grátis | Crédito obrigatório: "Narração: elevenlabs.io", na legenda |
| A música | "Tech House vibes", de Alejandro Magaña, na Mixkit | Mixkit Stock Music Free License, que permite redes sociais |
| Os efeitos | Sete sons do Freesound | CC0 1.0 |

A mixagem ficou em −16 LUFS, com pico abaixo de −4 dBFS. A música abaixa quando a voz entra.

## O que a equipe decide

- [x] De qual perfil o vídeo será publicado: o perfil público gih.grupo18, como **Reel**, e não só nos Stories,
  que somem em 24 horas
- [x] Qual música usar: "Tech House vibes", da Mixkit
- [x] Se o vídeo terá narração: sim, com a voz gerada no ElevenLabs
- [x] Se algum integrante aparece na cena da aprovação: não. A cena é a gravação da tela

## Antes e depois de publicar

- [ ] O vídeo tem 9:16, e os textos ficam visíveis na prévia do Instagram
- [ ] Uma pessoa assistiu com som e outra sem som
- [ ] As duas contas foram **marcadas na publicação**, e não só escritas na legenda. Só @pryscillabgoncalves
  ficou marcada. A marcação de @antenorparnaiba foi feita duas vezes em 05/12, pela edição do Reel, e o
  Instagram não a gravou. A legenda cita o perfil dele
- [ ] O vídeo não será apagado nem arquivado até as notas saírem
- [x] O link abre num navegador sem login, com o vídeo e a legenda. O Instagram mostra um convite para
  entrar ou se cadastrar, que pode ser fechado
- [ ] O link abre em outro aparelho e numa conta que não segue o perfil
