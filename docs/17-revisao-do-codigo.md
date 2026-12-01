# 17 — Revisão do código

**Projeto:** Growth Intelligence Hub (GIH)
**Versão:** 1.1 — 01/12/2026 · H114, Sprint 11, e H116, Sprint 12 · a revisão da versão 1.0.0-rc.2, com o que foi corrigido na 1.0.0
**Responsáveis:** Pedro (API, núcleo e modelo), Ingryd (interface), João Pedro (banco, testes e scripts), Thiago (CI), Marcio (texto)

Este documento conta como o código foi revisado, o que mudou, o que ficou como estava e por quê. Os números de
tamanho e das ferramentas são gerados por `scripts/revisar_codigo.py` e ficam no registro de cada entrega
(`docs/entrega/evidencias/`). Os defeitos estão nas issues, com a causa e a correção de cada um.

## O que foi pedido

| O que o enunciado pede | Onde está |
|---|---|
| Organização e estrutura | "Organização e limpeza" e "Cada parte do sistema" |
| Legibilidade e consistência | "Organização e limpeza" |
| Funcionamento | "O que foi corrigido" e "Como a revisão foi feita" |
| Remover o que é desnecessário | "Organização e limpeza" |
| Corrigir os problemas encontrados | "O que foi corrigido" |
| Tratamento de erros | "Tratamento de erros" |
| Proteção de informações sensíveis | "Segurança e proteção de dados" e "O que as ferramentas mostraram" |

## Como a revisão foi feita

1. **Leitura.** Em 28/11, cada parte do sistema foi lida e comparada com as regras do projeto (`CLAUDE.md`).
   Resultaram **61 itens**: 2 graves, 12 médios e 15 pequenos no funcionamento, 13 de código sem uso, 12 de estilo e
   7 de repetição.
2. **Confirmação.** Cada item foi reproduzido ou conferido no código antes de virar trabalho. Alguns alarmes eram
   falsos e foram descartados.
3. **Correção.** Cada defeito tem uma issue com a causa, a correção e como foi encontrado. Sempre que deu para
   testar, o teste novo também foi rodado **no código antigo, para provar que falha nele**.
4. **Busca de defeitos parecidos.** Ao conferir os casos de uso no código, apareceram a #329, a #330 e a #331. Duas
   vinham da troca da interface. Por isso, a interface atual foi comparada com a primeira.
5. **Conferência na tela.** Ao olhar as capturas do Manual do Usuário, apareceram a #336, a #337 e a #338. Nenhum
   teste automático via esses defeitos.
6. **Ferramentas externas.** A busca de segredos e a auditoria das dependências rodaram fora do projeto. Elas
   levaram à #340 e à #341.
7. **Rodada final.** Depois da última correção, todas as verificações do sistema rodaram de novo. O registro guarda
   o hash dos arquivos do sistema: se algo mudar depois, a geração da entrega para.

Dos 61 itens, **45 foram resolvidos**. Outros 2 foram resolvidos em parte, e **14 ficaram como estão**, cada um com
o motivo abaixo. Fora desses itens, a revisão achou mais **10 defeitos**, todos corrigidos: #314, #326, #329, #330,
#331, #336, #337, #338, #340 e #341.

## O que as ferramentas mostraram

As análises que a CI exige passam sem nenhum aviso: o `ruff` na API, no núcleo, no modelo e nos scripts, e o
`oxlint` na interface. As outras ferramentas rodaram uma vez, fora do projeto, e nenhuma virou dependência. A
licença de cada uma foi conferida antes:

| Ferramenta | Licença | Para quê | Resultado |
|---|---|---|---|
| gitleaks | MIT | Segredos em todo o histórico público | **Nenhum.** Os valores ficam ocultos, e a ferramenta roda sem rede. Num repositório de teste, ela achou os segredos falsos, até num arquivo já apagado |
| pip-audit | Apache 2.0 | Avisos nos pacotes instalados na imagem da API | Levou à #340 e à #341. Os avisos que ficaram estão em "Avisos das dependências" |
| npm audit | Artistic 2.0 | Avisos na interface e no gerador do PDF | **Nenhum na interface.** Os do gerador estão em "Avisos das dependências" |
| vulture | MIT | Código Python sem uso | Nenhum caso real no sistema. Ele aponta parâmetros dos testes que o SQLAlchemy ou o pytest exigem |
| knip | ISC | Código sem uso na interface | Uma sobra: `Resultado` é exportado em `Execucoes.jsx`, mas só é usado no próprio arquivo |

A complexidade e o tamanho das funções são **indicadores, e não defeitos**: eles mostram onde olhar. A guarda
numérica, por exemplo, é complexa porque cada caso veio de um erro medido do modelo de linguagem.

## O que foi corrigido

Cada número leva à issue, com a causa e a correção.

### Segurança e proteção de dados

- **Senhas na memória (#310).** As recusas de acesso usavam sempre a mesma exceção, e o Python guardava nela os
  dados de cada pedido, inclusive a senha digitada. Agora cada recusa cria a sua. Um teste lê todos os módulos e
  reprova uma exceção pronta.
- **Dados no log (#311).** Um erro do banco podia levar ao log os valores da consulta e a linha recusada, com o hash
  da senha. Os dois caminhos foram fechados.
- **A API parada antes do login (#340).** Um pedido malformado, sem login, ocupava a API por segundos. O leitor de
  formulários foi atualizado, e o tipo de formulário que nenhuma rota usa é recusado antes da leitura.
- **A trilha de auditoria (#315 e #341).** Uma senha redefinida pelo terminal aparecia como troca feita pela própria
  pessoa. E, com o cabeçalho do pedido alterado, a trilha podia guardar outro endereço.
- **Regra 2.1 (parte da #318).** Um exemplo do terminal usava o primeiro nome de um integrante. Agora o nome é
  fictício.

### Tratamento de erros

- **Erro do pedido não é erro do sistema (#313).** Um caractere nulo ou um número fora da faixa dava erro interno,
  até na tela de entrada. Agora a resposta explica o problema e aponta o campo quando possível.
- **Modelo de linguagem (#312).** Quando ele cai no meio da resposta, o sistema diz que está indisponível, e as
  mensagens usam o modelo fixo.
- **Núcleo travado (#317).** A consulta aos modos do núcleo tem limite de tempo. Antes, as telas Campanha e
  Benchmark podiam esperar sem fim.
- **Log (#316).** Cada linha tem data, nível e nome. Com o identificador do erro, dá para achar o que aconteceu.
- **Interface (#323, #324, #325 e #326).** Uma tela com erro não deixa mais a página em branco. Sem contato com o
  servidor, as telas de cálculo avisam e tentam de novo. As falhas da busca e da última geração aparecem, e um botão
  não leva mais a uma tela sem permissão.
- **Pequenos casos (#318).** Datas extremas nos filtros, o nome já usado, o zero na auditoria, as mensagens do
  terminal, o limite da busca e o cabeçalho de segurança na resposta de erro.

### Dados corretos

- **Números da importação (#320).** O leitor apagava o que não entendia: "10,00" pedidos viravam 1.000. Agora ele
  confere o texto inteiro e, na dúvida, **recusa a linha e explica o motivo**. A regra está no adendo da ADR-009.
- **Limites do banco (#321).** Uma linha fora dos limites não derruba mais o arquivo inteiro.
- **Nomes vazios (#314).** Um nome só com espaços é recusado.
- **Categoria sugerida (#329 e #330).** A tela voltou a mostrar quando a categoria é só uma sugestão e a permitir
  confirmá-la. A confirmação fica no histórico.

### Telas e textos

- **Gráficos (#331, #336 e #338).** O eixo não mostra mais faturamento negativo nem repete o mesmo texto. Os textos
  não ficam mais encobertos.
- **Mensagens (#337).** Saíram os códigos internos, como "(RN03)", e a tela de entrada não traz mais um número que
  é configurável. Um teste confere as mensagens da API.

### Organização e limpeza

- **Código sem uso:** saíram uma função antiga da importação, um campo nunca lido, constantes e rótulos repetidos,
  um motivo de sessão nunca gravado, parâmetros que ninguém passava, estilos e amostras de teste. Cada remoção foi
  conferida com uma busca no repositório inteiro.
- **Repetição:** o período anterior, o fim do dia e o erro de cada campo agora têm uma função só. Os textos que a
  pessoa lê não mudaram.
- **Comentários errados:** o mais grave enganava quem instala, porque citava a variável errada para a senha do
  administrador. Outros falavam no futuro do que já existe ou apontavam para o arquivo errado.
- **CI:** saíram passos que sobraram da Sprint 3 e a exceção para uma pasta que não existe. Os avisos do `oxlint`
  passaram a reprovar, e os scripts também têm os erros conferidos.
- **Nomes dos testes (#347):** três testes da interface rodam em quatro telas e tinham o mesmo título em todas. O
  registro das quatro suítes contaria 9 testes a menos, então se recusou a gravar. O endereço da tela foi para o
  título, e a conferência do registro ficou como estava.

## O que foi corrigido depois da revisão

Estes itens ficaram de fora da 1.0.0-rc.2 e foram corrigidos na **1.0.0**, cada um com o seu teste:

| Item | O que mudou |
|---|---|
| Mostrar as primeiras linhas quando o formato do relatório não é reconhecido ([#332](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/332)) | Toda recusa de formato devolve as três primeiras linhas, e a tela as mostra |
| Registrar as consultas que passam do limite de tempo ([#333](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/333)) | A consulta do painel ou dos parceiros que passa de 2 segundos vai para o log, sem dados pessoais |
| O aviso de que a GPU compensa nas campanhas grandes ([#351](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/351)) | Ele se perdeu na interface nova e só foi notado depois da revisão. Agora aparece ao escolher a GPU |
| Errar a senha atual, na troca de senha, não tinha limite nem registro ([#308](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/308)) | Cada erro entra na auditoria, e cinco seguidos encerram só aquela sessão. A regra foi aprovada na issue e está no RNF11 |
| O tamanho do corpo do pedido antes do login ([#309](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/309)) | A API guarda no máximo 2 MB, descarta o resto e responde 413, mesmo quando o pedido não diz o tamanho ou mente. Antes, num teste sem login, ela lia e guardava os 8 MB enviados |
| Nomes de parceiro que só diferem em maiúsculas, acentos ou espaços ([#307](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/307)) | A regra foi aprovada na issue e virou a RN12. O cadastro recusa o nome escrito de outro jeito, e a importação usa o parceiro que já existe. Se houver dois com o mesmo nome, ela recusa a linha em vez de escolher um. Não houve mudança no banco |
| O total da fila de aprovação não mudava depois de uma decisão ([#357](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/357)) | Apareceu no teste de gravação dos vídeos. O total agora desconta as mensagens que já saíram da lista |
| Textos com a concordância errada quando o número é 1 ([#358](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/358)) | "1 mudaram" e "1 repetições" viraram "1 mudou" e "1 repetição". Uma busca na interface achou os outros casos |
| Dois nomes ficavam um em cima do outro no gráfico do benchmark ([#362](https://github.com/PedroMiranda243/gih-fabrica-de-software/issues/362)) | Com 10.000 parceiros, a GPU e o OpenMP terminam quase juntos, com 224 e 240 ms. Agora os nomes ficam a pelo menos 16 px um do outro, sem mudar os pontos nem as linhas. O defeito foi visto depois do primeiro congelamento e corrigido antes da tag, numa exceção registrada na #353 |

## O que ficou, e por quê

Aqui estão as pendências do código. A lista do que quem usa ou instala o sistema pode notar, com o motivo, está
nas [limitações](16-manual-tecnico.md#limitações-conhecidas) do Manual Técnico.

### Espera uma decisão

| Item | Por que não foi feito agora |
|---|---|
| A trava que impede o sistema de ficar sem administrador (#21) | Ela já existe e tem teste, mas falta o aval da equipe, pedido na issue |

### Fica para depois da entrega

Nestes itens, o ganho é pequeno ou o risco é alto tão perto da entrega:

- **Duas importações do mesmo período ao mesmo tempo.** Pela leitura do código, a segunda pode dar erro interno, mas
  o banco não deixa os dados se repetirem.
- **Tempo limite do cálculo da campanha.** A busca para em 120 segundos, mas a espera pelo processo não tem limite.
  Antes de criar um, é preciso medir a folga da GPU.
- **Listas dos filtros.** Em oito telas, se a lista de um filtro não carregar, ela fica vazia e sem aviso. O resto
  da tela funciona.
- **Arquivos e funções grandes.** Dividir `esquemas.py` mudaria a documentação da API, e dividir as telas grandes
  exigiria testar tudo de novo.
- **Repetição pequena.** Algumas recusas e alguns preparos de teste se repetem. Juntar a regra da senha com a limpeza
  de nomes mudaria a regra da senha, e as duas ficam separadas de propósito.
- **Assistente.** A consulta ao banco fica aberta enquanto o modelo responde, e as contas de data podem falhar
  com um período no limite do calendário.
- **Banco.** Um índice do nome do parceiro é repetido, e `projecao` e o valor `SUGERIDA_IA` não são usados. Tirá-los
  exige uma migração. A limpeza das sessões vencidas também está pendente (ADR-007).
- **Log do banco.** A primeira frase de um erro do PostgreSQL ainda pode citar um valor inválido.
- **Instalação.** O contêiner da API roda como administrador e não tem verificação de saúde. A borda não envia uma
  política de conteúdo (CSP). As versões das dependências indiretas do Python não são fixas.
- **Textos e exibição.** No benchmark, "Uplift" deveria ser "ganho esperado". Desde a interface nova, não aparecem
  mais a data em que a mensagem foi gerada e o ganho de cada parceiro na comparação de planos. Os erros 404 e 405
  do próprio servidor saem em inglês, e a ajuda do comando `configurar-segmentacao` pode dar a entender que ele
  sempre reclassifica os períodos.
- **Detalhes.** Um parâmetro para cancelar consultas, que ainda não é usado; alguns comentários sem acento; marcas do
  lint sem efeito nos testes; uma opção antiga do SQLAlchemy; o `puppeteer`, que chega ao gerador por outro
  pacote; e o `export` que o `knip` apontou.

### Fica assim de propósito

- **As partes já entregues.** O código que gera as partes I a X se repete, e unificá-lo poderia mudar um documento
  já enviado.
- **Os roteiros antigos de captura, o protótipo e o `nucleo/spike/`.** Mostram como as evidências e as decisões
  foram feitas. A compilação no Windows usa um arquivo do `spike/`.
- **O código do núcleo.** Os três modos precisam dar o mesmo plano. Dividir as funções não ajudaria a ler e
  colocaria isso em risco.
- **Três tamanhos de letra e o fundo das rotas.** O código não usa esses valores, mas eles são parte do sistema
  visual documentado.

### Avisos das dependências

| Pacote | Situação |
|---|---|
| `python-multipart` | Atualizado para a 0.0.34 (#340) |
| `starlette` 0.41.3 | **Fica, com a #343.** As versões corrigidas pedem também um FastAPI mais novo. Hoje, os dados são gravados **antes** de a resposta sair, e isso pode mudar entre versões do FastAPI. A troca precisa de uma rodada própria |
| `pip` e `setuptools` | **Ficam.** Só trabalham ao montar a imagem e não atendem pedidos |
| Gerador do PDF (npm) | **Fica.** Só roda no computador de quem gera o documento, com os arquivos da equipe. Atualizar o desenhista de diagramas pode mudar as figuras já entregues |

Cada aviso do Starlette foi comparado com o que o sistema usa:
- **não se aplicam:** os de arquivos servidos pela API (`FileResponse` e `StaticFiles`) e o de `HTTPEndpoint`. O
  sistema não usa nenhum deles;
- **não têm mais efeito:** o dos campos sem limite no formulário simples, que agora é recusado, e os dois sobre
  `request.url`, que o código não usa mais;
- **continua, com impacto muito baixo:** na leitura de um arquivo grande, a gravação em disco ocupa a API por um
  instante.

## Cada parte do sistema

| Parte | Situação | O que mudou |
|---|---|---|
| `api/` | A permissão é conferida em cada rota, e nenhum SQL é montado com texto. Os problemas estavam na entrada e na saída de dados | Segurança, log, importação e respostas de erro |
| `web/` | Nenhum arquivo sem uso e nenhuma regra de negócio. Faltava mostrar os erros | Avisos de erro, gráficos e textos |
| `nucleo/` | Nenhum código Python sem uso. Os três modos dão o mesmo plano, por teste | Limite de tempo na consulta dos modos |
| `modelo/` | Só carrega os pesos do modelo, sem executar código do arquivo, e um teste confere isso | Um comentário |
| `scripts/` | Nenhum erro na análise, que agora também roda na CI | Parâmetros sem uso |
| `.github/` e `remoto/` | Funcionam como documentado | Passos antigos da CI e um comentário |
| `docs/entrega/` | A repetição está nas partes já entregues | Módulos comuns para a Parte XI |

## Limites desta revisão

- **Leitura não prova que não há defeitos.** Vários só apareceram na tela ou com uma ferramenta, e depois que todos
  os testes tinham passado.
- **O núcleo em C++ foi lido em parte** e não passou por uma busca de código sem uso. Ele é compilado sem avisos e
  comparado com o Python pelos testes.
- **As ferramentas só conhecem avisos já publicados.** O resultado vale para o dia em que rodaram.
- **Um resultado sem segredos não é garantia.** O gitleaks procura formatos conhecidos. Os outros cuidados são os
  `.env` fora do repositório e a verificação da CI.
- **A comparação com a primeira interface não foi linha a linha.** Os valores, os campos e as rotas foram comparados
  por completo. Os outros comportamentos, por amostra.
- **Nenhum Pull Request tem a aprovação de outro integrante registrada no GitHub** (RNF25).

## Como repetir

Na raiz do projeto, com as ferramentas num ambiente à parte:

```
api/.venv/Scripts/python scripts/revisar_codigo.py --saida PASTA
vulture api/app api/tests api/e2e api/migrations nucleo/gih_nucleo nucleo/tests modelo scripts --min-confidence 80
```

A lista dos pacotes sai da imagem da API (`python -m pip list --format=freeze`) e vai para o
`pip-audit -r LISTA --no-deps --disable-pip`. Tire o `+cpu` da versão do `torch`, que não existe na base de avisos.
Na interface, rode `npx knip` e `npm audit --package-lock-only`. O segundo também vale para `docs/entrega/`.

O gitleaks roda num clone do repositório público feito com `git clone --mirror`, sempre com `--redact=100`. **Se ele
achar algo, não publique o valor e siga o [SECURITY.md](../SECURITY.md).**
