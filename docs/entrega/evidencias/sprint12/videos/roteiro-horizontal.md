# Roteiro do vídeo horizontal (YouTube)

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 0.2 — 01/12/2026 · com o comunicado da professora de 01/12, para o ensaio (#354) · H74 (#166)

| | |
|---|---|
| **Formato** | 16:9, 1920×1080, até **10 minutos** no arquivo final |
| **Meta** | **9min30s** |
| **Narração** | Uma pessoa |
| **O que mostra** | O sistema real, na versão 1.0.0, com **dados fictícios** |

## Como usar

- **A fala pode mudar.** Quem narra adapta o texto ao próprio jeito de falar, sem mudar os fatos.
- **Onde estiver [NÚMERO DA TELA], leia o valor que aparece na gravação.** Nunca use um valor de outra
  execução ou
  de um documento.
- **Toda espera cortada leva o aviso "tempo reduzido" na tela.** O começo e o resultado precisam ser da
  **mesma
  execução**.
- **Previsão e ganho são estimativas.** Diga isso ao falar deles.
- **Não podem aparecer** senhas, caminhos do computador, notificações ou dados pessoais. Os nomes dos
  integrantes
  só aparecem na apresentação da equipe e nos créditos.

## O que mudou na versão 0.2

| O que o comunicado pede | Onde está |
|---|---|
| A apresentação da equipe e do projeto | Cena 1, com os cinco nomes e papéis na tela |
| A integração das duas disciplinas | Cenas 3 e 10 |
| Como o CUDA é usado | Cena 10, com uma animação |
| Os resultados e os diferenciais | Cena 14 |
| Criatividade, que vale nota | A lista do mínimo visual, no fim do roteiro |

As cenas 4, 5, 6 e 8 ficaram mais curtas, mas a fala não mudou. O total continua em **9min30s**.

## O resumo

| # | Cena | Começa em | Duração |
|--:|---|--:|--:|
| 1 | A equipe e o problema | 0:00 | 45 s |
| 2 | A solução | 0:45 | 25 s |
| 3 | A arquitetura e as tecnologias | 1:10 | 40 s |
| 4 | A importação | 1:50 | 25 s |
| 5 | O painel | 2:15 | 35 s |
| 6 | Um parceiro em risco | 2:50 | 35 s |
| 7 | O modelo preditivo | 3:25 | 40 s |
| 8 | A campanha e o otimizador | 4:05 | 65 s |
| 9 | A comparação de dois planos | 5:10 | 20 s |
| 10 | O benchmark e o CUDA | 5:30 | 100 s |
| 11 | As mensagens e a aprovação | 7:10 | 45 s |
| 12 | O assistente | 7:55 | 35 s |
| 13 | Os perfis e a auditoria | 8:30 | 20 s |
| 14 | Resultados, diferenciais e créditos | 8:50 | 40 s |
| | **Total** | | **9min30s** |

---

## 1. A equipe e o problema · 0:00 a 0:45

**Na tela:** o nome do projeto e, por uns 10 segundos, os **cinco nomes e papéis**. Depois, o Painel com a
câmera
lenta no ranking.

**Fala:**

> Somos o Grupo 18, e este é o GIH, o Growth Intelligence Hub, nosso projeto de Fábrica de Software e Tópicos
> Avançados. Numa rede de delivery, o time comercial cuida de perto dos maiores parceiros: o Top 15. Os
outros, a
> chamada cauda longa, podem passar meses sem contato. Quando alguém percebe que um deles está caindo, pode
ser
> tarde. E, quando aparece uma verba para campanha, fica a pergunta: em quem investir? Sem dados, essa escolha
acaba
> sendo feita no olho.

## 2. A solução · 0:45 a 1:10

**Na tela:** a animação do caminho dos dados: relatório, segmentos, previsão, plano e mensagem aprovada.

**Fala:**

> O GIH responde a essa pergunta com dados. Ele lê o relatório da semana, mostra quem
> cresce e quem cai, prevê o que pode acontecer e monta o plano da campanha. Depois, escreve as mensagens. A
decisão
> final é sempre de uma pessoa.

## 3. A arquitetura e as tecnologias · 1:10 a 1:50

**Na tela:** o diagrama da arquitetura, separando o que vem de **cada disciplina**.

**Fala:**

> De Fábrica de Software vêm a interface em React, a API em Python com FastAPI, o banco PostgreSQL e os
testes. De
> Tópicos Avançados vêm a rede neural, criada e treinada por nós com PyTorch, e o otimizador, também nosso.
Ele é
> escrito em C++, com OpenMP para os núcleos do processador e CUDA para a placa de vídeo. Um modelo de
linguagem, que
> é opcional, ajuda com os textos. Tudo roda no próprio computador, com Docker, e nenhum dado vai para
serviços de
> fora.

## 4. A importação · 1:50 a 2:15

**Na tela (perfil Analista):** **Importação** → preencher as datas → colar o relatório fictício, com uma linha
errada →
**Ver a prévia**. **Não gravar.**

**Fala:**

> Tudo começa com o relatório da semana. Antes de gravar, o sistema mostra uma prévia. Esta linha tem um valor
que ele
> não consegue ler com certeza. Em vez de adivinhar, ele recusa a linha e diz o motivo. As outras podem ser
gravadas.
> Por enquanto, nada foi salvo.

## 5. O painel · 2:15 a 2:50

**Na tela (perfil Gestor):** **Painel** → os indicadores → **Quem entrou e quem saiu** → o ranking.

**Fala:**

> No painel, o gestor vê o faturamento da rede e a comparação com a semana anterior. Aqui aparece quem entrou
e quem
> saiu do Top. Cada parceiro recebe um segmento, sempre pela mesma regra, que fica no código. E tem um detalhe
> importante: um parceiro do Top que está caindo aparece como **em risco**. É de propósito, para o time agir
antes de
> ele sair de lá.

## 6. Um parceiro em risco · 2:50 a 3:25

**Na tela:** **Parceiros**, com o filtro **Em risco** e a ordem pelo maior risco → abrir um parceiro → o
histórico e a
previsão.

**Fala:**

> Na lista, posso ver primeiro quem tem o maior risco. Vou abrir este parceiro. O que é medido aparece com
traço cheio.
> O que é **estimativa** aparece tracejado e com o nome "Estimativa", para ninguém confundir os dois. Pelo
modelo, a
> chance de ele estar em risco na próxima semana é de **[NÚMERO DA TELA]**.

## 7. O modelo preditivo · 3:25 a 4:05

**Na tela:** **Modelo** → **Treinar agora** → confirmar em **Treinar** → os resultados.

**Fala:**

> A previsão vem de uma rede neural pequena, treinada com as últimas semanas. Ela é testada numa semana que
não viu no
> treino, para não aprender com o futuro. E só entra em uso se errar menos que as contas simples em dois
pontos: no
> faturamento e no risco. Neste treino, o erro médio do faturamento foi de **[NÚMERO DA TELA]**, e o da melhor
conta
> simples, de **[NÚMERO DA TELA]**. A vantagem é pequena, e a tela mostra isso.

> **Se a rede não vencer neste treino:** troque as duas últimas frases por "Desta vez, a rede não venceu. Por
isso, a
> versão anterior continua em uso, e a tela mostra o motivo."

## 8. A campanha e o otimizador · 4:05 a 5:10

**Na tela:** **Campanha** → o orçamento, o máximo de ações e a cota da cauda longa → **Calcular plano** →
confirmar → o
plano. Depois, repetir com um orçamento baixo demais para a cota.

**Fala:**

> Agora, a parte principal do projeto. Tenho uma verba, um número máximo de ações e quero que pelo menos
> **[NÚMERO DA TELA]** delas vá para quem está fora do Top. Com só 200 parceiros e 4 tipos de ação, já existem
mais de
> 10 elevado a 139 planos possíveis. Testar todos seria impossível. Nosso otimizador usa um algoritmo
genético: cria
> vários planos, combina os melhores e repete o processo. No fim, outro código confere se o plano cumpre todas
as
> restrições. Este plano tem **[NÚMERO DA TELA]** ações, com ganho **esperado** de **[NÚMERO DA TELA]**. É uma
> estimativa.
>
> E se a conta não fechar? Com este orçamento, o sistema descobre, antes da busca, que nenhum plano é
possível. Ele diz
> qual restrição falhou e quanto falta.

## 9. A comparação de dois planos · 5:10 a 5:30

**Na tela:** **Execuções** → marcar dois planos → **Comparar os dois**.

**Fala:**

> Também posso comparar dois planos: o que mudou nas restrições, no ganho esperado e nos parceiros escolhidos.
Assim, o
> gestor vê o que cada escolha muda.

## 10. O benchmark e o CUDA · 5:30 a 7:10

**Na tela:** a **animação do CUDA** (192 planos, um bloco de 256 threads para cada um e os planos dentro da
placa) →
**Benchmark** → 2.000 parceiros → **Rodar benchmark** → corte com o aviso **"tempo reduzido"** → o
resultado da **mesma execução** → o gráfico.

**Fala:**

> Aqui entra a integração com Tópicos Avançados. O mesmo problema, com 2.000 parceiros, é resolvido de quatro
formas:
> em Python, em C++ com uma thread, em C++ com várias threads e na placa de vídeo, com CUDA.
>
> Na placa, cada geração tem 192 planos, e cada plano fica com um bloco de 256 threads. Elas montam o plano
juntas
> e também somam o ganho e o custo. Os planos continuam na placa entre uma geração e outra, porque levar e
trazer
> os dados custa caro.
>
> Os tempos foram **[NÚMERO DA TELA]**, **[NÚMERO DA TELA]**, **[NÚMERO DA TELA]** e **[NÚMERO DA TELA]**. O
> ganho do plano foi o mesmo nas quatro.
>
> Isso acontece porque cada sorteio depende da posição, e não da ordem das threads, e porque o dinheiro é
calculado em
> centavos inteiros.
>
> E a placa de vídeo ganha sempre? Não. Ela leva cerca de **[NÚMERO DA TELA]** só para começar. Neste tamanho,
quem
> terminou primeiro foi **[RESULTADO DA TELA]**. A busca em si é mais rápida na placa, e ela compensa nos
problemas
> maiores, como mostra o gráfico. Para nós, esse também é um resultado importante.

> **Antes de gravar, confira:** a fala do último parágrafo precisa bater com a tela. Se a placa de vídeo
terminar
> primeiro, ou se o gráfico mostrar outra coisa, mude a fala, e não o resultado.

## 11. As mensagens e a aprovação · 7:10 a 7:55

**Na tela:** **Mensagens** → a fila já pronta → **Aprovação** → **Os dados desta mensagem** → trocar um valor
por
R$ 999,99 → salvar → ver o aviso → corrigir → salvar → **Aprovar**.

**Fala:**

> O plano vira mensagens para os parceiros. O modelo de linguagem escreve o texto, mas **não calcula nenhum
número**.
> O código confere se os números escritos por ele vêm dos dados do parceiro. Se algum não vier, o texto é
descartado, e
> entra um modelo escrito pela equipe. Se uma pessoa editar a mensagem e puser um valor que não está nos
dados, o
> sistema avisa. Nenhuma mensagem é liberada sem a aprovação de um gestor, e quem envia também é uma pessoa.

## 12. O assistente · 7:55 a 8:30

**Na tela:** **Assistente** → "Qual foi o faturamento total da rede na última semana?" → a resposta com a
fonte →
"Qual vai ser a cotação do dólar amanhã?" → a recusa.

**Fala:**

> O assistente responde perguntas sobre os dados. Os números vêm das consultas do sistema, e a resposta mostra
a
> fonte. Agora pergunto algo que ele não tem como saber. Em vez de inventar, ele diz que não tem dados para
responder.

## 13. Os perfis e a auditoria · 8:30 a 8:50

**Na tela:** **Meu desempenho**, com uma conta de parceiro fictícia → **Auditoria**, com a conta do
Administrador,
filtrada por uma conta de demonstração. **A coluna Origem não pode aparecer.**

**Fala:**

> Cada pessoa só acessa o que o perfil dela permite, e quem confere isso é o servidor. O parceiro, por
exemplo, vê
> apenas os próprios números. As ações importantes ficam registradas na auditoria.

## 14. Resultados, diferenciais e créditos · 8:50 a 9:30

**Na tela:** os principais resultados, com a fonte de cada um → os **três diferenciais** → os limites → os
cinco
nomes e papéis → o link do repositório.

**Fala:**

> Nosso sistema tem três diferenciais. O otimizador foi feito por nós, e nesta demonstração as quatro versões
> chegaram ao mesmo plano. O que é medido nunca se confunde com o que é estimado. E a IA escreve, mas não
calcula.
> Quem aprova as mensagens é uma pessoa. Os dados são fictícios, mas os cálculos são reais. Para usar numa
rede de
> verdade, seria preciso treinar e medir tudo de novo. O código e a documentação estão no GitHub. Somos o
Grupo 18.
> Obrigado!

> **Antes de gravar, confira:** só diga "as quatro versões chegaram ao mesmo plano" se a execução gravada
mostrar
> isso.

---

## Os números do cartão final

Eles só podem aparecer com o tamanho do problema e a fonte. Os dois primeiros vêm da **gravação**. Os outros
vêm dos
registros do projeto, e o cartão deve dizer isso:

| Resultado | Fonte |
|---|---|
| Os tempos das quatro versões, com 2.000 parceiros | A tela **Benchmark**, na gravação |
| O erro da rede e o da melhor conta simples | A tela **Modelo**, na gravação |
| O plano chegou ao maior ganho possível em 75 de 75 recortes de 8 parceiros, nas duas bases medidas | `docs/medicoes/otimizador.md` |
| 0 respostas com número inventado, em 18 perguntas feitas para o assistente errar | `docs/medicoes/assistente.md` |

## O mínimo visual, que não pode ser cortado

A criatividade vale nota. Estes itens ficam, mesmo que o prazo aperte:

- [ ] A abertura com a equipe e o encerramento, com as cores e a fonte do sistema
- [ ] O caminho dos dados e a animação do CUDA
- [ ] As quatro versões do benchmark lado a lado, com os tempos da gravação
- [ ] Zoom nos números importantes e o nome de cada parte na tela
- [ ] Legendas e cortes sem tempo parado
- [ ] Música com licença, mais baixa que a voz, e uma capa que combine com a do vídeo vertical

**Se der tempo:** transições e sons extras. Se os cinco quiserem, cada um grava de 2 a 3 segundos para a
abertura.

## O que precisa estar pronto antes de gravar

- [ ] O sistema na versão 1.0.0, com a GPU e o assistente, e o `conferir_demonstracao.py` sem problemas
- [ ] A base de demonstração, com datas atuais, dois planos, mensagens pendentes e benchmarks com 500, 2.000 e
  10.000
  parceiros
- [ ] O modelo de linguagem já carregado. Se passar cerca de 5 minutos sem uso, ele precisa ser carregado de
  novo
- [ ] O navegador num perfil limpo, sem favoritos, com as notificações desligadas
- [ ] A fala de cada cena combinada com os números da tela
- [ ] O computador na tomada e sem suspensão automática

## Depois de editar

- [ ] O arquivo final tem 16:9 e **no máximo 10 minutos**
- [ ] Uma pessoa assistiu até o fim, com som
- [ ] As legendas acompanham a fala
- [ ] Os números falados são os que aparecem na tela
- [ ] O vídeo está **público ou não listado** no YouTube, **nunca privado**. O link abre numa janela anônima e
  em
  outro aparelho
