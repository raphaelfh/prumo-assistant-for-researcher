---
name: study
description: "Sessão de estudo socrática de 15 a 25 minutos, ancorada nas fontes do projeto e registrada em log."
allowed-tools: Read Glob Grep Bash(qmd *) Bash(prumo wiki *) Bash(prumo paper find *) Bash(cat *)
prumo:
  phrases:
    - "me ensina X"
    - "me coloca à prova sobre Y"
    - "preciso fixar Z"
  legacy: [active-learning]
  disclosure_task: "synthesis of study-session findings"
---

# study: estudar com as fontes do projeto

**Pronto quando** o pesquisador passou pelas cinco etapas respondendo com as próprias palavras, cada
correção citou uma fonte e o log foi fechado.

## Preparar

Busque o tópico em `docs/_index.md`, com `prumo paper find "<tópico>"` e, se houver `qmd`, com
`qmd query "<tópico>" -c <pasta do projeto>`. Mostre as 5 a 8 fontes que vai usar e espere o aceite. Se
o acervo não cobrir o tópico, diga isso antes de começar e ofereça `/par:wiki ingest`.

```bash
prumo wiki study-start "<tópico>" --date "<AAAA-MM-DD>" --sources '["[[pagina]]", "[@citekey]"]' --json
```

Guarde o `log_path` devolvido. Repetir o tópico no mesmo dia sobrescreve o log. Com mais de um escopo,
acrescente `--path docs/studies/<escopo>`.

## As cinco etapas

Uma pergunta por vez. Espere a resposta e só então comente: o que está certo, o que faltou e o que
está impreciso, sempre com a fonte. O retorno é qualitativo, sem nota.

1. `recall`: definir o tópico de memória, em 2 ou 3 frases.
2. `anchor`: dizer que fonte sustenta cada parte da definição.
3. `connect`: relacionar com um conceito vizinho do wiki; onde se separam, onde se completam.
4. `apply`: prever o que acontece num cenário concreto. Se houver `.claude/question.toml`, monte o
   cenário com `question` e `elements` do estudo.
5. `reflect`: dizer o que ainda está confuso e o que aprofundar.

Registre cada etapa assim que terminar:

```bash
prumo wiki study-step --log-path "<log_path>" --step recall --json <<'JSON'
{"question": "...", "answer": "...", "feedback": "...", "citations": ["[@citekey]"], "references_missing": []}
JSON
```

Se mais da metade das duas primeiras etapas ficar em `[REF FALTANTE]`, proponha parar e ingerir fontes.

## Fechar

Ofereça uma vez arquivar a síntese como finding, com `prumo wiki finding` e `--generator wiki/study`;
o formato está em [query](query.md), na seção "Guardar". Depois:

```bash
prumo wiki study-finish --log-path "<log_path>" --duration <minutos> --status completed \
  --missing '["<referência que faltou>"]' --finding "<caminho, ou vazio>" --json
```

`--status` é `partial` se a sessão parou no meio e `abandoned` se nem começou de fato. Termine dizendo
onde está o log e o que faltou no acervo. Se sobrar assunto, proponha outra sessão em vez de esticar
esta.
