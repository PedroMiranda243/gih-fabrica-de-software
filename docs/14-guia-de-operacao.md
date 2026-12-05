# 14 — Guia de operação

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 1.8 — 05/12/2026 · as marcações do vídeo vertical no documento da entrega final (1.7 — 04/12/2026, os documentos da versão 1.0.0 e o da entrega final; 1.6 — 30/11/2026, a medição da importação na carga máxima; 1.5 — 30/11/2026, a medição da taxa de mutação; 1.4 — 30/11/2026, como congelar os manuais e gerar os PDFs deles, e os registros do código e do repositório; 1.3 — 29/11/2026, como refazer as telas dos manuais; 1.2 — 29/11/2026, como conferir o PDF antes de entregar e como testar o gerador; 1.1 — 28/11/2026, o que cada medição faz, dito pelo nome do script; 1.0 — 16/11/2026, H109, Sprint 10; em 17/11 entraram os filtros por marco e a instalação do zero, sem nova versão)
**Responsáveis:** João Pedro (scripts e testes), Pedro (API e núcleo), Marcio (documentação)

---

O [README](../README.md) diz o que é preciso para **subir e avaliar** o sistema. Este guia tem o resto: o
que a equipe usa para desenvolver, testar, medir, administrar e montar as entregas. Os comandos são dados a
partir da raiz do repositório, salvo quando dizem outra coisa, e no formato do Git Bash; as diferenças do
PowerShell vêm ao lado.

**A senha do administrador** aparece em vários comandos como `GIH_ADMIN_SENHA=...`. No PowerShell, ela vai
numa variável antes: `$env:GIH_ADMIN_SENHA = "..."`, e depois o comando sem o prefixo. Ela nunca vai para
arquivo versionado.

## Desenvolver a API fora do contêiner

Para ter recarga automática ao salvar, o banco fica no contêiner e a API roda na máquina:

```bash
docker compose up -d postgres
cd api
python -m venv .venv && .venv/Scripts/activate      # Linux/Mac: source .venv/bin/activate
pip install -r requirements-dev.txt -r ../modelo/requirements.txt
pip install --no-deps -e ../modelo                   # o modelo preditivo, que a API chama
pip install --no-deps -e ../nucleo                   # o otimizador serial, idem
alembic upgrade head
uvicorn app.main:app --reload
```

A API fora do contêiner lê o `DATABASE_URL` do `api/.env` — o mesmo formato do `.env` da raiz, apontando
para `localhost` e para a porta publicada do banco (**5433** por padrão, `POSTGRES_PORT`). A 5432 costuma
estar ocupada por outro PostgreSQL na máquina, e as migrações rodariam no banco errado.

**Os testes e a análise estática**, de dentro de `api/`:

```bash
pytest
ruff check .
```

Os testes precisam do PostgreSQL no ar: eles criam um banco `gih_teste` separado, aplicam as migrações nele
e limpam as tabelas entre cada teste. SQLite em memória seria mais rápido e não exercitaria `JSONB`, os tipos
`ENUM` nem as restrições `CHECK` do esquema. O projeto não usa `ruff format`: o formato segue o do arquivo
vizinho.

Os testes que falam com o modelo de linguagem de verdade rodam quando o `OLLAMA_BASE_URL` do `api/.env`
aponta para um Ollama com o modelo (fora do Docker, `http://localhost:11434`); sem ele, pulam. Com
`GIH_ASSISTENTE_OBRIGATORIO=1`, reprovam em vez de pular.

**A interface**, de dentro de `web/`, com o Node 22: `npm ci`, `npm run lint` e `npm test`. O
`docker compose up` já a serve em `http://localhost:5173`, com recarga ao salvar.

**Mudou uma rota da API?** Ela precisa entrar na matriz de rastreabilidade (`docs/11`) e na documentação
da API (`api/app/documentacao_api.py`) — os testes reprovam a rota que falta em uma das duas. Depois:

```bash
api/.venv/Scripts/python scripts/exportar_api.py
```

Ele grava de novo o `docs/api/openapi.json` e o `docs/13-api.md`, a partir da mesma especificação do Swagger.
O teste da documentação reprova os dois quando ficam velhos.

## Verificação de ponta a ponta

A suíte do `pytest` sobe a aplicação em processo. A verificação abaixo roda contra **a API no ar** — HTTP
real, cookie real, banco real — e reporta cada checagem agrupada pelos itens de entrega da disciplina. É
também o roteiro da demonstração.

```bash
docker compose up -d
cd api
GIH_ADMIN_SENHA=... python e2e/verificacao.py
```

**Ela roda do Python da máquina, com as dependências da API**: o `.venv` da seção anterior. Sem ele, para no
primeiro `import`. O comando **sai com código diferente de zero** se qualquer verificação falhar — senão não é
verificação, é impressão.

Na mesma pasta estão os outros roteiros contra o sistema no ar: `validacoes.py` (a API recusa dado inválido
com mensagem clara), `transcricao_permissoes.py` (cada perfil, o que pode e o que não pode),
`persistencia.py` (os dados sobrevivem a reiniciar os contêineres) e as transcrições de cada módulo.

**A verificação não deixa resíduo no banco da equipe.** Ela importa relatórios em semanas no futuro, e antes
elas se acumulavam até o painel abrir numa semana de 2055. Agora, no fim de cada execução — mesmo
interrompida —, os períodos, importações, métricas, parceiros e categorias que ela gravou saem do banco, e a
última checagem confere que o painel voltou a abrir onde abria. Os usuários de teste ficam **desativados**,
não apagados, porque a trilha de auditoria aponta para eles. As transcrições fazem o mesmo.

A limpeza vai **direto no banco**, pelo `DATABASE_URL` do `.env`, porque a API recusa de propósito apagar
histórico — o porquê completo está em [`api/e2e/limpeza.py`](../api/e2e/limpeza.py). Se o `DATABASE_URL`
apontar para outro banco que não o da API, a limpeza recusa e a verificação reprova, em vez de dar por limpo
o banco errado.

A persistência desliga e religa os contêineres, e as validações param o banco por alguns segundos: rode com
a aplicação livre.

### A instalação do zero

O `scripts/instalar_do_zero.py` faz o que o README manda, num clone novo, e transcreve cada passo: o clone e
o `.env`, o `docker compose up -d`, a saúde, a senha sorteada no log (que ele usa e **não imprime**), a base
de demonstração, o `psql`, a documentação da API, e a verificação e a persistência do próprio clone. No fim,
ele desmonta o ensaio.

```bash
docker compose stop          # o ensaio usa as portas do README
api/.venv/Scripts/python scripts/instalar_do_zero.py --ref main
docker compose up -d
```

O ensaio é **um projeto à parte do Docker**, `gih-rc`: o volume do sistema principal não é tocado, e o
`down -v` do fim só roda depois de o script conferir que o Compose fala com o `gih-rc`. Com `--sem-cache`,
as imagens são construídas de novo, sem o cache do Docker; com `--manter`, o ensaio fica no ar. Ele não
substitui a validação do README por quem não o escreveu (H72, [`validacao-do-readme.md`](validacao-do-readme.md)).

## Testes pela tela

Os casos de teste do [`docs/12`](12-plano-de-testes.md) — funcionais, de validação e de navegação —
executados num navegador de verdade (o Edge ou o Chrome da máquina), contra o sistema no ar. Cada caso
registra o resultado obtido ao lado do esperado, com uma captura:

```bash
api/.venv/Scripts/python -m pip install -r scripts/requisitos-medicao.txt
GIH_ADMIN_SENHA=... api/.venv/Scripts/python scripts/testar_na_tela.py --saida <pasta>
```

`--so CT-N` roda só os de navegação; `--navegador chrome`, no Chrome; `--ver` abre a janela e vai devagar,
para demonstrar. Como a verificação, ele não deixa resíduo: as contas e os dados de teste levam a marca da
execução e saem no fim. Os dois casos do assistente pedem o perfil `assistente`; sem ele, saem como "não
executados".

## Medição de desempenho

```bash
api/.venv/Scripts/python scripts/medir_painel.py        # o painel com 5.000 parceiros (H40)
api/.venv/Scripts/python scripts/medir_importacao.py    # 52 semanas pela API, registro a registro (RNF04), depois do painel com 52
api/.venv/Scripts/python scripts/medir_modelo.py        # o modelo contra as referências (H46)
api/.venv/Scripts/python scripts/medir_otimizador.py    # o otimizador contra o guloso e o teto (H49)
api/.venv/Scripts/python scripts/medir_assistente.py    # o assistente contra o modelo de verdade (H65 a H68)
api/.venv/Scripts/python scripts/revisar_regras.py      # as regras RN01 a RN12, com o esperado e o que voltou (H99)
GIH_ADMIN_SENHA=... api/.venv/Scripts/python scripts/medir_telas.py   # as 30 telas: rolagem, axe e contraste (H76)
```

As duas últimas gravam [`docs/medicoes/regras.md`](medicoes/regras.md) e
[`docs/medicoes/acessibilidade.md`](medicoes/acessibilidade.md); a das telas usa o Edge da máquina e as
dependências de `scripts/requisitos-medicao.txt`, e roda contra o sistema no ar.

O núcleo em C++ é medido no contêiner, que é onde ele roda (ADR-012) — o OpenMP e a GPU contra o C++ serial,
o RNF01 e o RNF02 no cenário de referência, a transferência para a GPU e o kernel de avaliação:

```bash
docker build -t gih-nucleo nucleo
docker run --rm --gpus all -v "$PWD:/repo" -w /repo gih-nucleo python scripts/medir_nucleo.py
```

O `medir_mutacao.py` usa a mesma imagem, sem GPU, e compara o ganho do plano com outras taxas de mutação (ADR-011).
Ele não mede tempo:

```bash
docker run --rm -v "$PWD:/repo" -w /repo gih-nucleo python scripts/medir_mutacao.py
```

O `medir_painel.py` mede o tempo de resposta do painel (RNF03) e confere por `EXPLAIN` que as consultas têm
índice que as atenda. O `medir_otimizador.py` fixa o tempo do baseline serial, que é o denominador do
*speedup* (RNF02). O `medir_assistente.py` pede o modelo de linguagem no ar (o perfil `assistente`). Esses três
e o `medir_modelo.py` criam o banco `gih_medicao` na mesma instância e geram a massa lá — **o banco de
trabalho não é tocado**, então dá para medir com a aplicação aberta em outra janela.

O resultado é gravado em [`docs/medicoes/`](medicoes/), com o comando e a semente que o produzem.

## Dados de demonstração e o banco

O repositório **não contém dados reais**. Toda a massa de demonstração é gerada por script.

Para avaliar, o caminho é o `popular-demonstracao`, de dentro do contêiner, como no README. Os scripts abaixo
são os da equipe, e rodam do Python da máquina, com o `.venv` da API:

```bash
python scripts/gerar_dados_sinteticos.py --parceiros 2000 --periodos 12
python scripts/resetar_banco.py --parceiros 500
```

O gerador produz redes de 100 a 10.000 parceiros, com **cauda longa** (numa rede de algumas centenas, os 15
maiores parceiros concentram cerca de um terço do faturamento), perfis de trajetória distintos — em ascensão,
em queda, estável, volátil e recém-chegado —, sazonalidade e ruído. A semente é parametrizável, então a mesma
execução sempre produz a mesma rede.

Isso não é enfeite: sem cauda longa não existiria o problema que o produto resolve, e sem perfis de
trajetória não haveria o que segmentar nem o que o modelo preditivo aprender. O mesmo gerador alimenta o
benchmark do otimizador, que precisa de escala para evidenciar o ganho de paralelismo.

O `resetar_banco.py` reverte as migrações, reaplica, repovoa, segmenta e treina o modelo — é o ciclo que se
usa dezenas de vezes por dia durante o desenvolvimento.

**Os usuários vão junto.** No fim, o reset recria o administrador — com a senha de `ADMIN_SENHA`, ou sorteada
e impressa na saída do próprio reset, e não no log — e reinicia a API, cujas conexões abertas guardavam
consultas preparadas das tabelas antigas e respondiam erro interno (#115). Logins pessoais se recriam com
`criar-usuario`, como no README, ou pela tela **Usuários**.

**A estrutura do banco no ar**, tabela por tabela — colunas, tipos, chaves, restrições, índices e quantas
linhas cada uma tem —, lida do catálogo do PostgreSQL, e não escrita à mão:

```bash
api/.venv/Scripts/python scripts/descrever_banco.py --saida <arquivo>
```

Ele só lê, e usa o mesmo `DATABASE_URL` da verificação. O `docs/08` descreve o mesmo banco à mão, e o
`api/tests/test_modelo_de_dados.py` confere, a cada Pull Request, que o documento, as migrações e o banco
dizem a mesma coisa.

## Administração pelo terminal

As telas **Usuários** e **Configuração** cobrem a administração pelo navegador. Os comandos abaixo fazem o
mesmo pelo terminal, para quem administra sem abrir a aplicação. Criar usuário e redefinir senha estão no
README, em *Primeiro acesso*.

Os limiares da segmentação (RF21) — tamanho do Top N, períodos de queda para caracterizar risco e períodos de
histórico para o parceiro ainda ser recém-chegado:

```bash
docker compose exec api python -m app.cli configurar-segmentacao
docker compose exec api python -m app.cli configurar-segmentacao --top-n 20 --reprocessar
```

Sem argumento, mostra o que está em vigor. **Pelo terminal, alterar não reclassifica nenhum período** até o
`--reprocessar` ou o comando abaixo. Pela tela **Configuração**, o período mais recente muda na hora, e os
anteriores mantêm a classificação antiga até:

```bash
docker compose exec api python -m app.cli reprocessar-segmentos
```

Esse último é também o que classifica uma base carregada antes da segmentação existir — sem ele, o painel
mostra a distribuição vazia sem dizer por quê.

O modelo preditivo (UC07) treina pela tela **Modelo** ou pelo terminal:

```bash
docker compose exec api python -m app.cli treinar-modelo
```

Pelo terminal ele roda até o fim e imprime as métricas contra as referências e a versão que ficou em uso. As
regras são as da tela: com menos de 8 períodos na base o treino é recusado (RN09), e a versão treinada só
entra em uso se superar as referências (UC07-A1). O `resetar_banco.py` e o `popular-demonstracao` já treinam
depois de segmentar, e a base de demonstração nasce com previsão.

A campanha (UC08) se calcula pela tela **Campanha**, só pelo Gestor; o Analista consulta. O plano parte das
previsões da versão em uso: sem modelo treinado, a tela diz isso e não calcula. A busca roda em segundo plano,
uma por vez, e a campanha inviável é registrada sem plano, dizendo a restrição e quanto falta (RN07).

## Acesso de fora de casa, por rede privada

**O sistema não fica na internet, e isso é de propósito.** Todas as portas ficam presas à própria máquina
(RNF30). Para usá-lo de outro aparelho — o celular, o notebook, fora de casa —, o caminho é uma **rede
privada** (Tailscale): só os aparelhos da sua conta, ou os que você convidar, chegam ao sistema, por conexão
cifrada e HTTPS; e depois ainda vem o login do GIH. Um link público por túnel foi avaliado e recusado — o
porquê está na ADR-014 do [`docs/07`](07-arquitetura-preliminar.md).

É um perfil opcional, como o do modelo de linguagem. Sem ele, nada disto sobe.

**Uma vez só, na sua conta:**

1. Crie uma conta gratuita em `tailscale.com`, com **verificação em duas etapas** no login que você usar.
2. No painel dela, em **DNS**, ligue **MagicDNS** e **HTTPS Certificates**.

**Na máquina que roda o sistema:**

```bash
docker compose --profile remoto up -d --build
docker compose --profile remoto logs tailscale
```

O primeiro comando sobe dois serviços: a `borda`, que entrega a interface empacotada e repassa o `/api`, e o
`tailscale`, o nó da rede privada. O segundo mostra, na primeira subida, a linha `To authenticate, visit:` com
um endereço: abra-o, entre na sua conta e aprove a máquina **`gih`**. A identidade fica guardada num volume, e
as subidas seguintes entram sozinhas. Com a GPU ou o modelo de linguagem, junte o arquivo e o perfil deles ao
comando, como no README.

**No aparelho de onde você vai acessar:** instale o aplicativo do Tailscale, entre com a mesma conta e abra
`https://gih.<nome-da-sua-rede>.ts.net`. O endereço exato aparece no painel, em *Machines*, e na saída da
conferência abaixo. A primeira abertura leva alguns segundos, enquanto o certificado é emitido.

**Confira antes de confiar**, depois de mexer no Compose e antes de cada demonstração feita de fora:

```bash
python scripts/conferir_acesso_remoto.py
```

O roteiro reprova se alguma porta sair do `127.0.0.1`, se a borda entregar o servidor de desenvolvimento ou a
documentação interativa da API, se o cookie de sessão sair sem `Secure`, ou se o acesso estiver aberto para
fora da rede privada (Funnel). Com `GIH_ADMIN_SENHA` no ambiente, ele confere também o cookie; a sessão que
abre para isso é encerrada no fim.

| Para… | Faça |
|---|---|
| **Convidar um colega** | No painel, *Machines* › `gih` › *Share*: ele aceita com a conta **dele** e instala o aplicativo. Vê só esta máquina. O usuário dele no GIH é criado na tela **Usuários**, como qualquer outro |
| **Tirar o acesso de um colega** | No painel, remova o compartilhamento. No GIH, desative o usuário |
| **Desligar o acesso remoto** | `docker compose --profile remoto stop tailscale borda` |
| **Cortar tudo, de vez** | No painel, remova a máquina `gih`. Para voltar, é autorizar de novo |
| **Perdeu um aparelho** | No painel, remova o aparelho; no GIH, troque a senha em **Minha conta**, que derruba as outras sessões |

O que vale saber:

- **A máquina precisa ficar ligada**, sem suspender, e com o Docker aberto. Se o endereço parou de responder,
  é quase sempre isso.
- **A autorização da máquina vence em 180 dias**, por padrão. No painel, em *Machines* › `gih`, dá para
  desligar o vencimento.
- **O nome `gih` e o da sua rede ficam no registro público de certificados.** O endereço não responde fora da
  rede; só não ponha nada sensível no nome (`TS_HOSTNAME`, no `.env`).
- **Cinco senhas erradas seguidas, de qualquer aparelho de fora, travam o login de fora por 15 minutos** — o
  bloqueio é por origem (RNF11), e todos os remotos chegam pela borda. O acesso por esta máquina não é afetado.
- **Não troque isto por um túnel público**, nem tire o `127.0.0.1` de uma porta "só para testar": o roteiro de
  conferência reprova as duas coisas.

## Como gerar as entregas

O documento de cada entrega é acumulado — traz as sprints anteriores e a atual — e é **gerado a partir da
documentação deste repositório**, e não escrito à parte. O gerador fica em [`docs/entrega/`](entrega/), com
uma seção por sprint em `secoes/`:

```bash
node docs/entrega/renderizar_diagramas.js   # diagramas, a partir dos blocos mermaid do markdown
node docs/entrega/gerar.js                  # monta o .docx
powershell -ExecutionPolicy Bypass -File docs/entrega/converter_pdf.ps1 -Nome GRUPO-18-GIH-SPRINT-NN
```

A conversão pelo Word trava nesta máquina com frequência, sem erro e sem janela. Quando acontecer, o caminho
é abrir o `.docx` no Word e usar **Arquivo › Exportar › Criar PDF** — o resultado é o mesmo.

**A documentação técnica final** (H73) — a arquitetura e as ADRs, o modelo de dados, as classes e os
serviços, e os resultados medidos — não é escrita à parte: cada parte é o arquivo do repositório, convertido
como está (`docs/07`, `docs/08`, `docs/10` e `docs/medicoes/`). Ao contrário das entregas, que são o retrato
de uma data, ela **se regera a cada mudança** da documentação:

```bash
node docs/entrega/renderizar_diagramas.js arquitetura-geral   # só os diagramas que mudaram, pelo nome
node docs/entrega/gerar_documentacao.js
```

Sem nomes, o `renderizar_diagramas.js` refaz todos — e o Mermaid não sai idêntico de uma execução para a
outra, então o diff ganha arquivos que não mudaram de conteúdo. O PDF sai do `.docx` pelo Word, como o das
entregas.

O de uma versão sai com o nome da tag: `node docs/entrega/gerar_documentacao.js v1.0.0` grava o
`GRUPO-18-GIH-DOCUMENTACAO-TECNICA-1.0.0.docx`, e nunca fica por cima do vivo, que a Parte XI cita. Ele recusa
se um texto ou um diagrama mudou desde a tag, porque o documento não seria o daquela versão.

**As evidências de execução** vêm de execuções reais, e não são transcritas à mão. Cada entrega grava na sua
própria pasta, `docs/entrega/evidencias/sprintNN/`, e **a pasta de uma sprint já entregue não se regera** —
é o retrato daquela data:

```bash
cd api
GIH_ADMIN_SENHA=... python e2e/verificacao.py        > ../docs/entrega/evidencias/sprintNN/verificacao.txt
GIH_ADMIN_SENHA=... python e2e/transcricao_modelo.py > ../docs/entrega/evidencias/sprintNN/modelo.txt
GIH_ADMIN_SENHA=... python e2e/validacoes.py         > ../docs/entrega/evidencias/sprintNN/validacoes.txt
GIH_ADMIN_SENHA=... python e2e/persistencia.py       > ../docs/entrega/evidencias/sprintNN/persistencia.txt
cd ..
GIH_ADMIN_SENHA=... node docs/entrega/capturar_sprintNN.js       # as telas da sprint
api/.venv/Scripts/python scripts/registrar_testes.py --saida docs/entrega/evidencias/sprintNN
python scripts/registrar_bugs.py --desde AAAA-MM-DD --marco "Sprint NN acadêmica" --saida docs/entrega/evidencias/sprintNN
python scripts/registrar_revisoes.py --depois-do-pr NNN --marco "Sprint NN acadêmica" --saida docs/entrega/evidencias/sprintNN
node docs/entrega/registrar_commits.js > docs/entrega/evidencias/sprintNN/commits.txt
node docs/entrega/registrar_produto.js > docs/entrega/evidencias/sprintNN/produto.json   # no começo da rodada final
python scripts/registrar_repositorio.py --saida docs/entrega/evidencias/sprintNN
api/.venv/Scripts/python scripts/revisar_codigo.py --auditorias PASTA --saida docs/entrega/evidencias/sprintNN
```

O `registrar_produto.js` guarda o hash dos arquivos do sistema, e a geração para se algum mudar depois da
rodada. O `registrar_repositorio.py` só lê o GitHub, com um `gh` de administrador. O `revisar_codigo.py` mede o
código e junta as saídas das ferramentas externas, que estão no
[17 — Revisão do código](17-revisao-do-codigo.md#como-repetir).

Os registros de bugs e de revisões leem o GitHub, e pedem o `gh` autenticado; a janela das revisões começa
depois do PR do PDF da entrega anterior. O `--marco` separa os defeitos e os PRs pelo marco: é o que divide duas
sprints entregues no mesmo PDF, como a 09 e a 10. Ele compara o começo do título, e por isso vai com o
"acadêmica": há um marco antigo, "Sprint 10 · Otimizador integrado…", das sprints internas. Um PR sem marco fica
de fora — confira os da janela antes de gerar. Nenhum dos scripts deixa resíduo no banco. A seção de uma parte já entregue lê só a cópia da pasta dela, e
nunca o arquivo vivo: antes de exportar o PDF, compare o texto e as figuras das partes anteriores com o
documento já entregue (CLAUDE.md, seção 7).

**Antes de entregar, confira o PDF.** O Word não avisa quando uma página fica em branco ou quando uma parte
antiga muda. O `conferir_pdf.py` compara cada parte já entregue com o PDF enviado: o texto, as páginas e
**o que há em cada página**, com cada letra, linha, fundo e figura. Basta uma letra apagada ou uma figura meio
ponto fora do lugar para ele reprovar. Uma atualização do Word pode redesenhar as páginas com diferenças que não
aparecem. O script aceita isso se tudo for igual e se nada se mover mais que 0,25 ponto (0,09 mm), e informa quantas
páginas mudaram assim. Ele também aponta as páginas quase vazias e grava miniaturas das partes novas, para uma pessoa olhar. Ele usa o `pypdfium2` (BSD-3 e Apache-2.0) e o
`Pillow` (MIT-CMU), num ambiente à parte: os dois não entram nas dependências do projeto.

```bash
python -m venv ../gih-pdf && ../gih-pdf/Scripts/python -m pip install pypdfium2 Pillow
../gih-pdf/Scripts/python docs/entrega/conferir_pdf.py docs/entregas/GRUPO-18-GIH-SPRINT-NN.pdf \
    --entregue docs/entregas/GRUPO-18-GIH-SPRINT-MM.pdf --saida ../gih-pdf/miniaturas --miniaturas NN
```

Em `--entregue` vai o último PDF enviado; em `--miniaturas`, a parte nova, em romanos, ou `tudo`.

**Mudou o conversor de Markdown** (`docs/entrega/comum/`)? Rode `npm ci` e `npm test` em `docs/entrega/`. Depois
gere a última entrega antes e depois da mudança e compare os dois `.docx` por dentro: só o
`docProps/core.xml`, que guarda a data, pode mudar.

### Os PDFs dos manuais

O manual no PDF próprio e o que está dentro da entrega saem da **mesma cópia congelada**. Congele depois da
rodada final e com os manuais já no Git, e gere os dois documentos:

```bash
node docs/entrega/congelar_manuais.js sprintNN   # recusa se o sistema mudou desde a rodada
node docs/entrega/gerar_manuais.js sprintNN
```

Só os da Sprint 11 saem sem a versão no nome, porque a Parte XI tem links para eles. Os de qualquer outra
entrega levam a versão, como `GRUPO-18-GIH-MANUAL-TECNICO-1.0.0.docx`, e nunca ficam por cima daqueles.

### O documento da entrega final

É um PDF curto, com os links de tudo o que o avaliador precisa. Os links ficam em
`docs/entrega/final/links.json`, e os números saem das evidências da Sprint 12:

```bash
node docs/entrega/gerar_entrega_final.js --rascunho   # lista o que falta e marca PENDENTE no lugar do link
node docs/entrega/gerar_entrega_final.js              # o que vai ser enviado
```

Sem o `--rascunho`, ele recusa: link faltando, provisório ou fora do site certo (o repositório no GitHub, o
vídeo horizontal no YouTube e o vertical no Instagram); link para outra versão ou para um arquivo que não
existe; equipe ou turma diferente do `docs/06` e do README; e produto diferente do da tag. Antes de gerar o
que vai ser enviado, abra cada link num aparelho sem login e registre a data em `links_abertos_em`. No Reel,
confira também quem ficou marcado e registre em `marcados_no_instagram`: o Instagram pode descartar uma
marcação sem avisar, e o documento só diz "as duas marcações" quando as duas ficaram.

### As telas dos manuais

O [Manual do Usuário](15-manual-do-usuario.md) usa as capturas de `docs/manual/telas/`. Quando uma tela mudar,
refaça a etapa dela. O sistema precisa estar no ar com a GPU, o assistente e uma base de demonstração:

```bash
GIH_ADMIN_SENHA=... node docs/entrega/capturar_manual.js otimizacao
```

As etapas, nesta ordem, são `otimizacao`, `acesso`, `analise`, `comunicacao`, `administracao` e `importacao`. A
primeira roda o benchmark, que precisa da placa livre. Por isso, ela vem antes das que usam o modelo de
linguagem. A última importa uma semana nova.

**Faça um backup antes** (veja o [Manual Técnico](16-manual-tecnico.md#backup-e-restauração)). O roteiro usa contas
descartáveis, apaga o que gravou e compara as contagens da base antes e depois. Se sobrar alguma coisa, ele
reprova. Só ficam os registros de segurança, como a auditoria, e as contas desativadas.

**Depois, olhe cada imagem.** O roteiro confere se algumas partes da tela aparecem, mas não julga o resultado.
Olhando as imagens, a equipe achou valores repetidos no eixo do gráfico (#336), códigos internos em mensagens
(#337) e textos encobertos no gráfico (#338).
