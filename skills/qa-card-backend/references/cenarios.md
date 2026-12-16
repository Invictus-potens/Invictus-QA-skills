# Cenários de teste

## Formato do time

Sem arquivos `.feature` e sem tags `@`. Cada cenário:

````markdown
**CT-01: Vendedor não consegue apagar contato de outro vendedor**
Cobre: AC-02
Endpoint: DELETE /crm/v1/contacts/{id}
Massa: contato descartável "QA CRM-123 (apagar) 1"

```gherkin
Dado que estou logado como vendedor sem a permissão de gerenciar contatos
Quando tento apagar um contato que pertence a outro vendedor
Então recebo 403 com o código de erro de permissão
E o contato continua existindo quando o gestor o consulta
```
````

- Use dois-pontos depois do número do CT.
- Mantenha a numeração existente e acrescente novos no fim.
- Regra ainda sem resposta do dev: linha `Aguardando resposta:` com os dois esperados ("422 pelo AC ou 200 pelo PR").
- Cenário que você acrescenta ao conjunto de outra pessoa: marque como **(novo)** e diga em uma linha o que ele prova que os dela não provam.

No topo do arquivo, a **tabela de rastreabilidade**:

| AC | Cenários | Camada | Evidência |
|---|---|---|---|
| AC-01 | CT-01, CT-02 | API | CT-01_*.json, CT-02_*.json |
| AC-02 | CT-03 | Tela | CT-03_*.png |

Todo AC tem pelo menos um cenário, ou uma justificativa explícita de por que não é testável.

## Quantos cenários por AC

Pelo menos um **positivo** e os **negativos e de borda** que o AC implica: vazio, nulo, no limite, acima do limite, formato inválido, sem permissão, registro de outra empresa, registro inexistente.

Critérios de tela num card de backend não são "fora de escopo" por padrão. Se a tela está em outro card ainda não entregue, confirme com o usuário, marque a parte visual como fora de escopo apontando o card do front e teste a regra na API (ex.: "aviso de acesso negado" vira 403 com o código de erro).

## Heurísticas que mais encontram defeitos

**Todos os caminhos, não só o do card.** Uma regra ("nunca fica sem administrador", "só um registro por par", "toda alteração gera histórico") pode ser quebrada por vários caminhos: criar, alterar, sincronizar lista, bloquear, apagar, importar, ações do backoffice, tarefas agendadas. Liste todos no código atual e dê a cada um um cenário negativo mais um controle que não deveria ser barrado.

**Ordem das verificações.** Leia no código a ordem em que o sistema verifica as coisas (permissão, validação, limite, duplicidade). Uma verificação anterior esconde a de depois. Ordene os cenários por essa sequência; se um teste bateu na verificação errada, é falha de pré-condição do teste, não do card.

**Limpar um valor (nulo/vazio aceito).** Teste também a **alteração** que apaga um valor existente (PUT com `null` + GET). Muitos handlers tratam `null` como "campo não enviado" e respondem 200 sem mudar nada.

**Recusa que não grava.** Mande o campo proibido junto com alterações válidas na mesma chamada. Depois da recusa, tudo igual prova que o pedido inteiro foi recusado, não só o campo ruim ignorado. Inclua também "ler e reenviar sem mudar nada": uma validação nova às vezes recusa o que o próprio GET devolve.

**Normalização e variantes** (telefone com ou sem o 9, maiúsculas, acentos). Escolha um valor cuja variante seja **outro** registro real e confirme que ele não puxa os dados do outro. Teste nos dois sentidos.

**Remoção de campo.** Todo leitor da entidade ganha um cenário (outras listagens, `/me`, outros módulos). Confira a ausência em qualquer nível da resposta, e que mandar o campo removido em POST e PUT é ignorado.

**Isolamento entre empresas.** Peça o recurso de outra empresa pelo id em variações do contexto de empresa (sem o cabeçalho de empresa, com a sua, com a dela) e compare. Se o front sempre manda o cabeçalho, um vazamento só pela API é real, mas descreva-o como acesso direto à API, não como defeito de tela.

**Permissão.** Uma permissão no catálogo não protege nada sozinha: confira se a rota ou a validação realmente a exige. Confira também a grafia (hífen x sublinhado). Para "só o admin desta equipe pode", monte uma matriz de usuários descartáveis: admin da equipe sem permissão global (pode), membro comum (não pode), admin de outra equipe (não pode), quem tem a permissão global (pode).

**Concorrência e unicidade.** Dispare os pedidos simultâneos com uma barreira (todos saem juntos) e registre o horário de cada um ao milissegundo. Além dos dois pedidos do cenário, rode um extra com cerca de 8 simultâneos: exatamente um sucesso, o resto com o erro de conflito, e um registro só na releitura.

**Dados antigos.** "Registros que já existiam continuam funcionando" exige registros criados **e** alterados antes do deploy. Se o card chega cedo, salve uma leitura de antes do deploy como base.

**Eventos.** Se o comportamento depende de um evento do sistema (ao remover, ao bloquear), confira se cada caminho que faz a ação dispara esse evento. Escritas diretas no banco e exclusões em massa costumam pular eventos.

**Interruptores que valem para a empresa toda.** Rode as validações com o interruptor desligado. Antes de ligar num ambiente compartilhado, meça com uma consulta só de leitura o que ele afetaria e combine qual empresa usar. Guarde o valor original de tudo que mudar e restaure no fim.

**Massa de outra pessoa.** Cenário que grava num registro fixo real: confira de quem é e prefira um descartável com o mesmo formato.

## Comparar com o BDD existente

Depois de escrever a partir dos ACs, compare com a subtarefa de cenários existente e liste: cenários faltando, errados e a mais. Proponha os ajustes como rascunho. Quando o usuário pedir para executar **só** os cenários de outra pessoa, execute exatamente esses, com o texto dela, e registre as checagens extras como observação, não como critério.
