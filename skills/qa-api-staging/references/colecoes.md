# Coleções: Hoppscotch e Postman

## Adaptar a coleção do dev para staging

Coleções de dev costumam vir com `base_url=http://localhost` e autenticação Bearer, que dão 401 em staging. Gere uma cópia adaptada por script (não à mão) mantendo as chamadas, os nomes e os corpos do dev, e trocando só:

| O quê | De | Para |
|---|---|---|
| Endereço base | `localhost` | variável `base_url` = staging |
| Autenticação da coleção | Bearer | nenhuma (`noauth`), e cada item herda (`inherit`) |
| Cookie | nada | script de pré-requisição na coleção que insere `Cookie: __Host-atendas_session={{session}}` e falha com mensagem clara se `session` estiver vazia |
| Gravações | nada | o mesmo script busca `GET /iam/auth/csrf` e insere `X-CSRF-TOKEN` + o cookie `__Host-atendas_csrf` com o mesmo valor |
| Ids fixos | ids da máquina do dev | ids da massa em staging, no ambiente |

Depois:
- Mantenha os testes do dev e acrescente os seus a partir dos ACs. Adaptar muda **como chamar**, nunca o resultado esperado.
- Confira que o arquivo gerado não contém `localhost`, endereço de produção nem `Bearer`.
- Rode primeiro uma cópia **só com os GETs** pelo Newman, sem instalar nada:
  ```bash
  npx -y newman@6 run colecao.json -e ambiente.json --reporters cli
  ```
- Confira os dados fixos do dev (telefone, e-mail) antes de rodar as gravações, e limpe o que for criado.

Quando perguntarem se rodar a coleção do dev mudaria o resultado: o comportamento do servidor é o mesmo; muda só a autenticação, os dados fixos que ela reaproveita e as asserções dela.

Para responder "nossa coleção cobre a do dev?", faça uma tabela chamada a chamada: coberta, parcial, faltando, e o que só a nossa tem.

## Coleção do card no Hoppscotch

- Uma pasta com a chave do card (`CRM-123`) dentro da pasta do recurso (ex.: Contacts).
- Chamadas nomeadas pelo cenário (`CT-01 · ...`).
- Constantes no **ambiente**, não em variáveis da coleção (a linha de comando do Hoppscotch não lê as da coleção).
- Ids encadeados em corpos JSON vão sem aspas, para chegarem como número.
- A coleção que cria massa também a apaga no fim; confira os status da limpeza na saída.
- Rode pela linha de comando (`hopp test colecao.json -e ambiente.json`) com o ambiente gerado do `.env` na hora e apagado depois. Mascare cookies e telefones no log antes de salvar o relatório.
- Anexe no Jira a coleção e um ambiente **sem segredos** (sessão vazia).

Se os cenários dependem de algo que uma coleção não reproduz (mensagens recebidas de um celular, várias sessões, consultas SQL), diga isso no rascunho de publicação e deixe o usuário escolher entre "sem coleção, executado por script" e uma exportação das chamadas como registro.

## Entregar uma coleção para outra pessoa rodar

- O cookie vai no **valor atual** (Current value) da variável, **nunca** no valor inicial (Initial value), que é sincronizado na nuvem da ferramenta.
- Marque a variável de sessão como secreta.
- No **Hoppscotch pela web**, o navegador bloqueia cabeçalho `Cookie` manual: ligue o **Interceptor** (Agent ou Extensão) ou use o app de desktop, senão volta 401 ou 419.
- Explique a quem recebe que o cookie vale como senha e cai quando o mesmo usuário loga de novo.
