---
name: disclosure
description: "Declaração de uso de IA do projeto, montada a partir da proveniência gravada nos artefatos."
allowed-tools: Read Bash(prumo write disclosure *)
prumo:
  phrases:
    - "gera a declaração de uso de IA"
    - "disclosure de IA pro periódico"
---

# disclosure: declaração de uso de IA

**Pronto quando** a pessoa tem o parágrafo no idioma do manuscrito e sabe o que falta completar.

```bash
prumo write disclosure --venue <periódico> --json    # na raiz do pj_*
```

- `--venue` só se ela citar o periódico. Há perfil para `icmje`, `jama` e `bmj`; outro nome devolve o
  texto genérico com o aviso de conferir a política da revista.
- O JSON traz os dois idiomas. Mostre `statement_pt` ou `statement_en`, conforme o pedido ou o
  manuscrito, e a tabela de `tools`: ferramenta, modelo, tarefa, contagem e revisão humana.
- Com `venue` preenchido, mostre também `prohibited`, `authorship`, `source_url` e `accessed`. O que
  vier em "Complete antes de submeter" é a pessoa quem preenche.
- `tools` vazio: diga que nenhum artefato do projeto registra uso de IA. Isso não prova que não houve uso.

**Limite.** Não acrescente ao parágrafo ferramenta que o comando não listou. Proveniência errada se
corrige no artefato.
