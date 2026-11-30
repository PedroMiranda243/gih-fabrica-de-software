# Medição da taxa de mutação — H49

> Gerado por `scripts/medir_mutacao.py`. **Não edite à mão**: número escrito à mão não é evidência. Para atualizar, rode o comando abaixo de novo.

O genético usa **uma mutação por filho**, em média (ADR-011). Aqui, as mesmas buscas rodam com outras taxas e o resto igual. O que se compara é o ganho do plano, contra o **melhor dos dois planos gulosos**. Eles estão na população inicial, e o genético nunca fica abaixo deles.

## Ambiente

| Item | Valor |
|---|---|
| Data | 30/11/2026 15:25, em UTC |
| Campanhas | sintéticas, de `gih_nucleo.cenario`, com 5 ações e redes geradas com as sementes 42, 7, 2026 |
| Sementes de busca | 1, 2, 3, 4, 5 |
| Genético | população 48, 150 gerações, 4 partidas |
| Núcleo | C++ com OpenMP, g++ 13.3.0. O plano é o mesmo em qualquer modo (ADR-011) |

## Como reproduzir

```bash
docker build -t gih-nucleo nucleo
docker run --rm -v "$PWD:/repo" -w /repo gih-nucleo python scripts/medir_mutacao.py
```

Com as mesmas sementes, os resultados são sempre os mesmos. Só a data muda, e o compilador, se a imagem mudar.

## O ganho sobre o melhor plano guloso

Cada célula resume 15 buscas (3 redes × 5 sementes): a mediana e, entre parênteses, a faixa do menor ao maior.

| Campanha | Parceiros | Quase nenhuma | **1, a usada** | 2 | 4 |
| --- | --: | --: | --: | --: | --: |
| orçamento aperta | 500 | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,2%) | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) |
| máximo de ações aperta | 500 | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) |
| com cota da cauda longa | 500 | +2,5% (0,8% a 4,8%) | +4,2% (3,1% a 6,0%) | +0,2% (0,0% a 1,3%) | +0,0% (0,0% a 0,2%) |
| a do benchmark, com todas as cotas | 500 | +9,4% (4,0% a 17,9%) | +12,3% (4,9% a 19,6%) | +2,4% (0,0% a 12,3%) | +0,0% (0,0% a 12,3%) |
| orçamento aperta | 2.000 | +0,0% (0,0% a 2,5%) | +0,0% (0,0% a 0,6%) | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) |
| máximo de ações aperta | 2.000 | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) | +0,0% (0,0% a 0,0%) |
| com cota da cauda longa | 2.000 | +3,6% (1,6% a 6,7%) | +3,9% (2,5% a 5,9%) | +0,0% (0,0% a 0,9%) | +0,0% (0,0% a 0,0%) |
| a do benchmark, com todas as cotas | 2.000 | +10,5% (3,5% a 20,4%) | +12,0% (7,3% a 16,2%) | +4,8% (0,0% a 8,3%) | +1,5% (0,0% a 9,5%) |

**As que não saíram do plano guloso.** Das mesmas buscas, quantas terminaram com o ganho do melhor guloso:

| Campanha | Parceiros | Quase nenhuma | **1, a usada** | 2 | 4 |
| --- | --: | --: | --: | --: | --: |
| orçamento aperta | 500 | 15 de 15 | 8 de 15 | 15 de 15 | 15 de 15 |
| máximo de ações aperta | 500 | 15 de 15 | 15 de 15 | 15 de 15 | 15 de 15 |
| com cota da cauda longa | 500 | 0 de 15 | 0 de 15 | 4 de 15 | 14 de 15 |
| a do benchmark, com todas as cotas | 500 | 0 de 15 | 0 de 15 | 3 de 15 | 14 de 15 |
| orçamento aperta | 2.000 | 10 de 15 | 12 de 15 | 15 de 15 | 15 de 15 |
| máximo de ações aperta | 2.000 | 15 de 15 | 15 de 15 | 15 de 15 | 15 de 15 |
| com cota da cauda longa | 2.000 | 0 de 15 | 0 de 15 | 10 de 15 | 15 de 15 |
| a do benchmark, com todas as cotas | 2.000 | 0 de 15 | 0 de 15 | 1 de 15 | 6 de 15 |

## Uma mutação contra as outras taxas

As 120 buscas com uma mutação, cada uma contra a busca igual (a mesma campanha, a mesma rede e a mesma semente) com outra taxa:

| Uma mutação contra | Ganho maior | Ganho igual | Ganho menor |
| --- | --: | --: | --: |
| Quase nenhuma | 49 | 48 | 23 |
| 2 | 69 | 51 | 0 |
| 4 | 69 | 51 | 0 |

- **Quase nenhuma** é o menor valor que o núcleo aceita, uma parte por milhão por gene. Sobra praticamente só o cruzamento, e a coluna mostra quanto ele faz sozinho.
- **O ganho igual** não quer dizer que o plano seja o ótimo: as duas buscas podem ter parado no mesmo plano guloso.
