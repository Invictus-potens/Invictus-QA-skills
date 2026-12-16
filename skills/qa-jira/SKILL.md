---
name: qa-jira
description: Use ao ler ou escrever no Jira pela API (card, comentário, anexo, horas). Sempre em rascunho primeiro.
---

# Jira para QA

Responda ao usuário em português.

## Configuração

1. Crie um token de API em <https://id.atlassian.com/manage-profile/security/api-tokens>.
2. Preencha no `.env` (nunca no chat):
   ```
   JIRA_BASE_URL=https://<site>.atlassian.net
   JIRA_EMAIL=<seu e-mail do Jira>
   JIRA_API_TOKEN=<token>
   ```
3. Teste: `python scripts/jira.py ver <KEY>`.

**Deu 401 com e-mail e token certos?** Tokens criados "com escopos" não funcionam no endereço do site (e sites com domínio próprio também podem falhar). Use o gateway da Atlassian:
- descubra o `cloudId` em `https://<site>/_edge/tenant_info`;
- troque `JIRA_BASE_URL` por `https://api.atlassian.com/ex/jira/<cloudId>` (mesmo e-mail e token).

Para diagnosticar 401, olhe os cabeçalhos da resposta (`curl -D -`): o corpo vem vazio.

O token tem todo o seu acesso ao Jira. Revogue-o quando não precisar mais.

## Regra de ouro: rascunho primeiro

Toda escrita (comentário, bug, subtarefa, anexo, horas, transição) é mostrada ao usuário como rascunho e só vai com o ok dele. O `scripts/jira.py` já é seguro por padrão: sem `--enviar`, ele só mostra o que faria.

- Nunca rode o script de publicação na mesma leva em que edita o texto: se a edição falhar, o texto antigo é publicado.
- Depois de publicar, leia de volta (`jira.py ver`) e confira.
- Não mova cards sem pedido explícito, mesmo tendo permissão.

## Comandos

```bash
python scripts/jira.py ver CRM-123                          # card completo em texto
python scripts/jira.py comentar CRM-123 comentario.md       # mostra o rascunho
python scripts/jira.py comentar CRM-123 comentario.md --enviar
python scripts/jira.py anexar CRM-123 evidencias/*.json     # lista o que anexaria
python scripts/jira.py horas CRM-123 "1h 30m" "Testes de QA do card"
```

O `comentar` entende markdown simples: uma linha = um parágrafo, `- ` = lista, blocos ``` e `**negrito**`/`` `código` ``. Para documentos com tabelas e imagens embutidas, monte o ADF direto (veja abaixo).

Em Python: `from jira import req, adf_texto, md_para_adf` e `req(caminho, método, corpo)`. Note a ordem: o caminho vem primeiro.

## Ler um card direito

- `ver` mostra transições disponíveis. **Lista vazia = sua conta não pode mover o card.** Registre como impedimento; não procure atalho.
- Salve a saída em `card.txt` na pasta do card. Ao voltar, salve em `card.novo.txt` e compare: mudanças de status, subtarefas criadas por outra pessoa e comentários novos aparecem de uma vez.
- **"Em que pé está o card?"** se responde com três leituras: o histórico de status (`/rest/api/3/issue/<KEY>?expand=changelog`; uma volta de Revisão para Desenvolvimento é rejeição do PR, cujo motivo costuma estar só no PR), o painel de desenvolvimento (`/rest/dev-status/latest/issue/summary?issueId=<id numérico>`: PRs, build e deploy) e o próprio PR.

## Encontrar coisas

- **"Meus cards" de QA** = responsável **ou** o campo Tester. Descubra o id do campo em `/rest/api/3/field` (campos de usuário) e busque:
  ```
  (assignee = currentUser() OR cf[<id>] = currentUser()) AND statusCategory != Done
  ```
  `statusCategory != Done` já exclui todos os status finais (Feito, Concluído, Cancelado).
- Busca: `/rest/api/3/search/jql?jql=...` (pagine com `nextPageToken`).
- Duplicados de bug: procure por uma frase específica do defeito (`summary ~ "\"já usado\""`), não por palavra genérica.

## Criar issues

- **Tipo de subtarefa e campos obrigatórios mudam por projeto.** Descubra pela API em vez de copiar ids de outro projeto:
  - tipos: `GET /rest/api/3/issue/createmeta/<PROJETO>/issuetypes` (subtarefa tem `subtask: true`);
  - campos: `GET /rest/api/3/issue/createmeta/<PROJETO>/issuetypes/<id do tipo>` (ex.: "Ambiente afetado" obrigatório em bugs).
- A criação aceita só um link em `update.issuelinks`. Links extras: `POST /rest/api/3/issueLink` depois.
- Uma criação recusada volta como `{"HTTP_ERROR": 400, ...}` sem `key`: confira antes de usar.
- Confira o sentido do link: em `GET /rest/api/3/issue/<BUG>?fields=issuelinks`, `outwardIssue` é a feature que o bug bloqueia.
- Antes de criar a subtarefa de cenários, releia as subtarefas do card **na hora** e compare sem diferenciar maiúsculas e acentos ("cenários de teste", "cenários de testes"). Se já houver uma, mostre ao usuário em vez de criar.
- Sua conta pode não ter permissão de apagar issues. Uma duplicata criada por engano precisa de um administrador.

## ADF (o formato de texto do Jira)

Descrições e comentários são JSON no formato ADF:
```json
{"type": "doc", "version": 1, "content": [
  {"type": "paragraph", "content": [{"type": "text", "text": "Resultado", "marks": [{"type": "strong"}]}]},
  {"type": "codeBlock", "attrs": {"language": "gherkin"}, "content": [{"type": "text", "text": "Dado que ..."}]}
]}
```
- Tabela: `table` > `tableRow` > `tableHeader`/`tableCell` > `paragraph`.
- Imagem ou arquivo anexado embutido: anexe primeiro; pegue o id de mídia no cabeçalho `Location` de `GET /rest/api/3/attachment/content/<id>` (sem seguir o redirecionamento, o id está em `.../file/<uuid>/...`) e use em `mediaSingle` (imagem) ou `mediaGroup` > `media {type: "file", id, collection: ""}` (arquivo).
- Menção: nó `{"type": "mention", "attrs": {"id": "<accountId>"}}`. Ache o accountId em `/rest/api/3/user/search?query=<nome>`.
- Corrigir um comentário publicado: `PUT /rest/api/3/issue/<KEY>/comment/<id>`.

## Horas

- Formato com espaço: `"1h 30m"` (o script corrige `"1h30m"`, que dá 400).
- Leia os lançamentos existentes (`?fields=worklog`) antes de lançar. Ajustar um errado: `PUT /rest/api/3/issue/<KEY>/worklog/<id>`.
- Erro "permission to associate a worklog": passe as horas e a descrição para quem tem a permissão.
