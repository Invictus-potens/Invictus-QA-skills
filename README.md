# Invictus QA Skills

Skills que ensinam um agente de IA (Claude Code, Hermes, Cursor ou outro que leia arquivos `SKILL.md`) a fazer o QA de cards de backend da Atendas do jeito do time:

1. ler o card do Jira e os PRs;
2. transformar cada critério de aceite em cenários de teste;
3. testar a API em staging, guardando uma evidência por cenário;
4. preparar o resultado para o Jira, sempre como rascunho antes de publicar.

Prefere ler sem agente? O mesmo processo está explicado para pessoas em [docs/fluxo-qa-card-backend.md](docs/fluxo-qa-card-backend.md).

## As skills

| Skill | Para quê |
|---|---|
| [`qa-card-backend`](skills/qa-card-backend/SKILL.md) | O fluxo do card do início ao fim, com modelos de cenários, bug e comentário |
| [`qa-api-staging`](skills/qa-api-staging/SKILL.md) | Achar as rotas do card e chamar a API de staging (cookie de sessão + CSRF) |
| [`qa-jira`](skills/qa-jira/SKILL.md) | Ler e escrever no Jira pela API (card, comentário, anexo, horas) |

## Como usar

1. Copie as pastas de `skills/` para a pasta de skills do seu agente (no Claude Code: `~/.claude/skills/`).
2. Copie `.env.example` para `.env` e preencha com o seu cookie de staging e o seu token do Jira. O `.env` não vai para o Git.
3. Peça ao agente, por exemplo: "vamos testar o card CRM-123".

Requisitos: Python 3.9+ e o [GitHub CLI](https://cli.github.com/) (`gh`) logado.

O agente não publica no Jira nem grava dados em staging sem o seu ok.

## Cuidado

Cookies e tokens valem como senha: nunca os coloque em chat, issue ou commit. Não adicione ao repositório endereços internos, ids, dados de clientes ou nomes de pessoas.
