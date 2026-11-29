# `remoto/` — a borda do acesso remoto

A **borda** é a entrada de quem usa o sistema de outro aparelho, pela rede privada (ADR-014, RNF30). Ela só
sobe com o perfil `remoto` do Docker Compose; sem ele, nada daqui é usado.

| Arquivo | O que faz |
|---|---|
| `Dockerfile` | Constrói a interface com o `vite build` e a coloca num nginx que roda sem root. Quem chega de fora nunca recebe o servidor de desenvolvimento, que entrega o código-fonte |
| `nginx.conf` | Entrega a interface e repassa o `/api` pelo mesmo endereço. Põe o `Secure` no cookie de sessão e os cabeçalhos de segurança, e responde 404 na documentação da API |

Nenhuma porta desta borda é publicada na máquina: só o contêiner da rede privada (`tailscale`) chega a ela.
**Não a troque por um túnel ou link público**: a ADR-014, em
[`docs/07`](../docs/07-arquitetura-preliminar.md), explica o porquê.

O passo a passo está no
[guia de operação](../docs/14-guia-de-operacao.md#acesso-de-fora-de-casa-por-rede-privada). Depois de mudar
algo aqui ou no Compose, com o sistema no ar, confira da raiz do repositório:

```bash
python scripts/conferir_acesso_remoto.py
```
