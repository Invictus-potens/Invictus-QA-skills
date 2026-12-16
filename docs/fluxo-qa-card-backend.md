# Como o QA resolve um card de backend no Jira

Este documento explica, passo a passo, o que acontece desde o momento em que um card de backend chega para o QA até ele ser encerrado. A ideia é que qualquer pessoa (PO, gestor, alguém novo no time) entenda **o que** fazemos e **por que** fazemos cada coisa.

> **Resumo em uma frase:** lemos o que o card promete, transformamos cada promessa em um teste, rodamos esses testes no ambiente de testes (staging), guardamos a prova de cada resultado e publicamos tudo no Jira de um jeito padronizado.

---

## Antes de começar: algumas palavras que aparecem aqui

| Termo | O que significa, em palavras simples |
|---|---|
| **Card** | A tarefa no Jira. Diz o que precisa ser feito ou corrigido. |
| **Backend** | A parte do sistema que o usuário não vê: regras, dados, respostas que as telas recebem. |
| **API** | A "porta de entrada" do backend. As telas conversam com o sistema por ela, e o QA também pode conversar direto com ela, sem passar pela tela. |
| **Critério de aceite (AC)** | Cada promessa que o card faz. Ex.: "um usuário sem permissão não pode apagar o contato". |
| **Cenário de teste (CT)** | Um teste escrito para conferir uma promessa. Um AC costuma gerar mais de um CT (o caminho feliz e os casos de erro). |
| **Gherkin** | O jeito padronizado de escrever o cenário: *Dado que... Quando... Então...* Lê-se como uma frase comum. |
| **Staging** | Uma cópia do sistema feita para testes. Nunca testamos em produção (o sistema que os clientes usam). |
| **Massa de teste** | Os dados usados no teste (contatos, usuários, registros). Sempre que possível, criados só para o teste e apagados depois. |
| **PR (Pull Request)** | O pacote de alterações de código que o desenvolvedor fez para o card. |
| **Evidência** | A prova do resultado: a resposta do sistema salva em arquivo (JSON), um print ou um vídeo. |
| **Subtarefa "Cenários de Teste"** | Um "card filho" onde ficam os cenários e todas as evidências do QA. |
| **Hoppscotch** | Ferramenta onde guardamos as chamadas à API usadas no teste, para que qualquer um possa repetir. |
| **Rota (ou endpoint)** | Um "endereço" específico da API que faz uma coisa. Ex.: `GET /crm/v1/contacts` lista contatos. A Parte 2 explica em detalhe. |

---

## Visão geral do fluxo

```
 1. Pegar o card ──► 2. Entender o card ──► 3. Conferir o que foi entregue
        │
        ▼
 4. Escrever os cenários ──► 5. Preparar os dados ──► 6. Pedir autorização
        │
        ▼
 7. Executar e guardar provas ──► 8. Analisar o que falhou ──► 9. Publicar no Jira
        │
        ▼
10. Lançar horas ──► 11. Mover o card ──► (se houve bug) 12. Retestar a correção
```

---

# Parte 1: O caminho do card

## Passo 1: Pegar o card

**O que fazemos:** o card chega na coluna **Para QA**. O QA move para **Em QA**.

**Por quê:** assim o time inteiro vê que alguém já está cuidando dele e ninguém testa a mesma coisa duas vezes.

---

## Passo 2: Entender o que o card promete

**O que fazemos:**
- Lemos a descrição, os comentários e os anexos do card.
- Listamos **cada critério de aceite** e damos um número (AC-01, AC-02...).
- Anotamos também as **regras de negócio** que aparecem nos comentários ou no código, mas não estão escritas no card (chamamos de RB-01, RB-02...).
- Tudo que estiver ambíguo vira uma **pergunta para o desenvolvedor**.

**Por quê:**
- O ponto de partida é sempre **o que o card promete**, não o que o desenvolvedor diz que fez. Se começássemos pelo que foi entregue, só confirmaríamos o trabalho dele, e não o que o negócio pediu.
- Numerar os critérios garante que nenhum fique sem teste.

**Decisão importante:** quando o card diz uma coisa e a entrega faz outra, **não escolhemos sozinhos qual está certa**. Levamos a pergunta ao desenvolvedor com as duas opções claras:
1. A entrega está certa: o card é ajustado e o teste passa.
2. O card está certo: vira uma correção e um novo teste depois.

Enquanto não há resposta, o cenário fica marcado como **"Aguardando resposta"**.

---

## Passo 3: Conferir o que foi realmente entregue

**O que fazemos:**
- Abrimos o PR do card no GitHub e vemos o que mudou no código.
- Verificamos se **outros PRs mais recentes** mexeram no mesmo lugar depois.
- Confirmamos que a correção **já está no ambiente de testes** (staging).

**Por quê:**
- Testar antes da entrega chegar em staging gera falsos erros: o teste falha porque o código novo ainda nem está lá.
- Às vezes outro card altera o mesmo trecho depois. Precisamos saber disso para testar o código que existe hoje, não o de semanas atrás.
- Quando não existe um registro automático de "publicado em staging", fazemos um **teste rápido e inofensivo** que só dá um resultado diferente se o código novo estiver lá. Isso vira a prova de que a entrega chegou.

---

## Passo 4: Escrever os cenários de teste

**O que fazemos:** para cada critério escrevemos pelo menos:
- um **cenário positivo** (o que deve funcionar funciona), e
- os **cenários negativos e de limite** (o que deve ser recusado é recusado; valores no limite, vazios, inválidos).

Cada cenário segue o formato do time:

```
CT-01: Usuário sem permissão não consegue apagar o contato
Cobre: AC-03

Dado que estou logado como um usuário sem a permissão "apagar contato"
Quando tento apagar o contato de teste
Então o sistema recusa com erro de permissão
E o contato continua existindo
```

No topo do arquivo fica uma **tabela de rastreabilidade**: qual AC é coberto por quais cenários.

**Por quê:**
- O caminho feliz quase sempre funciona: os defeitos costumam aparecer nos casos de erro e nas bordas.
- A tabela de rastreabilidade mostra, de relance, que **nenhum critério ficou sem teste**.

**Decisões importantes:**
- **Se já existe uma subtarefa de cenários escrita por uma colega**, não criamos outra. Usamos a dela, mantemos o texto e a numeração dela, e acrescentamos os nossos cenários extras marcados como "novo", explicando o que eles provam a mais.
- **Nunca mudamos o resultado esperado de um cenário para ele passar.** Se o esperado está errado, isso é uma pergunta ao desenvolvedor ou ao PO, não uma edição silenciosa.
- **Critérios de tela** num card de backend: se a tela está em outro card ainda não pronto, testamos a regra direto na API e marcamos a parte visual como fora do escopo, apontando o card da tela.

---

## Passo 5: Preparar os dados de teste (massa)

**O que fazemos:**
- Procuramos dados já existentes que sirvam (só lendo, sem alterar).
- Quando precisamos criar algo, criamos **registros descartáveis**, com nome que deixa claro que são de teste (ex.: "QA CRM-150 (apagar)").
- Guardamos o valor original de qualquer configuração compartilhada que precisarmos mudar, para restaurar no final.

**Por quê:**
- Staging é compartilhado com outros QAs e desenvolvedores. Alterar um registro real de outra pessoa pode quebrar o teste dela.
- Para regras de permissão ("só o administrador pode..."), precisamos de um usuário **realmente sem** aquela permissão. O usuário do QA é administrador e vê tudo, então ele não serve para provar uma recusa.

---

## Passo 6: Pedir autorização antes de executar

**O que fazemos:** antes de rodar qualquer teste que **grava ou apaga** algo em staging, o plano é apresentado e só seguimos com o "ok".

**Por quê:** testes que escrevem dados têm efeito real no ambiente compartilhado. Consultas que só leem (descobrir ids, ver o estado atual) não precisam dessa autorização.

---

## Passo 7: Executar e guardar a prova de cada cenário

**O que fazemos:**
- Rodamos os cenários na API de staging (por script ou pela coleção do Hoppscotch). O detalhe de como encontramos as rotas e montamos cada chamada está na **Parte 2**.
- Para cada cenário salvamos **a sua própria evidência**: a resposta do sistema em um arquivo `CT-xx_<tema>.json`, ou um print/vídeo quando é teste de tela.
- Depois de cada gravação, **lemos de novo** o registro para confirmar que o sistema guardou o que disse que guardou.
- No topo do arquivo de cenários mantemos uma **tabela de execução**, atualizada desde o primeiro teste:

| Campo | Valor |
|---|---|
| Ambiente | Staging |
| Data de execução | 15/12/2026 |
| Massa de teste | Contato 123 e usuário "QA CRM-150 (apagar)" |
| Status geral | 🟡 EM EXECUÇÃO |
| Como rodou | API, por script |

**Por quê:**
- "Funcionou" sem prova não serve para ninguém. A evidência permite que outra pessoa confira o resultado sem refazer o teste.
- Um sistema pode responder "salvo com sucesso" e não ter salvo nada. Só a releitura pega esse tipo de defeito.
- **Removemos das evidências** senhas, cookies, tokens e dados pessoais (CPF, e-mail, telefone de pessoas reais) antes de anexar.

**Ordem dos testes:** quando há vários erros possíveis no mesmo fluxo, olhamos no código **qual verificação o sistema faz primeiro**. Se testarmos na ordem errada, uma verificação anterior "esconde" a que queremos testar e o resultado parece um defeito que não existe.

---

## Passo 8: Analisar o que falhou (antes de chamar de bug)

Nem toda falha é um bug do card. Antes de abrir um bug, fazemos estas checagens:

1. **Caso de controle:** repetimos o mesmo caminho com algo que já funcionava antes. Se o controle também falha, o problema é do ambiente (configuração de staging), não do card. Nesse caso não abrimos bug: avisamos o desenvolvedor do que precisa ser configurado.
2. **Já existia antes?** Comparamos o código de produção com o código novo. Se o defeito já existia, ele é registrado, mas não é culpa da entrega atual.
3. **Aconteceu uma vez só?** Um caso isolado vira **observação**. Só vira bug quando se repete em amostras independentes.
4. **Achamos lendo o código?** Isso é um **risco**, não um bug, até ser reproduzido de verdade com um teste.
5. **Falta de dados não é reprovação:** se o cenário não rodou porque staging não tinha um dado no formato certo, o resultado é **"sem massa"**, e apresentamos as alternativas (aprovar com ressalva, criar o dado, ou declarar não testável em staging).

**Por quê:** um bug falso custa tempo do desenvolvedor e tira a credibilidade do QA. Um bug bem comprovado é corrigido rápido.

**Quando é bug mesmo:**
- Abrimos um card do tipo **Bug**, no mesmo projeto, ligado ao card original com o vínculo **"Bloqueia"**.
- A descrição segue o padrão: **Contexto, Passos para reproduzir, Resultado atual, Resultado esperado** e as evidências.
- A prioridade vem com uma justificativa de uma linha (ex.: "falha silenciosa que duplica envios").
- O card original vai para **Impedido** até a correção.
- Se é um ajuste pequeno que o desenvolvedor pode fazer no próprio card, o QA pode optar por registrar no próprio card em vez de abrir um bug novo.

---

## Passo 9: Publicar no Jira

**Regra de ouro:** tudo que vai para o Jira (comentário, bug, subtarefa, horas) é mostrado **primeiro como rascunho** e só é publicado depois de aprovado.

**Onde fica cada coisa:**

| Lugar | O que vai lá |
|---|---|
| **Subtarefa "Cenários de Teste"** | A tabela de execução, todos os cenários com o resultado de cada um, as evidências (JSONs, prints) e a coleção do Hoppscotch. É o "dossiê" completo. |
| **Comentário na subtarefa** | O documento de evidências no modelo da TDR-18: para cada cenário, o título com ✅ ou ❌, o Gherkin, o que foi obtido e a evidência logo abaixo. |
| **Card principal** | Só um comentário curto (até 10 linhas): resultado geral, o que passou, o que falhou (com o número do bug) e uma linha "Evidências: <subtarefa>". |

**Por quê:**
- Comentários longos no card principal não são lidos. Quem quer só o veredito encontra em 10 linhas, e quem quer o detalhe sabe onde procurar.
- Cada cenário com a sua própria evidência logo abaixo permite conferir qualquer resultado isolado.

**Regras de escrita:**
- **Sem perguntas nos comentários do Jira.** Comentários trazem fatos e resultados. Dúvidas vão para o desenvolvedor por fora (mensagem direta).
- O resultado de cada cenário entra numa linha **"Resultado:"** abaixo do Gherkin, sem reescrever o cenário. Mudar o cenário depois do teste seria mudar o que foi prometido.
- Status geral sempre com cor: 🟢 APROVADO, 🟢 APROVADO COM RESSALVA, 🔴 REPROVADO.

---

## Passo 10: Lançar as horas

**O que fazemos:** registramos o tempo gasto como *worklog* **no card principal**, com uma linha descrevendo a atividade. Antes, conferimos o que já foi lançado para não duplicar.

**Por quê:** é como o time acompanha o esforço de QA por card. Lançar também na subtarefa contaria as mesmas horas duas vezes.

---

## Passo 11: Mover o card

**Quem move:** o próprio QA, manualmente. Os scripts de publicação não movem cards.

**Para onde:**
- **Passou:** status de concluído do projeto (ex.: **Feito**, ou **Concluído** no CRM). **Nunca "Aprovado"**: "Aprovado" libera para produção e essa decisão não é do QA.
- **Falhou:** **Impedido**, com o bug vinculado.
- **Aprovado com ressalva:** quando um defeito não impede o objetivo do card e o responsável aceita seguir, os cenários afetados ficam "Aprovado com ressalva", apontando o card de melhoria, e o card segue para concluído.

---

## Passo 12: Retestar a correção (quando houve bug)

Quando o desenvolvedor avisa "corrigido, está em staging":

1. **Achamos a correção** (o PR, muitas vezes citado só nos comentários do bug).
2. **Confirmamos que ela está em staging** (mesma lógica do passo 3).
3. **Rodamos de novo** o cenário que falhou, com dados novos, **e** os cenários próximos que a correção pode ter afetado. Uma correção pode consertar uma coisa e quebrar outra ao lado.
4. **Publicamos o reteste** no mesmo padrão: o resultado original (❌) continua registrado, e acrescentamos uma linha "Reteste: ✅ <data>".
5. O bug e o card original seguem para concluído, movidos pelo QA.

**Por quê manter o ❌ original:** o histórico mostra que o QA encontrou o defeito e que ele foi corrigido. Apagar a falha esconderia esse trabalho.

---

# Parte 2: Como testamos APIs

A Parte 1 mostrou o caminho do card. Esta parte abre o Passo 7 e explica o trabalho técnico do meio: **como descobrimos quais rotas testar, como conversamos com elas e o que conferimos em cada resposta.**

## O que é testar uma API, em uma imagem

Pense num restaurante:

- A **tela** do sistema é o salão, com cardápio bonito e garçom.
- A **API** é o balcão da cozinha. Os pedidos chegam por escrito, num formato exato, e a cozinha responde com o prato ou com um recado ("acabou", "pedido ilegível", "você não pode pedir isso").

Testar pela API é ir direto ao balcão. Isso tem duas vantagens:
1. **Testamos a regra de verdade.** A tela pode esconder um botão, mas se o balcão aceita o pedido mesmo assim, qualquer pessoa com um pouco de conhecimento consegue burlar a regra. Quem garante a regra é o backend.
2. **É repetível e rápido.** Uma chamada salva pode ser refeita mil vezes, sempre igual, sem depender de cliques.

## Anatomia de uma rota

Toda rota tem duas partes: **o que se quer fazer** (o método) e **onde** (o caminho).

```
GET    /crm/v1/contacts        → listar contatos
GET    /crm/v1/contacts/123    → ler o contato 123
POST   /crm/v1/contacts        → criar um contato
PUT    /crm/v1/contacts/123    → alterar o contato 123
DELETE /crm/v1/contacts/123    → apagar o contato 123
```

| Método | Em palavras simples | Mexe em dados? |
|---|---|---|
| `GET` | Ler, consultar | Não |
| `POST` | Criar algo novo | Sim |
| `PUT` / `PATCH` | Alterar algo que existe | Sim |
| `DELETE` | Apagar | Sim |

O começo do caminho indica o **módulo** do sistema: `/crm/` (contatos, funis, segmentos), `/ccs/` (conversas e mensagens), `/iam/` (usuários, permissões, login), e assim por diante.

Quando a chamada cria ou altera algo, ela leva um **corpo**: os dados do pedido, num formato chamado JSON. Ex.: `{"name": "Contato de teste", "email": "teste@exemplo.com"}`.

## Passo A: Encontrar as rotas que o card afeta

Um card raramente diz "teste a rota X". Ele diz "o vendedor não pode ver contatos de outro vendedor". Nosso trabalho é descobrir **quais rotas** fazem isso acontecer. Procuramos em várias fontes, nesta ordem:

| Fonte | O que ela nos dá | Cuidado |
|---|---|---|
| **1. O card e os comentários do dev** | Muitas vezes o dev escreve um "Como testar" ou anexa uma coleção do Postman com as chamadas que usou. | É o ponto de partida, mas o dev costuma testar só o caminho feliz. Usamos as rotas dele, não os esperados dele. |
| **2. O PR (alterações de código)** | A lista de arquivos alterados mostra exatamente o que mudou. Olhamos principalmente três tipos de arquivo (explicados abaixo). | O PR do card não é a última palavra: outro PR depois pode ter mudado a mesma regra. Por isso conferimos o código atual (`develop`). |
| **3. A documentação da API (`/docs`)** | O "cardápio oficial": cada rota, o que ela aceita e o que ela responde. | Às vezes a documentação está desatualizada em relação ao código. Quando divergem, isso vira uma pergunta ou um achado. |
| **4. As coleções do Hoppscotch do time** | Chamadas prontas, separadas por módulo (IAM, CRM, CCS, IA, Chatbot). | Estão desatualizadas e apontam para produção. Nunca rodamos como estão: copiamos e apontamos para staging. |
| **5. A própria tela** | Usamos a tela com o "Inspecionar" do navegador aberto (aba Rede) e vemos quais rotas ela chama e com quais dados. | É o jeito mais fiel de saber o formato exato que o front envia. |
| **6. Uma busca no código** | Quando precisamos saber "quem mais grava esse campo?", buscamos em uma cópia local do código do backend. | Serve para achar **outros caminhos** que fazem a mesma coisa e que o card esqueceu. |

### Os três arquivos que mais olhamos no código

Não é preciso saber programar para entender o papel de cada um:

| Arquivo | Analogia | O que tiramos dele |
|---|---|---|
| **Arquivo de rotas** (`routes/`) | O cardápio | Quais endereços existem e quem pode chamar cada um. |
| **Regras de validação** (FormRequest) | A lista do que a cozinha aceita no pedido | Campos obrigatórios, tamanhos máximos, formatos aceitos e **quem tem permissão** de fazer o pedido. Daqui saem os cenários negativos. |
| **Formato da resposta** (Resource) | Como o prato é montado | Quais campos voltam na resposta. Serve para conferir se um campo novo apareceu ou se um campo removido sumiu de verdade. |

### "Todos os caminhos", não só o do card

Uma regra como "nunca pode ficar sem nenhum administrador" pode ser quebrada por vários caminhos: mudar o cargo, remover da equipe, bloquear o usuário, apagar o usuário. O dev costuma proteger só o caminho citado no card. Por isso **listamos todas as rotas que conseguem quebrar a regra** e cada uma ganha um cenário. É aqui que o QA mais encontra defeitos.

### Na prática: o roteiro que seguimos para achar as rotas

A tabela acima diz **onde** procuramos. Este é o **passo a passo** que fazemos em todo card:

1. **Achar o PR do card.** No GitHub, buscamos o PR pela chave do card (ex.: `CRM-150`). Os PRs dos devs costumam ter a chave no nome da branch (`feature/CRM-150`) ou no título. Se a busca não acha, lemos os comentários do card (o dev quase sempre cola o link) e buscamos por palavras do título.
2. **Conferir para onde o PR foi.** Staging roda o código do ramo `develop`. Se o PR foi para outro ramo, a entrega **ainda não está em staging**, por mais que o PR apareça como "concluído".
3. **Ler a lista de arquivos alterados** e separar os que interessam:
   - mexeu num **arquivo de rotas** → nasceu, mudou ou sumiu um endereço. Anotamos o método e o caminho;
   - mexeu numa **regra de validação** → a rota correspondente ganhou ou perdeu regras. Cada regra nova vira um cenário negativo;
   - mexeu num **formato de resposta** → a rota que devolve esse dado muda o que mostra. Vira cenário de contrato.
4. **Ligar cada arquivo à sua rota.** Uma regra de validação não diz o endereço sozinha. Abrimos o arquivo de rotas do módulo e procuramos qual endereço usa aquela regra. Assim chegamos a frases como "a regra nova vale para `POST /crm/v1/contacts` e `PUT /crm/v1/contacts/{id}`".
5. **Conferir o código de hoje, não o do PR.** Olhamos se algum PR **posterior** mexeu nos mesmos arquivos. Se mexeu, testamos o comportamento atual, e a mudança vira uma pergunta para o dev.
6. **Procurar os outros caminhos.** Buscamos no código quem mais faz a mesma ação (ex.: quem mais apaga contato, quem mais muda o cargo de um usuário). Cada caminho achado entra na lista.
7. **Confirmar pela tela.** Abrimos a tela da funcionalidade com o "Inspecionar" do navegador na aba **Rede** e fazemos a ação. Aparece a rota exata que o botão chama e o corpo exato que ele envia. Isso confirma o que lemos no código e dá o formato certo do pedido.
8. **Comparar com a documentação (`/docs`).** Se a rota não está documentada, ou está documentada diferente do código, anotamos como observação ou pergunta.
9. **Fechar a lista.** O resultado é uma tabela simples: **critério do card → rotas que o afetam → cenários**. Nenhum critério pode ficar sem rota, e nenhuma rota alterada pode ficar sem cenário.

> **Por que não usar só a coleção do dev?** Ela mostra as rotas que **ele** lembrou de testar. O PR e a busca no código mostram as rotas que **o código** realmente afeta. A diferença entre as duas listas é exatamente onde os defeitos costumam estar.

## Passo B: Entrar no sistema (autenticação)

A API só responde a quem está logado. Em staging isso funciona assim:

1. **O login tem duas etapas:** senha e um código enviado por e-mail. Por isso **quem faz o login é sempre a pessoa do QA**, numa janela de navegador separada só para os testes.
2. Depois do login, o navegador guarda um **"crachá" temporário** (o cookie de sessão). Copiamos esse crachá direto do navegador para um arquivo protegido, sem exibi-lo na tela, e os testes passam a usá-lo.
3. **Toda gravação exige uma segunda chave** (o token CSRF), que pedimos ao sistema antes de cada escrita. É uma proteção contra sites maliciosos fazendo pedidos em nome do usuário. Os scripts cuidam disso sozinhos.

**Regras de segurança:**
- **Senhas nunca são coladas em conversa ou em arquivo de teste.** A pessoa loga sozinha e nós usamos só o crachá.
- Um novo login do mesmo usuário em outro lugar **invalida o crachá anterior**. Se os testes começam a receber "não autenticado" do nada, o primeiro suspeito é esse.
- **Um usuário por janela.** Para testar "administrador vs. vendedor", abrimos duas janelas (com perfis separados do navegador), uma para cada usuário, e identificamos cada uma com uma faixa colorida para não haver confusão na hora de logar.
- Para testar como **outra empresa**, usamos a função "Entrar como cliente" do backoffice, que gera um crachá especial daquela empresa.

### Cookie de sessão x token no Postman: qual a diferença?

É comum o dev entregar uma coleção do Postman que usa um **token** (o famoso "Bearer token"), e é natural perguntar: "por que o QA não usa essa coleção direto?". A resposta é que são **duas formas diferentes de provar quem você é**, e staging só aceita uma delas nas rotas que testamos.

**A analogia:**
- **Token** é como uma **pulseira de evento**: você recebe uma vez, mostra em cada pedido e pronto. Funciona em qualquer lugar onde você estiver.
- **Cookie de sessão** é como o **crachá de visitante de um prédio**: emitido na portaria depois de identificação (senha e código do e-mail), vale só para aquela visita, e para entrar em áreas restritas (gravar dados) você ainda precisa mostrar uma segunda senha que a portaria te dá na hora (o CSRF).

| | Token (Postman do dev) | Cookie de sessão (como o QA testa) |
|---|---|---|
| **Como se obtém** | Gerado uma vez por uma chamada de login ou pelo ambiente do dev | Login normal na tela: senha + código enviado por e-mail |
| **Como é enviado** | No cabeçalho `Authorization: Bearer <token>` | No cabeçalho `Cookie: __Host-atendas_session=<valor>` |
| **Gravações (criar, alterar, apagar)** | Basta o token | Precisa **também** da chave CSRF: pedimos ao sistema antes de cada gravação e mandamos em dois lugares (cookie e cabeçalho), que precisam ser iguais. Sem ela: erro **419** |
| **Quanto dura** | Até expirar ou ser revogado | Até expirar **ou até o mesmo usuário logar de novo em outro lugar**, que derruba o crachá anterior |
| **Funciona em staging?** | **Não** nas rotas da plataforma: um token copiado do navegador ou do ambiente do dev recebe **401** | **Sim**, é o mesmo jeito que a tela usa |
| **Representa o usuário real?** | Nem sempre (pode ser um token de integração, com outros poderes) | Sim: é exatamente o que um usuário logado faz na tela |

**Por que isso importa para o teste:**
1. **Testamos pelo mesmo caminho do usuário.** A tela usa cookie. Se testássemos por outro caminho, poderíamos aprovar algo que se comporta diferente para quem usa o sistema de verdade.
2. **A coleção do dev costuma apontar para o computador dele** (`localhost`) e usar um token que só existe lá. Em staging ela só devolve "não autenticado".
3. **Cuidado com atalhos:** algumas coleções de dev chamam um serviço interno **direto**, pulando a API principal. Por esse atalho, regras de validação da API principal não rodam, e um teste pode passar no atalho e falhar pela tela (ou o contrário). Quando isso acontece, rodamos dos dois jeitos e mostramos lado a lado.

**O comportamento do sistema não muda.** Usar cookie ou token não altera as regras de negócio: o backend é o mesmo. O que muda é só **a forma de entrar**. Por isso, quando nos pedem "valide com a coleção do dev", rodamos **a coleção dele, com as mesmas chamadas e os mesmos corpos**, trocando apenas:

| O que trocamos | De | Para |
|---|---|---|
| Endereço base | `localhost` (o computador do dev) | `https://api.staging.atendas.com.br` |
| Autenticação | `Bearer <token>` | Cookie de sessão do QA |
| Gravações | nada | Um passo automático antes de cada gravação que busca a chave CSRF e a coloca no pedido |
| Ids e dados fixos | Ids que só existem na máquina do dev | Ids dos registros de teste em staging |

As conferências do dev são mantidas, e acrescentamos as nossas a partir dos critérios do card.

**Se alguém quiser rodar no próprio Postman ou Hoppscotch:**
- Cole o cookie no campo **"Current value"** (valor local) da variável, **nunca** em "Initial value", que é sincronizado na nuvem da ferramenta e ficaria visível para outras pessoas.
- O cookie fica no domínio **`api.staging.atendas.com.br`** (e não no `app.`). No navegador: Inspecionar → Application → Cookies → `__Host-atendas_session`.
- No **Hoppscotch pela web**, o navegador bloqueia o envio manual de cookie. É preciso ligar o **Interceptor** (modo Agent ou Extensão) ou usar o app de desktop, senão toda chamada volta 401 ou 419.
- Trate o cookie como uma senha: quem tem ele age como você até ele expirar.

## Passo C: Montar a chamada

Para cada cenário montamos a chamada com:
- o **método e o caminho** (do Passo A);
- o **corpo**, no **mesmo formato que a tela envia** (conferido no código do front ou na aba Rede). Um corpo diferente do da tela pode disparar um erro que o usuário real nunca veria, e isso gera um bug falso;
- os **dados de teste** (ids dos registros descartáveis do Passo 5).

Cada chamada recebe o nome do cenário que ela prova (`CT-03 · Vendedor tenta apagar contato`), para que fique fácil achar a prova depois.

## Passo D: Rodar, sempre do mais seguro para o mais arriscado

1. **Primeira rodada: só leitura** (`GET`). Confirma que o login funciona, que os dados de teste existem e que as conferências estão certas, **sem mexer em nada**.
2. **Teste de "a entrega chegou?"**: uma chamada inofensiva cujo resultado só muda se o código novo estiver em staging (Passo 3 da Parte 1). Se o código antigo responder, paramos ali: não é reprovação, é só "ainda não publicado".
3. **Depois, as gravações, nesta ordem:**
   - **negativos primeiro** (o que deve ser recusado), seguidos de uma releitura que prova que **nada mudou**;
   - **dados antigos** (registros que já existiam antes da entrega), antes que um teste positivo os altere;
   - **positivos** (o que deve funcionar), seguidos de releitura que prova que **gravou exatamente o que foi enviado**;
   - **limpeza** dos registros descartáveis e restauração de qualquer configuração alterada.

Um truque que usamos nos negativos: mandamos o dado proibido **junto com dados válidos** na mesma chamada. Se depois da recusa nada mudou, provamos que o sistema recusou o pedido inteiro, e não que só ignorou o campo ruim e salvou o resto.

## Passo E: O que conferimos em cada resposta

### 1. O código de status (o "recado" da cozinha)

| Código | Significado | Quando esperamos |
|---|---|---|
| **200 / 201** | Deu certo | Cenários positivos |
| **401** | Não está logado | Crachá ausente ou vencido |
| **403** | Está logado, mas não tem permissão | Cenários de permissão |
| **404** | Não encontrado | Registro inexistente ou de outra empresa |
| **419** | Faltou a chave de segurança (CSRF) | Problema de montagem do teste, não do card |
| **422** | Pedido inválido (campo faltando, formato errado, regra violada) | Cenários de validação |
| **500** | Erro interno do sistema | Nunca deveria acontecer: quase sempre é bug (ou o ambiente fora do ar) |

### 2. O código de erro do sistema

Além do status, o sistema da Atendas devolve um código próprio, como `ATD-IAM-0011` ("limite de usuários atingido"). Conferimos o código exato, porque dois erros diferentes podem ter o mesmo status 422 e só o código diz qual regra barrou o pedido.

### 3. O conteúdo da resposta

- Os campos esperados estão lá, com os valores certos?
- O campo que deveria ter sido removido sumiu **em todos os níveis** da resposta?
- A resposta bate com o que a documentação (`/docs`) promete?

### 4. O que ficou gravado (a releitura)

Depois de toda gravação, lemos o registro de novo. **O sistema dizer "salvo" não prova que salvou.** Esse tipo de defeito (responde sucesso e não grava, ou grava diferente) só aparece na releitura.

## Tipos de teste de API que mais fazemos

| Tipo | Pergunta que responde | Exemplo |
|---|---|---|
| **Validação** | O sistema recusa o que é inválido? | Nome vazio, texto acima do limite, e-mail mal formado. |
| **Permissão** | Quem não pode, realmente não consegue? | Usuário sem permissão tenta apagar e recebe 403, e o registro continua lá. |
| **Isolamento entre empresas** | Uma empresa consegue ver dados de outra? | Pedimos o registro de outra empresa de três jeitos diferentes e comparamos as respostas. |
| **Contrato** | A resposta tem o formato prometido? | Campos e tipos iguais aos da documentação. |
| **Dados antigos** | O que já existia antes da entrega continua funcionando? | Um registro criado antes do deploy aparece certo sem precisar ser salvo de novo. |
| **Limites e concorrência** | O sistema aguenta pedidos simultâneos ou em volume? | 8 pedidos iguais ao mesmo tempo devem criar só 1 registro. |
| **Regressão** | A entrega quebrou algo que funcionava? | Rodamos de novo os caminhos vizinhos ao código alterado. |

## As ferramentas e quando usamos cada uma

| Ferramenta | Para quê | Quando |
|---|---|---|
| **Hoppscotch** | Coleção de chamadas do card (uma pasta com a chave do card, ex.: `CRM-150`), com ambiente apontado para staging. Roda pela linha de comando e gera um relatório de aprovado/reprovado por chamada. | Padrão para cards de API. A coleção é anexada no Jira para qualquer pessoa repetir o teste. |
| **Scripts (Python)** | Testes que a coleção não consegue fazer sozinha: dois usuários ao mesmo tempo, pedidos simultâneos, preparação de dados mais complexa. Gravam um arquivo de prova por cenário. | Cards com várias sessões, concorrência ou muitos passos. O Jira diz que o teste foi por script e por quê. |
| **Postman / Newman** | Rodar a coleção que o dev entregou, adaptada para staging. | Quando a orientação é "valide com a coleção do dev". |
| **Banco de dados de staging (só leitura)** | Provar algo que a API não mostra (um campo interno, um registro de auditoria). O QA roda a consulta no console do Google Cloud e o print vira evidência. | Cenários cuja prova só existe no banco. |
| **Logs de staging** | Provar que o sistema registrou um evento ou entender um erro 500. | Cenários de log e investigação de falhas. |

## Um exemplo completo, do card à prova (ilustrativo)

> **Card fictício:** "O vendedor não pode apagar contatos. Só o gestor pode."

1. **Encontrar a rota:** o PR alterou a regra de validação de `DELETE /crm/v1/contacts/{id}`. A tela confirma: o botão "Excluir" chama essa rota.
2. **Outros caminhos:** a busca no código mostra que contatos também podem ser apagados em lote por outra rota. Ela ganha um cenário próprio.
3. **Entrar:** duas janelas, uma com o gestor (faixa vermelha) e outra com um vendedor de teste (faixa azul).
4. **Dados:** o gestor cria um contato descartável "QA CRM-999 (apagar)".
5. **Teste de "a entrega chegou?":** o vendedor tenta apagar com um id inválido. O código novo responde 403 (permissão é conferida primeiro); o antigo responderia outro erro. Respondeu 403: a entrega está em staging.
6. **Negativo:** o vendedor tenta apagar o contato descartável → **403**, código de erro de permissão. Releitura pelo gestor → contato **continua existindo**. ✅
7. **Negativo (outro caminho):** o vendedor tenta a exclusão em lote → recebeu 200 e o contato sumiu. ❌ Antes de chamar de bug, repetimos com outro contato e conferimos no código: a rota em lote não tem a proteção. Vira bug, com as duas provas.
8. **Positivo:** o gestor apaga um segundo contato descartável → **200**. Releitura → **404** (não existe mais). ✅
9. **Limpeza:** confirmamos que não sobrou nenhum registro de teste.
10. **Provas:** cada passo virou um arquivo `CT-xx_*.json`, sem cookies nem dados pessoais, anexado na subtarefa de cenários.

---

## Princípios que valem para todos os passos

- **O card manda.** Testamos o que foi pedido, não o que foi entregue.
- **Só staging.** Produção nunca é alvo de teste.
- **Toda afirmação tem prova.** Sem evidência, não há resultado.
- **Rascunho antes de publicar.** Nada vai para o Jira sem aprovação.
- **Dúvida não é decisão.** Quando card e entrega divergem, perguntamos, não escolhemos.
- **Dados de outras pessoas são intocáveis.** Usamos dados descartáveis e restauramos o que mudamos.
- **Dados sensíveis ficam de fora.** Senhas, tokens e dados pessoais nunca entram nas evidências.
