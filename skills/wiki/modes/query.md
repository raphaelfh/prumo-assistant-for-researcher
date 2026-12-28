---
name: query
description: "Resposta a uma pergunta a partir do wiki e do acervo, com citação em cada afirmação."
allowed-tools: Read Glob Grep Bash(qmd *) Bash(prumo wiki *) Bash(prumo paper find *) Bash(cat *)
prumo:
  phrases:
    - "o que a literatura diz sobre X"
    - "compara Y e Z"
    - "quais decisões tomamos sobre W"
  legacy: [wiki-query]
  disclosure_task: "synthesis of answers grounded in the project knowledge base"
---

# query: responder com o que o projeto sabe

**Pronto quando** a pergunta foi respondida em 2 ou 3 linhas, com detalhes em que cada afirmação leva
a `[[página]]` ou `[@citekey]`, ressalvas e lacunas.

## Buscar

- `docs/_index.md` é o catálogo; `prumo paper find "<termos>"` busca no acervo.
- `qmd query "<pergunta>" -c <pasta do projeto>` faz a busca semântica. Sem `-c`, ela traz páginas de
  outros projetos. Zero resultado costuma ser índice velho: `qmd update && qmd embed`.
- Sem `qmd`, use busca textual em `docs/` e avise que a cobertura é menor.

Leia inteiras as páginas que sustentam a resposta, não só o trecho encontrado. Se a pergunta for
ampla demais, peça um recorte uma vez; se a pessoa insistir, declare a interpretação usada.

## Responder

- Comparação vira tabela, com a coorte ou o dataset de cada número.
- O que o wiki não cobre é dito como lacuna, com sugestão de fonte para `/par:wiki ingest`. Conhecimento
  geral do modelo não preenche a lacuna.
- Página de `feedback/` ou `submissions/` não é evidência: só entra atribuída a quem opinou.
- `_extract.md` é resumo automático. Se a resposta depende de um número dele, confira no PDF ou diga
  que não conferiu.

## Guardar

Ofereça uma vez arquivar a resposta como finding. Com um "sim", o comando cria a nota e atualiza
`_index.md` e `_log.md`:

```bash
prumo wiki finding --slug "<slug>" --title "<título>" --date "<AAAA-MM-DD>" \
  --tags '["<tag>"]' --sources '["[[pagina]]", "[@citekey]"]' --generator wiki/query --json <<'MD'
## Pergunta
...

## Resposta consolidada
...

## Evidências
...

## Limitações
...
MD
```

- Slug que já existe é sobrescrito sem aviso: confira antes em `docs/studies/<escopo>/notes/`.
- Com mais de um escopo, acrescente `--path docs/studies/<escopo>`.

Sem arquivar, registre só a pergunta, no fim de `docs/_log.md`:

```bash
cat >> docs/_log.md <<'MD'

## [AAAA-MM-DD] query | <pergunta curta>

- Respondida sem arquivar. <lacuna, se houver>
MD
```

**Limites**
- Este modo não roda análise nem cria página `concept` ou `entity`.
