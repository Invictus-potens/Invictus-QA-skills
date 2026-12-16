---
name: qa-api-staging
description: Use ao descobrir rotas de um card e testar a API de staging (cookie + CSRF, ordem, conferências).
---

# Testar a API de staging

Responda ao usuário em português. Regras gerais do QA (rascunho antes de publicar, só staging, ok antes de gravar) estão em `qa-card-backend`.

## 1. Encontrar as rotas do card

O card fala de comportamento ("o vendedor não pode apagar contato"); você precisa chegar às rotas. Roteiro:

1. **Ache o PR do card** e confira se foi para `develop` (staging). Detalhes: `qa-card-backend/references/prs-e-deploy.md`.
2. **Separe os arquivos alterados** que importam:
   - **rotas** (`routes/`): endereço novo, alterado ou removido;
   - **validação** (FormRequest, `rules()` e `authorize()`): regras e permissões de entrada. Cada regra nova vira um cenário negativo;
   - **formato de resposta** (Resource): campos que a rota devolve. Vira cenário de contrato.
3. **Ligue cada arquivo à rota.** Procure no arquivo de rotas do módulo qual endereço usa aquele controller/validação. Resultado: "a regra nova vale para `POST /x` e `PUT /x/{id}`".
4. **Confira o código de hoje** (`develop`), não só o do PR: um PR posterior pode ter mudado a regra.
5. **Procure os outros caminhos** que fazem a mesma ação (busca no clone local: quem mais apaga, altera, sincroniza). Cada um ganha um cenário.
6. **Confirme pela tela:** DevTools → aba **Rede** (Network), faça a ação e veja a rota e o corpo exatos que o front envia.
7. **Compare com a documentação** da API: rota não documentada ou documentada diferente vira observação ou pergunta.
8. **Feche a lista** na tabela de rastreabilidade: AC → rotas → cenários. Nenhuma rota alterada sem cenário.

Fontes extras: o "Como testar" do dev e a coleção dele (use as rotas, não os esperados), as coleções do time (desatualizadas e às vezes apontando para produção: copie e aponte para staging antes de rodar).

A coleção do dev mostra o que **ele** lembrou de testar; o código mostra o que a mudança **realmente** afeta. A diferença entre as duas listas é onde estão os defeitos.

## 2. Entrar: cookie de sessão + CSRF

Staging autentica as rotas da plataforma pelo **cookie de sessão**, o mesmo que a tela usa. Um token Bearer copiado do navegador ou do ambiente do dev volta **401**.

### Pegar o cookie
1. O usuário faz login em staging no navegador (senha + código por e-mail). **Ele faz o login, nunca você**, e senha nunca é colada no chat.
2. DevTools → Application → Cookies → domínio **da API** (`api.staging...`, não `app.`) → valor de `__Host-atendas_session`.
3. Cole no `.env` como `SESSION_<PAPEL>=<valor>` (ex.: `SESSION_ADMIN`, `SESSION_VENDEDOR`). Nunca no chat.
4. Confira de quem é: `stg.call("GET", "/iam/me", quem="ADMIN")` e veja usuário, empresa e permissões. Não imprima a resposta inteira (ela pode ter configurações sensíveis e e-mails).

### Gravações precisam de CSRF
Toda chamada que grava precisa da chave CSRF: `GET /iam/auth/csrf` devolve `csrf_token`, que vai **no cabeçalho `X-CSRF-TOKEN` e no cookie `__Host-atendas_csrf`**, com o mesmo valor. Sem isso: **419**. O `scripts/stg.py` faz isso sozinho.

### Armadilhas da sessão
- **Um login novo do mesmo usuário derruba a sessão anterior.** Se as chamadas começarem a dar 401 do nada, o usuário provavelmente logou em outro lugar: pegue o cookie de novo. Uma data de expiração futura não garante que a sessão está viva.
- **Um usuário por janela.** Para dois papéis ao mesmo tempo, use perfis de navegador separados (ou uma janela anônima), um para cada usuário. Sair de uma janela mata a cópia do cookie dela no `.env`.
- **Nomeie as janelas** antes de pedir dois logins (título da aba ou uma faixa colorida): é fácil logar o usuário errado na janela errada.
- **"Entrar como cliente" (backoffice)** cria um cookie à parte, `__Host-atendas_impersonate`, que precisa ir **junto** com o de sessão. Confirme usuário e empresa com `/iam/me` antes de qualquer cenário e lembre que as gravações ficam no nome do usuário personificado.
- **Todas as chamadas autenticadas dando 500 de repente** (até `/iam/me`), enquanto as sem login dão 401: é o ambiente fora do ar, geralmente logo após um deploy. Pare, não marque cenários como reprovados, anote a massa que ficou pela metade e retome depois.
- Ao terminar, apague do `.env` as sessões que não vão mais ser usadas.

### Cookie x token (Postman do dev)
| | Token Bearer | Cookie de sessão |
|---|---|---|
| Enviado em | `Authorization: Bearer <token>` | `Cookie: __Host-atendas_session=<valor>` |
| Gravações | Só o token | Também CSRF (cabeçalho + cookie iguais) |
| Cai quando | Expira ou é revogado | Expira **ou o mesmo usuário loga de novo** |
| Em staging | 401 nas rotas da plataforma | Funciona (é o caminho da tela) |

As regras de negócio são as mesmas; muda só a forma de entrar. Coleções de dev que chamam um **serviço interno direto** (pulando a API principal) pulam também as validações dela: quando for o caso, rode dos dois jeitos e mostre lado a lado.

## 3. Montar as chamadas

- Corpo **no formato que a tela envia** (aba Rede ou o código do front): todas as chaves presentes, `null` quando vazio. Um corpo diferente pode disparar um erro que o usuário real nunca veria.
- Mande `Content-Type: application/json` só quando há corpo: algumas rotas respondem 400 a um GET/DELETE com esse cabeçalho e sem corpo.
- Nomeie cada chamada pelo cenário: `CT-03 · Vendedor tenta apagar contato`.

## 4. Ordem segura de execução

1. **Só leitura** (GET): valida login, massa e conferências sem mexer em nada.
2. **Sonda de deploy** (veja `prs-e-deploy.md`): se mostrar o código antigo, pare.
3. **Negativos** + releitura provando que nada mudou.
4. **Dados antigos** (registros anteriores ao deploy), antes que um positivo os altere.
5. **Positivos** + releitura provando que gravou exatamente o enviado.
6. **Limpeza** (`DELETE` → `GET` 404) e restauração de configurações, num bloco `finally` para rodar mesmo se algo falhar.

Antes de gravar, confira o estado inicial esperado e pare se ele não bater: staging é compartilhado e muda entre uma sessão e outra.

## 5. O que conferir em cada resposta

| Status | Significado | Observação |
|---|---|---|
| 200/201 | Sucesso | A documentação pode dizer 201 onde a API responde 200: compare e anote |
| 401 | Sem sessão | Cookie ausente ou derrubado: problema do teste |
| 403 | Sem permissão | Confira o código de erro: só o código de permissão é uma recusa por permissão |
| 404 | Não encontrado | Inexistente ou de outra empresa |
| 419 | Faltou CSRF | Problema de montagem do teste, não do card |
| 422 | Entrada inválida | Confira campo e código de erro |
| 500 | Erro interno | Quase sempre bug, a menos que todo o ambiente esteja fora |

- **Código de erro do sistema** (ex.: `ATD-IAM-0011`): dois erros diferentes podem ter o mesmo status; o código diz qual regra barrou.
- **Conteúdo:** campos e valores esperados; campo removido ausente em **qualquer nível**; formato igual ao da documentação.
- **Releitura:** "salvo" não prova que salvou. Leia de novo depois de toda gravação.
- **404 com código de outro serviço** (ex.: "não encontrado" vindo do serviço interno) significa que a permissão **passou**: não é recusa.

## 6. Scripts

### `scripts/stg.py`: chamadas com cookie e CSRF
```python
import sys; sys.path.insert(0, "<caminho>/qa-api-staging/scripts")
import stg
status, corpo = stg.call("GET", "/iam/me", quem="ADMIN")          # usa SESSION_ADMIN do .env
status, corpo = stg.call("POST", "/crm/v1/contacts", {"name": "QA CRM-123 (apagar) 1"}, quem="ADMIN")
```
- Devolve `(status, corpo)`; `corpo` é `None` quando a resposta é vazia (use `(corpo or {})`).
- Cabeçalhos da última resposta em `stg.last_headers`.
- Cookie extra (ex.: personificação): `stg.call(..., extra_cookies="__Host-atendas_impersonate=<valor>")`.

### `scripts/sanitizar.py`: limpar evidências
```python
from sanitizar import limpar
json.dump(limpar(corpo), arquivo)   # remove segredos, mascara dados pessoais e URLs assinadas
```
Rode `python sanitizar.py` para o autoteste.

### Script de execução de um card
Estrutura que funciona: um `execucao.py` na pasta do card, com o código dentro de `if __name__ == "__main__":`, que:
- roda em modo de simulação por padrão (imprime o plano) e grava só com `--enviar`;
- confere o estado inicial antes de gravar;
- registra cada chamada (cenário, método, rota, status, corpo sanitizado) num `evidencias/execucao.jsonl`;
- separa esse log em um JSON por cenário no fim;
- limpa a massa num `finally`;
- quando há várias fases (ex.: uma por usuário), guarda os ids criados em `evidencias/estado.json` e não refaz uma fase já concluída.

Se o erro foi da asserção do script, corrija a asserção e reavalie sobre o log salvo, sem gravar de novo.

## 7. Coleções (Hoppscotch, Postman)

Como adaptar a coleção do dev para staging e entregar uma coleção que outra pessoa consiga rodar: `references/colecoes.md`.
