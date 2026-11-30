# CLAUDE.md — contexto do projeto para assistentes de IA

> **Leia este arquivo inteiro antes de escrever qualquer linha de código.**
>
> Cinco pessoas desenvolvem este projeto, e todas usam assistentes de IA. Sem um contrato comum, cada
> assistente inventa a sua própria arquitetura, os seus próprios nomes e as suas próprias regras de
> negócio — e o resultado é um repositório com cinco projetos dentro. Este arquivo é esse contrato.
>
> Vale para Claude Code, Copilot, Cursor, Gemini ou qualquer outro. Se você é uma pessoa, leia também:
> as regras são as mesmas.

---

## 1. O que é este projeto

**Growth Intelligence Hub (GIH)** — plataforma que recebe relatórios periódicos de desempenho de uma rede
de comércios parceiros de delivery e devolve um **plano de ação comercial priorizado**: quem está
crescendo, quem vai cair, e em quem investir a verba limitada da próxima campanha.

Projeto integrador das disciplinas **Fábrica de Software** e **Tópicos Avançados** (UNINASSAU, 2026.2).
Entrega final em **05/12/2026**.

O coração técnico é um **otimizador combinatório paralelizado** (serial → OpenMP → CUDA) alimentado por um
**modelo preditivo treinado pela equipe**. Não é um CRUD com um chatbot pendurado.

Documentação completa em [`docs/`](docs/). Comece por
[`docs/01-visao-do-produto.md`](docs/01-visao-do-produto.md).

---

## 2. Regras inegociáveis

Estas nove regras não são preferências. Violar qualquer uma delas reprova o Pull Request.

### 2.1 O repositório é público — nada real entra aqui

- **Nenhum dado real** de nenhuma operação, empresa ou pessoa. Toda massa de demonstração vem de
  `scripts/gerar_dados_sinteticos.py`.
- **Nenhum segredo**: senhas, tokens e cadeias de conexão ficam em `.env`, que está no `.gitignore`.
  O repositório contém apenas `.env.example`, com valores fictícios.
- **Nenhum nome** de organização, cliente, parceiro ou pessoa real — em código, comentário, documentação,
  teste ou dado de exemplo.

### 2.2 Commits são apenas dos integrantes

**Nunca** adicione `Co-Authored-By` de assistente de IA, nem `Generated with`, nem qualquer menção a
ferramenta de IA em mensagem de commit, título de Pull Request ou descrição.

O trabalho é da equipe e o histórico reflete isso. Esta regra já custou uma reescrita de histórico — não
a reintroduza.

### 2.3 O modelo de linguagem nunca calcula número

Ranking, segmentação, métricas, previsão e otimização são **determinísticos**, implementados em código.
O LLM só redige texto e responde sobre dados já recuperados, citando o período de origem ou se abstendo.

Se você está prestes a pedir a um modelo que some, conte, compare ou classifique por valor: pare. Isso é
código.

### 2.4 Regra de negócio nunca no frontend

A interface exibe e coleta. A API decide. Se você precisa de um `if` sobre valor de negócio no React,
ele está no lugar errado.

### 2.5 Autorização é verificada no servidor

Esconder um botão não é controle de acesso. Todo endpoint valida o perfil do usuário no servidor, sempre,
mesmo que a interface já impeça a ação.

### 2.6 As regras de negócio estão escritas — não as invente

RN01 a RN12 em [`docs/02-requisitos.md`](docs/02-requisitos.md), parte IV. Se o seu código precisa de uma
regra que não está lá, **abra uma issue e pergunte**. Não escolha um comportamento razoável e siga em
frente: quatro outras pessoas vão escolher outro.

As duas mais fáceis de errar:

- **RN01** — a segmentação tem ordem de precedência, e *Em Risco vence Top de propósito*. Os três limiares
  são configuráveis (Top 15, 2 períodos de tendência e 3 de recém-chegado, de fábrica): **nenhum texto de
  tela ou de arquivo pode trazer o número escrito** — foi assim que o rótulo "Top 15" passou a mentir com o
  limiar em 10 (#229).
- **RN02** — a mobilidade do Top N lê o **ranking**, nunca o segmento armazenado. Ler do segmento faz o
  sistema anunciar que um parceiro saiu do Top N enquanto ele continua lá.

### 2.7 Toda alteração passa por Pull Request revisado

`main` é protegida. Nada de push direto, nada de auto-aprovação. Ver [`CONTRIBUTING.md`](CONTRIBUTING.md).

### 2.8 Tudo é autoral ou open source

Nenhuma dependência paga, nenhum serviço que cobre por uso, nenhuma API proprietária de IA. O que o
sistema faz, ele faz com código da equipe ou com biblioteca livre rodando na própria infraestrutura.

- **IA roda local.** Modelo via Ollama, na máquina. Nunca OpenAI, Gemini, Claude ou similar por API — além
  do custo, mandaria dados para fora e tiraria a reprodutibilidade da avaliação.
- **O núcleo de decisão é escrito pela equipe.** Segmentação, previsão e otimização. Pegar um solver pronto
  resolveria o problema e eliminaria justamente o componente que a disciplina avalia (ver ADR-002 em
  `docs/07-arquitetura-preliminar.md`).
- **Bibliotecas com licença permissiva** — MIT, Apache 2.0 ou BSD. Evite copyleft forte: o repositório é
  público mas com direitos reservados aos autores, e uma dependência GPL/AGPL conflita com isso.
- **Exceção conhecida:** o CUDA Toolkit é gratuito, porém proprietário da NVIDIA. Foi explicitamente
  recomendado pela disciplina, então fica. O equivalente aberto é o **OpenCL**, já registrado como
  alternativa no risco R1 do cronograma.

Antes de adicionar qualquer dependência: confira a licença e registre a escolha na issue.

### 2.9 Não altere o que não é seu sem combinar

Ver o mapa de responsabilidades na seção 4. Assistentes de IA adoram "melhorar de passagem" arquivos
vizinhos — é a principal fonte de conflito de merge em equipe. Se algo fora do seu escopo está errado,
**abra uma issue**.

---

## 3. Arquitetura

```
Navegador ──▶ web/ (React + Vite)
                  │  REST /api
                  ▼
              api/ (Python 3.11 + FastAPI) ──────▶ PostgreSQL 16
                  │
        ┌─────────┴──────────┬──────────────────┐
        ▼                    ▼                  ▼
   modelo/ (PyTorch)   nucleo/ (C++/CUDA)   assistente (LLM local)
```

| Camada | Responsabilidade | O que **não** faz |
|---|---|---|
| `web/` | Exibe, formata, coleta entrada | Nenhuma regra de negócio |
| `api/` | Regras de negócio, autorização, persistência, orquestração | Cálculo pesado dentro da requisição |
| `nucleo/` | Otimizador: serial, OpenMP, CUDA | Não conhece autenticação nem banco |
| `modelo/` | Previsão de faturamento e risco | Não decide ação comercial |
| assistente | Redige texto | **Não calcula número** |

Detalhes e decisões registradas em
[`docs/07-arquitetura-preliminar.md`](docs/07-arquitetura-preliminar.md).

### Stack — não troque por conta própria

Python 3.11 + FastAPI · C++17 + OpenMP + CUDA · PyTorch + NumPy · PostgreSQL 16 + Alembic ·
React + Vite · pytest + Vitest · Docker Compose.

A disciplina orienta que **JavaScript não seja usado no núcleo computacional**. JavaScript existe apenas
em `web/`. IA, processamento intensivo, paralelismo, otimização e GPU ficam em Python, C++ e CUDA.

Trocar biblioteca ou padrão arquitetural exige issue com justificativa e aval da equipe. "O assistente
sugeriu" não é justificativa.

---

## 4. Mapa de responsabilidades

Cada diretório tem um dono. Isso não impede ninguém de contribuir — impede cinco pessoas de editarem o
mesmo arquivo na mesma semana.

| Diretório | Dono | Papel | Quem mais mexe |
|---|---|---|---|
| `api/` | @PedroMiranda243 | Dev Backend / Núcleo | Banco/Testes (migrações e testes) |
| `nucleo/` | @PedroMiranda243 | Dev Backend / Núcleo | responsável único — ver abaixo |
| `modelo/` | @PedroMiranda243 | Dev Backend / Núcleo | — |
| `web/` | @ingrydaraujob | Dev Frontend | — |
| `remoto/` | @PedroMiranda243 | Dev Backend / Núcleo | Frontend, se o build da interface mudar |
| `api/migrations/` | @joaopfranca04 | Banco de Dados | Backend, com aviso |
| `scripts/` | @joaopfranca04 | Banco de Dados | todos |
| `docs/` | @mihaeldatoman | Product Owner | todos |
| `.github/` | @ThiagojFalcao | Scrum Master | — |

Esse mapa está automatizado em [`.github/CODEOWNERS`](.github/CODEOWNERS): ao abrir um Pull Request que
toque um destes caminhos, o dono é convidado a revisar.

**`nucleo/` tem um único responsável, e isso é um risco assumido.** É o R4 do cronograma: se só uma pessoa
entende o motor do projeto, a banca pode perguntar a quem não sabe responder. Como não há par, a mitigação
é **transferência de conhecimento**:

- Toda decisão não óbvia vira ADR em `docs/07-arquitetura-preliminar.md`, não só comentário no código
- O código do núcleo é apresentado à equipe antes da gravação dos vídeos, com alguém além do autor
  conseguindo explicar o que o kernel faz e por quê. Estava previsto para as revisões das Sprints 10 e 11, que
  fecharam antes dela (`docs/06`, seção 1)
- Os comentários no `nucleo/` explicam o *porquê* com mais rigor que no resto do projeto

### Como evitar conflito de merge

1. Uma issue por vez, um ramo por issue.
2. Atualize seu ramo com `main` **todo dia**: `git pull --rebase origin main`.
3. Pull Request pequeno vale mais que Pull Request completo. Prefira dois PRs de 200 linhas a um de 800.
4. Vai mexer em arquivo fora do seu diretório? Comente na issue **antes**.
5. Migrações de banco: uma por PR, nunca duas em paralelo — o número sequencial conflita.

---

## 5. Convenções de código

### Idioma

| Onde | Idioma |
|---|---|
| Domínio de negócio: entidades, campos, segmentos, mensagens ao usuário | **Português** (`Parceiro`, `faturamento`, `EM_RISCO`) |
| Termos técnicos universais | Inglês, como já se escreve (`endpoint`, `commit`, `cache`) |
| Comentários e documentação | **Português** |
| Mensagens de commit e Pull Request | **Português** |

Não traduza pela metade. `partnerFaturamento` não existe.

### Nomenclatura

| Contexto | Padrão | Exemplo |
|---|---|---|
| Python: funções, variáveis | `snake_case` | `calcular_ticket_medio` |
| Python: classes | `PascalCase` | `SegmentadorDeterministico` |
| Python: constantes | `MAIÚSCULO_COM_UNDERSCORE` | `LIMIAR_TOP_N` |
| Banco: tabelas e colunas | `snake_case`, tabela no singular | `parceiro`, `historico_segmento` |
| C++: funções e variáveis | `snake_case` | `avaliar_populacao` |
| C++: tipos | `PascalCase` | `PlanoCampanha` |
| React: componentes | `PascalCase` | `PainelRanking.jsx` |
| React: hooks | `useCamelCase` | `useParceiros` |
| Rotas da API | plural, `kebab-case` | `/api/parceiros`, `/api/planos-campanha` |

### Comentários

Comentário explica **por que**, não o quê. O quê já está no código.

```python
# Em Risco vence Top de propósito: é assim que o painel responde
# "quem está prestes a sair do Top 15?" (RN01).
if quedas_consecutivas >= limiar:
    return Segmento.EM_RISCO
```

Se um trecho parece estranho, o comentário deve dizer por que é assim. Se não parece estranho, provavelmente
não precisa de comentário.

### Contrato da API

A API é o contrato entre `api/` e `web/`. Ele é definido **antes** de qualquer um dos dois codificar.

- A especificação está em `/api/docs` (Swagger), com o sistema no ar, e em
  [`docs/13-api.md`](docs/13-api.md) no repositório. O FastAPI a gera das rotas, e
  `api/app/documentacao_api.py` a completa: o resumo de cada rota, os perfis, a sessão, os
  formatos de erro e os exemplos
- Mudou o formato de uma resposta? Avise no canal da equipe **e** atualize a issue
- Frontend não codifica contra a implementação; codifica contra o contrato

### Erros

Cliente recebe mensagem genérica em português. Detalhe técnico vai para o log com identificador de
correlação. Nunca exponha rastreamento de pilha na resposta (RNF18, RNF19).

---

## 6. Trabalhando com assistente de IA

Sugestões práticas para que cinco assistentes produzam código coerente.

### Faça

- **Dê o contexto certo**: aponte o assistente para este arquivo, para a issue e para os requisitos
  envolvidos (RFxx, RNFxx, RNxx).
- **Peça mudanças cirúrgicas**: "edite a função X" produz diffs revisáveis. "reescreva o arquivo" produz
  Pull Requests que ninguém consegue revisar.
- **Cole a regra de negócio** de `docs/02-requisitos.md` em vez de descrevê-la de memória.
- **Exija teste junto**: toda regra de negócio nova vem com teste no mesmo Pull Request.
- **Leia o que foi gerado antes de commitar.** Você assina o commit; a responsabilidade é sua, e a
  disciplina avalia participação individual.

### Não faça

- Não aceite refatoração fora do escopo da issue, por mais tentadora que pareça.
- Não deixe o assistente inventar valor de negócio: limiar, peso, custo de ação, fórmula de uplift.
  Se não está em `docs/`, pergunte na issue.
- Não deixe o assistente criar dado de exemplo com nome de empresa real — use o gerador sintético.
- Não deixe o assistente adicionar dependência nova sem discussão. Cada biblioteca é dívida.
- Não peça ao assistente para "fazer os testes passarem". Peça para corrigir o defeito.

### Interface: carregue as referências de design antes de codificar

Tela feita "no capricho do momento" fica com cara de template. Antes de escrever qualquer coisa em `web/`,
carregue as skills de design e UX disponíveis no seu assistente — e, para **qualquer gráfico**, carregue a
referência de visualização de dados **antes da primeira linha de código do gráfico**, não depois.

Isto vale especialmente aqui: o produto **é** um painel. Ranking, séries históricas, comparativo de
benchmark e distribuição por segmento são o núcleo da experiência, não enfeite. Gráfico ilegível ou paleta
inconsistente compromete a demonstração final, que vale 20% da nota.

O que precisa estar decidido antes de codificar, e registrado em `docs/`:

- Paleta, tipografia e escala de espaçamento — uma vez, para o projeto inteiro
- Regra de cor para os **segmentos** (Prospecção, Recém-chegado, Em Risco, Top, Em Ascensão, Estável — os
  seis da RN01, na ordem de precedência): cada segmento
  tem uma cor e só uma, usada de forma idêntica em tabela, gráfico e indicador
- Contraste mínimo AA (RNF22) e layout a partir de 768 px (RNF21) — verificados, não presumidos
- Estados vazios: base sem dados, período único, otimização sem solução viável

**O protótipo (H08) é portão, não sugestão.** A direção visual precisa estar aprovada pela equipe antes de
existir CSS. Num projeto anterior deste mesmo domínio, "tema escuro e elegante" foi tratado como
especificação suficiente; o redesign inteiro foi rejeitado depois de pronto e ~500 linhas de CSS foram
descartadas. Validar antes custa uma conversa; validar depois custa o trabalho inteiro.

### Sistema visual: as regras que não se negociam

Vieram da correção daquele redesign rejeitado, e a versão 2 da interface ("Etiqueta e Lacre", H103) as
manteve. O detalhe está em [`docs/09-sistema-visual.md`](docs/09-sistema-visual.md).

**1. Cada cor tem um trabalho só.** A cor de ação (o cobalto, `--acao`) significa *"responde ao seu clique"* —
botão, link, foco, seleção — e nada mais. No projeto anterior ela era marca, ação **e** dado ao mesmo tempo,
usada 18 vezes incluindo todas as barras de categoria. Quando uma cor significa tudo, não significa nada.

- O **lacre** amarelo é decisão gravada ou valor medido — nunca estimativa, fundo ou enfeite
- A **cor da rota** é a área do sistema, e nunca aparece sem o nome da área
- A **cor do segmento** nunca aparece sem o nome do segmento: com o nome, ela é etiqueta tingida
- Erro é vermelho; abstenção, vazio e indisponível não são erro

Se você for acrescentar a cor de ação em algo que não responde a clique, é sinal de que a cor errada está
sendo usada.

**2. Medido é lacrado; estimativa é tracejada.** Toda previsão do modelo aparece com a etiqueta "Estimativa",
em tracejado — no bloco, no indicador e no gráfico. Cor diferente sozinha não basta.

**3. Hierarquia vem do tamanho do número e da rota, não do contraste.** Passar no teste de contraste não faz
o olho achar nada. Na tabela de parceiros, o nome deve ser o **único** elemento em peso alto da linha; o
número principal do painel é o maior da tela.

### Antes de abrir o Pull Request

- [ ] Li o diff inteiro e entendo cada linha
- [ ] Nenhum dado real, segredo ou nome real entrou
- [ ] Nenhuma menção a assistente de IA no commit ou no PR
- [ ] Testes passam localmente
- [ ] Não mexi em diretório que não é meu sem combinar
- [ ] A regra de negócio que implementei está em `docs/`, e eu cito o identificador dela

---

## 7. Armadilhas conhecidas

Boa parte destas veio de um projeto anterior no mesmo domínio, onde cada uma custou horas. Se bater de
frente com alguma, a resposta já está aqui.

### Dados e regras de negócio

- **Importação sem período corrompe a segmentação em silêncio.** Sem as datas, as métricas ficam órfãs na
  linha do tempo e a segmentação por tendência classifica errado *sem emitir erro*. Aconteceu de verdade:
  parceiros perderam classificação e o painel continuou parecendo correto. Por isso a importação sem
  período é recusada na entrada (RN03), não tolerada com um valor padrão.

- **Mobilidade do Top N lida do segmento dá resposta errada.** Ver RN02. O teste que cobre isso precisa
  incluir um parceiro que está no Top N *e* em queda.

- **Ticket médio é derivado, nunca armazenado.** Guardar como coluna faz o valor divergir das parcelas que
  o originam (RN04).

- **Limpar os parceiros apaga os usuários.** `usuario.parceiro_id` aponta para `parceiro`, e um
  `TRUNCATE parceiro ... CASCADE` esvazia toda tabela que aponta para ela — o administrador junto. É por isso
  que o `resetar_banco.py` e o `popular-demonstracao --substituir` recriam o administrador no fim. Script
  novo que limpe a base precisa fazer o mesmo, ou deixa o sistema sem ninguém que entre.

- **Sempre que a escolha for entre seguir com dado parcial e recusar explicando, recuse e explique.**
  Corromper em silêncio custa muito mais caro que falhar alto.

- **O CSV exportado vai para a planilha, e a planilha executa fórmula.** Um parceiro cadastrado como
  `=HYPERLINK(...)` vira link na planilha de quem exporta (injeção de CSV). Toda coluna de texto do usuário
  passa por `planilha.texto` (`app/planilha.py`), que põe um apóstrofo na frente de `=`, `+`, `-`, `@`; as
  de número, não — a variação negativa precisa continuar somável. O texto das mensagens também passa: vem do
  modelo ou do gestor. Exportação nova usa `planilha.gerar`, que já traz o separador, o BOM e a sessão própria
  (H70, H64).

### Desempenho

- **Nada de N+1 na segmentação.** Recalcular o segmento com uma consulta por parceiro funciona com 100 e
  morre com 10.000 — que é a carga do RNF04, com resposta em até 2 s pelo RNF03. A solução é **consulta
  agregada**, não thread. Isso precisa estar certo na primeira versão do serviço, não virar otimização
  depois.

- **Escala pequena não mostra ganho de GPU — e agora há número.** O spike da H47 mediu: abaixo de ~4.000
  planos candidatos, 16 threads de OpenMP batem a GPU inteira; acima disso, a GPU com transferência a cada
  geração ganha só 1,1x–1,3x do OpenMP — mas o kernel sozinho ganha 11x. A transferência é 88% do tempo.
  Por isso a população **permanece na GPU entre gerações** (H54c): não é otimização, é o que justifica usar
  GPU. O benchmark usa o cenário de referência de 2.000 parceiros por isso — e essa limitação faz parte do
  resultado a ser reportado, não é defeito. Ver `nucleo/spike/RESULTADO.md`.

- **A GPU paga ~0,2 s antes de qualquer conta, a cada cálculo.** Iniciar o driver e criar o contexto da
  placa custa isso no contêiner, com 500 ou com 10.000 parceiros. Com a população residente, o laço na GPU
  ganha 7,4x do OpenMP com 2.000 parceiros; com o contexto, a busca inteira perde dele, e só passa a ganhar
  perto de 10.000. Não compare o laço de um modo com o processo inteiro de outro: o `gih-nucleo` informa o
  contexto à parte, e o `medir_nucleo.py` mostra os dois. E não crie o contexto "para aquecer" antes de
  medir a busca — ele é parte do que o gestor espera. Ver o adendo H54c da ADR-012.

- **GPU não é garantida.** O sistema precisa funcionar em máquina sem placa compatível, caindo para CPU
  paralela (RNF06). Nunca assuma CUDA disponível. A GPU só entra com o `docker-compose.gpu.yml`; o
  `docker-compose.yml` sozinho não pode reservar placa, senão o sistema não sobe em máquina sem ela. E o
  executável sem GPU sai com 1 — é o sinal para cair para a CPU, não um erro a propagar.

- **O núcleo roda no contêiner, e é lá que se mede.** Dentro do Docker (WSL2), a transferência para a GPU
  custa ~40% a mais que no Windows nativo, e o OpenMP do GCC ganha menos que o do MSVC em trabalho pequeno
  (0,8x contra 10,4x em 256 planos). Número tirado do `construir.bat` não vale para o benchmark. Ver a
  parte 3 de `nucleo/spike/RESULTADO.md` e a ADR-012.

- **Speedup contra o Python mede o compilador, não o paralelismo.** O genético em C++ serial já é 76x mais
  rápido que o mesmo algoritmo em Python, com o mesmo plano (H53a). O ganho do OpenMP e da GPU se lê contra
  o C++ serial; o RNF02 pede o Python como baseline, e o benchmark mostra as duas colunas.

- **O Python do benchmark não roda dentro da API.** Na thread de fundo, ele dividiria o interpretador com
  as requisições da própria tela, que consulta o andamento a cada 2 s, e o baseline sairia mais lento — o
  ganho medido, maior do que é. O `servico_benchmark` o roda num processo à parte, criado com `spawn`
  (`fork` copiaria a API com as threads dela). Vale para qualquer medição nova do Python: meça fora do
  processo que atende requisições.

- **No contêiner, mais threads não é mais previsível.** Com 8 threads, uma por núcleo físico, o OpenMP
  ganhou do C++ serial 6,0x numa medição e 6,3x na seguinte, com 2.000 parceiros e faixa estreita. Com 16,
  todas as threads lógicas, a mediana foi de 4,6x numa e 7,2x na outra, e houve execução em 1,0x: o
  contêiner disputa a CPU com o próprio Windows. Use o número de núcleos físicos, não o padrão do OpenMP.
  Ver `docs/medicoes/nucleo.md` e o adendo da ADR-011.

### Modelo de linguagem

- **O modelo não se contém sozinho — e isso foi medido.** Mandado usar só os fatos, o `qwen2.5:7b` contou
  ao parceiro o segmento interno dele ("no segmento Em Risco"), e classificou "Qual a capital da França?"
  como pergunta de segmento, com o parceiro "catálogo_geográfico". O texto do pedido orienta; quem garante é
  o código. A guarda numérica (`app/guarda_numerica.py`) reprova o texto com número que não veio dos fatos,
  e o parceiro de uma pergunta precisa existir na base. Ver a ADR-013.

- **A primeira chamada ao modelo leva ~45 s.** Carregar o modelo do disco para a placa custa 25 s, antes de
  qualquer palavra; carregado, uma mensagem sai em 2 a 4 s. Não é travamento, e abaixar o limite do
  redator (120 s) faz a primeira mensagem de todo lote falhar.

- **Modelo lento de repente é a memória da placa, e não o código.** Na medição do assistente, com a GPU de
  8 GB em 7,8 GB, um pedido trivial levou 114 s em vez de 2,5 s, e as perguntas passaram do limite de 180 s.
  Descarregar e recarregar o modelo resolveu. Antes de procurar defeito, olhe `nvidia-smi` e
  `ollama ps`.

- **Temperatura zero não faz o texto se repetir.** Com semente fixa, duas chamadas seguidas na GPU deram
  frases diferentes para os mesmos fatos. Não escreva teste que compare o texto do modelo; compare os números
  dele contra os fatos, que é o que a guarda faz.

- **A guarda do valor não vê o sinal.** "Caiu 12,50%" é o jeito certo de escrever -12,50%, e por isso
  `numeros_sem_origem` compara o valor sem o sinal — o que deixaria passar "caiu 12,50%" onde o fato é
  +12,50%: o número certo e a notícia invertida. Quem confere o sentido é o `sentido_trocado`. Texto novo
  do modelo passa pelas duas guardas, e não só pela primeira.

- **Campo opcional no esquema do `extrair` volta vazio.** Com os campos da pergunta opcionais, o modelo
  fechava o JSON logo depois do tipo, e nenhuma data chegava. Todo campo do esquema é obrigatório, ainda que
  nulo, e o que tem formato leva `pattern`: a gramática da saída obedece a ele, e a instrução, não. Mudou a
  instrução ou o esquema do assistente? Meça contra o modelo de verdade antes de confiar (ADR-013, adendo
  H65).

- **Guarda que reprova demais some em silêncio.** O texto reprovado vira modelo fixo, e a mensagem continua
  certa — só que sem o modelo. Foi assim que o "05/10", data sem o ano, derrubou 2 das 23 mensagens de um
  plano: a guarda lia o dia e o mês como números soltos. A verificação de ponta a ponta diz quantas saíram de
  cada redator e o motivo das do modelo fixo; se elas crescerem, leia os motivos antes de mexer na instrução.

- **Sem o modelo, o sistema funciona igual.** O `docker compose up` sozinho não sobe o Ollama: ele está no
  perfil `assistente`. Nunca faça uma tela ou um teste depender dele: as mensagens saem do modelo fixo, e o
  assistente se diz indisponível. Os testes usam um Ollama de mentira (`tests/test_redator.py`).

### Como testar de verdade

- **Teste o que o usuário vê, não o que o código diz.** Num projeto anterior, a tela de login "não fazia
  nada": o login funcionava, mas a tela não sumia. O atributo `[hidden]` tem especificidade baixíssima em
  CSS e uma classe com `display` o anulava. **Os testes validavam a propriedade `hidden` e passavam com a
  tela visível na frente do usuário.** Verifique visibilidade por `getComputedStyle().display`, nunca pelo
  atributo — e mantenha um reset `[hidden] { display: none !important }` no CSS.

- **Todo teste da interface passa pelo axe, e toda cor de texto, pelo contraste.** O
  `web/src/testes/preparar.js` roda o axe-core no fim de cada teste: uma tela nova sem rótulo ou sem nome
  acessível reprova o teste que a monta. E o `web/src/estilos/contraste.test.js` reprova a cor de texto que
  não está na tabela dele — o `--carbono-3` sobre o `--chao`, a 4,32:1, não passa. Precisa de uma tinta ou de
  um fundo novo? Ponha o par na tabela e deixe o teste medir. Campo novo leva a `--fio-forte`, e não o `--fio`.

- **O axe de uma tela solta não vê a página inteira.** As regras de página — o nome único de cada região, o
  conteúdo fora de região, o título de nível 1 — ficam desligadas no teste de uma tela, que não tem a casca. Foi
  assim que a interface nova chegou do laboratório com duas regiões "Ranking de parceiros" (a seção e a caixa
  de rolagem da tabela) passando em todo teste e reprovando em 16 de 60 auditorias no navegador. O
  `web/src/App.acessibilidade.test.jsx` abre a aplicação inteira, com a casca, e liga essas regras.

- **A versão do axe muda o que se mede.** O laboratório media com o axe 4.13 e passava; a medição oficial, no
  4.14, reprovou 58 de 60 auditorias, por uma regra que o 4.13 não aplicava: o nome do link precisa conter o
  texto que se vê nele (WCAG 2.5.3). Um `aria-label` com pontuação que a tela não mostra — "Fulana, Gestor"
  onde se lê "Fulana Gestor" — já basta para reprovar. Prefira o nome vindo do texto visível, com o
  complemento em `.sr-only`; e compare medições só com a mesma versão do instrumento.

- **Teste da tela com a API simulada não prova o contrato.** A tela da Campanha lia `pode_editar_catalogo`, que a
  API nunca mandou, e um `pode_executar` que a API calculava sem olhar o perfil. Os testes da tela passavam, porque
  o `simularApi` mandava os dois campos certos; na tela de verdade, o gestor não editava o catálogo e o analista via
  "Calcular plano" (#190). Campo que a tela lê precisa de teste **na API**, e é a captura com a API no ar que junta
  os dois lados.

- **O valor que a tela compara precisa ser um que o sistema grava.** A interface nova comparava a origem da
  categoria com `SUGERIDA_IA`, um valor que existe no enum e nunca é gravado: a importação grava `INFERIDA`. A
  categoria sugerida parecia confirmada, e ninguém conseguia confirmá-la (#329). Nenhum teste pegou: as
  amostras e a base de demonstração só tinham categorias confirmadas. Teste cada caso, inclusive o que a base
  de demonstração não tem. E, ao trocar uma tela, compare também **os comportamentos que a suíte antiga
  cobria**: um teste por requisito não bastou (ADR-015, adendo).

- **Desconfie do instrumento antes do resultado.** Uma auditoria de contraste lia as cores com regex
  esperando `rgb()`; como as cores eram `oklch()`, o regex lia zeros e acusava falha catastrófica que não
  existia. O mesmo padrão deu falso positivo em testes de XSS feitos com regex sobre HTML. Meça contraste
  pintando a cor num `<canvas>` e lendo o pixel; parseie HTML com parser de HTML. **Medição surpreendente
  geralmente é medição quebrada.**

- **Benchmark com número fixo de repetições mede o relógio, não o trabalho.** Na validação do toolchain
  (H47), o ganho do OpenMP em 1.024 planos saiu **7,5x numa execução e 13,9x na seguinte**, no mesmo cenário
  e no mesmo binário: cinco repetições de uma passada sub-milissegundo são ruído. Calibre quantas repetições
  cabem num alvo de tempo (~300 ms), aqueça antes de medir e reporte **mediana de várias execuções**. Sem
  isso, o gráfico mostra um número que não se reproduz na frente da banca.

- **A medição paralela oscila mais que a serial — reporte dispersão.** No mesmo teste, o tempo serial repetiu
  em 0,1% entre execuções enquanto o paralelo variou 45%. Um número único de *speedup* esconde isso.

- **Kernel curto se mede em lote, e com a placa aquecida.** A placa parada roda em relógio baixo. Um
  lançamento isolado, com a GPU esperando a CPU entre um e outro, mede a latência e o relógio do momento,
  e não o kernel. O de avaliação da H54b oscilou de 11 a 88 µs com 500 parceiros, e o primeiro tamanho
  medido saía mais lento que o seguinte. Aqueça por tempo (~200 ms de trabalho), e meça lotes de lançamentos
  seguidos, que é como o laço na GPU lança. Ver `nucleo/cpp/avaliacao.cu` e `docs/medicoes/nucleo.md`.

- **Comentário sem medição é hipótese.** Um comentário afirmando "aqui o CORS nem é exercitado" escondeu
  um bug por semanas. Se você não mediu, não escreva como certeza — a próxima pessoa vai confiar no
  comentário em vez de investigar.

- **Escreva o teste de ponta a ponta cedo.** Num projeto anterior ele só apareceu depois da auditoria de
  segurança, e foi identificado como erro de ordem. Aqui ele entra junto com a ingestão.

### Ambiente Windows

- **O console mostra mojibake** (`JoÃ£o`) mesmo com os dados corretos em UTF-8. **Não confunda com bug de
  encoding.** Para verificar de verdade, escreva num arquivo com `encoding='utf-8'` e leia o arquivo, ou
  cheque os bytes.

- **Aspas em JSON no shell quebram com frequência.** Para testar a API, prefira um script Python a
  `curl -d '{...}'` — já houve teste "passando" porque o corpo chegava vazio.

- **O caminho deste projeto tem acento, e o `cmd` quebra com ele.** `cd` funciona, mas encadear com `&&`,
  `|` ou `&` na mesma linha falha sem mensagem útil — e `cl`/`nvcc` só existem depois do `vcvars64.bat`,
  que é exatamente um encadeamento desses. Por isso compilar o `nucleo/` é sempre por `construir.bat`, nunca
  chamando o compilador solto. Se precisar mesmo de uma linha de `cmd`, use o caminho curto 8.3 (obtido com
  `for %I in (".") do @echo %~sI`).

- **Arquivo gravado no Windows vira CRLF e quebra o contêiner.** O `entrypoint.sh` com fim de
  linha CRLF faz o shebang virar `/bin/sh\r`, e o Docker responde
  `exec ./entrypoint.sh: no such file or directory` — apontando para o arquivo, **que existe**. Pior: o
  `git diff` não mostra nada, porque o git normaliza na leitura enquanto o Docker copia o arquivo do
  disco. O `.gitattributes` fixa LF nos arquivos que o Linux lê; e se você gravar um `.sh` por
  script Python, passe `newline="\n"` — o modo texto traduz para CRLF sozinho.

- **Docker para quando a máquina fica ociosa.** Se a API não sobe e o banco está fora, é provavelmente
  isso. Suba o Docker Desktop de novo antes de procurar bug.

### Erros, memória e log

- **Nunca guarde uma exceção pronta no módulo para relançar.** O Python pendura o traceback na própria exceção,
  e cada `raise` acrescenta os frames do pedido, com as variáveis deles. O 401 do login era uma constante, e
  **as senhas digitadas ficavam na memória** até a API reiniciar (#310). Crie a exceção a cada uso;
  `test_nenhum_modulo_guarda_uma_excecao_pronta` reprova a constante.

- **O erro do banco leva dados para o log, por dois caminhos.** O SQLAlchemy mostra os valores da consulta, e o
  `hide_parameters` os tira. Mas o PostgreSQL também repete **a linha recusada inteira** no `DETAIL`, com o hash
  da senha junto. O filtro de `app/registro.py` tira o `DETAIL` da pilha em dois loggers: `gih` e
  `uvicorn.error`, porque o uvicorn registra de novo todo erro 500. Comando de terminal que mostre o erro do
  banco passa por `sem_dados_do_banco` (#311).

- **Limpe o texto antes de conferir o tamanho.** O `field_validator` padrão roda depois do `min_length`: um nome
  só de espaços passava pelo mínimo e era gravado vazio (#314). Use `Aparado`, em `esquemas.py`. Corpo de pedido
  novo herda de `Entrada`, que recusa o caractere nulo; um teste cobra (#313).

- **`except OSError` não pega a resposta HTTP cortada.** `IncompleteRead` e `BadStatusLine` são
  `http.client.HTTPException`. E o servidor de mentira precisa **ler o pedido inteiro** antes de cortar a
  resposta: fechar com dados por ler dá um erro de conexão comum, e o teste passa sem testar o defeito (#312).
  Rode o teste novo também no código antigo, e confira que ele falha pelo motivo certo.

- **O corpo do pedido é lido antes do login.** O FastAPI monta o formulário ou o JSON e só depois chama a
  dependência da sessão. O `CorpoLimitado` guarda no máximo 2 MiB (#309), que é o limite da borda e comporta o maior
  relatório válido: os dois mudam juntos. Um aviso de segurança do leitor de formulários vale também para quem
  não entrou. O formulário simples é recusado antes da leitura (`SemFormularioSimples`, #340), e os limites
  do `multipart` vêm da versão do `python-multipart`: não a volte atrás. Antes de atualizar o FastAPI ou o
  Starlette, veja se a saída das dependências com `yield` continua antes da resposta: o commit depende disso.

- **Não responda enquanto o pedido ainda está chegando.** O uvicorn fecha a conexão, e o servidor da interface, que
  ainda está enviando, troca a resposta por um 502. Foi assim que o 413 de um arquivo grande sumiu na tela (#309). Os
  clientes de teste não mostraram isso, só o navegador. Leia e descarte o resto antes de responder, com limite de
  tamanho e de tempo, e teste envios grandes pela porta 5173.

- **Uma exceção desfaz a transação do pedido, mesmo a de uma recusa.** Se a recusa precisa gravar algo, como o fim
  de uma sessão, grave antes de levantar a exceção (#308). Confira o banco depois da resposta: só o código HTTP
  não prova que a gravação ficou.

- **Não use `request.url` para registrar nem para decidir nada.** Ele é montado com o cabeçalho `Host`, que
  vem de quem pede, e a auditoria podia guardar um caminho que não era o pedido (#341). Use `request.scope["path"]`;
  `test_nenhum_modulo_le_o_caminho_de_request_url` cobra.

### Acesso de fora da máquina

- **O sistema não sai da máquina, e o servidor de desenvolvimento, muito menos.** Toda porta do Compose é
  `127.0.0.1:…` (RNF30); publicada sem o endereço, ela abre o serviço para a rede local inteira. Para usar o
  sistema de outro aparelho existe o perfil `remoto`: uma rede privada, e uma borda que entrega a interface
  empacotada (ADR-014). **Nunca um túnel público**, e nunca o serviço `web` exposto "só para mostrar": o Vite
  de desenvolvimento entrega o código-fonte, e o bloqueio de login é por origem (RNF11) — com a tela de login
  ao alcance de qualquer um, cinco senhas erradas de um estranho travam a entrada de todos.

- **Mexeu no Compose, rode `scripts/conferir_acesso_remoto.py`.** Ele não está na CI: confere o ambiente no ar,
  e não o código. Reprova a porta sem o `127.0.0.1`, o Funnel ligado e o cookie sem `Secure`.

- **O `Secure` do cookie é posto na borda, e não na API.** Ligar `COOKIE_SEGURO` parece o certo e quebra os
  roteiros de `api/e2e/`: o cliente deles não devolve cookie `Secure` por `http://localhost` — medido. A API é
  a mesma para o acesso local, em HTTP, e para o remoto, em HTTPS; quem sabe por onde a pessoa chegou é a
  borda (`remoto/nginx.conf`).

### Processo

- **O projeto não usa `ruff format`.** Rodá-lo reformata dezenas de arquivos que ninguém tocou, e o PR vira
  um diff que ninguém revisa. A análise é o `ruff check`; o formato segue o do arquivo vizinho.

- **Uma migração por Pull Request.** Duas em paralelo conflitam no número sequencial e quebram o histórico
  do banco para todo mundo.

- **O `autogenerate` do Alembic não remove os tipos ENUM no downgrade.** Ele só derruba as tabelas. Sem
  acrescentar `DROP TYPE` à mão, reverter e reaplicar falha com *type already exists* — e o erro só aparece
  na segunda execução, quando já se perdeu tempo procurando em outro lugar. Toda migração que cria enum
  precisa derrubá-lo no downgrade. Ver `esquema_inicial`.

- **A porta 5432 costuma estar ocupada.** Outro Postgres na máquina impede o container de subir. O
  `docker-compose.yml` usa `POSTGRES_PORT`, com 5433 como padrão — e o `DATABASE_URL` precisa apontar para
  a mesma porta, senão as migrações rodam no banco errado.

- **Rota nova entra na matriz de rastreabilidade, no mesmo Pull Request.** O `test_rastreabilidade.py` reprova a
  rota que não está em `docs/11-rastreabilidade.md`, e o requisito cuja coluna Perfis não é a união dos perfis
  das rotas dele. Na primeira execução ele achou sete requisitos em que `docs/02` dizia menos do que a API
  fazia desde a Sprint 1. Rota que não é de um requisito só vai para a seção "Rotas de apoio", com o motivo.

- **Rota nova entra também na documentação da API.** O `test_documentacao_api.py` reprova a rota sem o
  resumo em `app/documentacao_api.py`, sem descrição ou sem exemplo do corpo — e o exemplo que o próprio
  esquema recusaria. Depois de mudar uma rota, `python scripts/exportar_api.py` gera de novo o
  `docs/api/openapi.json` e o `docs/13-api.md`; o mesmo teste reprova os dois quando ficam velhos.
- **Os manuais acompanham o sistema.** O `test_manuais.py` compara os dois com o código. No do usuário, confere os
  endereços, quem abre cada tela, os nomes do menu e as mensagens citadas. No técnico, as variáveis, o padrão
  delas e o repasse pelo Compose, as dependências e as imagens com a versão, as tabelas, os comandos e os grupos
  da API. Também confere os links de todos os documentos vivos. Mudou algum desses itens? Atualize o manual no
  mesmo Pull Request. Se uma tela mudou de aparência, refaça a captura dela (`docs/14`, *As telas dos manuais*).

- **A parte entregue do documento lê a cópia da entrega, nunca o arquivo vivo.** A Parte VI lia a medição das
  telas direto de `docs/medicoes/`, e na geração da Sprint 07 passou a dizer 26 telas onde o PDF entregue diz
  20 — sem erro e sem aviso (#208). Evidência, figura e medição de uma entrega ficam na pasta dela
  (`docs/entrega/evidencias/sprintNN/`, `docs/entrega/diagramas/parte-…/`), e a seção só lê dali. Antes de
  exportar o PDF, compare o texto e as figuras das partes anteriores com o documento já entregue.

---

## 8. Onde encontrar o resto

| Preciso de… | Está em |
|---|---|
| Problema, objetivos, público-alvo | [`docs/01-visao-do-produto.md`](docs/01-visao-do-produto.md) |
| Requisitos e **regras de negócio RN01–RN12** | [`docs/02-requisitos.md`](docs/02-requisitos.md) |
| Casos de uso e fluxos | [`docs/03-casos-de-uso.md`](docs/03-casos-de-uso.md) |
| O que construir e em que ordem | [`docs/04-product-backlog.md`](docs/04-product-backlog.md) |
| Prazos, marcos e riscos | [`docs/05-cronograma.md`](docs/05-cronograma.md) |
| Papéis, cerimônias, Definition of Done | [`docs/06-equipe-e-processo.md`](docs/06-equipe-e-processo.md) |
| Arquitetura e decisões registradas | [`docs/07-arquitetura-preliminar.md`](docs/07-arquitetura-preliminar.md) |
| Tabelas, chaves, índices e o que o banco garante | [`docs/08-modelo-de-dados.md`](docs/08-modelo-de-dados.md) |
| Cores, tipografia, estados e o mapa das telas | [`docs/09-sistema-visual.md`](docs/09-sistema-visual.md) |
| Os diagramas de classes | [`docs/10-diagrama-de-classes.md`](docs/10-diagrama-de-classes.md) |
| Onde cada requisito está: rota, tela e teste | [`docs/11-rastreabilidade.md`](docs/11-rastreabilidade.md) |
| Cada rota da API: quem pode, parâmetros, corpo, respostas e exemplos | [`docs/13-api.md`](docs/13-api.md) |
| Como se testa, e os casos executados pela tela | [`docs/12-plano-de-testes.md`](docs/12-plano-de-testes.md) |
| Os números medidos, e como refazer cada medição | [`docs/medicoes/`](docs/medicoes/README.md) |
| Desenvolver, testar, medir, administrar pelo terminal e gerar as entregas | [`docs/14-guia-de-operacao.md`](docs/14-guia-de-operacao.md) |
| Usar o sistema, tela por tela | [`docs/15-manual-do-usuario.md`](docs/15-manual-do-usuario.md) |
| Instalar, configurar, fazer backup e manter o sistema | [`docs/16-manual-tecnico.md`](docs/16-manual-tecnico.md) |
| O que a revisão do código corrigiu, e o que ficou e por quê | [`docs/17-revisao-do-codigo.md`](docs/17-revisao-do-codigo.md) |
| Ramos, commits, Pull Requests | [`CONTRIBUTING.md`](CONTRIBUTING.md) |

**Este arquivo é vivo.** Decisão de arquitetura ou convenção nova entra aqui, no mesmo Pull Request que a
introduz. Se o código diverge deste documento, um dos dois está errado — e vale a pena descobrir qual
antes de seguir.
