# pj_<NOME>

_(o estudo em 1 a 3 linhas)_

**Status:** _(rascunho, em execução, pausado ou concluído)_

## Começar

Abra esta pasta no Claude ou no Antigravity, com o PAR instalado, e peça para começar: `/par:start`
no Claude, `/start` no Antigravity. Os comandos abaixo estão na forma do Claude; no Antigravity, tire o
`par:`.

| Quero… | Peça |
|---|---|
| não sei por onde começar | `/par:start` |
| trazer papers do Zotero para o acervo | `/par:paper library` |
| resumir um PDF de forma estruturada | `/par:paper extract` |
| guardar uma fonte (URL, DOI, PDF) no wiki | `/par:wiki ingest <fonte>` |
| perguntar ao meu acervo, com citações | `/par:wiki query "..."` |
| fechar a pergunta do estudo | `/par:protocol question` |
| escrever ou revisar um texto | `/par:write manuscript`, `/par:review critique` |

Para acrescentar uma parte ao projeto (protocolo, código, notebooks, ML), peça "quais módulos posso
ativar?" ou rode `prumo add`.

## Onde fica cada coisa

| Caminho | Conteúdo |
|---|---|
| [`docs/project_guide.md`](docs/project_guide.md) | objetivo, hipótese e setup do editor |
| [`docs/_index.md`](docs/_index.md) e [`docs/_log.md`](docs/_log.md) | catálogo e diário do wiki |
| [`docs/references/`](docs/references/_index.md) | acervo do Zotero: `.bib`, notas e PDFs |
| `docs/studies/<slug>/notes/` | páginas do wiki, com o tipo no campo `type:` do frontmatter |
| `docs/studies/<slug>/writing/` | protocolo, plano de análise e manuscrito |
| `docs/studies/<slug>/decisions/` | decisões do estudo (ADRs) |
| `.claude/` | configuração e regras do projeto |
