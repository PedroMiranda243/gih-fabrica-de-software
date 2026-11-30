# Segurança

Este é um projeto acadêmico, e o repositório é **público**: tudo o que se escreve numa issue, num Pull Request
ou num commit pode ser lido por qualquer pessoa.

## Se você achar um problema de segurança

1. **Não publique o detalhe.** Nada de senha, chave, dado de alguém ou passo a passo de ataque em issue, Pull
   Request ou commit.
2. **Peça um contato privado.** Abra uma issue que diga só que você quer falar de segurança, sem explicar o
   problema. Um integrante da equipe combina com você como conversar em particular. A lista dos integrantes
   está no [README](README.md#equipe).
3. **Conte a versão, onde está e como reproduzir**, só nessa conversa privada.

## Se um segredo foi publicado por engano

Considere-o vazado. **Troque-o na hora**: apagar o arquivo ou o commit não basta, porque o histórico e as
cópias continuam existindo. Depois, avise a equipe em particular.

## O que já protege o sistema

- Nenhum segredo fica no repositório: a configuração vai no `.env`, que o Git ignora, e a integração contínua
  reprova um `.env` versionado.
- Todas as portas ficam presas à própria máquina. O acesso de fora é só por rede privada, e nunca por link
  público (ADR-014).
- A permissão de cada perfil é conferida no servidor, e os acessos negados entram na trilha de auditoria.

O que o sistema faz, e os testes que conferem cada item, estão na seção 8 de
[`docs/07-arquitetura-preliminar.md`](docs/07-arquitetura-preliminar.md). O acesso remoto está no
[guia de operação](docs/14-guia-de-operacao.md#acesso-de-fora-de-casa-por-rede-privada).
