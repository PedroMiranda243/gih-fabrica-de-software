# Medição da importação na carga máxima — RNF04

> Gerado por `scripts/medir_importacao.py`. **Não edite à mão**: número escrito à mão não é evidência. Para atualizar, rode o comando abaixo de novo.

O RNF04 pede 10.000 parceiros e 52 períodos importados e consultáveis. Aqui, cada semana vira um relatório em texto e passa pela **importação de verdade**, pela API. Depois, cada registro gravado é comparado com o da origem. O tempo das consultas nessa carga está em [`painel-10000-52.md`](painel-10000-52.md).

**Resultado: 7 de 7 conferências passaram.**

## Ambiente

| Item | Valor |
|---|---|
| Data | 30/11/2026 22:02 |
| Versão do sistema | 1.0.0 |
| Origem | `gih_medicao`, só para leitura |
| Banco | `gih_importacao` — **separado do banco de trabalho**, recriado a cada execução |
| PostgreSQL | PostgreSQL 16.14 on x86_64-pc-linux-musl |
| Python | 3.11.9 |
| Aplicação | em processo, pelo `TestClient`: as rotas, a sessão e o perfil de verdade |

## Como reproduzir

```bash
api/.venv/Scripts/python scripts/medir_painel.py --parceiros 10000 --periodos 52 --semente 42 --relatorio docs/medicoes/painel-10000-52.md
api/.venv/Scripts/python scripts/medir_importacao.py
```

## O que foi conferido

O esperado sai só dos dados de origem.

| O que se confere | Esperado | Voltou | |
|---|--:|--:|---|
| registros importados | 489.510 | 489.510 | ok |
| registros diferentes da origem (semana, nome, faturamento ou pedidos) | 0 | 0 | ok |
| parceiros cadastrados pela importação | 10.000 | 10.000 | ok |
| semanas com os segmentos calculados | 52 | 52 | ok |
| faturamento da semana mais recente, no painel | 94.262.323,51 | 94.262.323,51 | ok |
| semanas na série do painel | 52 | 52 | ok |
| parceiros no ranking da semana mais recente | 10.000 | 10.000 | ok |

## O tempo de cada importação

Nenhum requisito limita esse tempo: ele fica aqui só como registro. Ele inclui ler o relatório, cadastrar os parceiros novos, gravar e calcular os segmentos da semana, tudo numa transação.

As 52 importações levaram 2,4 minutos. A mediana foi de 2,8 s, o p95, de 3,0 s, e a mais demorada levou 3,5 s. O maior relatório teve 292.967 caracteres, e o limite é de 500.000.

| Semana | Início | Linhas | Caracteres | Tempo |
|--:|---|--:|--:|--:|
| 1 | 01/12/2025 | 9.390 | 274.742 | 3,5 s |
| 10 | 02/02/2026 | 9.390 | 274.776 | 2,7 s |
| 20 | 13/04/2026 | 9.390 | 274.885 | 2,8 s |
| 30 | 22/06/2026 | 9.390 | 274.949 | 2,8 s |
| 40 | 31/08/2026 | 9.390 | 275.037 | 2,8 s |
| 50 | 09/11/2026 | 9.608 | 281.396 | 2,8 s |
| 52 | 23/11/2026 | 10.000 | 292.967 | 2,9 s |
