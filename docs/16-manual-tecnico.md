# 16 — Manual Técnico

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 1.2 — 01/12/2026 · H112, Sprint 11, e H116, Sprint 12 · para o sistema na versão 1.0.0
**Responsáveis:** Marcio (texto), Pedro (API e núcleo), João Pedro (banco, backup e o teste que compara o manual com o sistema), Thiago (repositório)

Um teste confere se as variáveis, as dependências, as tabelas, os comandos e os grupos da API deste manual são os
do sistema (`api/tests/test_manuais.py`).

## Visão geral da arquitetura

O GIH recebe o relatório semanal de uma rede de parceiros e devolve quatro coisas: o painel, a previsão, o plano
de campanha e as mensagens. Ele roda inteiro na máquina de quem o usa, sem serviço pago e sem IA de terceiros.

![Diagrama da arquitetura: navegador, interface, API, núcleo computacional, assistente e banco](entrega/diagramas/arquitetura-geral.png "A arquitetura geral")

| Camada | O que faz | O que não faz |
|---|---|---|
| **Interface** (`web/`) | Mostra os dados e recebe o que a pessoa digita | Nenhuma regra de negócio. Esconder um botão não é controle de acesso |
| **API** (`api/`) | Regras de negócio, permissões, gravação e coordenação dos cálculos | Não faz cálculo pesado dentro da requisição |
| **Núcleo computacional** (`modelo/` e `nucleo/`) | Prevê e otimiza | Não conhece o banco, as contas nem as regras de negócio |
| **Assistente** (Ollama) | Entende a pergunta e escreve textos | **Nunca calcula um número** |
| **Banco** (PostgreSQL) | Guarda os dados e recusa estados inválidos | Nenhuma regra de negócio |

**Onde cada parte roda.** A interface, a API e o banco são três contêineres. O modelo preditivo roda no processo
da API, em segundo plano. O otimizador em C++ é um executável dentro da imagem da API, que o chama como um
processo à parte. A GPU, o assistente e o acesso remoto são opcionais.

**Sem GPU e sem o assistente, o sistema continua funcionando:** o otimizador usa a CPU, e as mensagens saem do
modelo fixo, com os mesmos números. Só a tela **Assistente** avisa que está indisponível.

### O caminho dos dados

Os módulos não se chamam: cada um grava o resultado no banco, e o seguinte lê de lá. Assim, o risco mostrado na
lista, no cadastro e na campanha é sempre o mesmo número.

![Diagrama do caminho dos dados: importação, segmentação, treino, previsão, otimizador, plano e telas](entrega/diagramas/fluxo-entre-modulos.png "O caminho dos dados entre os módulos")

### Regras que não podem ser quebradas

Estas regras sustentam o sistema. Antes de mudar qualquer parte, leia o [`CLAUDE.md`](../CLAUDE.md) e a decisão
indicada:

1. **As decisões vêm do código, e não do modelo de linguagem.** O segmento, o ranking e o plano são calculados por
   código da equipe (ADR-003 e ADR-013).
2. **A permissão é conferida no servidor, em toda rota.** Toda rota exige uma sessão, menos a de saúde, a de
   entrada e a documentação da API.
3. **O período é obrigatório** em toda importação, e cada parceiro tem uma só medição por período.
4. **Um plano respeita todas as restrições, ou não existe.**
5. **As quatro versões do otimizador chegam ao mesmo plano.** Os sorteios e as contas são iguais em todas
   (ADR-011).
6. **O sistema nunca fica exposto na internet.** Todas as portas ficam presas à própria máquina, e o acesso de
   fora só passa pela rede privada (ADR-014).

As decisões ADR-001 a ADR-015, com as alternativas e as consequências, estão no
[documento de arquitetura](07-arquitetura-preliminar.md#5-decisões-de-arquitetura).

## Tecnologias, linguagens e bibliotecas

| Linguagem | Onde |
|---|---|
| **Python 3.11** | A API, o modelo preditivo, a versão de referência do otimizador e os scripts |
| **C++17**, com **OpenMP** e **CUDA** | As versões rápidas do otimizador |
| **JavaScript** (React) | Só a interface e o gerador dos documentos de entrega |
| **SQL** (PostgreSQL) | O banco, pelo SQLAlchemy e pelas migrações |

### Dependências diretas, com versão e licença

As versões do Python e das imagens são fixas, menos as imagens de base `python:3.11-slim`, `node:22-alpine` e
`postgres:16-alpine`. Essas três recebem as correções da mesma versão quando a imagem é baixada de novo. Na
interface, o `web/package.json` diz a faixa aceita, e o `package-lock.json` fixa a versão exata, que é a da
tabela.

As licenças foram conferidas em **29/11/2026**: as dos pacotes, no próprio pacote instalado; as das imagens, no
repositório oficial de cada projeto; e a do modelo de linguagem, com `ollama show`.

| Dependência | Versão | Licença | Para quê |
|---|---|---|---|
| **API** | | | |
| `fastapi` | 0.115.6 | MIT | As rotas e a documentação da API |
| `uvicorn` | 0.34.0 | BSD-3-Clause | O servidor da API |
| `sqlalchemy` | 2.0.36 | MIT | O acesso ao banco |
| `psycopg` | 3.2.3 | **LGPL-3.0** | A conexão com o PostgreSQL |
| `alembic` | 1.14.0 | MIT | As migrações do banco |
| `pydantic` | 2.14.3 | MIT | A validação do que entra e do que sai |
| `pydantic-settings` | 2.7.0 | MIT | A leitura das variáveis de ambiente |
| `argon2-cffi` | 23.1.0 | MIT | O hash das senhas |
| `python-multipart` | 0.0.34 | Apache-2.0 | O envio de arquivos |
| **Modelo preditivo** | | | |
| `torch` | 2.14.0+cpu | BSD-3-Clause, com partes em outras licenças permissivas | A rede neural, na CPU |
| `numpy` | 2.4.6 | BSD-3-Clause, com partes em outras licenças permissivas | As contas do treino |
| **Interface** | | | |
| `react` | 19.3.1 | MIT | As telas |
| `react-dom` | 19.3.1 | MIT | As telas no navegador |
| `react-router-dom` | 7.18.4 | MIT | Os endereços das telas |
| `@fontsource-variable/atkinson-hyperlegible-next` | 5.3.0 | OFL-1.1 | A fonte, servida pelo próprio sistema |
| **Desenvolvimento e testes** | | | |
| `pytest` | 8.3.4 | MIT | Os testes da API, do modelo e do núcleo |
| `pytest-cov` | 6.0.0 | MIT | A cobertura dos testes |
| `httpx` | 0.28.1 | BSD-3-Clause | As chamadas à API nos testes |
| `ruff` | 0.8.4 | MIT | A análise do código Python |
| `vite` | 8.3.4 | MIT | O servidor de desenvolvimento e o pacote da interface |
| `@vitejs/plugin-react` | 6.1.2 | MIT | O React no Vite |
| `vitest` | 5.0.5 | MIT | Os testes da interface |
| `@testing-library/react` | 16.3.3 | MIT | Os testes das telas |
| `@testing-library/jest-dom` | 7.0.1 | MIT | As conferências dos testes das telas |
| `@testing-library/user-event` | 14.6.8 | MIT | As ações da pessoa nos testes |
| `jsdom` | 30.1.3 | MIT | O navegador simulado dos testes |
| `axe-core` | 4.14.0 | **MPL-2.0** | A conferência de acessibilidade |
| `oxlint` | 1.89.0 | MIT | A análise do código JavaScript |

| Imagem ou programa | Versão | Licença | Para quê |
|---|---|---|---|
| `postgres` | 16-alpine | PostgreSQL License | O banco |
| `python` | 3.11-slim | PSF-2.0 | A base da API |
| `node` | 22-alpine | MIT | A base da interface |
| `ollama/ollama` | 0.32.5 | MIT | O servidor do modelo de linguagem (opcional) |
| `nginxinc/nginx-unprivileged` | 1.30.5-alpine | BSD-2-Clause (nginx) e Apache-2.0 (a imagem) | A borda do acesso remoto (opcional) |
| `tailscale/tailscale` | v1.102.5 | BSD-3-Clause | A rede privada do acesso remoto (opcional) |
| `nvidia/cuda` | 13.4.1-devel-ubuntu24.04 | **Proprietária da NVIDIA**, gratuita | A compilação para a GPU (opcional) |
| Modelo `qwen2.5:7b` | 7 bilhões de parâmetros | Apache-2.0 | A redação do assistente (opcional) |

Fora do sistema, a equipe também usa o `playwright` (Apache-2.0) nos testes pela tela. Para gerar os documentos
de entrega, usa o `docx` (MIT), o `marked` (MIT) e o `@mermaid-js/mermaid-cli` (MIT).

### As licenças que não são permissivas

A regra 2.8 do `CLAUDE.md` pede licenças permissivas (MIT, Apache 2.0 ou BSD) e manda evitar o copyleft forte,
como o da GPL. Quatro dependências não são MIT, Apache nem BSD:

| Dependência | O que a licença pede | Como atendemos |
|---|---|---|
| `psycopg` (LGPL-3.0) | Copyleft **fraco**: quem muda a biblioteca publica a mudança e deixa trocá-la | Usamos a biblioteca sem mudá-la, e ela pode ser trocada no `requirements.txt`. O copyleft dela é fraco, e o que a regra manda evitar é o forte. Trocá-la agora afetaria todo o acesso ao banco, sem necessidade |
| `axe-core` (MPL-2.0) | Copyleft **fraco**, por arquivo: quem muda um arquivo dela publica esse arquivo | Só é usada nos testes, sem mudanças, e não vai no sistema |
| Fonte Atkinson Hyperlegible Next (OFL-1.1) | A fonte não pode ser vendida sozinha, e a licença precisa acompanhá-la | O pacote da fonte traz a licença, e o sistema não vende a fonte |
| CUDA (proprietária, gratuita) | Os termos de uso da NVIDIA | É a exceção prevista na regra 2.8, recomendada pela disciplina. O sistema funciona sem ela |

As imagens do PostgreSQL e do Python também usam licenças próprias, e as duas são permissivas.

## Módulos e componentes

| Pasta | O que tem |
|---|---|
| `api/app/` | A API: as rotas, as regras de negócio, o modelo do banco e os comandos de administração |
| `api/migrations/` | As migrações do banco |
| `api/tests/` e `api/e2e/` | Os testes da API e a verificação de ponta a ponta, com o sistema no ar |
| `modelo/gih_modelo/` | O modelo preditivo: variáveis, referências, rede neural, treino e avaliação |
| `nucleo/gih_nucleo/` | O otimizador em Python, que serve de referência, e a chamada ao executável |
| `nucleo/cpp/` | O mesmo otimizador em C++: em série, com OpenMP e com CUDA |
| `web/src/` | A interface |
| `remoto/` | A entrada do acesso remoto |
| `scripts/` | O gerador de dados fictícios, as medições e os testes pela tela |
| `docs/` | A documentação, as medições e o gerador das entregas |

### Dentro da API

Uma requisição passa por estas camadas, nesta ordem:

1. **A rota**, em `api/app/rotas/`: recebe o pedido e responde. O `exigir`, de `api/app/dependencias.py`, confere a
   sessão e o perfil, e os formatos ficam em `api/app/esquemas.py`.
2. **O serviço**, nos arquivos `servico_*.py`: aplica as regras de negócio. Quando a rota só lista ou consulta, ela
   mesma faz a consulta. Algumas regras ficam em módulos próprios: a segmentação, o ranking, a leitura do
   relatório e a sugestão de categoria.
3. **O modelo do banco**, em `api/app/modelos.py`: as tabelas. As consultas usam parâmetros e nunca são montadas
   com texto.

| Assunto | Onde está |
|---|---|
| Senhas, sessões e bloqueio | `api/app/seguranca.py`, `api/app/sessoes.py` e `api/app/bloqueio.py` |
| Auditoria | `api/app/auditoria.py` grava; `api/app/servico_auditoria.py` lê e resume |
| Leitura do relatório | `api/app/leitor_relatorio.py` e `api/app/servico_importacao.py` |
| Segmentação e ranking | `api/app/servico_segmentacao.py` e `api/app/ranking.py` |
| Previsão | `api/app/servico_previsao.py`, que usa o pacote `gih_modelo` |
| Campanha e benchmark | `api/app/servico_otimizacao.py` e `api/app/servico_benchmark.py`, que usam o `gih_nucleo` |
| Mensagens e assistente | `api/app/redator.py` fala com o Ollama, e `api/app/guarda_numerica.py` confere os números |
| Log e erros | `api/app/registro.py`, `api/app/erros.py` e `api/app/main.py` |
| Comandos de administração | `api/app/cli.py` |

### Dentro da interface

| Pasta em `web/src/` | O que tem |
|---|---|
| `paginas/` | Uma tela por arquivo, com o teste dela ao lado |
| `componentes/` | As partes usadas em várias telas: estrutura, formulários, listas e avisos |
| `graficos/` | Os gráficos, desenhados em SVG, com os números em tabela |
| `navegacao/` | O menu e as permissões de cada endereço. A lista de telas do perfil vem do servidor |
| `api/` | As chamadas à API, a sessão e o acompanhamento dos cálculos longos |
| `estilos/` | As cores, as letras e os espaços, definidos em `tokens.css` |

Os endereços ficam em `web/src/App.jsx`. As regras visuais estão no [sistema visual](09-sistema-visual.md), e os
diagramas de classes, [neste documento](10-diagrama-de-classes.md).

## Banco de dados

O banco é o **PostgreSQL 16**. A estrutura vem só das migrações, e o modelo está em
[três níveis no documento próprio](08-modelo-de-dados.md): entidades, tabelas e banco criado. A cada Pull
Request, um teste compara o documento, as migrações e o banco.

| Tabela | O que guarda |
|---|---|
| **Acesso e auditoria** | |
| `usuario` | As contas, com o hash da senha, o perfil e a situação |
| `sessao_acesso` | As sessões abertas e encerradas. O identificador fica guardado só como hash |
| `tentativa_login` | Cada tentativa de entrada, usada no bloqueio. Também guarda se a senha atual conferiu na troca da própria senha, para encerrar a sessão depois de erros seguidos |
| `auditoria` | Quem fez o quê e quando |
| **Parceiros e desempenho** | |
| `categoria` | Os ramos de atuação |
| `parceiro` | Os comércios da rede, com contato, status e categoria |
| `periodo` | Cada semana, com as datas de início e fim |
| `importacao` | Cada relatório importado: quem, quando e quantas linhas |
| `metrica` | O faturamento e os pedidos de cada parceiro por período |
| `historico_segmento` | O segmento de cada parceiro por período |
| `configuracao_segmentacao` | Os limiares em vigor |
| **Previsão** | |
| `treino_modelo` | Cada treino: as medidas, as referências e os pesos da rede |
| `previsao` | O faturamento previsto e a chance de queda de cada parceiro |
| **Campanha** | |
| `acao_comercial` | O catálogo de ações, com os custos e os efeitos |
| `execucao_otimizador` | Cada cálculo: o pedido, o modo e o resultado |
| `plano_campanha` | O plano de uma execução viável |
| `item_plano` | A ação de cada parceiro no plano |
| `execucao_benchmark` | As medições do benchmark |
| **Mensagens** | |
| `lote_mensagens` | Cada geração de mensagens, com o público e as falhas |
| `mensagem` | O texto gerado, o final, os dados usados e a decisão |

**As ligações entre as tabelas** estão nos cinco diagramas abaixo, um por assunto. Juntos, eles mostram todas as
ligações do [modelo completo](08-modelo-de-dados.md#1-modelo-conceitual-mer), que fica pequeno demais numa página.
A tabela `tentativa_login` não aparece porque não se liga a nenhuma outra. Ela também guarda as tentativas com um
login que não existe.

**Como ler:** na ponta de cada linha, dois traços querem dizer um só. O círculo quer dizer que pode não haver nenhum,
e a ponta que se abre, que pode haver vários.

![Contas: cada sessão é de um usuário. O usuário também se liga à auditoria, ao parceiro que representa e à configuração](entrega/diagramas/mer-acesso.png "As contas e a auditoria")

![Desempenho: a importação é de um usuário e de um período, e origina as métricas. As métricas e o histórico de segmentos ligam parceiro e período. A categoria classifica o parceiro](entrega/diagramas/mer-desempenho.png "Os parceiros e o desempenho")

![Previsão: o treino e a previsão partem de um período, e cada previsão é de um parceiro. Uma linha tracejada liga o treino às previsões](entrega/diagramas/mer-previsao.png "O treino e as previsões, com os campos principais")

Na figura acima, a linha tracejada **não é uma chave estrangeira**. O treino e as previsões se ligam pelo nome da
versão, gravado em `modelo_versao`.

![Campanha: a execução parte de um período e pode produzir um plano. Cada item do plano liga o plano, um parceiro e uma ação comercial. O benchmark se liga só ao usuário](entrega/diagramas/mer-campanha.png "A campanha, do cálculo ao plano")

![Mensagens: cada mensagem é de um parceiro e pode vir de um lote e de um item do plano. Um usuário pede o lote e decide a mensagem](entrega/diagramas/mer-comunicacao.png "As mensagens e a decisão")

**O banco recusa estados inválidos**, mesmo que o código erre. Por exemplo: uma medição repetida para o mesmo
parceiro e período, uma execução sem solução viável e sem motivo, ou uma mensagem decidida sem autor. As
restrições e os índices estão no [modelo de dados](08-modelo-de-dados.md#5-o-que-o-banco-garante-sozinho).

**Nenhum dado é apagado em cadeia.** Usuários e parceiros são desativados, e só um parceiro sem histórico pode
ser excluído. Sessões são encerradas, e importações, substituídas. O registro continua nos dois casos.

**Os dados ficam no volume `dados_postgres`.** Eles continuam lá depois de parar, atualizar ou recriar os
contêineres. O comando `docker compose down -v` apaga **todos os volumes do projeto**. Com eles vão o banco
inteiro, o modelo de linguagem baixado e a identidade da máquina na rede privada. **Não use esse comando numa
instalação com dados.**

## Requisitos de ambiente

**Para usar o sistema, basta o Docker:**

| O quê | Detalhe |
|---|---|
| **Docker com o Compose v2** | Docker Desktop no Windows, com WSL2, ou no macOS; Docker Engine no Linux |
| **Git** | Para baixar o repositório |
| **Memória** | Pelo menos 8 GB na máquina. Em repouso, os três contêineres usam cerca de 0,8 GB |
| **Disco** | Cerca de 5 GB livres |
| **Portas livres** | 5173 (interface), 8000 (API) e 5433 (banco). As duas últimas podem mudar no `.env` |
| **Caminho curto, no Windows** | Em pastas com caminho longo, o `git clone` pode falhar. Use, por exemplo, `C:\gih` |
| **Navegador** | Uma versão atual. Os testes pela tela usam o Edge e, na navegação, também o Chrome |

**Opcionais:**

| Para… | Também é preciso |
|---|---|
| **Usar a GPU no otimizador** | Placa NVIDIA, driver compatível com o CUDA 13 e cerca de 14 GB de disco |
| **Usar o assistente** | Cerca de 13 GB de disco. Com uma placa de 8 GB, ele responde em segundos; na CPU, é bem mais lento |
| **Usar de outro aparelho** | Uma conta gratuita no Tailscale, com verificação em duas etapas |
| **Desenvolver** | Python 3.11 e Node.js 22 |

## Instalação e configuração

### Instalar

```bash
git clone https://github.com/PedroMiranda243/gih-fabrica-de-software.git
cd gih-fabrica-de-software
cp .env.example .env
docker compose up -d
```

No PowerShell, o `cp` também funciona. Na primeira vez, a construção das imagens leva alguns minutos.

Quando a API sobe, ela **espera o banco, aplica as migrações e cria o administrador**, se ainda não houver
nenhum. Para conferir a instalação:

1. `http://localhost:8000/api/health` mostra `"status":"ok"`, `"banco":"ok"` e a versão do sistema;
2. `http://localhost:5173` abre a tela de entrada;
3. `docker compose ps` mostra os três serviços em execução, e o banco como saudável (`healthy`).

Antes do primeiro uso, revise o `.env`. Para testar na própria máquina, os valores de exemplo já servem. Para
usar com dados de verdade, **troque `POSTGRES_PASSWORD` antes da primeira subida**. Faça a mesma troca dentro de
`DATABASE_URL`. Todas as variáveis estão em
[Variáveis de ambiente e serviços](#variáveis-de-ambiente-e-serviços).

### Primeiro acesso

**Não existe senha padrão.** Se `ADMIN_SENHA` estiver vazia, o sistema sorteia uma senha e a mostra **uma única
vez**, no log:

```bash
docker compose logs api | grep "Senha sorteada"
```

No PowerShell:

```powershell
docker compose logs api | Select-String "Senha sorteada"
```

Entre com o login de `ADMIN_LOGIN`, que é `admin` se você não mudou, e troque a senha em **Minha conta**. Crie as
outras contas na tela **Usuários** ou pelo terminal, como em
[Comandos de administração](#comandos-de-administração).

### Dados de demonstração

A base começa vazia. Para experimentar o sistema, carregue dados **totalmente fictícios**:

```bash
docker compose exec api python -m app.cli popular-demonstracao
```

O comando cria 500 parceiros com 12 semanas, calcula os segmentos e treina o modelo. Se a base já tiver dados,
ele não muda nada. A opção `--substituir` **apaga tudo, inclusive as contas**: use só numa base de teste. O
administrador é criado de novo. Se `ADMIN_SENHA` estiver vazia, a senha nova aparece na saída do comando.

### Com a GPU

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Esse comando compila o otimizador com CUDA e entrega a placa à API. Na tela **Campanha**, o modo **GPU** passa a
aparecer. Se a placa falhar durante um cálculo, o sistema usa a CPU e registra o motivo.

Para voltar à CPU, suba o sistema sem o segundo arquivo: `docker compose up -d --build`.

### Com o assistente

```bash
docker compose --profile assistente up -d
```

Na primeira vez, o Docker baixa o Ollama e o modelo, o que ocupa cerca de 13 GB. Para usar também a GPU:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml --profile assistente up -d --build
```

Se já houver um Ollama na máquina, aponte `OLLAMA_BASE_URL` para ele. Nesse caso, não é preciso usar o perfil.

### De outro aparelho

O acesso de fora só funciona por uma **rede privada** (Tailscale), com o perfil `remoto`. **Nunca troque isso por
um link ou túnel público.** O [guia de operação](14-guia-de-operacao.md#acesso-de-fora-de-casa-por-rede-privada)
traz o passo a passo, do convite à remoção de um aparelho.

## Execução do sistema

| Para… | Comando |
|---|---|
| Subir | `docker compose up -d` |
| Ver a situação | `docker compose ps` |
| Acompanhar o log da API | `docker compose logs -f api` |
| Parar sem perder dados | `docker compose stop` |
| Subir a versão nova depois de um `git pull` | `docker compose up -d --build` |

Se o sistema usa a GPU ou os perfis, **repita os mesmos arquivos e perfis em todo comando que sobe os
contêineres**. Sem eles, o `up` recria a API sem a placa. Não é preciso repeti-los sempre: defina as variáveis
abaixo e use os comandos da tabela. O exemplo inclui a GPU e o assistente. No Git Bash:

```bash
export COMPOSE_FILE="docker-compose.yml;docker-compose.gpu.yml"
export COMPOSE_PROFILES=assistente
```

No PowerShell:

```powershell
$env:COMPOSE_FILE = "docker-compose.yml;docker-compose.gpu.yml"
$env:COMPOSE_PROFILES = "assistente"
```

No Linux e no macOS, os arquivos são separados por `:`, em vez de `;`. As variáveis valem só para o terminal
aberto.

Se o Docker for reiniciado, os serviços voltam sozinhos, menos os que foram parados com `stop`.

| Endereço | O que é |
|---|---|
| `http://localhost:5173` | O sistema |
| `http://localhost:8000/api/health` | A saúde da API e do banco, com a versão |
| `http://localhost:8000/api/docs` | A documentação interativa da API |
| `http://localhost:8000/api/redoc` | A mesma documentação, para leitura |

**Os cálculos longos não param quando a pessoa sai da tela.** Se a API for reiniciada durante um treino, uma
campanha, um benchmark ou uma geração de mensagens, o registro em andamento é marcado como **falho** na volta.
Depois disso, a pessoa pode começar outro.

### Comandos de administração

Com o sistema no ar, use `docker compose exec api python -m app.cli`, seguido de um destes comandos:

| Comando | O que faz |
|---|---|
| `criar-admin` | Cria o primeiro administrador, se não houver nenhum. A API já faz isso ao subir |
| `criar-usuario` | Cria uma conta. Pede `--login` e `--nome`; o perfil vai em `--perfil` e, sem essa opção, é Gestor. Não cria contas de Parceiro |
| `redefinir-senha` | Troca a senha de uma conta, informada em `--login`, e encerra as sessões dela |
| `configurar-segmentacao` | Sem opções, mostra os limiares. Para mudá-los, use `--top-n`, `--periodos-tendencia` e `--periodos-novato`. Com `--reprocessar`, classifica de novo todas as semanas; sem essa opção, nenhuma muda. Pela tela, a mais recente muda na hora |
| `reprocessar-segmentos` | Classifica de novo todas as semanas ou só a de `--periodo-id` |
| `treinar-modelo` | Treina o modelo e mostra os resultados |
| `popular-demonstracao` | Carrega a base de demonstração |

As senhas são digitadas no terminal. **Nenhum comando as recebe como argumento**, para que não fiquem no
histórico.

### Para desenvolver

O banco fica no Docker, e a API roda na máquina, recarregando a cada mudança. O passo a passo está em
[Desenvolver a API fora do contêiner](14-guia-de-operacao.md#desenvolver-a-api-fora-do-contêiner). Na interface,
use `npm ci` e `npm run dev`, dentro de `web/`.

| Conferência | Na pasta | Comando |
|---|---|---|
| API | `api/` | `pytest` e `ruff check .` |
| Modelo preditivo | `modelo/` | `pytest` e `ruff check .` |
| Otimizador | `nucleo/` | `pytest` e `ruff check .` |
| Interface | `web/` | `npm run lint`, `npm test` e `npm run build` |

Os testes da API usam um banco separado, o `gih_teste`, e não mexem na base do sistema. Os testes que usam o
sistema no ar, como a verificação de ponta a ponta, os testes pela tela e a instalação do zero, estão no
[guia de operação](14-guia-de-operacao.md#verificação-de-ponta-a-ponta).

## Variáveis de ambiente e serviços

A configuração fica no arquivo `.env`, na raiz do projeto. **Ele não vai para o repositório.** O `.env.example`
traz só valores de exemplo. Nunca coloque uma senha ou chave real no código, na documentação ou numa issue.

Depois de mudar o `.env`, rode `docker compose up -d` com os mesmos arquivos e perfis, para recriar os
contêineres afetados. Reiniciar com `restart` não lê o `.env` de novo.

A coluna **Compose** mostra se o `.env` da raiz muda essa variável no sistema do Docker.

### Variáveis do `.env.example`

| Variável | Padrão | Compose | O que faz |
|---|---|---|---|
| `POSTGRES_USER` | `gih` | Sim | O usuário do banco. Vale só na criação do volume |
| `POSTGRES_PASSWORD` | `troque-esta-senha` | Sim | A senha do banco. Vale só na criação do volume |
| `POSTGRES_DB` | `gih` | Sim | O nome do banco. Vale só na criação do volume |
| `POSTGRES_PORT` | `5433` | Sim | A porta do banco na máquina |
| `DATABASE_URL` | Aponta para `localhost:5433` | Não | O endereço do banco para a API e os scripts **fora** do contêiner. A API do Docker monta o próprio endereço |
| `API_PORT` | `8000` | Sim | A porta da API na máquina |
| `TZ` | `America/Recife` | Sim | O fuso horário da API. O filtro por data da auditoria usa esse horário |
| `SESSAO_DURACAO_HORAS` | `8` | Sim | Quantas horas a sessão dura, mesmo em uso |
| `COOKIE_SEGURO` | `false` | Sim | `true` só envia o cookie por HTTPS. No acesso remoto, quem faz isso é a borda |
| `ADMIN_LOGIN` | `admin` | Sim | O login do primeiro administrador |
| `ADMIN_NOME` | `Administrador` | Sim | O nome do primeiro administrador |
| `ADMIN_SENHA` | Vazia | Sim | Vazia, o sistema sorteia a senha e a mostra uma vez no log |
| `OLLAMA_BASE_URL` | No Compose, `http://ollama:11434` | Sim | O endereço do Ollama |
| `LLM_MODEL` | `qwen2.5:7b` | Sim | O modelo de linguagem |
| `TS_HOSTNAME` | `gih` | Sim | O nome da máquina na rede privada. Ele fica num registro público |
| `TS_AUTHKEY` | Vazia | Sim | A chave para entrar na rede sem abrir o link. É **segredo**, e só vai no `.env` |

### Variáveis que só a API conhece

Estas sete têm um valor padrão em `api/app/config.py` e **não são repassadas pelo Compose**. Fora do contêiner,
podem ser definidas em `api/.env`. Para mudar uma delas no Docker, acrescente-a em `environment`, no serviço
`api` do `docker-compose.yml`:

| Variável | Padrão | Compose | O que faz |
|---|---|---|---|
| `TAMANHO_MAXIMO_RELATORIO` | `500000` | Não | O tamanho máximo do relatório importado: em bytes, no arquivo, e em caracteres, no texto colado |
| `TAMANHO_MAXIMO_PERGUNTA` | `1000` | Não | O tamanho máximo da pergunta ao assistente, em caracteres |
| `SESSAO_COOKIE` | `gih_sessao` | Não | O nome do cookie de sessão |
| `LOGIN_FALHAS_PARA_BLOQUEAR` | `5` | Não | Quantas senhas erradas seguidas bloqueiam a origem |
| `LOGIN_JANELA_MINUTOS` | `15` | Não | Por quantos minutos essas falhas contam |
| `SENHA_TAMANHO_MINIMO` | `10` | Não | O tamanho mínimo de uma senha nova |
| `LLM_TEMPO_LIMITE_S` | `120` | Não | Quantos segundos a API espera o Ollama |

Fora do Docker, o `api/.env` pode definir todas as variáveis que a API lê. Para ela, o padrão de
`OLLAMA_BASE_URL` é vazio, e o assistente fica desligado. Na interface, `GIH_API_URL` diz onde está a API. No
contêiner da interface, ela já vem definida.

### Os serviços

| Serviço | Quando sobe | Porta na máquina | Para quê |
|---|---|---|---|
| `postgres` | Sempre | `127.0.0.1:5433` | O banco |
| `api` | Sempre | `127.0.0.1:8000` | A API e os cálculos |
| `web` | Sempre | `127.0.0.1:5173` | A interface |
| `ollama` | Perfil `assistente` | Nenhuma | O modelo de linguagem. Só a API o alcança |
| `ollama-modelo` | Perfil `assistente` | Nenhuma | Baixa o modelo e termina |
| `borda` | Perfil `remoto` | Nenhuma | Entrega a interface a quem vem da rede privada |
| `tailscale` | Perfil `remoto` | Nenhuma | Liga a borda à rede privada, com HTTPS |

Nenhuma porta fica aberta para a rede local ou a internet. O Ollama não tem senha, e por isso a porta dele não
pode ser publicada.

## APIs e integrações

### A API REST

A interface usa a mesma API que outros programas podem usar. Os endereços começam com `/api`, e os dados vão e
voltam em JSON. Há três formas de consultá-la:

- **`/api/docs`**, com o sistema no ar, mostra as rotas e permite testá-las;
- [`docs/13-api.md`](13-api.md) traz todas as rotas e um exemplo completo em Python;
- [`docs/api/openapi.json`](api/openapi.json) é a especificação, para gerar clientes. É exportada da própria API.

| Grupo | O que oferece |
|---|---|
| `autenticação` | Entrar, sair, ver a sessão e trocar a própria senha |
| `usuários` | Criar, listar, mudar e redefinir a senha das contas |
| `parceiros` | Cadastro, busca, categorias e exportação |
| `importação` | Prévia, gravação e histórico dos relatórios |
| `painel` | Indicadores, evolução, segmentos e ranking |
| `configuração` | Os limiares da segmentação |
| `modelo preditivo` | O treino, o histórico e a versão em uso |
| `campanha` | O cálculo do plano, as execuções, a comparação e o catálogo |
| `benchmark` | A comparação entre os modos do otimizador |
| `mensagens` | A geração, a fila de aprovação e a exportação |
| `portal do parceiro` | O desempenho do próprio comércio |
| `assistente` | As perguntas e respostas |
| `auditoria` | A busca e a exportação da trilha |
| `relatórios` | Os quatro relatórios, na tela e em CSV |
| `ajuda` | As regras em vigor |
| `sistema` | A saúde da API e do banco |

**Como a API funciona:**

- **A sessão fica no servidor.** `POST /api/sessao` devolve um cookie que o JavaScript não lê (`HttpOnly`) e que
  os pedidos vindos de outros sites não levam, a não ser quando um link abre o sistema (`SameSite=Lax`). Não há
  chave de API nem token.
- **A permissão** de cada rota está na documentação. Sem sessão, a resposta é `401`. Sem permissão, é `403`, e a
  tentativa é registrada na auditoria.
- **Os erros** vêm em português. Quando uma regra de negócio recusa o pedido, a resposta é `409`, com o que
  fazer. Um campo inválido responde `422`. Uma falha inesperada responde `500`, sem detalhes internos, mas com o
  identificador do erro.
- **Cálculos longos** respondem `202` na hora e continuam em segundo plano. O acompanhamento é feito pelo `id`.
- **Dinheiro** vai e volta como texto, como `"12500.40"`, para não perder centavos.

### As integrações entre as partes

| Ligação | Como funciona |
|---|---|
| Interface → API | A interface usa o próprio endereço, e o servidor dela repassa os pedidos de `/api`. Assim, o cookie funciona sem liberar o acesso a outros sites (CORS) |
| API → modelo preditivo | Chamada direta em Python, no processo da API. O treino roda em segundo plano |
| API → otimizador em C++ | A API chama o executável `gih-nucleo`, envia o problema em texto e lê o plano. Se a GPU não responder, usa a CPU e registra o motivo |
| API → Ollama | HTTP, dentro da rede do Docker. Se ele não responder a tempo, as mensagens usam o modelo fixo |
| Sistema → outros programas | Arquivos CSV, protegidos contra fórmulas que uma planilha poderia executar |

**O sistema não se conecta aos aplicativos de delivery nem envia mensagens.** Essa escolha é explicada na
[visão do produto](01-visao-do-produto.md).

## IA, processamento e otimização

O sistema tem quatro componentes. Os três primeiros calculam, e **só o último usa um modelo de linguagem, e só
para escrever**.

### A segmentação

Cada parceiro recebe um segmento por período, sempre pela mesma regra (RN01). O primeiro critério que servir
define o segmento: Prospecção, Recém-chegado, Em risco, Top, Em ascensão ou Estável. **Em risco vem antes de Top
de propósito**, para a equipe agir antes de o parceiro sair do Top. Os limiares ficam no banco e podem ser
mudados em **Configuração**.

### O modelo preditivo

| Item | Como é |
|---|---|
| **O que prevê** | O faturamento da próxima semana e a chance de o parceiro estar em risco nela |
| **O que usa** | As últimas quatro semanas do parceiro: vendas, pedidos, ticket médio, tendência, posição, categoria e tempo na rede |
| **A rede** | Uma rede neural pequena em PyTorch, criada e treinada pela equipe |
| **Como é avaliado** | Os períodos são separados **por data**. A semana mais recente testa, a anterior valida, e as outras treinam. Assim, o modelo nunca aprende com o futuro |
| **Com o que é comparado** | Contas simples: repetir a última semana, usar a média móvel e, no risco, usar a proporção já observada |
| **Quando entra em uso** | Só se errar menos que as contas simples **nos dois resultados**. O faturamento é medido pelo MAPE e o risco, pelo Brier |
| **Onde fica** | Os pesos ficam no banco, junto de cada treino |

Para treinar, a base precisa de pelo menos oito períodos. Para ter uma previsão, o parceiro precisa de pelo menos
quatro. Os resultados medidos estão na [medição do modelo](medicoes/modelo.md), e a decisão, na ADR-010.

### O otimizador

**O problema:** escolher no máximo uma ação para cada parceiro, com o **maior ganho esperado**, sem passar do
orçamento nem do número de ações e respeitando as cotas. O ganho soma o crescimento que a ação pode trazer e a
perda que pode evitar (RN10). A formulação completa está na
[seção 4.1 da arquitetura](07-arquitetura-preliminar.md#41-formalização-do-problema).

**Como resolve:**

1. Antes da busca, verifica **com exatidão** se as restrições cabem juntas. Se não couberem, informa qual não
   coube e quanto falta.
2. Cria duas soluções iniciais com o método simples (guloso). Assim, o resultado **nunca é pior que a melhor
   delas**.
3. Melhora essas soluções com um **algoritmo genético**, escrito pela equipe: várias buscas independentes
   combinam e mudam soluções, e o melhor plano fica.
4. Confere todas as restrições de novo antes de gravar o plano.

**O mesmo plano em quatro versões:** Python, que serve de referência, C++ em série, C++ com OpenMP e CUDA. Nelas,
os sorteios dependem só da posição, e as contas usam números inteiros. Por isso, mudar de versão muda o tempo, e
não o plano. A tela **Benchmark** compara os quatro tempos, e os resultados medidos estão nas medições
[do otimizador](medicoes/otimizador.md) e [do núcleo](medicoes/nucleo.md).

Na campanha, há três modos: **GPU** (CUDA), **CPU paralelo** (C++ com OpenMP) e **Serial**, que usa a versão de
referência, em Python, e está sempre disponível. O modo **Automático** usa o primeiro dessa lista que estiver
disponível. O C++ em série aparece só no benchmark. A busca pode durar até **120 segundos**. Se esse tempo
acabar, o sistema entrega o melhor plano viável que encontrou e avisa.

### O assistente

O modelo de linguagem `qwen2.5:7b` roda **na própria máquina**, pelo Ollama. Ele entende a pergunta e escreve
textos com dados que a API já buscou.

1. **Na tela Assistente,** o modelo diz de que tipo é a pergunta, num catálogo fechado criado pela equipe, e de
   quem ela fala. A API confere isso no banco, busca os dados com as mesmas contas das telas e monta a resposta.
   O modelo pode reescrever as respostas em texto corrido. As listas saem como a API as montou, para que nenhum
   item se perca.
2. **Nas mensagens,** ele recebe os dados de cada parceiro e escreve o texto.
3. **Nos dois casos,** a API compara os números do texto do modelo com os dados. Se algum não vier deles, o texto
   é descartado: a mensagem usa o modelo fixo, e a resposta volta a ser a que a API montou.

Se a pergunta pedir algo que nenhuma consulta responde, o assistente **diz que não tem base para responder**. As
mensagens sempre esperam a aprovação de um gestor. A decisão está na ADR-013, e os resultados, na
[medição do assistente](medicoes/assistente.md).

## Manutenção e continuidade

### Backup e restauração

**Faça um backup antes de atualizar o sistema, trocar a versão do banco ou carregar dados de demonstração.** Ele
guarda o banco inteiro, inclusive as contas, as decisões e os pesos do modelo. O `.env` precisa de uma cópia
separada. O modelo de linguagem pode ser baixado de novo, e a máquina pode entrar outra vez na rede privada.

> **O arquivo do backup contém dados pessoais e os hashes das senhas.** Guarde-o **fora da pasta do projeto**, num
> lugar protegido, e nunca o envie para o repositório.

Os comandos abaixo usam o usuário e o banco `gih`, que são os valores de exemplo do `.env`. Se os seus forem
outros, troque-os. Os comandos são os mesmos no Git Bash e no PowerShell, e devem ser usados na raiz do projeto,
com o sistema no ar. Troque `DATA` pela data do backup. **Não salve o backup com `>`**: no PowerShell, isso
corrompe o arquivo.

**Fazer o backup:**

```bash
docker compose exec postgres pg_dump -U gih -d gih -Fc -f gih.dump
docker compose cp postgres:gih.dump ../gih-DATA.dump
docker compose exec postgres rm gih.dump
```

**Conferir se o backup pode ser restaurado**, sem mexer no banco em uso. Os comandos abaixo criam um banco de
teste, restauram o backup nele e contam os parceiros:

```bash
docker compose cp ../gih-DATA.dump postgres:gih.dump
docker compose exec postgres createdb -U gih gih_conferencia
docker compose exec postgres pg_restore -U gih -d gih_conferencia --exit-on-error gih.dump
docker compose exec postgres psql -U gih -d gih_conferencia -c "SELECT count(*) FROM parceiro;"
```

Compare o total com o do banco em uso, trocando `gih_conferencia` por `gih` no último comando. Depois, apague o
banco de teste e a cópia:

```bash
docker compose exec postgres dropdb -U gih gih_conferencia
docker compose exec postgres rm gih.dump
```

**Restaurar de verdade.** O banco atual é **renomeado, e não apagado**. Assim, dá para voltar a ele. Pare a API,
para que ninguém use o banco durante a troca:

```bash
docker compose stop api
docker compose cp ../gih-DATA.dump postgres:gih.dump
docker compose exec postgres psql -U gih -d postgres -c "ALTER DATABASE gih RENAME TO gih_anterior;"
docker compose exec postgres createdb -U gih gih
docker compose exec postgres pg_restore -U gih -d gih --exit-on-error gih.dump
docker compose exec postgres rm gih.dump
docker compose start api
```

**Se algum comando falhar, pare e não ligue a API.** Para voltar ao banco anterior, apague só o banco `gih` que
acabou de ser criado, renomeie `gih_anterior` para `gih` e ligue a API. Se a falha aconteceu **antes** do
`RENAME`, só ligue a API de novo. Ao ligar, ela aplica as migrações que faltarem. Depois de conferir o sistema,
você pode apagar o `gih_anterior` com `dropdb`.

**Use um backup feito na mesma versão do sistema ou em uma anterior.** Se ele for de uma versão mais nova, a API
não reconhecerá as migrações e não vai subir.

Em 29/11/2026, testamos a cópia, a restauração e a renomeação **em bancos descartáveis**, no Git Bash. A cópia e
a restauração também foram testadas no PowerShell. As 21 tabelas ficaram com as mesmas contagens nos dois
bancos. São as 20 do sistema e a que guarda a versão das migrações. A API reconheceu a versão do banco
restaurado.

### Encontrar um erro pelo identificador

Quando algo inesperado falha, a tela mostra o **Identificador para o suporte**, com 12 caracteres. O mesmo código
aparece no log da API, com a data, a hora e a causa. Troque `IDENTIFICADOR` pelo código recebido:

```bash
docker compose logs api --no-log-prefix | grep -A 40 "IDENTIFICADOR"
```

No PowerShell:

```powershell
docker compose logs api --no-log-prefix | Select-String "IDENTIFICADOR" -Context 0,40
```

Cada linha tem a data, o fuso, o nível, a origem e a mensagem, como neste exemplo:

```text
2026-11-29T10:22:42-0300 ERROR gih: [f8373d8a52e1] valor recusado pelo banco em GET /api/auditoria
```

As linhas seguintes mostram em que ponto do código o erro aconteceu. Os valores das consultas e as linhas
recusadas pelo banco não aparecem. Mesmo assim, **leia o trecho antes de enviá-lo a alguém**, porque a mensagem
principal do banco ainda pode citar um valor. **Recriar os contêineres apaga o log.** Copie o trecho antes de
atualizar o sistema.

### Encontrar consultas demoradas

Quando uma consulta do painel ou dos parceiros passa de 2 segundos, o log guarda a rota e o tempo. A busca e o
parceiro consultado não aparecem:

```bash
docker compose logs api --no-log-prefix | grep "consulta demorada"
```

No PowerShell:

```powershell
docker compose logs api --no-log-prefix | Select-String "consulta demorada"
```

```text
2026-11-30T10:22:42-0300 WARNING gih: consulta demorada: GET /api/parceiros levou 2.7 s, e o limite é 2.0 s
```

Uma linha isolada pode ser só um momento em que o computador estava ocupado. Se elas se repetirem, meça com
`scripts/medir_painel.py`, que também mostra o plano de cada consulta no banco.

### Solução de problemas

| O que acontece | Causa provável | O que fazer |
|---|---|---|
| O `git clone` para com `Filename too long` | O caminho é longo demais no Windows | Clone em `C:\gih` ou rode `git config --global core.longpaths true` antes |
| O Docker diz que a porta já está em uso (`port is already allocated` ou `Ports are not available`) | Outro programa usa a porta | Mude `API_PORT` ou `POSTGRES_PORT` no `.env`. A porta 5173 precisa estar livre |
| A tela abre, mas não fala com o servidor | A API ainda está subindo ou falhou | Confira `docker compose ps` e `docker compose logs api` |
| `/api/health` mostra o banco indisponível | O banco parou, ou a senha do `.env` mudou depois que o volume foi criado | Confira `docker compose logs postgres`. Se a senha mudou, volte à anterior no `.env` |
| A API reinicia sem parar depois de uma atualização | Uma migração falhou, ou o banco é de uma versão mais nova que a do código | Leia o erro em `docker compose logs api`. Volte à versão anterior do código ou use uma versão que tenha a migração. **Não apague o volume** |
| A senha sorteada não aparece no log | Já existia um administrador, ou a API foi recriada e o log foi apagado | Use o comando `redefinir-senha` |
| Muitas tentativas bloqueiam a entrada | Houve senhas erradas demais na mesma origem | Espere a janela passar. Redefinir a senha **não** desfaz o bloqueio |
| A mudança no `.env` não teve efeito | O contêiner não foi recriado, ou o Compose não repassa a variável | Rode `docker compose up -d` com os mesmos arquivos e perfis. Depois, confira a coluna **Compose** |
| A tela Campanha diz que não há GPU | O sistema subiu sem o arquivo da GPU, ou o Docker não vê a placa | Suba com os dois arquivos e teste `docker compose exec api nvidia-smi` |
| O assistente está indisponível | O perfil está desligado, ou o modelo ainda está sendo baixado | Suba com o perfil `assistente` e confira `docker compose logs ollama-modelo` |
| A primeira resposta do assistente demora | O modelo está sendo carregado | Aguarde. As respostas seguintes costumam ser mais rápidas |
| Um cálculo aparece como interrompido | A API foi reiniciada durante o cálculo | Comece outro. Nenhum plano incompleto é gravado |
| O modelo novo não entrou em uso | Ele não foi melhor que as contas simples | É o comportamento esperado. Leia o motivo na tela **Modelo** e treine de novo quando houver mais semanas |
| O endereço remoto não abre | O Tailscale está desligado, ou a máquina parou ou suspendeu | Confira os dois e rode `scripts/conferir_acesso_remoto.py` |

Se o problema continuar, use o [identificador do erro](#encontrar-um-erro-pelo-identificador).

### Treinar o modelo de novo

Treine de novo depois de importar semanas novas. A tela **Modelo** avisa quando a previsão parte de dados
antigos. Use **Treinar agora**, nessa tela, ou o comando:

```bash
docker compose exec api python -m app.cli treinar-modelo
```

- O treino leva alguns segundos e usa sempre a mesma semente. Na mesma máquina, com os mesmos dados e as mesmas
  versões, o resultado se repete.
- Uma versão nova só entra em uso se for melhor que as contas simples. A anterior continua guardada.
- Para medir o modelo depois de mudar o código dele, use `scripts/medir_modelo.py`, com dados fictícios. O
  resultado vai para `docs/medicoes/modelo.md`.
- Mudar **Períodos de tendência** muda também o que o modelo entende como queda. Treine de novo depois disso.

### Atualizar dependências

Atualize uma dependência por vez, em uma issue e um Pull Request próprios.

1. **Confira a licença.** Só entram licenças permissivas, e nunca copyleft forte. Registre a escolha na issue.
2. **Mude a versão no lugar certo:** `api/requirements.txt`, `modelo/requirements.txt` ou o `Dockerfile`. Em
   `web/`, use o `npm install`, que atualiza também o `package-lock.json`.
3. **Se mudar o FastAPI ou o Pydantic**, exporte a documentação da API de novo com `scripts/exportar_api.py`. No
   FastAPI e no Starlette, confira também se os dados continuam sendo gravados **antes** de a resposta sair
   ([#343](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/343)).
4. **Rode todos os testes** e reconstrua as imagens com `docker compose up -d --build`.
5. **Teste a instalação do zero** com `scripts/instalar_do_zero.py`, que sobe uma cópia separada do sistema.
6. **Atualize a tabela de dependências** deste manual. O teste compara as versões.

Antes de passar para outra versão principal do PostgreSQL, como da 16 para a 17, **faça um backup e restaure-o na
versão nova**. Um volume criado em uma versão principal não abre em outra.

### Receitas para continuar o desenvolvimento

Toda mudança começa por uma issue com critérios de aceite. Depois vem um ramo e um Pull Request, como explica o
[`CONTRIBUTING.md`](../CONTRIBUTING.md).

**Criar uma rota na API:**

1. Escreva a rota em `api/app/rotas/`. Declare os perfis com `exigir` e os formatos em `api/app/esquemas.py`. Se for
   um arquivo novo, registre-o em `api/app/main.py`.
2. Escreva os testes: o uso normal, a recusa e a permissão. O teste `api/tests/test_autorizacao.py` já experimenta
   todas as rotas com todos os perfis.
3. Documente a rota em `api/app/documentacao_api.py` e rode `scripts/exportar_api.py`.
4. Acrescente a rota à [matriz de rastreabilidade](11-rastreabilidade.md).

**Criar uma tela:**

1. Se a tela usa uma área nova, acrescente-a em `TELAS`, em `api/app/dependencias.py`, com a rota de que ela
   depende. As permissões vêm dessa rota.
2. Crie a tela em `web/src/paginas/`, com um teste ao lado que também confira a acessibilidade com o axe.
3. Declare o endereço em `web/src/App.jsx`, com a permissão de `web/src/navegacao/telas.js`. Se a tela tiver item no
   menu, coloque-o no mesmo arquivo.
4. Siga o [sistema visual](09-sistema-visual.md) e inclua a tela no mapa de navegação e na
   [matriz de rastreabilidade](11-rastreabilidade.md).
5. Inclua a tela no [Manual do Usuário](15-manual-do-usuario.md). Um teste compara os endereços, o menu e os perfis.

**Mudar o banco:**

1. Mude `api/app/modelos.py` e gere a migração, dentro de `api/`, com
   `alembic revision --autogenerate -m "o que muda"`.
2. **Leia a migração gerada.** Na volta, o Alembic não remove os tipos `ENUM`. Escreva essa remoção à mão.
3. Teste a ida, a volta e a ida de novo: `alembic upgrade head`, `alembic downgrade -1` e `alembic upgrade head`.
4. Atualize o [modelo de dados](08-modelo-de-dados.md) e a lista de tabelas deste manual no mesmo Pull Request.
5. Nunca mude uma migração que já está na `main`. Crie outra.

**Criar uma variável de ambiente:**

1. Defina-a em `api/app/config.py`, com um valor padrão seguro.
2. Para que chegue ao Docker, acrescente-a em `environment`, no serviço `api`, e ao `.env.example`, com um valor
   de exemplo.
3. Inclua-a na tabela deste manual. O teste confere o nome, o padrão e o repasse pelo Compose.

**Criar um tipo de pergunta para o assistente:**

1. Descreva o tipo em `api/app/assistente/catalogo.py`, com um exemplo. O modelo usa essa descrição para
   escolher, e a tela mostra o exemplo.
2. Monte a resposta em `api/app/assistente/respostas.py`, com as mesmas funções das telas e com os dados que
   sustentam cada número.
3. Acrescente perguntas aos conjuntos de `api/tests/assistente/` e meça de novo com
   `scripts/medir_assistente.py`.

**Mudar o otimizador:** faça a mesma mudança nas quatro versões. Os testes de `nucleo/` comparam os planos gene a
gene e conferem casos pequenos contra a solução exata. Depois, meça de novo com `scripts/medir_nucleo.py`.

### Publicar uma versão

1. Rode todos os testes e a verificação com o sistema no ar.
2. Mude a versão em `api/app/documentacao_api.py`, no `web/package.json`, no `web/package-lock.json` e no começo
   dos dois manuais. Depois, exporte a documentação da API.
3. Depois do merge, espere a integração contínua passar e crie a tag `vX.Y.Z` nesse commit da `main`.
4. Teste a tag numa instalação do zero, sem usar o cache, com
   `python scripts/instalar_do_zero.py --ref vX.Y.Z --sem-cache`.
5. Publique o Release no GitHub **só se essa instalação passar**. Se ela falhar, corrija o problema e crie outra
   versão. **Nunca mova uma tag publicada.**

A instalação de teste usa as mesmas portas. Antes de testá-la, pare o sistema principal com
`docker compose stop`.

## Limitações conhecidas

Esta é a **lista única** das limitações da versão 1.0.0, cada uma com o motivo. As pendências internas do código,
que quem usa não percebe, estão na [revisão do código](17-revisao-do-codigo.md#o-que-ficou-e-por-quê).

### Os dados e os resultados

| Limitação | O que significa | Por que ficou assim |
|---|---|---|
| Os dados da demonstração são fictícios | Os resultados da rede neural valem para essa base. Numa rede de verdade, seria preciso treinar e medir de novo | Nenhum dado real pode entrar no projeto (RNF29) |
| Os efeitos das ações comerciais não foram medidos | O ganho do plano é uma **estimativa**, feita com os valores do catálogo | Medir exigiria campanhas reais. O Gestor pode editar os valores |
| A vantagem da rede sobre as contas simples é pequena | Se um treino não superar as duas contas, a versão anterior continua em uso | É o resultado medido, e a tela **Modelo** o mostra |
| A placa de vídeo nem sempre é a mais rápida | Nas campanhas pequenas, o tempo para ela começar pode ser maior que o ganho | É uma característica da placa. O benchmark mostra quando ela compensa |

### O funcionamento

| Limitação | Efeito | Por que ficou assim |
|---|---|---|
| O sistema não envia mensagens nem recebe dados dos aplicativos de delivery | O relatório é importado, e as mensagens aprovadas são enviadas por uma pessoa | Fica fora do escopo, conforme a [visão do produto](01-visao-do-produto.md) |
| O assistente precisa de uma GPU para responder rápido | Na CPU, cada resposta demora bem mais | Ele é opcional, e o restante do sistema não depende dele |
| Há uma só instância da API | Os cálculos em segundo plano dependem dela, e mais cópias em paralelo não são suportadas | Faz parte da arquitetura atual (ADR-010) e atende a demonstração |
| Dois cadastros feitos no mesmo instante podem criar o mesmo nome com grafias diferentes | A importação recusa as linhas desse nome, em vez de escolher um dos dois (RN12). O assistente responde sobre um deles | Uma trava no banco prenderia conexões durante uma importação grande (ADR-009). Para resolver, mude um dos nomes em **Parceiros** |
| Duas importações da mesma semana ao mesmo tempo podem fazer a segunda falhar com um erro interno | Os dados não se repetem, porque o banco impede. É preciso importar de novo | O risco foi visto no código, e corrigi-lo perto da entrega exigiria testar toda a importação de novo |
| A API não limita o tempo total de espera pelo executável do otimizador | Se ele travar, o cálculo continua como "em andamento" até a API reiniciar | A busca já para em 120 segundos. Para limitar a espera, é preciso antes medir a folga da GPU |
| Em oito telas, a lista de um filtro que não carrega fica vazia, sem aviso | O resto da tela funciona | O ganho é pequeno, e a mudança mexeria em oito telas perto da entrega |
| Alguns textos e dados ainda podem melhorar | Por exemplo, o benchmark diz "Uplift" em vez de "ganho esperado" | São detalhes. A lista está na [revisão do código](17-revisao-do-codigo.md#fica-para-depois-da-entrega) |

### A segurança e a manutenção

| Limitação | Efeito | Por que ficou assim |
|---|---|---|
| A API lê o corpo do pedido antes de conferir a sessão | Cada pedido sem sessão ainda pode ocupar até 2 MB. Não há limite de pedidos ao mesmo tempo | Desde a 1.0.0, só 2 MB são guardados. O resto é descartado, até 32 MB ou 10 segundos. O sistema só atende a própria máquina e a rede privada |
| O Starlette em uso tem avisos de segurança, e as versões corrigidas pedem outro FastAPI | Um só ainda atinge o sistema, com impacto muito baixo: um arquivo grande ocupa a API por um instante | A troca pode mudar o momento em que os dados são gravados e precisa de todos os testes: [#343](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/343) |
| As sessões vencidas e as tentativas de login continuam no banco | As duas tabelas crescem devagar | A ADR-007 prevê a limpeza das sessões, que não é urgente neste volume |
| O log ainda pode citar um valor inválido que o PostgreSQL recusou | Só a primeira frase do erro vai para o log, e quem tem acesso à máquina pode lê-la | Tirar essa frase atrapalharia achar a causa de um erro |
| O contêiner da API roda como administrador e não tem verificação de saúde. A borda do acesso remoto não envia uma política de conteúdo (CSP) | São proteções a mais que ainda faltam | O sistema só atende a própria máquina e a rede privada. Mudar a instalação perto da entrega exigiria refazer todos os testes dela |

### Os requisitos que não estão completos

A [rastreabilidade](11-rastreabilidade.md#4-requisitos-não-funcionais) mostra o que foi conferido em cada um.

| Requisito | O que falta | Por que ficou assim |
|---|---|---|
| **RNF04** · 10.000 parceiros e 52 semanas | A medição com 52 semanas. A de 10.000 parceiros foi feita com 12 | Ela não foi feita antes do congelamento |
| **RNF07** e **RNF27** · instalar só com o README | Alguém que não escreveu o código precisa instalar numa máquina limpa | Depende de uma pessoa da equipe: [#164](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/164). Por script, num clone novo, a instalação funciona |
| **RNF08** · Chrome, Edge e Firefox | O teste no Firefox | Ele não está instalado na máquina de teste. No Edge e no Chrome, a navegação passou |
| **RNF20** · usar sem treinamento | Observar alguém que nunca usou o sistema | Depende de uma pessoa de fora do desenvolvimento: [#301](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/301) |
| **RNF25** · Pull Requests revisados | A aprovação de outro integrante nos Pull Requests | A proteção da `main` pede uma aprovação, mas não vale para os administradores ([06](06-equipe-e-processo.md)) |
| **RNF26** · CI obrigatória | Impedir a mesclagem quando a CI não passa | A CI roda em todo Pull Request, mas a proteção da `main` não a exige. Esperar por ela é combinado da equipe |
