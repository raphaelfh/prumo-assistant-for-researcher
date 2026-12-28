---
name: export
description: "Docx do manuscrito com citações vivas do Zotero, para a revisão do coautor ou final, e a declaração de uso de IA."
allowed-tools: Read Bash(prumo write export *) Bash(prumo write disclosure *)
prumo:
  phrases:
    - "exporta o docx para o coautor revisar"
    - "gera a versão final em Word"
    - "quero usar o Zotero no Word"
    - "gera a declaração de uso de IA"
---

# export: docx e declaração de uso de IA

**Pronto quando** a pessoa tem o caminho do docx certo para o uso que vai fazer e sabe o que pode
fazer com ele no Word.

Há dois docx, e trocar um pelo outro estraga o trabalho dela. Se o pedido não disser, pergunte: "É para
o coautor revisar e voltar para o PAR, ou é a versão final?". Na dúvida, ou se o arquivo vai voltar com
comentários, é revisão.

| Para quê | Comando, na raiz do `pj_*` | No Word |
|---|---|---|
| **Revisão** | `prumo write export <página.md> --to docx` | Comentar e editar o texto. As citações ficam travadas: erro no Refresh é a trava funcionando. |
| **Final** | `prumo write export <página.md> --to docx --final` | Tudo, inclusive Refresh, Add/Edit Citation e troca de estilo. Não volta para o PAR: o ingest recusa. |

- `--style <estilo>` só se a pessoa pedir outro que não APA.
- Os dois saem no mesmo caminho, em `build/exports/`. Se o CLI disser que o arquivo já existe, ele pode
  ser o que voltou do coautor: use `--out-dir <outra pasta>`, ou `--force` com um "sim".
- Com uma revisão em andamento, não edite nem exporte a página de novo antes do ingest: cada export
  regrava em `reviews/<slug>/` os mapas que o ingest usa.
- Repasse os avisos do CLI. Se citações saíram sem vínculo com o Zotero, inclua o comando de refazer que
  o aviso traz. O docx é válido do mesmo jeito.
- Marca CriticMarkup na página (`{>>…<<}`, `{++…++}`) sai como texto literal. Pergunta ao coautor vai
  como frase no texto ou na mensagem a ele.
- Docx gerado com pandoc direto perde as citações vivas e a volta da revisão. Não use como alternativa.

Entregue o caminho com uma frase:

- revisão: "Peça ao coautor para não usar os botões do Zotero (Refresh, Add/Edit Citation) neste
  arquivo. Quando ele devolver, peça para eu ingerir a revisão." O ingest é
  `prumo write review ingest <revisado.docx> --page <página.md>`.
- final: "Pode usar o Zotero no Word. Para trocar de estilo, use Document Preferences ou peça um novo
  export."

## Declaração de uso de IA

Na versão final, ou quando pedirem. Não acrescente ferramenta que o comando não listou: proveniência
errada se corrige no artefato.

```bash
prumo write disclosure --venue <periódico> --json    # na raiz do pj_*
```

- `--venue` só se a pessoa citar o periódico. Há perfil para `icmje`, `jama` e `bmj`; outro nome devolve
  o texto genérico com o aviso de conferir a política da revista.
- Mostre `statement_pt` ou `statement_en`, conforme o manuscrito, e a tabela de `tools`. Com `venue`,
  também `prohibited`, `authorship`, `source_url` e `accessed`. O que vier em "Complete antes de
  submeter" é a pessoa quem preenche.
- `tools` vazio quer dizer que nenhum artefato registra uso de IA. Isso não prova que não houve uso.
