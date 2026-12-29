---
name: manuscript
description: "Rascunho do manuscrito inteiro, de uma seção ou de um parágrafo, na estrutura do tipo de estudo e com citação só do acervo."
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *)
prumo:
  phrases:
    - "escreve um draft do meu paper"
    - "rascunho IMRaD sobre X"
    - "escreve essa seção"
    - "expande este parágrafo"
    - "traz o meu manuscrito do Word para o projeto"
  write_kind: [paper, scientific]
  disclosure_task: "drafting of manuscript sections"
---

# manuscript: escrever o artigo ou parte dele

**Pronto quando** o texto pedido está gravado, do tamanho pedido, coerente com a pergunta do estudo e com
o plano de análise, e toda afirmação tem citação ou `[REF FALTANTE]`.

Siga [`../references/drafting.md`](../references/drafting.md). O pedido decide o tamanho:

| Pedido | `--kind` | Ponto de partida |
|---|---|---|
| Artigo, ou várias seções dele | `paper` | a pergunta do estudo; sem ela, pare e aponte `/par:protocol question` |
| Uma seção, um parágrafo, texto avulso | `scientific` | o texto do autor; a pergunta é opcional. Um parágrafo é um parágrafo |

Em qualquer tamanho, se o texto é do manuscrito:

- **A pergunta do estudo é o fio.** `type` e `design` definem Methods; `elements`, a população, a
  exposição e o desfecho; a hipótese ou o objetivo, o que a Introduction anuncia.
- **O cartão define a estrutura** (seção *Manuscrito*): subseções de Methods, primeira figura e
  tabela, e tom causal ou associativo da Discussion.
- **Methods segue o plano de análise.** Ele não vem no JSON: leia o `statistics-*.md` mais recente em
  `docs/studies/<slug>/writing/` ou, sem ele, o `statistical_analysis_plan*.md` preenchido. Desvio do
  plano é declarado, com o motivo.
- **Title** afirma o achado em até 180 caracteres. **Abstract** tem 250 a 300 palavras, sem citação.
  Venue informada pelo autor vence esses limites.
- **Limitations** sai do protocolo e das decisões do estudo, não de frases genéricas.
- **References** fica vazia: o export gera a lista.

## O manuscrito só existe em Word

```bash
prumo write import <manuscrito.docx> --to docs/studies/<slug>/writing/<nome>.md
```

O docx fica como está, e a página nova passa a ser o texto de trabalho. Se houver mudança marcada ou
comentário pendente, avise antes: a mudança entra como aceita e o comentário fica só no Word. Depois,
na página, sem mudar uma palavra do texto:

- Citação escrita à mão ("(Silva, 2020)", "¹²") vira `[@citekey]`, conferida pela lista de referências
  do próprio manuscrito. Fora do acervo, `[REF FALTANTE: ...]`, com a referência.
- A lista de referências sai: o export a refaz. Só a apague quando toda entrada tiver destino.
- Legenda e chamada de tabela e figura viram `{#tbl:...}`, `@tbl:...`, `{#fig:...}` e `@fig:...`.

Mostre as citações que não casaram e peça o "sim" antes de apagar a lista.

Depois do rascunho, sugira `/par:write style` e `/par:review critique`. Plano de análise é
`protocol sap`; projeto para comitê é `protocol cep`.
