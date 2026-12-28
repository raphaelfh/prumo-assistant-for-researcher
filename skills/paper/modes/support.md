---
name: support
description: "Diz se cada citação de uma página sustenta a frase que a cita, lendo o PDF. Só sinaliza."
allowed-tools: Read Glob Grep Bash(prumo paper verify-refs *) Bash(prumo validate *) Agent
prumo:
  phrases:
    - "as referências batem com o que eu afirmo?"
    - "checa se as citações sustentam as frases"
  legacy: [citation-support]
---

# support: a citação sustenta a frase?

**Pronto quando** cada par frase e citação tem um veredito com página e trecho do PDF, ou o motivo de
não ter. Nada no texto, no `.bib` ou nas notas foi alterado.

1. `prumo paper verify-refs <pj> --page <página.md> --json` vem primeiro. Referência retratada ou DOI
   inexistente abre o relatório.
2. Para cada frase com `[@citekey]`, monte `{sentence, citekey, pdf_path, locators, retracted}`:
   - `pdf_path`: caminho absoluto de `docs/references/pdfs/<citekey>.pdf`, ou `null`;
   - `locators`: a linha `**Onde:**` do `_extract.md`, se houver. Só orienta onde procurar;
   - `retracted`: `true` para a citekey retratada no passo 1.
3. Despache o agent `verifier` (`par:verifier`; arquivo `agents/verifier.md`) com `page` e `pairs`.
   Ele devolve `SupportReport/v1`: `fully`, `partially`, `unsubstantiated` ou `no-source`.
4. Valide com `prumo validate SupportReport/v1 --json` (JSON por stdin). Se for recusado, devolva o
   erro ao verifier uma vez; na segunda recusa, mostre o erro, sem completar veredito por conta própria.
5. Entregue uma tabela com frase, citekey, veredito, página, trecho e justificativa, e a lista do que
   o autor pode fazer.

**Limites**
- Sem PDF lido, o veredito é `no-source`.
- Referência retratada nunca é `fully`.
