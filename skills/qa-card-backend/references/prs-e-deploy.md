# PRs e prova de deploy

Use o [GitHub CLI](https://cli.github.com/) (`gh`). Troque `<org>/<repo>` pelo repositório do backend.

## Achar os PRs do card

```bash
gh pr list --repo <org>/<repo> --state all --search "CRM-123" \
  --json number,title,state,headRefName,baseRefName,mergedAt
```

- A busca é por texto e pode trazer PRs que só citam algo parecido: confira se a chave aparece no título ou na branch (`feature/CRM-123`).
- Nada encontrado? Leia os comentários do card (o dev costuma colar o link) e busque por palavras do título ou pelo código de erro citado.
- Refaça a busca toda vez que voltar ao card: devs adicionam PRs de correção no meio do QA.

## Ler o PR

```bash
gh pr view <n> --repo <org>/<repo> --json body,files,reviews
gh pr diff <n> --repo <org>/<repo> > crm-123/pr<n>.diff
```

- O corpo do PR traz regras que viram RB (dados antigos, formato de erro, "fora do escopo"). Um AC empurrado para "outra tarefa" é divergência: vire pergunta ao dev logo.
- PR de correção com milhares de linhas para um ajuste pequeno costuma carregar commits de outra branch. Liste os commits (`gh api repos/<org>/<repo>/pulls/<n>/commits`) e leia só os do card.
- Revisões e comentários do revisor (`gh api repos/<org>/<repo>/pulls/<n>/comments`) explicam idas e voltas e costumam ter pontos "pendente para o QA".

## O PR não é a última palavra

- **Para onde foi o merge?** Staging roda `develop`. PR mesclado em outra branch não está em staging.
- **O que veio depois?** Liste commits posteriores nos mesmos arquivos:
  ```bash
  gh api "repos/<org>/<repo>/commits?sha=develop&path=<arquivo>&since=<data ISO>"
  ```
  Outro card pode ter mudado a mesma regra. Teste o código atual; uma mudança intencional vira RB atualizada e pergunta, não bug.
- **Leia o arquivo como está hoje:**
  ```bash
  gh api "repos/<org>/<repo>/contents/<caminho>?ref=develop" -H "Accept: application/vnd.github.raw"
  ```
- **Revert vazio:** um PR de "Revert" pode não mudar nada (`gh pr view <n> --json additions,deletions,changedFiles` tudo 0). Confira o símbolo revertido em `develop` antes de testar.
- **Mudanças transversais** (formato de erro, autenticação, exceções compartilhadas) às vezes chegam dentro do PR de outro card. Quando um cenário falha e o código do card parece certo, liste commits no arquivo compartilhado e ache o PR com `gh api repos/<org>/<repo>/commits/<sha>/pulls`.

## Leitura de código em volume

A busca de código do GitHub tem limite de uso e não indexa tudo. Para perguntas como "quem mais grava esse campo?", mantenha um clone raso:

```bash
git clone --depth 1 --branch develop https://github.com/<org>/<repo>.git backend-develop
git -C backend-develop pull --depth 1     # antes de cada card
grep -rn "nome_do_campo" backend-develop/app
```

Antes de afirmar "esse caminho pula a validação", leia o handler e o controller inteiros: uma busca parcial já levou a perguntas erradas.

## Provar que a entrega está em staging

Mesclado não é publicado. Quando não há um registro de deploy visível, faça uma **sonda decisiva**: uma chamada inofensiva cuja resposta só muda com o código novo.

| Mudança no PR | Sonda sem efeito colateral |
|---|---|
| Campo novo numa resposta | Um GET que mostra o campo |
| Regra nova de validação | POST com um corpo que também quebra um campo obrigatório: o código novo devolve o erro da regra nova junto com o `required` |
| Permissão nova na validação (`authorize`) | POST com corpo vazio pelo usuário sem permissão: código novo 403, antigo 422, e nada é criado |
| Rota nova ou escopo novo de rota | GET que antes dava 200 e agora dá 404 (com um controle que continua 200) |
| Novo tipo de registro de auditoria/log | Uma consulta de leitura que encontra uma linha desse tipo |

- Se a sonda mostra o comportamento antigo, **pare**: não é reprovação, é "ainda não publicado". Salve como `sonda-deploy-antes-<data>.json`.
- Logo depois de um merge, repita a sonda de tempos em tempos (a cada ~4 min, até ~40 min) em vez de pedir para alguém avisar.
- Mande junto um controle num caminho já publicado, para "nada aconteceu" não ser um serviço parado.

## Regressão ou já estava em produção?

Para cada defeito, compare o arquivo em `main` (produção) e em `develop`:

```bash
gh api "repos/<org>/<repo>/contents/<arquivo>?ref=main" -H "Accept: application/vnd.github.raw" > main.txt
gh api "repos/<org>/<repo>/contents/<arquivo>?ref=develop" -H "Accept: application/vnd.github.raw" > develop.txt
```

Diga claramente se é regressão desta versão ou se já existia. Defeito pré-existente continua sendo ❌ no cenário; se ele bloqueia o deploy é decisão do responsável, não do QA.

## CI verde não é evidência

Um passo de CI pode terminar com sucesso mesmo quando o comando dentro dele falhou. Para um AC do tipo "é barrado automaticamente", leia o log do job (`gh run view <id> --log`) numa execução em que a barreira deveria ter falhado.
