# Invictus QA Skills

Skills de QA para agentes de IA (Claude Code, Hermes, Cursor e qualquer ferramenta que leia o formato **Agent Skills**, ou seja, pastas com um `SKILL.md`). Elas ensinam o agente a seguir o fluxo de QA de backend da Atendas: ler o card do Jira, escrever cenários a partir dos critérios de aceite, testar a API em staging, guardar evidências e preparar a publicação no Jira.

Não usa agente? Leia o [guia do fluxo](docs/fluxo-qa-card-backend.md). É o mesmo processo, explicado para pessoas.

## O que tem aqui

| Skill | Use quando | O que ela traz |
|---|---|---|
| [`qa-card-backend`](skills/qa-card-backend/SKILL.md) | For testar um card de backend do início ao fim | O fluxo completo, regras do time, como escrever cenários, evidências, bug e publicação. Modelos prontos em `templates/`. |
| [`qa-api-staging`](skills/qa-api-staging/SKILL.md) | For descobrir rotas e chamar a API de staging | Como achar as rotas de um card, login por cookie + CSRF, ordem segura dos testes, o que conferir na resposta, adaptar a coleção do dev. Scripts `stg.py` e `sanitizar.py`. |
| [`qa-jira`](skills/qa-jira/SKILL.md) | For ler ou escrever no Jira pela API | Configuração do token, leitura do card em texto, comentário, anexo e horas (sempre em modo rascunho primeiro). Script `jira.py`. |

As três se complementam: `qa-card-backend` é o roteiro e chama as outras duas nos passos certos.

## Instalação

1. Clone o repositório:
   ```bash
   git clone https://github.com/Invictus-potens/Invictus-QA-skills.git
   ```
2. Copie (ou crie um link de) cada pasta de `skills/` para a pasta de skills do seu agente:

   | Agente | Pasta |
   |---|---|
   | Claude Code (só para você) | `~/.claude/skills/` |
   | Claude Code (só para um projeto) | `<projeto>/.claude/skills/` |
   | Hermes | `~/.hermes/skills/` (ou a pasta de skills do seu perfil) |
   | Outros | Consulte onde a ferramenta procura arquivos `SKILL.md` |

   Exemplo (Linux, macOS ou Git Bash):
   ```bash
   cp -r Invictus-QA-skills/skills/* ~/.claude/skills/
   ```
3. Crie sua configuração local a partir do exemplo e preencha:
   ```bash
   cp .env.example .env
   ```
   O `.env` fica fora do Git (está no `.gitignore`). Os scripts o procuram na pasta atual e nas pastas acima dela, então deixe-o na pasta onde você guarda os cards em teste.
4. Requisitos: Python 3.9 ou mais novo (os scripts usam só a biblioteca padrão) e o [GitHub CLI](https://cli.github.com/) (`gh`) logado com acesso aos repositórios da empresa, para ler PRs.

## Configuração (`.env`)

| Variável | Para quê |
|---|---|
| `API_BASE_URL` | Endereço da API de staging |
| `SESSION_ADMIN`, `SESSION_<PAPEL>` | Cookie de sessão de cada usuário de teste. Veja como copiar em [`qa-api-staging`](skills/qa-api-staging/SKILL.md#2-entrar-cookie-de-sessão--csrf) |
| `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` | Acesso ao Jira. Veja [`qa-jira`](skills/qa-jira/SKILL.md#configuração) |

Cookies e tokens valem como senha: nunca os cole em chat, em issue ou em commit.

## Como usar no dia a dia

Peça ao agente em linguagem normal, por exemplo:

- "Vamos testar o card CRM-123." → o agente lê o card, os PRs e monta o plano de cenários.
- "Quais rotas esse card afeta?" → roteiro de descoberta de rotas.
- "Roda os cenários só de leitura." → primeira rodada segura em staging.
- "Monta o rascunho do comentário de resultado." → texto no padrão do time, sem publicar.

O agente **nunca publica no Jira, nem grava ou apaga dados em staging, sem o seu ok**. Ele mostra o rascunho ou o plano primeiro.

## Contribuindo

- Uma lição nova vai para a skill (ou para o arquivo de `references/`) do assunto dela. Não repita uma regra que já existe.
- Escreva regras gerais, que sirvam para qualquer QA. Nada de ids de registros, nomes de pessoas, caminhos da sua máquina ou dados de clientes.
- **Este repositório é público.** Não adicione endereços internos, nomes de bancos ou clusters, ids de empresa, tokens nem dados pessoais. Detalhes desse tipo ficam no seu `.env` ou em notas locais.
