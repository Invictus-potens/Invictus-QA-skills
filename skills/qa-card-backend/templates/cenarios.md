# Cenários de Teste: <KEY> <título do card>

| Campo | Valor |
|---|---|
| Ambiente | Staging |
| Data de execução | a definir |
| Massa de teste | a definir |
| Status geral | 🟡 EM EXECUÇÃO |
| Como rodou | API por script / Hoppscotch / tela |

## Critérios de aceite (AC)

- **AC-01:** <copiado do card>
- **AC-02:** <copiado do card>

## Regras de negócio (RB), da descrição e dos PRs

- **RB-01:** <regra que aparece só em comentário ou PR, com a fonte>

## Rastreabilidade

| AC/RB | Cenários | Camada | Evidência |
|---|---|---|---|
| AC-01 | CT-01, CT-02 | API | CT-01_*.json, CT-02_*.json |
| AC-02 | CT-03 | Tela | CT-03_*.png |

## Cenários

**CT-01: <título>**
Cobre: AC-01
Endpoint: <MÉTODO /rota>
Massa: <registros usados>

```gherkin
Dado que <pré-condição>
Quando <ação>
Então <resultado esperado: status, código de erro, campo>
E <o que a releitura deve mostrar>
```

Resultado: ✅ / ❌ <BUG> / 🟡 aprovado com ressalva
Evidência: CT-01_<tema>.json. Obtido: <o que a resposta e a releitura mostraram>

**CT-02: <título>**
Cobre: AC-01
Aguardando resposta: <pergunta ao dev; esperado "X pelo AC ou Y pelo PR">

```gherkin
Dado que ...
Quando ...
Então ...
```

## Não executados

- CT-xx: <motivo>

## Observações

- <achados que não são bug: ocorrência única, risco lido no código, comportamento pré-existente>
