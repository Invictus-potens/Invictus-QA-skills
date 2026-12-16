---
name: qa-card-backend
description: Use ao testar um card de backend do Jira (feature ou bug) do início ao fim. Fluxo, regras e publicação do QA.
---

# QA de card de backend (fluxo completo)

Roteiro para levar um card de backend de **Para QA** até o veredito publicado no Jira. As outras skills deste repositório cuidam das partes técnicas: `qa-api-staging` (rotas, login, chamadas) e `qa-jira` (ler e escrever no Jira).

Responda ao usuário em português.

## Regras que valem sempre

1. **Só staging.** Produção nunca é alvo de teste, nem para "só conferir".
2. **Rascunho antes de qualquer escrita no Jira.** Comentário, bug, subtarefa, horas e transição: mostre o texto pronto, espere o ok, e só então publique.
3. **Plano antes de gravar em staging.** Leituras (GET) para descobrir ids e estado são livres. Qualquer chamada que cria, altera ou apaga precisa do ok do usuário.
4. **Nunca use senha colada no chat**, nem de usuário descartável. O usuário faz o login e você usa só o cookie de sessão (veja `qa-api-staging`).
5. **O card manda.** Os cenários saem dos critérios de aceite (AC), não do que o dev diz que fez.
6. **Nunca mude um resultado esperado para o teste passar.** Divergência entre card e entrega vira pergunta ao dev com as duas opções.
7. **Toda afirmação tem prova.** Cada cenário tem sua própria evidência (JSON da resposta, print ou vídeo), sem cookies, tokens ou dados pessoais.
8. **Não mova o card sozinho.** O QA move o card. Transicione só quando o usuário pedir explicitamente. QA aprovado vai para o status de concluído do projeto (ex.: Feito, Concluído), **nunca "Aprovado"**, que é a liberação para produção.
9. **Sem perguntas nos comentários do Jira.** Comentários trazem fatos. Dúvidas para o dev vão ao usuário como mensagem pronta para ele enviar.
10. **Perguntas ao usuário em linguagem simples:** diga em passos curtos o que a escolha envolve e por quê, depois faça uma pergunta só. Repita o texto completo de um rascunho pendente em vez de apontar para "a mensagem anterior".

## Pasta de trabalho do card

Crie uma pasta por card (ex.: `crm-123/`) com:

```
crm-123/
  card.txt                 # dump do card (qa-jira), para comparar quando voltar ao card
  cenarios-CRM-123.md      # cenários + tabela de execução + resultados (templates/cenarios.md)
  rascunhos-jira.md        # tudo que vai para o Jira, antes de ir
  evidencias/              # um arquivo por cenário: CT-01_<tema>.json, CT-02_<tema>.png ...
```

Antes de criar ou rodar qualquer script na pasta, **liste o que já existe**: uma tentativa anterior pode já ter gravado dados em staging ou publicado no Jira.

## O fluxo

### 1. Ler o card
- Leia card, subtarefas, links, anexos e **todos** os comentários (`qa-jira`). Leia também os cards ligados (o par front/back, os bloqueados): eles costumam trazer regras e pendências.
- Procure uma subtarefa de cenários já existente ("Cenários de Teste", "Cenários de testes", qualquer variação). Se existir, **use-a**: mantenha o texto e a numeração do autor e acrescente os seus cenários como extras.
- Leia o campo de Tester: se for outra pessoa, avise antes de começar.

### 2. Listar o que o card promete
- Numere os critérios: AC-01, AC-02...
- Regras que aparecem só em comentários ou no PR viram RB-01, RB-02... (escreva o título por extenso: "Regras de negócio (RB), da descrição e dos PRs").
- Cada ambiguidade vira uma pergunta para o dev. Não adivinhe.

### 3. Ler a entrega
- PRs do card, para onde foram, PRs posteriores no mesmo código e prova de que a entrega está em staging: `references/prs-e-deploy.md`.
- Rotas afetadas pelo card: `qa-api-staging`, seção "Encontrar as rotas".
- Compare o PR com os ACs linha a linha. Toda diferença (conjunto de status maior, "ou" virou "e", item "fora do escopo") vira RB, pergunta e cenário com os dois esperados sob `Aguardando resposta:`.

### 4. Escrever os cenários
Formato, rastreabilidade e as heurísticas que mais acham defeitos: `references/cenarios.md`. Modelo: `templates/cenarios.md`.

### 5. Preparar a massa
- Prefira dados que já existem (só leitura) e registros descartáveis com nome claro (`QA CRM-123 (apagar)`).
- Nunca use registro real de outra pessoa para um teste que grava.
- Antes de mudar uma configuração compartilhada, salve o valor original e anote-o para restaurar no final.
- Regra de permissão precisa de um usuário que **realmente não tenha** a permissão. O usuário administrador do QA não prova recusa.

### 6. Pedir o ok e executar
Mostre o plano (o que será criado, alterado, apagado). Com o ok, execute na ordem segura descrita em `qa-api-staging`: leitura, prova de deploy, negativos, dados antigos, positivos, limpeza.

Assim que a execução começar, ponha a **tabela de execução** no topo de `cenarios-<KEY>.md` (`🟡 EM EXECUÇÃO`) e mantenha-a atualizada a cada rodada.

### 7. Analisar falhas antes de chamar de bug
- **Controle:** mande pelo mesmo caminho algo que já funcionava. Se o controle também falha, é configuração de staging, não o card.
- **Já existia?** Compare o código de produção (`main`) com o de staging (`develop`). Defeito pré-existente é registrado, mas não é regressão da entrega.
- **Uma ocorrência só** é observação. Vira bug quando se repete em amostras independentes.
- **Achado lendo código** é risco, não bug, até ser reproduzido com um teste e um controle.
- **Sem dado no formato necessário** é "SEM MASSA", não reprovação. Ofereça as opções: aprovar com ressalva no equivalente mais próximo, criar o estado, ou "não testável em staging" citando o teste automatizado do PR.
- **Falha causada pelo próprio script** (asserção errada) se corrige reavaliando a resposta já salva, sem regravar dados.

### 8. Publicar
Tudo como rascunho em `rascunhos-jira.md` primeiro. Onde vai cada coisa, o modelo de evidência por cenário, o comentário curto e o bug: `references/evidencias-e-publicacao.md`.

### 9. Horas
Pergunte as horas reais e confira o que já foi lançado no card. O lançamento vai **só no card principal**.

### 10. Reteste de bug
Quando o dev disser "corrigido, está em staging":
1. Ache a correção (o link costuma estar só nos comentários do bug) e prove que está em staging.
2. Rode o cenário que falhou com massa nova **e** os caminhos vizinhos que a correção pode ter afetado.
3. Mantenha o `Resultado: ❌` original e acrescente `Reteste: ✅ <data>` embaixo. A falha original é histórico.
4. Publique no mesmo modelo. O bug e o card voltam ao status de concluído, movidos pelo QA.

## Encerramento
- Limpe a massa descartável e confira com uma leitura (apagado = 404). Liste o que não pôde ser apagado.
- Restaure cada configuração compartilhada que foi alterada e releia para confirmar.
- Feche as janelas de navegador de teste e apague as sessões do `.env` que não serão mais usadas.
