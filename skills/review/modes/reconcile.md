---
name: reconcile
description: "Propõe no worklist da revisão as mudanças do Word que o CLI não conseguiu posicionar. Quem aceita é o pesquisador."
allowed-tools: Read Glob Grep Bash(prumo write review events *) Bash(prumo doctor *) mcp__plugin_par_prumo__review_status mcp__plugin_par_prumo__review_events mcp__plugin_par_prumo__review_worklist mcp__plugin_par_prumo__propose_prose_edit
prumo:
  phrases:
    - "reconcilia os eventos ambíguos da revisão"
    - "resolve as marcas sem âncora do docx"
  legacy: [review-reconcile]
---

# reconcile: marcas do Word sem lugar certo

**Pronto quando** cada evento ambíguo virou uma proposta pendente em `reviews/<slug>/review.md` ou foi
devolvido ao pesquisador com o motivo, e ele tem o comando para decidir.

Parte de um ciclo já aberto por `prumo write review ingest <revisado.docx> --page <página.md>`. Sua única
escrita é a tool MCP `propose_prose_edit`. Não edite `review.md`, `events.yaml` nem a página, e não rode
`apply`.

## 1. Ler

`review_events(page)` lista os eventos e `review_worklist(page)` traz o texto com as marcas;
`review_status(page)` dá só as contagens. Sem as tools na sessão, peça uma sessão nova. Até lá, use
`prumo write review events --page <página.md> --json` (ou `--checklist`, com a ação de cada evento), leia
`reviews/<slug>/review.md` e descreva em prosa a proposta que faria: não há comando do CLI para propor.

| `kind` | O que fazer |
|---|---|
| `unanchored-mark`, `ambiguous-anchor`, `non-identity-span` | Propor (passo 2) |
| `citation-touched-prose` | Do pesquisador: rejeitar no Word ou editar a fonte |
| `citation-drop` | Do pesquisador: confirmar no `apply` com `--confirm-citation-drops <occ_id>`, vários separados por vírgula |
| `applied` | Histórico, não é pendência |

## 2. Propor

Entenda a intenção do coautor por `detail`, `mark_excerpt` e `author`. Ache o lugar lendo o contexto no
worklist, não pela posição em relação ao evento anterior. Então chame `propose_prose_edit` com:

- `page`: a página original;
- `anchor_excerpt`: o menor trecho copiado do worklist que ocorre uma única vez;
- `kind` e `position`: `ins` com `before` ou `after`, texto novo em `b`; `del` ou `sub` com `replace`, `a`
  idêntico a `anchor_excerpt` e, em `sub`, o texto novo em `b`;
- `a` e `b`: só o que o coautor mudou;
- `author`: deixe o padrão, `agente`. A proposta é sua, não do coautor.

A tool recusa antes de gravar. Como reagir:

| Recusa | Reação |
|---|---|
| Âncora não encontrada | Releia o worklist e copie o trecho literal |
| Âncora ambígua | Amplie o trecho até ficar único |
| Âncora encosta em citação (`[@key]` ou `@key`) | Escolha outra que não encoste, ou devolva ao pesquisador |
| Payload com citekey ou sintaxe de citação | Tire a citação do payload. Se a intenção era mexer nela, devolva |
| Resultado composto inválido (marcas ou citações mudariam) | Tente outra âncora uma vez. Se repetir, devolva com o payload tentado |

**Citação nunca é proposta, movida nem criada aqui.** O mesmo cuidado vale para wikilink, callout, bloco
de código e embed: se a única âncora fiel toca um deles, ou se restar dúvida sobre o lugar, devolva em vez
de chutar.

## 3. Entregar

Liste as propostas feitas, os eventos que ficaram com o pesquisador e suas observações, que não viram
marca. Depois explique o que cabe a ele, nesta ordem:

1. Apagar de `reviews/<slug>/events.yaml` o bloco inteiro de cada evento já resolvido. A proposta não
   remove o evento, e o `apply` bloqueia enquanto houver algum que não seja `citation-drop` ou `applied`.
2. Decidir, trocando `--accept` por `--reject` para descartar:

   ```bash
   prumo write review apply --page <página.md> --by-author agente --accept
   ```

   Havendo `citation-drop`, o `apply` exige a confirmação de todos na mesma chamada.

Não sugira refazer o ingest para limpar eventos: com `--force`, ele reescreve `review.md` e apaga as
propostas pendentes.
