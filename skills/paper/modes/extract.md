---
name: extract
description: "Resumo estruturado de um PDF do acervo, com página e trecho de cada afirmação central."
allowed-tools: Read Glob Grep Bash(prumo paper extract-prep *) Bash(prumo paper extract *) Bash(prumo paper sync-pdfs *) Bash(cat *) Agent
prumo:
  phrases:
    - "resuma o paper X"
    - "extraia os principais pontos do paper"
    - "processa todos os papers novos"
  legacy: [paper-extract, paper-extract-all]
  disclosure_task: "structured extraction of key information from source documents"
---

# extract: do PDF ao resumo com locators

**Pronto quando** cada paper pedido tem `docs/references/papers/<citekey>/_extract.md` com todas as
seções do template do projeto (`.claude/paper_extraction.md`), ou um motivo de erro relatado.

## Um paper

1. `prumo paper extract-prep <citekey> --json` confere os pré-requisitos e devolve `language`,
   `template_path` e `pdf_path`. Se falhar, a mensagem diz o que rodar.
2. Despache o agent `reader` (`par:reader`; arquivo `agents/reader.md`) com `citekey`, `pdf_path`,
   `template_path`, `language`, `pj_path` (raiz absoluta), `model` (o desta sessão) e `date` (hoje,
   AAAA-MM-DD). Ele grava com `prumo paper extract` e devolve só
   `{"citekey", "status", "error"?}`.
3. Mostre o extract gravado, ou o erro.

## Vários papers

São elegíveis as notas `docs/references/papers/*/_meta.md` com PDF em `docs/references/pdfs/` e
`extracted_at: null`. Se o pedido for refazer os desatualizados (`--stale-only`), são as notas cujo
`extracted_template_hash` difere dos 12 primeiros caracteres do sha256 do template atual.

Os tetos vêm de `[paper_extract.batch]` em `.claude/pj_config.toml`: `default_limit` papers por
pedido (padrão 20) e `subagents_per_wave` readers em paralelo (padrão 8). Se houver mais elegíveis que
o limite, diga quantos ficaram de fora.

Rode `extract-prep` e um `reader` por paper. Um erro não interrompe os outros. No fim, entregue uma
tabela com citekey, status e erro, e a contagem dos pulados por falta de PDF.

**Limites**
- Extrair de novo substitui o `_extract.md` inteiro. As seções escritas pelo pesquisador ficam no
  `_meta.md`, e este modo não mexe nelas.
- Não baixe PDF: ele vem do Zotero, por `prumo paper sync-pdfs`.
