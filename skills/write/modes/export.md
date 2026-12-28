---
name: export
description: "Docx do manuscrito com citações vivas do Zotero, para o coautor e para a submissão, e a declaração de uso de IA."
allowed-tools: Read Bash(prumo write export *) Bash(prumo write disclosure *)
prumo:
  phrases:
    - "exporta o docx para o coautor revisar"
    - "gera a versão final em Word"
    - "quero usar o Zotero no Word"
    - "gera a declaração de uso de IA"
---

# export: docx e declaração de uso de IA

**Pronto quando** a pessoa tem o caminho do docx e sabe o que fazer quando ele voltar.

```bash
prumo write export <página.md> --to docx     # na raiz do pj_*
```

É o mesmo arquivo para o coautor e para a submissão. Citações e bibliografia já saem formatadas, e o
Zotero no Word funciona: Refresh, Add/Edit Citation e troca de estilo.

- `--style <estilo>` só se a pessoa pedir outro que não APA.
- Se o CLI disser que o arquivo já existe em `build/exports/`, ele pode ser o que voltou do coautor: use
  `--out-dir <outra pasta>`, ou `--force` com um "sim".
- Repasse os avisos do CLI. Se citações saíram sem vínculo com o Zotero, inclua o comando de refazer que
  o aviso traz. O docx é válido do mesmo jeito.
- Pergunta ao coautor vai como frase no texto ou na mensagem a ele.
- Docx gerado com pandoc direto perde as citações vivas. Não use como alternativa.

Para o coautor, sugira ligar o controle de alterações no Word. Quando o arquivo voltar, siga
[`review word`](../../review/modes/word.md).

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
