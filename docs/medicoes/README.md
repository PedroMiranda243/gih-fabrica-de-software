# Medições

Resultados de desempenho medidos contra o sistema em execução. **Os arquivos deste diretório são
gerados por script** — não os edite à mão. Número escrito à mão não é evidência, e a diferença só
aparece na frente da banca.

| Arquivo | O que mede | História |
|---|---|---|
| [`painel-5000.md`](painel-5000.md) | Tempo de resposta do painel com 5.000 parceiros | H40 (RNF03, RNF05) |
| [`painel-10000.md`](painel-10000.md) | O mesmo com 10.000 parceiros e 12 semanas | H40 |
| [`painel-10000-52.md`](painel-10000-52.md) | O mesmo na carga máxima do RNF04: 10.000 parceiros e 52 semanas | H116 |
| [`importacao-10000-52.md`](importacao-10000-52.md) | A carga máxima importada pela API, com cada registro comparado com o da origem | H116 (RNF04) |
| [`modelo.md`](modelo.md) | O modelo preditivo contra as referências, em várias redes e sementes | H42, H43, H46 |
| [`otimizador.md`](otimizador.md) | O otimizador serial contra o guloso e contra um teto do ótimo; o tempo do baseline | H48, H49 (RNF02) |
| [`mutacao.md`](mutacao.md) | O ganho do plano com quase nenhuma, uma, duas e quatro mutações por filho | H49 |
| [`nucleo.md`](nucleo.md) | O núcleo no contêiner: o OpenMP e a GPU contra o C++ serial, a transferência e o kernel de avaliação | H53b a H54c (RNF01, RNF02) |
| [`acessibilidade.md`](acessibilidade.md) | As telas a 768 e a 1440 px, o axe no navegador nos dois temas e o contraste dos tokens | H76 (RNF21, RNF22) |
| [`assistente.md`](assistente.md) | O assistente contra o modelo de verdade: a leitura das perguntas, os números inventados e a abstenção | H65 a H68 (RF41 a RF43) |
| [`regras.md`](regras.md) | As regras de negócio RN01 a RN12 contra o que o sistema faz: o cenário, o esperado e o que voltou | H99 |

## Como refazer

```bash
api/.venv/Scripts/python scripts/medir_painel.py
api/.venv/Scripts/python scripts/medir_importacao.py   # depois do painel com 52 semanas
api/.venv/Scripts/python scripts/medir_modelo.py
api/.venv/Scripts/python scripts/medir_otimizador.py
api/.venv/Scripts/python scripts/medir_assistente.py
api/.venv/Scripts/python scripts/medir_telas.py
api/.venv/Scripts/python scripts/revisar_regras.py
```

O núcleo é medido no contêiner, que é onde ele roda (ADR-012). A medição da mutação usa a mesma imagem, mas
não precisa de GPU:

```bash
docker build -t gih-nucleo nucleo
docker run --rm --gpus all -v "$PWD:/repo" -w /repo gih-nucleo python scripts/medir_nucleo.py
docker run --rm -v "$PWD:/repo" -w /repo gih-nucleo python scripts/medir_mutacao.py
```

O `medir_painel.py`, o `medir_modelo.py`, o `medir_otimizador.py` e o `medir_assistente.py` criam o banco
`gih_medicao` na mesma instância do Postgres e geram a massa lá. O `medir_importacao.py` só lê essa massa e recria
o `gih_importacao`. **O banco de trabalho não é tocado**: quem estiver com a aplicação aberta não perde os dados nem o usuário.

O `medir_assistente.py` precisa do modelo de linguagem no ar: o Ollama da máquina, por padrão, ou o
endereço dado em `--ollama`. Sem ele, o script para e diz por quê. Com `--sem-preparar`, ele reusa a massa
que já está no `gih_medicao`, sem gerar nem treinar de novo.

O `medir_telas.py` é a exceção ao banco à parte: ele mede as telas **da aplicação no ar**, com os dados que
ela tiver, pelo navegador. Cria três usuários de medição e calcula dois planos, e no fim desativa os usuários
e apaga os planos, pela mesma limpeza da verificação de ponta a ponta. Precisa do `docker compose up`, da
senha do administrador em `GIH_ADMIN_SENHA` e do Playwright (`scripts/requisitos-medicao.txt`), que usa o
Edge da máquina.

O `revisar_regras.py` não mede tempo: confere regra. Usa um banco só dele, `gih_regras`, recriado a cada
execução, com uma rede de 22 parceiros desenhada para cair em cada ramo de cada regra; o esperado está
escrito no roteiro, deduzido da regra, e não sai do código que se revisa.

O comando exato de cada medição está dentro do próprio relatório, com a semente usada.

## O que torna estes números confiáveis

- **Repetições calibradas por alvo de tempo**, não fixas. Cinco repetições de uma passada curta medem o
  relógio, não o trabalho — foi o que enganou a equipe na validação do toolchain (H47), onde o mesmo
  binário deu 7,5x numa execução e 13,9x na seguinte.
- **Mediana, p95 e dispersão**, nunca um número só. Um valor isolado esconde justamente a variação.
- **`EXPLAIN (ANALYZE, BUFFERS)` de cada consulta que o endpoint realmente executou**, capturada do
  SQLAlchemy durante a chamada. Nenhuma foi reescrita à mão para o relatório.
- **`ANALYZE` antes de medir.** O gerador insere em massa e o autovacuum não teve tempo de rodar; sem
  atualizar as estatísticas, o planejador escolhe plano de um banco que não existe. Na primeira execução
  isso custou 46 ms no ranking contra 25 ms depois do `ANALYZE` — e fez a busca varrer a tabela em vez de
  usar o índice de trigrama.

## Varredura sequencial não é índice faltando

A primeira versão do script reprovava a busca por varrer `parceiro`. Estava errada: numa tabela de poucas
páginas, varrer é mais barato que ler o índice, e o planejador acerta ao escolher isso.

O que precisa ser verdade é outra coisa — que **exista índice capaz de atender o filtro quando a tabela
crescer**. Por isso, onde a varredura aparece numa consulta que filtra, a mesma consulta roda de novo com
`enable_seqscan = off`: se o plano passa a usar índice, era escolha do planejador; se continua varrendo,
falta índice, e a medição reprova.
