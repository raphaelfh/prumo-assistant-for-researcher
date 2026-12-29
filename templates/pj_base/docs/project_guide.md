# pj_<NOME>

## Objetivo
_(1–3 linhas)_

## Hipótese
_(a tese central do estudo)_

## Research Questions
- RQ1:
- RQ2:

## Escopo do wiki
- **Entidades principais** (datasets, ferramentas, instituições):
- **Conceitos centrais** (métodos, abordagens):
- **Decisões já tomadas** (viram ADR em `docs/studies/<slug>/decisions/`):

## Editor (Zettlr)

Setup, uma vez só, no [Zettlr](https://www.zettlr.com) 4.8 ou mais novo (o export do PAR precisa de pandoc 3.8.2 ou mais novo; `prumo doctor` confere):

1. **Workspace:** File → Open Workspace → raiz deste projeto.
2. **Citações:** Settings → Display → "Render citations". Ao digitar `@`, as chaves vêm de `docs/references/_references.bib`, ligado ao Zotero por `prumo paper connect`.
3. **Mudanças do agente:** ligue "Always load remote changes to the current file".
4. **Perfil docx:** rode `prumo write zettlr-profile` e importe `docs/templates/prumo-docx.yaml` em Settings → Assets Manager → defaults files. Se o `prumo doctor` avisar que o perfil está velho, rode o comando de novo; não precisa reimportar.

O docx do perfil serve para leitura. Para coautor e entrega, use `/par:write export`, que passa pelas checagens.

O preview mostra sempre Chicago no texto; o estilo real aparece no export. Com o Zotero fechado, o `.bib` pode estar desatualizado.
