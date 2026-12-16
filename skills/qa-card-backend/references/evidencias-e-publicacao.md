# Evidências e publicação no Jira

## Evidências

- **Uma evidência por cenário**, com o nome do cenário: `CT-01_recusa-sem-permissao.json`, `CT-04_tela-lista.png`. Controles vão junto do cenário que apoiam; criação e limpeza de massa vão em `CT-00_massa-e-limpeza.json`.
- Para testes por API, a evidência é a resposta salva (método, rota, status, corpo) **mais a releitura** que prova o que ficou gravado.
- **Sanitize antes de salvar**, não só antes de publicar: cookies, tokens, senhas, URLs assinadas e dados pessoais (e-mail, telefone, CPF, nomes de pessoas reais). Use `qa-api-staging/scripts/sanitizar.py` e remova pelo nome do campo (`token|password|secret|api_key|credential`), não por uma lista fixa.
- Em listagens, guarde só ids e os campos que o cenário confere: elas carregam dados de outras pessoas.
- **Prints:** confira se não aparecem o painel do DevTools com cookie ou senha, nem telefones e e-mails de outras pessoas. Recorte ou borre antes de anexar e guarde só a cópia tratada.
- Um print mostra a tela, não o que foi gravado. Depois de um cenário de tela que grava, leia o registro pela API e salve essa leitura também.
- Antes de mostrar um relatório, confira cada linha contra a evidência salva. Linhas escritas de memória costumam afirmar mais do que foi provado.

## Tabela de execução (topo do arquivo de cenários e da subtarefa)

| Campo | Valor |
|---|---|
| Ambiente | Staging |
| Data de execução | 15/12/2026 |
| Massa de teste | O que foi usado e o que sobrou (só o que foi verificado) |
| Status geral | 🟡 EM EXECUÇÃO |
| Como rodou | API por script / Hoppscotch / tela / SQL (e por que não há coleção, se for o caso) |

Status geral sempre começa com a bolinha: `🟢 APROVADO`, `🟢 APROVADO COM RESSALVA`, `🔴 REPROVADO: 10 passaram, 1 reprovou`, `🟡 EM EXECUÇÃO`.

Uma limpeza que ainda depende de alguém é escrita como pendente, nunca como feita.

## Onde vai cada coisa

| Lugar | Conteúdo |
|---|---|
| **Subtarefa de cenários** | Descrição: tabela de execução + cenários com `Resultado:` sob cada Gherkin. Anexos: `cenarios-<KEY>.md`, um JSON/print por cenário, coleção do Hoppscotch (cards de API). |
| **Comentário na subtarefa** | O documento de evidências: para cada cenário, ✅/❌ + título em negrito, o Gherkin em bloco de código, o que foi obtido em itálico e a evidência do cenário embutida logo abaixo. Sem limite de linhas. |
| **Card principal** | Só o comentário curto de resultado (até 10 linhas) e as horas. |

Regras:
- **Se a subtarefa de cenários não existe, pergunte antes de criar.** E confira de novo logo antes de criar: alguém pode ter criado enquanto você testava.
- **Subtarefa escrita por outra pessoa:** não reescreva o texto dela. Ponha a tabela de execução no topo, mantenha os blocos dela idênticos, e acrescente uma linha de resultado por cenário dela e os seus cenários extras.
- **Bug aberto pelo QA** é um cenário só: as evidências do reteste vão no próprio bug, sem subtarefa.
- **Resultado sob o Gherkin, sem reescrevê-lo.** Se só deu para provar algo de forma indireta, ou a massa real difere da do Gherkin, explique na linha do obtido.

## Comentário curto no card principal

Modelo em `../templates/comentario-resultado.md`. Regras:
- No máximo 10 linhas. Comentário longo não é lido.
- Contagem coerente: se um cenário não rodou, escreva "N executados, aprovados exceto CT-07 não executado", nunca "todos aprovados".
- Sempre termina com a linha `Evidências: <SUBTAREFA> (...)` dizendo o que foi anexado e onde.
- Nenhuma pergunta. Uma menção (`@Dev`) serve para avisar, não para perguntar.
- Comentário de progresso (card pausado): o que foi confirmado, uma linha por pendência com o responsável, e sem a linha de evidências se elas só vão no encerramento.

## Bug

Modelo em `../templates/bug.md`.
- Tipo Bug, no projeto da feature, ligado com **"Bloqueia"** (o bug bloqueia a feature). A feature vai para Impedido quando o usuário mover.
- Seções: **Contexto** (tela/rota, regra do AC, ambiente, data, massa), **Passos para reproduzir**, **Resultado atual**, **Resultado esperado**, evidências.
- Prioridade com uma linha de justificativa (falha silenciosa? duplica ou perde ações? há quanto tempo está em `develop`/produção?).
- Antes de criar, procure duplicado com uma frase específica do defeito, não com uma palavra genérica.
- Campos obrigatórios variam por projeto (ex.: "Ambiente afetado"): descubra-os pela API (`qa-jira`) em vez de copiar ids de outro projeto.
- Defeito pequeno que o dev pode corrigir no próprio card: pergunte ao usuário se prefere um bug novo ou um registro no próprio card.
- **Antes de abrir bug por divergência de AC**, confirme a interpretação com o dev. O texto do AC às vezes está atrás do desenho.
- Dev reclassificou o defeito como "melhoria": isso não faz o AC passar sozinho. Explique quais ACs continuam quebrados; a decisão de fechar é do usuário, e os cenários afetados viram "Aprovado com ressalva (<melhoria>)".

## Dados pessoais e segredos (checagem final)

Antes de publicar qualquer texto ou anexo, procure: CPF (`\d{3}\.\d{3}\.\d{3}-\d{2}` ou 11 dígitos seguidos), e-mails, telefones, cookies, tokens e `Signature=`. Use valores fictícios (`999.999.999-99`) em exemplos. Um dado pessoal publicado fica no histórico da issue mesmo depois de editado.

## Horas

- Pergunte as horas reais e o que já foi lançado (outra pessoa pode ter lançado parte).
- "N horas no total" = total do card: lance só a diferença. "Mais N" = acrescente N e diga o total resultante.
- Formato com espaço entre unidades: `"1h 30m"`. `"1h30m"` dá erro 400.
- Lançamento só no card principal; não duplique na subtarefa.
