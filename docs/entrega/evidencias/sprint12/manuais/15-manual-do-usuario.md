# 15 — Manual do Usuário

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 1.1 — 01/12/2026 · H111, Sprint 11, e H116, Sprint 12 · para o sistema na versão 1.0.0
**Responsáveis:** Marcio (texto), Ingryd (telas), João Pedro (teste que compara o manual com o sistema)

As imagens ficam em [`docs/manual/telas/`](manual/telas/) e são tiradas do sistema por
`docs/entrega/capturar_manual.js`. Um teste confere se os endereços, os perfis, os nomes do menu e as mensagens
deste manual são os do sistema (`api/tests/test_manuais.py`).

## Apresentação e objetivo

O **Growth Intelligence Hub (GIH)** ajuda quem cuida de uma rede de comércios parceiros de delivery a decidir
em quem investir a verba da próxima campanha. A partir do relatório de vendas de cada semana, o sistema:

1. mostra como a rede foi, quem cresceu e quem caiu;
2. separa os parceiros em **segmentos**, sempre pela mesma regra;
3. **prevê** o faturamento da próxima semana e a chance de cada parceiro cair;
4. monta um **plano de campanha** que cabe no orçamento, com a ação indicada para cada parceiro;
5. escreve uma mensagem para cada parceiro, que **só fica pronta depois que um gestor aprova**.

O sistema **não envia mensagens** e não fala com os aplicativos de delivery. As mensagens aprovadas ficam prontas
para uma pessoa enviar.

**Para usar, basta um navegador atualizado**, num computador ou tablet. As telas funcionam a partir de 768 pixels
de largura. Quem precisa instalar o sistema encontra o passo a passo no
[Manual Técnico](16-manual-tecnico.md).

> Os parceiros, os valores e as pessoas das imagens são **fictícios**: foram criados por um programa, para
> demonstração.

## Público-alvo e perfis

O GIH é para operações regionais de delivery que trabalham com uma rede de comércios parceiros, como
restaurantes, mercados, farmácias e petshops. Cada pessoa entra com a própria conta, e cada conta tem **um
perfil**, que define o que ela pode abrir e fazer.

| Perfil | Quem costuma ser | O que faz no sistema |
|---|---|---|
| **Gestor** | Quem responde pela operação | Faz quase tudo da operação: importa, analisa, treina o modelo, calcula a campanha e **aprova as mensagens**. Só não cuida das contas, da auditoria e da configuração |
| **Analista** | Quem cuida dos parceiros no dia a dia | Importa relatórios, analisa, cadastra parceiros e gera mensagens. Consulta os planos e a fila de aprovação, mas **não calcula a campanha nem aprova mensagens** |
| **Administrador** | Quem cuida do sistema | Cria as contas, acompanha a auditoria e ajusta os limiares. Vê o painel e o histórico das importações e das execuções. Também treina o modelo e roda o benchmark, mas **não abre os dados de cada parceiro nem os planos** |
| **Parceiro** | Um comércio da rede | Vê **só o próprio desempenho** |

Em cada tela, o sistema mostra só o que o seu perfil pode fazer. A permissão também é conferida no servidor. Por
isso, abrir pelo endereço uma tela que não é do seu perfil leva à página
["Sem acesso"](#páginas-de-aviso).

## Acesso e autenticação

### Entrar

1. Abra no navegador o endereço que a sua equipe passou. Na máquina em que o sistema está instalado, é
   `http://localhost:5173`.
2. Digite o seu **login** e a sua **senha**. O botão ao lado da senha mostra o que você digitou.
3. Clique em **Entrar**.

Depois de entrar, você vai para a página que tinha pedido. Se não pediu nenhuma, abre o **Painel** ou, no perfil
Parceiro, **Meu desempenho**.

![Tela de entrada do GIH, com os campos de login e senha e o botão Entrar](manual/telas/entrar.jpg "A entrada no sistema")

Se algo estiver errado, o sistema responde sempre a mesma frase, sem dizer se o erro foi no login ou na senha.
Isso protege as contas. A senha digitada é apagada, e o login continua preenchido.

![Tela de entrada com o aviso de login ou senha inválidos](manual/telas/entrar-recusada.jpg "A entrada recusada: o login fica, e a senha é apagada")

> **Depois de várias senhas erradas seguidas**, o sistema bloqueia as entradas daquela origem por um tempo. Na
> configuração inicial, são 5 erros em 15 minutos. Espere e tente de novo. O bloqueio vale para a origem, e não
> para a conta: quem entra pelo mesmo caminho que você também espera. É o caso de quem usa o acesso remoto.

### Sair

Clique em **Encerrar sessão**, no alto da tela. Isso encerra a sessão também no servidor. Se você não sair, ela
termina sozinha depois de um tempo, que é de 8 horas na configuração inicial. Quando a sessão termina com uma
tela aberta, a página de entrada avisa. Depois de entrar de novo, você volta para onde estava.

### Trocar a própria senha

1. Clique no **seu nome**, no alto da tela, para abrir **Minha conta**.
2. Em **Trocar a senha**, digite a senha atual e, duas vezes, a nova.
3. Clique em **Trocar a senha**.

A troca **encerra as suas outras sessões**, em outros aparelhos e navegadores. A sessão que você está usando
continua. Se a senha atual estiver errada, o aviso aparece embaixo do campo. **Depois de vários erros seguidos, o
sistema encerra a sua sessão**, por segurança. Basta entrar de novo: a sua conta não é bloqueada.

![Minha conta, com o aviso de senha atual incorreta embaixo do campo](manual/telas/conta-senha-atual-errada.jpg "Minha conta: a senha atual não confere")

### Esqueci a senha

O sistema não envia a senha por e-mail. **Peça a um administrador** que redefina a sua senha, como em
[Redefinir a senha de alguém](#redefinir-a-senha-de-alguém). Depois de entrar com a senha nova, troque-a em
**Minha conta**.

### Entrar de outro aparelho, pela rede privada

Se a sua equipe ligou o acesso remoto, dá para usar o sistema no celular ou em outro computador, por uma
**rede privada**. Um link comum, aberto na internet, não funciona, e isso é proposital.

1. Peça o convite a quem opera o sistema.
2. Abra o convite e entre com a **sua própria conta** do Tailscale. Se não tiver uma, crie na hora.
3. Instale o aplicativo do Tailscale no seu aparelho e entre com a mesma conta.
4. Abra o endereço que quem opera o sistema passou. Ele começa com `https://` e só funciona com o Tailscale
   ligado.
5. Entre no GIH com o seu login e a sua senha, como em qualquer lugar.

Se o endereço não abrir, confira se o Tailscale está ligado. Depois, pergunte se a máquina do sistema também
está.

## Como ler a tela

- **O menu**, à esquerda, separa as telas por área, e cada área tem uma cor. Em telas mais estreitas, ele fica
  escondido: abra pelo botão do alto, à esquerda.
- **O cabeçalho** mostra a área, o caminho até a tela e o título. À direita ficam o seu nome, que abre **Minha
  conta**, e os botões **Ajuda**, **Modo escuro** (ou **Modo claro**) e **Encerrar sessão**.
- **O lacre amarelo** indica um valor **medido**, que veio dos relatórios, ou uma **decisão já gravada**, como
  uma mensagem aprovada.
- **O contorno tracejado com a palavra "Estimativa"** indica um valor que **ainda não aconteceu**: o faturamento
  previsto, a chance de queda e o ganho esperado de uma ação. Não trate estimativa como resultado.
- **Um travessão (—)** quer dizer que o valor não existe, o que é **diferente de zero**.
- **Os gráficos** têm o botão **Ver os números**, que mostra os valores em uma tabela.
- **Os filtros ficam no endereço da página.** Você pode copiar o endereço e mandar a uma pessoa da equipe: ela
  abre a mesma visão, se o perfil dela puder.

A tela **Ajuda** mostra o que o seu perfil pode fazer. Para quem cuida da rede, explica também os segmentos e as
estimativas, com os valores em vigor no sistema. Para o Parceiro, explica só o portal dele.

![Tela de Ajuda, com o que o perfil pode fazer em cada área](manual/telas/ajuda.jpg "A Ajuda mostra o que o seu perfil pode fazer")

## Telas e funcionalidades

A tabela mostra cada tela, como chegar a ela e quem a abre. As telas sem item no menu abrem a partir de outra
tela. "Todos" quer dizer todos os perfis, depois de entrar.

| Tela | Como chegar | Endereço | Quem abre |
|---|---|---|---|
| Entrar | Ao abrir o sistema sem uma sessão | `/entrar` | Sem login |
| Painel | Menu **Painel** | `/` | Administrador, Gestor e Analista |
| Meu desempenho | Menu **Meu desempenho** | `/meu-desempenho` | Parceiro |
| Importação | Menu **Importação** | `/importacao` | Administrador, Gestor e Analista |
| Parceiros | Menu **Parceiros** | `/parceiros` | Gestor e Analista |
| Novo parceiro | Parceiros, botão **Novo parceiro** | `/parceiros/novo` | Gestor e Analista |
| Cadastro do parceiro | O nome do parceiro, na lista ou no painel | `/parceiros/:id` | Gestor e Analista |
| Assistente | Menu **Assistente** | `/assistente` | Gestor e Analista |
| Relatórios | Menu **Relatórios** | `/relatorios` | Gestor e Analista |
| Desempenho por período | Relatórios | `/relatorios/desempenho` | Gestor e Analista |
| Parceiros em risco | Relatórios | `/relatorios/risco` | Gestor e Analista |
| Campanha (relatório) | Relatórios | `/relatorios/campanha` | Gestor e Analista |
| Operações do sistema | Menu **Operações** | `/relatorios/operacoes` | Administrador |
| Modelo | Menu **Modelo** | `/modelo` | Administrador e Gestor |
| Campanha | Menu **Campanha** | `/campanha` | Gestor e Analista |
| Execuções | Menu **Execuções** | `/execucoes` | Administrador, Gestor e Analista |
| Comparação de planos | Execuções, com dois planos marcados | `/execucoes/comparar` | Gestor e Analista |
| Plano de uma execução | A data da execução | `/execucoes/:id` | Gestor e Analista |
| Benchmark | Menu **Benchmark** | `/benchmark` | Administrador e Gestor |
| Mensagens | Menu **Mensagens** | `/mensagens` | Gestor e Analista |
| Aprovação | Menu **Aprovação** | `/aprovacao` | Gestor e Analista |
| Usuários | Menu **Usuários** | `/usuarios` | Administrador |
| Novo usuário | Usuários, botão **Novo usuário** | `/usuarios/novo` | Administrador |
| Conta de um usuário | O nome da pessoa, em Usuários | `/usuarios/:id` | Administrador |
| Auditoria | Menu **Auditoria** | `/auditoria` | Administrador |
| Configuração | Menu **Configuração** | `/configuracao` | Administrador |
| Minha conta | O seu nome, no alto da tela | `/conta` | Todos |
| Ajuda | Botão **Ajuda**, no alto da tela | `/ajuda` | Todos |
| Página não encontrada | Um endereço que não existe | `*` | Todos |

Em algumas telas, **abrir não quer dizer poder fazer tudo**:

- **Importação:** o Administrador vê só o histórico; quem importa é o Gestor ou o Analista.
- **Campanha:** o Analista consulta o plano e o catálogo; quem calcula e edita o catálogo é o Gestor.
- **Execuções:** o Administrador vê a lista, mas não abre os planos.
- **Aprovação:** o Analista acompanha a fila; quem decide é o Gestor.

### O Painel

O **Painel** resume a semana mais recente. No alto, escolha outro **período** ou uma **categoria**, e os números,
o gráfico e o ranking acompanham a escolha. A mobilidade do Top e a posição no ranking são sempre as da **rede
inteira**, e a tela lembra disso.

![Painel com os indicadores da semana e o gráfico do faturamento](manual/telas/painel.jpg "O Painel: os números da semana mais recente")

De cima para baixo, ele mostra:

1. **Os indicadores:** faturamento, pedidos, ticket médio, parceiros ativos, quem está em risco e a mobilidade do
   Top, com a variação em relação à semana anterior. Na mobilidade, clique em **Quem entrou e quem saiu** para
   ver os nomes.
2. **O gráfico do faturamento**, com um ponto por semana. Uma semana sem medição aparece como um intervalo, e não
   como zero.
3. **A distribuição por segmento.** Na semana mais recente, cada segmento abre a lista dos parceiros dele.
4. **Próximo período e última campanha**, só para o Gestor e o Analista: o faturamento previsto, quem tem a maior
   chance de queda e o resumo do último plano.
5. **O ranking**, com a posição, quantas posições cada parceiro subiu ou desceu e a variação do faturamento. O
   Gestor e o Analista podem clicar no nome para abrir o cadastro.

![Ranking de parceiros no Painel, com a posição, a mudança de posição, o segmento e a variação](manual/telas/painel-ranking.jpg "O ranking da semana, no Painel")

### O portal do parceiro

O perfil **Parceiro** vê apenas **Meu desempenho**, com o faturamento, os pedidos e o ticket médio do próprio
comércio. Os números são da semana mais recente, comparados com a semana anterior **dele**, e o gráfico traz o
histórico. Nenhum outro parceiro e nenhum ranking aparecem. Se o último relatório não trouxe o comércio, a tela
avisa e deixa os números vazios.

![Portal do parceiro, com os três indicadores e o gráfico dele](manual/telas/meu-desempenho.jpg "Meu desempenho: o parceiro vê só os números dele")

### Páginas de aviso

- **Sem acesso:** o seu perfil não abre aquela tela. A página mostra o perfil e o endereço, e **Ir para o
  início** leva de volta. Se você precisa dessa tela, fale com um administrador.

![Página Sem acesso, com o perfil e o botão para voltar ao início](manual/telas/sem-acesso.jpg "Sem acesso: o perfil não abre esta tela")

- **Página não encontrada:** o endereço não existe no sistema. Confira se ele foi copiado inteiro.

![Página não encontrada, com o endereço pedido e o botão para o início](manual/telas/pagina-nao-encontrada.jpg "Página não encontrada: o endereço não existe")

## Passo a passo

### Importar o relatório da semana

Quem faz: **Gestor** ou **Analista**. O relatório tem um cabeçalho e uma linha por parceiro, com três colunas:
o nome, o faturamento e os pedidos. Por exemplo:

```text
Parceiro;Faturamento;Pedidos
Padaria Exemplo;3.480,50;96
Mercado Exemplo;12.900,00;310
```

1. Abra **Importação**.
2. Informe o **início** e o **fim do período**. São obrigatórios: sem eles, os números não teriam lugar na linha
   do tempo.
3. Escolha **Colar o texto** e cole o relatório, ou escolha **Enviar um arquivo CSV**. Uma planilha do Excel
   precisa ser salva como CSV antes.
4. Clique em **Ver a prévia**. **Nada é gravado ainda.**

![Importação recusada por falta do período, com o motivo embaixo das datas](manual/telas/importacao-sem-periodo.jpg "Sem o período, o sistema recusa e explica o motivo")

5. Confira a prévia. À esquerda ficam as linhas que serão gravadas, e os parceiros que ainda não estão cadastrados
   aparecem como **novo**. À direita ficam as **linhas rejeitadas**, cada uma com o motivo. Você pode corrigir o
   relatório e pedir a prévia de novo, ou seguir só com as linhas válidas.

![Prévia da importação, com um parceiro novo e uma linha rejeitada com o motivo](manual/telas/importacao-previa.jpg "A prévia: o que será gravado, quem é novo e o que foi rejeitado")

6. Clique em **Gravar**, que mostra quantos registros serão gravados. Ou a semana válida entra inteira, ou nada
   entra.

![Aviso de importação gravada, com o número de registros e o caminho para o painel](manual/telas/importacao-gravada.jpg "A importação gravada, com o caminho para o Painel")

Ao gravar, o sistema cadastra os parceiros novos e calcula de novo os segmentos da semana importada e das
seguintes. Se a semana importada for antiga, **Ver no painel** abre a semana mais recente; escolha a outra no
alto da tela.

**Se a semana já tiver sido importada**, o sistema pergunta antes de substituir. A pergunta mostra quantos
registros seriam apagados, quem os importou e quando. **Cancelar** deixa tudo como está. **Substituir mesmo
assim** apaga os números antigos daquela semana e grava os novos. O histórico continua mostrando a importação
anterior, marcada como **substituída**.

![Aviso de período já importado, com as opções de cancelar e substituir](manual/telas/importacao-periodo-repetido.jpg "Período repetido: nada é substituído sem a sua decisão")

**Os números aceitos:**

| Coluna | Aceita | Rejeita a linha, com o motivo |
|---|---|---|
| Faturamento | `12500`, `12.500`, `12.500,40`, `12500.40` e `1,234.56`, com ou sem `R$` e `reais` | `12 mil`, parênteses, porcentagem, letras no meio e `12,500`, que pode ser doze e meio ou doze mil e quinhentos |
| Pedidos | `312`, `1.312`, `312 pedidos` e casas decimais só com zeros, como `10,00` | `12,5`, porque não existe meio pedido |

As colunas podem vir em qualquer ordem, e colunas a mais são ignoradas. O separador pode ser ponto e vírgula,
tabulação, barra vertical ou vírgula. O título também pode variar: por exemplo, `loja` no lugar de `parceiro`,
`vendas` no lugar de `faturamento` e `qtd` no lugar de `pedidos`.

### Encontrar quem precisa de atenção

Quem faz: **Gestor** ou **Analista**.

1. No **Painel**, clique no segmento **Em risco**. Ou abra **Parceiros** e escolha **Em risco** em **Segmento**.
2. Clique no título de uma coluna para ordenar. **Risco de queda**, por exemplo, põe no alto quem tem a maior
   chance de cair.
3. Clique no nome do parceiro para abrir o cadastro dele.

![Lista de parceiros do segmento Em risco, ordenada pela coluna Risco de queda](manual/telas/parceiros-em-risco.jpg "Os parceiros em risco, do maior risco de queda para o menor")

O cadastro reúne o que o sistema sabe do parceiro: o **desempenho** medido, a **previsão** para a próxima semana,
a participação no **último plano de campanha**, os **dados do cadastro** e o **histórico** das alterações.

![Cadastro de um parceiro, com o desempenho, a previsão e os dados](manual/telas/parceiro-ficha.jpg "O cadastro do parceiro: o que foi medido e o que é estimativa")

### Cadastrar ou editar um parceiro

Quem faz: **Gestor** ou **Analista**. Normalmente, quem cria os parceiros é a importação. Para cadastrar um antes
do primeiro relatório dele:

1. Em **Parceiros**, clique em **Novo parceiro**.
2. Digite o **nome** do jeito que ele vem nos relatórios. É por ele que a importação reconhece o parceiro.
   Maiúsculas, acentos e espaços a mais não fazem diferença.
3. Ao sair do campo do nome, o sistema pode sugerir uma **categoria**. Clique em **Usar** para aceitar, escolha
   outra ou deixe em branco. Se nenhuma servir, crie uma em **Nova categoria**.
4. Escolha o **status comercial**. **Prospecção** é para quem ainda não fechou com a operação.
5. Se quiser, preencha o **contato**, que aparece junto das mensagens aprovadas. Depois, clique em
   **Cadastrar parceiro**.

Se o nome já existir, mesmo escrito de outro jeito, o sistema não cria outro cadastro e mostra o caminho para o
que já existe.

![Cadastro recusado por nome repetido, com o link para o parceiro que já existe](manual/telas/parceiro-nome-repetido.jpg "O nome repetido é recusado, com o caminho para o cadastro que já existe")

Para editar, abra o cadastro, mude os dados e clique em **Salvar alterações**. **Desfazer mudanças** volta ao
que estava salvo. Se você tentar sair sem salvar, o sistema pergunta antes: **Continuar editando** mantém você
na tela, e **Sair sem salvar** descarta as mudanças.

![Aviso de alterações não salvas, com as opções de continuar ou sair](manual/telas/alteracoes-nao-salvas.jpg "O sistema avisa antes de perder o que você mudou")

### Confirmar uma categoria sugerida

Quem faz: **Gestor** ou **Analista**. Quando a importação cria um parceiro e o nome dele indica uma categoria, o
sistema grava essa categoria como **sugestão**. Na lista, ela aparece com o selo **sugerida**. Até alguém
confirmar, a categoria **não vale** para as cotas da campanha nem para as mensagens por categoria.

1. Abra o cadastro do parceiro. Embaixo da categoria, o aviso diz que ela ainda não foi confirmada.
2. Se estiver certa, clique em **Confirmar a categoria**. Se não estiver, escolha outra e clique em **Salvar
   alterações**.

Se você salvar outra mudança do cadastro sem trocar a categoria sugerida, ela **também fica confirmada**. O
histórico mostra quem confirmou e quando.

![Cadastro com a categoria sugerida e o botão Confirmar a categoria](manual/telas/parceiro-categoria-sugerida.jpg "A categoria sugerida espera a confirmação de uma pessoa")

### Desativar ou excluir um parceiro

Quem faz: **Gestor** ou **Analista**.

- **Desativar** tira o parceiro das próximas campanhas e guarda o histórico dele. O botão fica em **Situação**,
  no cadastro, e vira **Reativar** para trazer o parceiro de volta.
- **Excluir parceiro** apaga o cadastro de vez e só funciona para quem **não tem histórico**. Se houver
  histórico, o sistema explica o motivo e oferece **Desativar em vez de excluir**.

### Treinar o modelo de previsão

Quem faz: **Gestor** ou **Administrador**. As previsões vêm de um modelo treinado com as semanas já importadas.
Treine de novo depois de importar semanas novas.

1. Abra **Modelo**. A tela mostra a versão em uso e compara o erro dela com o das contas simples, chamadas de
   **referências**. **Quanto menor o erro, melhor.**
2. Clique em **Treinar agora** e confirme em **Treinar**.
3. Acompanhe o resultado. O treino leva alguns segundos e continua mesmo se você sair da tela.

A versão nova só entra em uso **se for melhor que as referências**. Se não for, a atual continua em uso, e a tela
diz por quê. O histórico guarda todos os treinos.

![Tela do Modelo, com a versão em uso e o erro contra as referências](manual/telas/modelo.jpg "O Modelo: a versão em uso, comparada com as referências")

### Planejar a campanha

Quem faz: **Gestor**. O Analista consulta o resultado. O modelo precisa estar treinado.

1. Abra **Campanha**. No alto, a tela mostra quantos parceiros podem entrar no plano e quantos ficam fora, com o
   motivo.
2. Em **Restrições**, informe o **orçamento** e o **máximo de ações** que a equipe consegue fazer.
3. Se quiser, defina a **cota mínima da cauda longa**: a parte das ações reservada a quem está fora do Top. Em
   **Adicionar cota de categoria**, defina o mínimo e o máximo de cada categoria.
4. Confira as datas de **aplicação**, que já vêm sugeridas. Deixe o **modo de execução** em **Automático**.
5. Clique em **Calcular plano** e confirme.

![Formulário das restrições da campanha, preenchido](manual/telas/campanha-restricoes.jpg "As restrições da campanha: a verba, as ações, as cotas e as datas")

O cálculo roda no servidor, e você pode sair da tela. Quando ele termina, o plano mostra:

- **o ganho esperado**, que é uma **estimativa**, e a comparação com um plano simples, o **guloso**;
- **o custo**, o **número de ações** e a **folga**: quanto sobrou do orçamento e das ações;
- **cada parceiro do plano**, com a ação, o custo e o ganho esperado.

![Plano de campanha calculado, com o ganho esperado e as ações por parceiro](manual/telas/campanha-plano.jpg "O plano calculado: quem recebe cada ação, o custo e o ganho esperado")

**Se não houver solução**, por exemplo quando as cotas pedem mais do que o orçamento paga, o sistema **não entrega
um plano pela metade**. Ele diz qual restrição não coube e quanto falta. Ajuste as restrições e calcule de novo.

![Campanha sem solução viável, com a restrição que não coube](manual/telas/campanha-sem-solucao.jpg "Sem solução viável: o sistema diz o que não coube")

### Cuidar do catálogo de ações

Quem faz: **Gestor**. O catálogo fica na tela **Campanha**, abaixo do plano. Ele lista as ações que podem entrar
num plano, com o custo e dois efeitos: o de **crescimento** e o de **retenção**. O de crescimento estima quanto
a ação aumenta as vendas. O de retenção, quanto ela evita de perda quando o parceiro corre risco de cair.

1. Clique em **Nova ação** ou em **Editar**, na linha da ação.
2. Preencha o nome, o custo e os dois efeitos, em porcentagem.
3. Para tirar a ação das próximas campanhas, desmarque a opção de ação ativa. Não é possível excluir uma ação,
   porque os planos antigos podem usá-la.
4. Salve.

![Catálogo de ações, com o custo, os efeitos e a situação de cada uma](manual/telas/campanha-catalogo.jpg "O catálogo: as ações que o plano pode usar")

### Comparar dois planos

Quem faz: **Gestor** ou **Analista**.

1. Abra **Execuções**, que lista todos os cálculos, do mais recente para o mais antigo.
2. Marque **dois planos calculados** e clique em **Comparar os dois**. Só planos viáveis podem ser comparados.

O plano mais antigo é o **A**, e o mais novo, o **B**. A comparação mostra o que mudou no pedido, no resultado e
em cada parceiro. Se os dois partiram de previsões diferentes, a tela avisa. É o caso quando o modelo foi treinado
ou uma semana foi importada entre os dois cálculos: a diferença de um parceiro pode vir da previsão, e não do
plano.

![Comparação de dois planos, com os parâmetros e os resultados lado a lado](manual/telas/execucoes-comparar.jpg "Dois planos lado a lado: o que foi pedido e o que saiu")

Para ver um plano sozinho, clique na data da execução. Nessa página, você pode exportar o plano em CSV, imprimir,
salvar em PDF ou **Gerar mensagens para este plano**.

### Gerar as mensagens

Quem faz: **Gestor** ou **Analista**.

1. Abra **Mensagens**, ou clique em **Gerar mensagens para este plano**, no plano. Nesse caso, o público já vem
   escolhido, e você pode ir direto ao passo 4.
2. Em **Para quem**, escolha **Segmento e categoria**, **Plano de campanha** ou **Escolher parceiros**. Só o plano
   de campanha inclui a ação de cada parceiro na mensagem.
3. Clique em **Ver quem entra**. A prévia mostra quem recebe a mensagem e quem fica de fora, com o motivo.
4. Clique em **Gerar**, que mostra quantas mensagens serão criadas.

![Mensagens: a prévia de quem entra, antes de gerar](manual/telas/mensagens-publico.jpg "Antes de gerar, o sistema mostra quem entra")

As mensagens aparecem conforme ficam prontas. A primeira pode levar cerca de um minuto, enquanto o modelo de
linguagem é carregado. **Todas ficam pendentes** até um gestor decidir.

Cada mensagem mostra quem a escreveu: o **assistente** ou o **modelo fixo** da equipe, com o motivo. **Os números
do texto vêm sempre do sistema.** Se o assistente escrever um número que o sistema não informou, o texto é
descartado, e o modelo fixo entra no lugar. Se a geração falhar para algum parceiro, o nome dele aparece com o
motivo e a opção **Tentar de novo**.

![Mensagens geradas, cada uma com quem a redigiu](manual/telas/mensagens-geradas.jpg "As mensagens geradas, todas à espera da aprovação")

### Aprovar, editar ou rejeitar mensagens

Quem decide: **Gestor**. O Analista acompanha a fila, mas sem os botões de decisão.

1. Abra **Aprovação**. A aba **Pendentes** mostra o que espera uma decisão, da mensagem mais antiga para a mais
   nova.
2. Leia a mensagem. **Os dados desta mensagem** mostra os números usados no texto.
3. Escolha o que fazer:
   - **Aprovar** deixa a mensagem pronta para ser enviada por uma pessoa.
   - **Editar** muda o texto. **Salvar não aprova**: a mensagem continua na fila. Se você escrever um número que
     não veio do sistema, a tela avisa.
   - **Rejeitar** tira a mensagem da fila. O motivo é opcional e fica no histórico.

![Fila de aprovação, com as mensagens pendentes e os botões de decisão](manual/telas/aprovacao-fila.jpg "A fila de aprovação: nada sai sem a decisão de um gestor")

![Mensagem sendo rejeitada, com o campo do motivo](manual/telas/aprovacao-rejeitar.jpg "Ao rejeitar, o motivo é opcional e fica no histórico")

Para aprovar várias de uma vez, marque as mensagens, clique em **Aprovar selecionadas** e confirme. Cada uma
guarda o registro da sua decisão.

**O sistema não envia nada.** Na aba **Aprovadas**, cada mensagem mostra o contato do parceiro e o botão
**Copiar texto**. **Exportar aprovadas (CSV)** baixa as mensagens do filtro com o contato e o texto final, para
quem vai enviar. A aba **Rejeitadas** guarda as outras, com o motivo.

### Perguntar ao assistente

Quem faz: **Gestor** ou **Analista**.

1. Abra **Assistente**.
2. Escreva a pergunta ou clique num dos exemplos. O campo mostra o limite de caracteres.
3. Clique em **Perguntar**. A tecla Enter também envia, e Shift+Enter pula uma linha.

O assistente responde sobre o desempenho, a evolução, a posição, o segmento e a previsão de um parceiro. Também
responde sobre o ranking, os parceiros de um segmento, quem entrou e saiu do Top, o resumo da rede, a
distribuição dos segmentos e o último plano de campanha.

Os números vêm do sistema, e **cada resposta com números mostra a fonte**: o período e a importação de onde eles
vieram. O assistente também pode:

- **dizer que não tem base para responder**, por exemplo quando a pergunta pede uma conta, um motivo ou um dado
  que os relatórios não trazem. Isso é uma resposta, e não um defeito;
- **pedir mais detalhes**, por exemplo quando há mais de um parceiro com nome parecido. Escolha uma das opções.

As respostas **não são gravadas**: somem quando você recarrega a página.

![Assistente com uma resposta em lista e a fonte dos números](manual/telas/assistente.jpg "O assistente responde com a fonte dos números")

### Criar uma conta

Quem faz: **Administrador**.

1. Abra **Usuários** e clique em **Novo usuário**.
2. Informe o **login**, o **nome** e a **senha inicial**. O login não pode ser mudado depois.
3. Escolha o **perfil**. Para uma conta de **Parceiro**, busque o comércio pelo nome e selecione-o. Essa conta
   verá apenas os dados dele.
4. Clique em **Criar usuário** e passe o login e a senha à pessoa, em particular. O sistema não obriga a pessoa a
   trocar a senha inicial: peça que ela faça isso em **Minha conta**.

![Nova conta de perfil Parceiro, com a busca do comércio pelo nome](manual/telas/usuario-novo.jpg "Uma conta de Parceiro é vinculada a um comércio da rede")

Para mudar o nome, o perfil ou a situação, clique no nome da pessoa na lista. **Desativar** impede novas entradas
e encerra na hora as sessões abertas. O histórico da pessoa continua guardado, e você pode reativar a conta
depois. A lista começa mostrando só as contas ativas. Para ver as desativadas, mude o filtro **Situação**.

![Lista de usuários, com o login, o perfil e a situação](manual/telas/usuarios.jpg "Os usuários do sistema, com o perfil de cada um")

### Redefinir a senha de alguém

Quem faz: **Administrador**.

1. Em **Usuários**, clique no nome da pessoa.
2. Em **Senha**, digite a senha nova e clique em **Redefinir a senha**.
3. Confirme. As sessões abertas da pessoa são encerradas na hora, e a senha antiga deixa de funcionar.
4. Passe a senha nova em particular e peça que a pessoa a troque em **Minha conta**.

Depois de salva, **ninguém consegue ver a senha**, nem o administrador. Para trocar a sua própria, use **Minha
conta**.

### Ajustar os limiares da segmentação

Quem faz: **Administrador**. Os três limiares definem em que segmento cada parceiro entra, e valem para a rede
inteira:

- **Tamanho do Top:** quantos parceiros formam o Top.
- **Períodos de tendência:** quantas quedas seguidas colocam um parceiro em risco e quantas altas seguidas o
  colocam em ascensão.
- **Períodos de recém-chegado:** com menos semanas de histórico do que esse número, o parceiro é recém-chegado.

1. Abra **Configuração** e mude o valor.
2. Clique em **Salvar limiares**. A tela explica o que vai mudar e pede a confirmação.

![Configuração dos limiares, com o pedido de confirmação](manual/telas/configuracao.jpg "Antes de salvar, a tela diz o que vai mudar")

A semana mais recente é reclassificada na hora. **As anteriores mantêm a classificação que tinham.** Para
reclassificar todas, quem opera o sistema usa um comando, explicado no
[Manual Técnico](16-manual-tecnico.md#comandos-de-administração).

### Acompanhar o que foi feito

Quem faz: **Administrador**.

- **Auditoria** mostra quem fez o quê e quando, do mais recente para o mais antigo. Você pode buscar por texto,
  filtrar por ação, pessoa e data e exportar o resultado em CSV. **O que foi gravado** abre os detalhes de cada
  registro. Senhas nunca aparecem.
- **Operações** soma essas ações por tipo, pessoa e dia. Se você não escolher datas, mostra os últimos trinta
  dias.

![Trilha de auditoria, com a data, a pessoa, a ação e o que aconteceu](manual/telas/auditoria.jpg "A auditoria: quem fez o quê, e quando")

### Medir a velocidade do cálculo

Quem faz: **Gestor** ou **Administrador**. O **Benchmark** resolve o mesmo problema de quatro formas e compara os
tempos: Python, C++ serial, OpenMP, que usa vários núcleos do processador, e GPU, que usa a placa de vídeo.
Ele usa dados de teste, separados dos parceiros e dos planos da rede.

1. Abra **Benchmark**. A tela mostra os modos disponíveis nesta máquina e o motivo quando falta algum.
2. Escolha o número de parceiros, de ações e de repetições, ou mantenha os valores sugeridos.
3. Clique em **Rodar benchmark**. Pode levar alguns minutos: com muitos parceiros, o modo em Python é bem mais
   lento.

O resultado compara o tempo médio de cada modo e confirma que **todos chegaram ao mesmo plano**. Em problemas
pequenos, a GPU pode perder, porque precisa de um tempo fixo para começar. Nesse caso, a tela explica.

![Resultado do benchmark, com o tempo e o ganho de cada modo](manual/telas/benchmark.jpg "O benchmark: o mesmo problema resolvido de quatro formas")

## Cadastros, consultas e relatórios

### Cadastros

| Cadastro | Onde | Quem muda | O que fica registrado |
|---|---|---|---|
| Parceiros | Parceiros | Gestor e Analista | O histórico, no próprio cadastro, e a auditoria |
| Categorias | No cadastro do parceiro, em **Nova categoria** | Gestor e Analista | A auditoria |
| Ações da campanha | Campanha, em **Catálogo de ações** | Gestor | A auditoria |
| Usuários | Usuários | Administrador | A auditoria |
| Limiares | Configuração | Administrador | Quem mudou por último, na tela, e a auditoria, com o valor antigo e o novo |

### Consultas

As listas têm filtros no alto, e algumas têm também busca por texto. Na lista de **Parceiros**, a busca pelo nome
ignora maiúsculas e acentos, e basta um pedaço do nome. É também a lista que você pode ordenar: clique no título
de uma coluna, e outro clique inverte a ordem. Quando uma lista tem várias páginas, use **Anterior** e
**Próxima**, no fim dela.

Em várias listas, **Limpar filtros** volta à visão completa. Se nenhum item corresponder aos filtros, a tela
avisa.

### Relatórios

Quem abre: **Gestor** e **Analista**. O relatório de operações é só do **Administrador**.

| Relatório | O que responde |
|---|---|
| **Desempenho por período** | Como a rede foi na semana, por categoria e por segmento, e quanto mudou desde a semana anterior |
| **Parceiros em risco** | Quem tem mais chance de cair, o faturamento medido e o previsto, e a ação de cada um no último plano |
| **Campanha** | Para onde vai a verba de um plano, por ação, por categoria e por segmento |
| **Operações do sistema** | O que foi feito no sistema, por tipo, por pessoa e por dia |

1. Abra **Relatórios** e escolha um. O Administrador usa o menu **Operações**.
2. Ajuste os filtros no alto da tela.
3. Clique em **Exportar CSV** para abrir os dados numa planilha, ou em **Imprimir ou salvar em PDF**. A folha
   impressa traz os filtros usados, a data e quem a gerou.

**O relatório mostra as mesmas contas das outras telas.** O de parceiros em risco pode ter várias páginas: o CSV
traz todas as linhas, e a folha impressa, só a página aberta. A folha avisa disso.

![Relatório de parceiros em risco, pronto para exportar ou imprimir](manual/telas/relatorio-risco.jpg "O relatório Parceiros em risco, com os filtros no alto")

Outras telas também exportam CSV: a lista de parceiros, o plano de uma execução, as mensagens aprovadas e a
auditoria. **Sempre saem só os itens do filtro que você está vendo.**

## Mensagens, validações e situações comuns

Quando algo não pode ser feito, o sistema explica o motivo e, quando possível, diz o que fazer. Se o erro for em
um campo, o aviso aparece embaixo dele. **Um erro vem em vermelho e com um ícone.** Uma lista vazia ou um recurso
indisponível não é um erro, e o aviso tem outra cor.

Nas tabelas abaixo, as reticências (…) ficam no lugar de um nome ou de um número, que muda em cada caso.

### Acesso e senha

| O que aparece | Por que aparece | O que fazer |
|---|---|---|
| "Login ou senha inválidos." | O login não existe, a senha está errada ou a conta está desativada | Confira se a tecla Caps Lock está ligada e tente de novo. Se não der certo, fale com um administrador |
| "Muitas tentativas. Aguarde alguns minutos antes de tentar de novo." | Houve senhas erradas demais na mesma origem | Espere alguns minutos |
| "A sua sessão terminou. Entre de novo para continuar de onde parou." | A sessão venceu ou foi encerrada pelo sistema, como depois de vários erros da senha atual na troca da senha | Entre de novo. Você volta para a mesma tela |
| "A senha atual está incorreta." | A senha atual que você digitou não confere | Digite de novo. Se tiver esquecido, peça a redefinição a um administrador |
| "As duas digitações da senha nova não são iguais." | As duas senhas novas estão diferentes | Digite as duas de novo |
| "A senha precisa ter pelo menos … caracteres." | A senha é curta demais | Use uma frase mais longa |
| "A senha não pode conter o login." | O login faz parte da senha | Escolha uma senha sem o seu login |
| "A senha é repetitiva demais — use mais variedade de caracteres." | A senha repete poucos caracteres | Use mais caracteres diferentes |
| "O seu perfil não abre esta tela" | A tela é de outro perfil | Fale com um administrador, se você precisa dela |
| "Página não encontrada" | O endereço não existe | Confira o endereço ou clique em **Ir para o início** |

### Importação

| O que aparece | Por que aparece | O que fazer |
|---|---|---|
| "Campo obrigatório." | Um campo obrigatório está vazio, como uma das datas do período | Preencha o campo |
| "A data final do período não pode ser anterior à inicial." | As datas estão trocadas | Corrija as datas |
| "Este período já foi importado." | A semana já está no sistema | Cancele ou escolha **Substituir mesmo assim** |
| "Não foi possível identificar o separador das colunas." | O cabeçalho não tem ponto e vírgula, tabulação, barra vertical nem vírgula | Veja as linhas que chegaram, abaixo do erro, e copie a tabela com o cabeçalho |
| "O cabeçalho não traz as colunas necessárias: …" | Faltou a coluna do nome, do faturamento ou dos pedidos, ou o título é desconhecido | Veja as linhas que chegaram, abaixo do erro, e corrija o cabeçalho |
| "Nome do parceiro em branco." | A linha está sem o nome | Complete a linha |
| "Faturamento não numérico: …" | O valor não está num formato aceito, como em `12 mil` | Escreva o valor completo, como `12.000,00` |
| "Faturamento ambíguo: …" | O valor pode ser lido de dois jeitos, como em `12,500` | Use ponto para o milhar e vírgula só para os centavos |
| "Número de pedidos inválido: …" | O número não está num formato aceito ou tem parte decimal, como em `12,5` | Escreva um número inteiro |
| "Parceiro repetido — já aparece na linha …" | O mesmo parceiro aparece duas vezes, mesmo escrito de outro jeito | Deixe só uma linha dele |
| "Mais de um parceiro tem este nome: …" | Há cadastros diferentes com o mesmo nome | Em **Parceiros**, mude o nome de um deles. Depois, importe de novo |
| "O arquivo passa do limite de … bytes." | O arquivo é grande demais | Confira se é o relatório certo, com uma semana só |
| "O envio passa do limite de 2 MB." | O arquivo ou o texto colado é grande demais | Confira se é o relatório certo, com uma semana só |
| "… não é um arquivo de texto." | O arquivo é uma planilha do Excel ou outro formato | Salve como CSV e envie de novo |

### Cadastros e contas

| O que aparece | Por que aparece | O que fazer |
|---|---|---|
| "Já existe um parceiro com o nome …" | O nome já está em uso | Clique em **Abrir o cadastro** para ver o que já existe |
| "Este nome já existe, escrito de outro jeito: …" | Só mudam as maiúsculas, os acentos ou os espaços | Clique em **Abrir o cadastro** e edite o que já existe |
| "Já existe uma categoria com o nome …" | A categoria já existe | Escolha essa categoria na lista |
| "O parceiro … tem histórico e não pode ser excluído." | Excluí-lo mudaria os números das semanas passadas | Desative o parceiro |
| "Já existe um usuário com o login …" | O login já está em uso | Escolha outro login |
| "Este é o último administrador ativo." | Sem nenhum administrador, ninguém poderia criar ou mudar contas | Crie ou reative outra conta de Administrador antes |
| "Esta é a sua própria conta." | Você tentou redefinir a sua própria senha na tela de usuários | Use **Minha conta** |
| "Algum valor enviado não é aceito. Confira e tente de novo." | Um dos valores enviados não pode ser gravado | Confira os campos |
| "Há alterações que não foram salvas. Sair desta tela agora descarta o que você mudou." | Você tentou sair sem salvar | Clique em **Continuar editando** e salve |

### Previsão e campanha

| O que aparece | Por que aparece | O que fazer |
|---|---|---|
| "O modelo ainda não foi treinado." | Ainda não há previsões | Peça a um gestor ou administrador que treine o modelo |
| "Há um treino em andamento." | Só pode haver um treino por vez | Espere terminar |
| "O catálogo não tem nenhuma ação ativa." | Todas as ações estão desativadas | Ative ou crie uma ação no catálogo |
| "Sem solução viável" | As restrições não cabem juntas | Leia qual delas não coube e ajuste os valores |
| "Nenhuma ação do catálogo cabe no orçamento com ganho esperado." | O plano saiu, mas não compensa fazer nenhuma ação | Aumente o orçamento ou revise o catálogo |
| "O cálculo atingiu o limite de tempo: este é o melhor plano viável encontrado até ali." | O cálculo parou antes de terminar toda a busca | O plano respeita as restrições. Em **Modo de execução**, escolha **Automático** e calcule de novo |

### Mensagens e assistente

| O que aparece | Por que aparece | O que fazer |
|---|---|---|
| "Só um gestor decide." | O seu perfil acompanha a fila, mas não decide | Peça a um gestor que decida |
| "Nenhum parceiro ativo neste público: nada a gerar." | Nenhum parceiro corresponde ao público escolhido | Escolha outro público |
| "Esta mensagem já foi decidida." | Outra pessoa decidiu enquanto você lia | Veja a fila atualizada |
| "O assistente está indisponível." | O modelo de linguagem está desligado | Gere as mensagens mesmo assim: elas usam o modelo fixo |
| "O assistente está indisponível agora." | O modelo de linguagem está desligado | Use as outras telas e fale com quem opera o sistema |
| "Está demorando mais que o normal: o modelo de linguagem deve estar sendo carregado. A primeira pergunta depois de uma pausa leva perto de 45 s." | O modelo é carregado quando recebe a primeira pergunta | Aguarde. As próximas respostas costumam ser mais rápidas |

### Problemas gerais

| O que aparece | Por que aparece | O que fazer |
|---|---|---|
| "Não foi possível falar com o servidor. Confira a conexão e tente de novo." | O sistema está desligado ou sem conexão | Confira a conexão. Se o aviso continuar, fale com quem opera o sistema |
| "Sem contato com o servidor; tentando de novo" | Uma tela perdeu o contato enquanto acompanhava um cálculo. **Isso não quer dizer que o cálculo falhou** | Aguarde. O aviso some quando o contato volta |
| "Não foi possível concluir a operação." | Aconteceu um erro inesperado | Copie o **Identificador para o suporte** e envie a quem opera o sistema |

Com o **Identificador para o suporte**, quem opera o sistema encontra o erro exato nos registros. O
[Manual Técnico](16-manual-tecnico.md#encontrar-um-erro-pelo-identificador) explica como.

### Dúvidas comuns

- **Por que o parceiro aparece como Em risco se ainda está no Top?** É proposital: quem vem caindo aparece em
  risco mesmo que ainda esteja entre os maiores. Assim, a equipe pode agir antes de ele sair do Top.
- **Por que um parceiro não tem previsão?** Porque tem poucas semanas de histórico ou não vendeu na semana mais
  recente. O cadastro dele mostra o motivo.
- **Por que um parceiro ficou fora do plano?** Só entram parceiros ativos e com previsão. Entre eles, o plano
  escolhe as ações que geram mais ganho dentro da verba e das cotas. A tela mostra quantos ficaram fora desde o
  início, e por quê.
- **Mudei os limiares, e uma semana antiga continua igual. Por quê?** Só a semana mais recente é reclassificada.
- **A previsão é garantida?** Não. É uma estimativa, e o erro dela aparece na tela **Modelo**.

## Glossário

| Termo | O que quer dizer |
|---|---|
| **Ação** | O que a campanha faz com um parceiro, com um custo e os efeitos esperados |
| **Assistente** | A tela que responde a perguntas sobre os dados. O modelo de linguagem só entende a pergunta e escreve; os números vêm do sistema |
| **Auditoria** | O registro de quem fez o quê e quando. Não pode ser apagado pelo sistema |
| **Benchmark** | A comparação entre os tempos das quatro formas de calcular o plano |
| **Categoria confirmada** | O ramo do parceiro, escolhido ou confirmado por uma pessoa. Só ela conta para as cotas e as mensagens por categoria |
| **Categoria sugerida** | O ramo que o sistema sugeriu pelo nome e que ninguém confirmou ainda |
| **Cauda longa** | Os parceiros que estão fora do Top |
| **Chance de queda** | A estimativa de que o parceiro esteja em risco na próxima semana. Nunca aparece como certeza |
| **Cota** | O mínimo ou o máximo de ações para um grupo de parceiros |
| **Estimativa** | Um valor calculado pelo modelo sobre algo que ainda não aconteceu. Sempre vem tracejado e com essa palavra |
| **Execução** | Um cálculo de plano de campanha, viável ou não |
| **Folga** | O que sobrou do orçamento e do máximo de ações |
| **Ganho esperado** | Quanto uma ação deve render: o que ela acrescenta às vendas mais a perda que ela evita. No benchmark, aparece como uplift |
| **Guloso** | Um plano simples, usado para comparar com o plano do sistema |
| **Lacre** | A marca amarela dos valores medidos e das decisões gravadas |
| **Limiar** | Um valor que define em que segmento o parceiro entra. Fica em **Configuração** |
| **MAPE e Brier** | As medidas de erro do modelo: do faturamento previsto e da chance de queda. Nas duas, menor é melhor |
| **Mobilidade do Top** | Quantos parceiros entraram no Top e quantos saíram, de uma semana para a outra |
| **Modelo fixo** | O texto pronto da equipe, usado quando o modelo de linguagem não pode escrever ou erra um número |
| **Período** | A semana de um relatório, com data de início e de fim |
| **Prévia** | A conferência do que vai acontecer, antes de gravar ou gerar |
| **Ranking** | A ordem dos parceiros por faturamento na semana, do maior para o menor |
| **Referência** | Uma conta simples, usada para saber se o modelo vale a pena. O modelo só entra em uso se for melhor que ela |
| **Segmento** | O grupo do parceiro na semana. O sistema segue esta ordem, e vale o primeiro que servir: **Prospecção** (ainda não fechou com a operação), **Recém-chegado** (pouco histórico), **Em risco** (quedas seguidas), **Top** (entre os maiores), **Em ascensão** (altas seguidas) e **Estável** (os demais) |
| **Situação** | Se o parceiro ou a conta está ativo ou desativado. Não é o mesmo que o status comercial |
| **Status comercial** | Como está a relação com o parceiro: ativo, em prospecção ou inativo |
| **Ticket médio** | O faturamento dividido pelo número de pedidos |
| **Top** | Os parceiros com o maior faturamento da semana. O tamanho do Top fica em **Configuração** |
