# As devolutivas das sprints

**Versão:** 1.1 — 05/12/2026 · a autoria e as revisões lidas de novo para a entrega final

Este documento reúne as 13 observações que a equipe recebeu nas devolutivas das Sprints 01 a 04. Para cada
uma, ele diz o que foi feito, onde conferir e a situação **na versão 1.0.0**. A situação foi conferida de novo
nesta versão, e não copiada da Parte VI do documento de entrega, que registra como estava em 30/09.

Até 01/12, a equipe não recebeu devolutivas das Sprints 05 a 11. Se alguma chegar, ela entra aqui.

## O resumo

| Situação | Observações |
|---|--:|
| Resolvida | 9 |
| Resolvida de outro modo | 1 |
| Em parte | 1 |
| Em aberto | 2 |

## As observações

| Sprint | Observação | O que foi feito | Onde conferir | Situação |
|---|---|---|---|---|
| 01 | Reduzir o escopo do MVP | O escopo foi priorizado, e não cortado: as histórias foram separadas em Must, Should e Could, e o assistente ficou por último, para sair primeiro se o prazo apertasse. Ele entrou na versão final. Os 56 requisitos funcionais estão implementados, e os não funcionais que faltam estão listados com o motivo | [Backlog](04-product-backlog.md), [rastreabilidade](11-rastreabilidade.md) e [limitações](16-manual-tecnico.md#limitações-conhecidas) | Resolvida de outro modo |
| 01 | Definir os papéis da equipe | Product Owner, Scrum Master, Frontend, Banco de Dados e Backend/Núcleo. Cada diretório tem um dono no `CODEOWNERS`, que é convidado a revisar os Pull Requests da área | [Equipe e processo](06-equipe-e-processo.md) e [CODEOWNERS](../.github/CODEOWNERS) | Resolvida |
| 01 | Sprints semanais | O projeto teve 13 sprints semanais. O cronograma mostra como elas se encaixam nas sprints de entrega da disciplina | [Cronograma](05-cronograma.md) | Resolvida |
| 02 | Documentação acompanhando o código | Os documentos descrevem o sistema como ele foi construído. Testes automáticos comparam os manuais, a documentação da API e a rastreabilidade com o código e reprovam o que ficou para trás | [Manual Técnico](16-manual-tecnico.md), [API](13-api.md) e [rastreabilidade](11-rastreabilidade.md) | Resolvida |
| 02 | Controlar o escopo, com pouca margem para atraso | O escopo foi entregue, e o código foi congelado em 30/11, antes da entrega final. Mas as Sprints 09 a 11 ocuparam o tempo que o primeiro congelamento, de 25/10, tinha reservado para os vídeos. O PDF da Sprint 12 não saiu no prazo, de 28/11, e os vídeos ficaram para a última semana | [Cronograma](05-cronograma.md), risco R7 | Em parte |
| 02 | Evidência objetiva do modelo, do paralelismo e da GPU | As medições são geradas por script. O benchmark mostra os quatro modos na tela, com o mesmo plano. Na versão 1.0.0, os 280 testes do otimizador rodaram na placa, sem pular nenhum | [Medições](medicoes/README.md) e [registro dos testes](entrega/evidencias/sprint12/testes.txt) | Resolvida |
| 03 | Tela de administração de usuários | A tela **Usuários** cria a conta, muda o nome e o perfil, liga a conta ao parceiro, redefine a senha e desativa ou reativa a conta | [Manual do Usuário](15-manual-do-usuario.md) | Resolvida |
| 03 | Levar à interface o rigor do backend | Todo teste da interface passa pelo axe. Na versão 1.0.0, as 30 telas foram medidas no navegador, nos dois temas, sem nenhum problema, e os 77 pares de cores passam no contraste | [Medição das telas](entrega/evidencias/sprint12/medicoes/acessibilidade.md) | Resolvida |
| 03 | Ampliar as validações negativas | Cada módulo ganhou uma seção na transcrição das validações. Na versão 1.0.0, as 64 respostas a dados inválidos saíram como esperado | [Validações](entrega/evidencias/sprint12/validacoes.txt) | Resolvida |
| 03 | Cronograma sincronizado com o que aconteceu | O cronograma registra o calendário real, a correspondência entre as duas numerações de sprints e o que falta, a cada entrega | [Cronograma](05-cronograma.md) | Resolvida |
| 04 | Fechar as lacunas: limiares, histórico de importações e sugestão de categoria | As três foram feitas. A confirmação da categoria sugerida, que tinha parado de aparecer na interface nova, voltou na versão 1.0.0-rc.2 (#329) | [Manual do Usuário](15-manual-do-usuario.md) | Resolvida |
| 04 | Distribuir a autoria dos commits | Cada commit leva como coautor o dono da área, e o GitHub mostra os coautores. Mas os 661 commits da `main` têm o mesmo autor | [Registro dos commits](entrega/evidencias/sprint12/commits.txt) | Em aberto |
| 04 | Revisão cruzada real dos Pull Requests | Os Pull Requests pedem a revisão do dono de cada área. Mas nenhum dos 142 Pull Requests mesclados tem a aprovação de um colega registrada no GitHub | [Registro do repositório](entrega/evidencias/sprint12/repositorio.json) e [revisões](entrega/evidencias/sprint12/revisoes.txt) | Em aberto |

## As duas em aberto

Os números acima foram lidos do GitHub em 05/12/2026, sem contar o Pull Request da entrega final. Os registros
ligados na tabela são os da Sprint 12, de 04/12, e por isso trazem números um pouco menores. Os dois pontos não
podem ser resolvidos por um texto: só contam os commits feitos pela conta de cada integrante e as aprovações
registradas nos Pull Requests. Até 05/12, isso não mudou: os commits continuam com um só autor, e nenhum Pull
Request tem a aprovação de um colega.
