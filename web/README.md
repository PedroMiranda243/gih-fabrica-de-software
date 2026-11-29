# `web/` — a interface

React e Vite. **A interface exibe e coleta; a API decide.** Nenhuma regra de negócio fica aqui, e esconder um
botão não é controle de acesso: a permissão é conferida no servidor.

| Pasta, em `src/` | O que tem |
|---|---|
| `paginas/` | Uma tela por arquivo, com o teste dela ao lado |
| `componentes/` | O que as telas dividem: a casca, os formulários, as listas, os avisos e os limites de erro |
| `graficos/` | Os gráficos em SVG, com a tabela dos números a um clique |
| `navegacao/` | O menu e a tela que cada permissão abre. A lista de telas do perfil vem do servidor |
| `api/` | O cliente da API, a sessão e os ganchos que carregam os dados e acompanham os cálculos longos |
| `estilos/` | As cores, a tipografia e os espaços. As cores e os tamanhos saem de `tokens.css` |
| `testes/` | A montagem dos testes, as respostas de exemplo da API e a conferência com o axe |

Os endereços de cada tela estão em `src/App.jsx`.

## Comandos

Para usar o sistema, basta o `docker compose up -d` do [README](../README.md). Para desenvolver, nesta pasta:

```bash
npm ci          # instala as dependências
npm run dev     # a interface em http://localhost:5173; a API precisa estar no ar
npm run lint    # qualquer aviso reprova
npm test        # os testes, com o axe no fim de cada um
npm run build   # o pacote, em dist/
```

## Antes de mudar uma tela

- Leia o [sistema visual](../docs/09-sistema-visual.md): cada cor tem um trabalho só, e estimativa é sempre
  tracejada.
- Todo teste termina com a tela conferida pelo axe. Cor de texto nova precisa entrar na tabela do
  `src/estilos/contraste.test.js`.
- Os textos são em português, e nenhum limiar configurável, como o tamanho do Top, fica escrito na tela: o
  valor vem da API.
- Endereço novo entra no [`docs/11`](../docs/11-rastreabilidade.md) e no
  [mapa de navegação](../docs/09-sistema-visual.md#9-telas-e-navegação).
