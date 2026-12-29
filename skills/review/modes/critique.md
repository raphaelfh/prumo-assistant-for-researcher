---
name: critique
description: "Parecer estruturado sobre um draft (paper, capítulo, projeto): forças, fraquezas com correção, afirmações sem evidência e citações conferidas."
allowed-tools: Read Glob Grep Bash(prumo validate *) Agent
prumo:
  guidelines_reviewed: "2026-12-21"
  phrases:
    - "revisa este draft"
    - "me dá um peer review"
    - "quais buracos no meu argumento"
    - "seja o advogado do diabo"
    - "seja duro"
    - "revisa antes de submeter"
  disclosure_task: "critical review of draft sections"
---

# critique: parecer de revisor

**Pronto quando** o pesquisador tem uma recomendação, cada fraqueza com trecho literal e correção, e um
relatório que passou no contrato `PeerReviewReport/v1`. O draft não foi alterado.

## 1. Gênero

Defina `draft_genre` (valores em `agents/reviewer.md`). Num `pj_*`, leia o `type` e o `design` de
`.claude/question.toml`: eles decidem, salvo se o draft descrever claramente outro
desenho. Nesse caso vale o do draft, e você avisa da divergência. Fora de um projeto, deduza do draft.

O guideline sai de [`../references/reporting-guidelines.md`](../references/reporting-guidelines.md):
TRIPOD+AI, TRIPOD-LLM, CHART, DECIDE-AI, CLAIM, CONSORT 2025, STARD, PRISMA, STROBE e outros. Capítulo de
tese é julgado por argumento e clareza para a banca; projeto de fomento, pelo alinhamento entre
problema, método e impacto.

## 2. Despachar o reviewer

A revisão vale porque roda num contexto que não viu a redação. Não leia o draft inteiro antes, não o
resuma para o agent e não explique o que o autor quis dizer.

Despache o agent `reviewer` (`par:reviewer`; arquivo `agents/reviewer.md`) só com:

- `draft_path`, `guidelines_path` (o arquivo do passo 1) e `draft_genre`;
- `study_card_path`: `../../protocol/references/study-types/<type>.md`, se houver cartão do tipo. Tese e
  projeto sobre um estudo também levam;
- `protocol_path`: o `protocol.md` ou o plano de análise do escopo, se houver;
- `references_dir`: `docs/references/` do `pj_*` do draft, se existir. É por ele que as fontes são conferidas;
- `section`, `venue` e `critical_only`, se pedidos.

Todos os caminhos são absolutos. Se o pesquisador pedir advogado do diabo, dureza ou revisão antes de
submeter, e não for uma seção só, despache em paralelo um segundo `reviewer` com `pass: adversarial`.
Junte os achados dele no relatório, sem repetir os de mesmo sentido, e reavalie `recommendation` se a
conclusão cair.

## 3. Validar

```bash
cat <<'JSON' | prumo validate PeerReviewReport/v1 --json
<relatório já juntado>
JSON
```

O CLI confere os campos, se cada `quote` é literal do draft com até 25 palavras e se cada citekey está
nele. Se recusar, devolva o erro ao reviewer uma vez; na segunda recusa, mostre o erro, sem completar o
relatório por conta própria. Sem terminal (draft colado num chat), confira os `quote` à mão e diga que não
houve validação automática.

## 4. Entregar

Em markdown, nesta ordem, omitindo o que vier vazio:

1. tese, recomendação e os três pontos a resolver antes de submeter;
2. forças;
3. fraquezas críticas e depois menores, cada uma com `quote` e correção;
4. afirmações sem evidência;
5. citações conferidas: citekey, veredito, nível de evidência, trecho da fonte e justificativa, com
   `contradicts` e `partial` primeiro;
6. sugestões por seção, guideline usado e fontes lidas.

Com citação `partial`, `contradicts`, `not_found` ou `no_source`, sugira `paper support` para o veredito
frase a frase com o PDF.

## 5. Arquivar, com um "sim"

Em `docs/studies/<slug>/feedback/<AAAA-MM-DD>_ia.md`, no escopo do draft; fora de `docs/studies/`, em
`docs/feedback/`. Se já houver um do dia, `_ia-2`, `_ia-3`. O corpo é o parecer do passo 4 e termina com a
tabela ponto a ponto de [`../references/feedback.md`](../references/feedback.md): uma linha `open` por
fraqueza, `R1.1`, `R1.2`, e `R2.x` para as do passe adversarial. O frontmatter:

```yaml
type: feedback
source: ai
title: "Crítica de <draft-stem>"
date: "<YYYY-MM-DD>"
targets: ["<caminho do draft, relativo à raiz do projeto>"]
status: open
recommendation: "<accept|minor|major|reject>"
human_reviewed: false
_meta:
  schema: PeerReviewReport/v1
  skill: review/critique
  model: "<id do modelo desta sessão; omita a linha se não souber>"
  timestamp_utc: "<YYYY-MM-DDTHH:MM:SSZ>"
```

O `type` é `feedback`, nunca `finding`: finding é achado do estudo e entra no manuscrito. O `_meta`
alimenta a declaração de uso de IA.
