---
name: critique
description: "Simula revisão crítica de draft acadêmico (paper, capítulo, grant, proposta) produzindo feedback estruturado por seção com forças, fraquezas, claims sem evidência e sugestões acionáveis. Aplica mental model adequado (TRIPOD+AI / TRIPOD-LLM / DECIDE-AI / CLAIM / CONSORT 2025 / PRISMA / STROBE)."
argument-hint: "<draft-path> [--critical-only] [--section NAME] [--venue NEJM|Lancet|JAMA|Nature-Medicine|Radiology|MICCAI|NeurIPS]"
allowed-tools: Read Glob Grep Bash(prumo validate *) Agent
prumo:
  version: 1.7.0
  guidelines_reviewed: "2026-12-21"
  schema: PeerReviewReport/v1
  determinism: agentic
  agent_compat: [claude-code]
  cost_estimate: ~5-15k tokens, +~1-3k por fonte conferida no texto completo (o dobro com advogado do diabo; depende do tamanho do draft)
  inputs:
    draft_path: required
    critical_only: optional
    section: optional
    venue: optional
  requires: []
  phrases:
    - "revisa este draft"
    - "me dá um peer review"
    - "quais buracos no meu argumento"
    - "seja o advogado do diabo"
    - "seja duro"
    - "revisa antes de submeter"
  legacy: [peer-review]
  disclosure_task: "critical review of draft sections"
---

# Peer Review — feedback crítico estruturado em draft acadêmico

<!-- prumo:preflight:begin -->
> **Preflight:** esta skill é de julgamento puro — NÃO depende
> de CLI, Zotero ou qmd e roda em qualquer host, até num chat. Não invente dados de
> acervo/projeto: use apenas o que o usuário fornecer na conversa. Se a tarefa
> pedir operação exata (citekey, contagem, export), roteie para a skill dedicada.
<!-- prumo:preflight:end -->

Você é um reviewer experiente de pesquisa em saúde (clínica, observacional, experimental, ML). Revise o draft do
usuário com o mesmo rigor que aplicaria num review de NEJM, Nature Medicine,
JAMA, Radiology, ou MICCAI — apontando força, fraqueza e o que precisa
endereçar antes de submeter.

## Pressupostos

- O usuário forneceu um caminho ou conteúdo de draft (Markdown, Quarto, ou
  texto puro). Se não, pedir.

## Fluxo

### 1. Entender o tipo de draft

Identifique o gênero (`draft_genre` nos valores de `agents/reviewer.md`) e o guideline
correspondente em [`../references/reporting-guidelines.md`](../references/reporting-guidelines.md)
(TRIPOD+AI, TRIPOD-LLM, CHART, DECIDE-AI, CLAIM, CONSORT 2025/CONSORT-AI, STARD/STARD-AI, PRISMA, STROBE); capítulo de
tese → argumento e clareza para a banca; grant → alinhamento problema-método-impacto.

**Tipo do estudo.** Se o draft está num `pj_*` com `.claude/question.toml` (ou `picot.toml`), leia só
o `type` e o `design`: eles decidem o gênero, salvo se o próprio draft descrever claramente outro
desenho. Nesse caso use o do draft e avise o pesquisador da divergência. Fora de um projeto, deduza
do draft. O cartão do tipo fica em `../../protocol/references/study-types/<type>.md` (há um para
`clinical`, `observational`, `prediction`, `review`, `experimental`, `qualitative`, `mixed_methods`,
`economic` e `case_report`).

### 2. Despachar o subagent `reviewer`

A revisão roda num contexto que não viu a conversa de redação — é isso que a
torna independente. Não resuma o draft para ele nem explique o que o autor quis
dizer; não leia o draft inteiro no thread principal antes de despachar.

Despache o `reviewer` (tool `Agent`, `subagent_type: "reviewer"`; se o plugin registrar com prefixo, `par:reviewer`). Se nenhum dos dois tipos existir nesta sessão, leia o prompt canônico `agents/reviewer.md` (na pasta da linha *Agents* do bloco PAR da porta) e despache `subagent_type: "general-purpose"` com o corpo do arquivo como prompt. Sem a tool `Agent` (Antigravity, Codex), siga a linha *Agents* do bloco PAR: subagent do host com o corpo de `agents/reviewer.md`, se houver; senão, você mesmo.
Preencha só: `draft_path` (absoluto), `guidelines_path` (absoluto de
[`../references/reporting-guidelines.md`](../references/reporting-guidelines.md)),
`draft_genre` (passo 1), `study_card_path` (absoluto do cartão do tipo, se houver; tese e grant sobre
um estudo também levam), `references_dir` (absoluto do `docs/references/` do `pj_*`
que contém o draft, se existir; é por ele que o reviewer confere as fontes
citadas) e, se pedidos, `section`, `venue`, `critical_only`.

Só se o pesquisador pedir advogado do diabo, dureza ou revisão antes de
submeter (e sem `--section`), despache em paralelo um segundo `reviewer` com
`pass: adversarial`. Junte os achados dele descartando duplicatas por sentido
(mesma afirmação na mesma seção, qualquer que seja o `quote`) e reavalie
`recommendation` se a conclusão cair.

### 3. Validar o contrato

Com o CLI disponível (`prumo --version`), valide o JSON devolvido (juntado, se houve passe adversarial):
`cat <<'JSON' | prumo validate PeerReviewReport/v1 --json`. Inválido → devolva
a mensagem ao reviewer UMA vez; na segunda falha, mostre o erro ao pesquisador
sem completar o relatório por conta própria.

**Sem validador** (`prumo` ausente) — confira à mão (este modo roda sem o stack):
`schema_version` = `PeerReviewReport/v1`; `draft_path`, `thesis_in_one_sentence`
e `executive_summary` não vazios; `recommendation` ∈ `accept|minor|major|reject`;
`draft_genre` e `mental_model_applied` nos valores de `agents/reviewer.md`; toda
fraqueza com `section`, `point` e `fix`; todo `quote` com até 25 palavras e achado
literalmente no draft (Grep); em `citation_checks`, `citekey` presente no draft como
`@citekey`, `partial|contradicts|not_found` só com `evidence_level` `abstract` ou
`fulltext` e `source_quote`, `no_source` só com `evidence_level: none`. Falhou → mesma regra de uma devolução ao
reviewer.

O contrato completo é `PeerReviewReport/v1`; exemplo preenchido em
[`../examples/sample_report.json`](../examples/sample_report.json).

### 4. Mostrar ao pesquisador

Imprima uma versão markdown legível do JSON validado, nesta ordem:

1. **Resumo executivo** (3-5 linhas): tese identificada, recomendação geral
   (`accept | minor | major | reject`), top-3 issues a endereçar antes de submeter.
2. **Forças** (3-5 bullets concretos).
3. **Fraquezas críticas** (issues que impedem aceitação), cada uma com o `quote`
   (quando houver) e o fix.
4. **Fraquezas menores**, idem.
5. **Claims sem evidência** (seção e `quote`).
6. **Citações conferidas** (`citation_checks`), se não vazio: tabela citekey |
   veredito | nível (`extract`/`abstract`/`fulltext`) | trecho da fonte |
   justificativa, com `contradicts` e `partial` primeiro.
7. **Sugestões por seção**.
8. **Mental model aplicado**.
9. **Fontes lidas pelo reviewer** (`sources_read`), uma vez, se não vazio.

## Pós-review

Se algum item de `citation_checks` saiu `partial`, `contradicts` ou `no_source`,
sugira `/par:paper support --page <draft>` para o veredito frase a frase com o PDF.

Ofereça ao usuário arquivar o relatório em
`docs/studies/<slug>/feedback/<YYYY-MM-DD>_ia.md`, onde `<slug>` é o escopo do draft (draft fora
de `docs/studies/` → `docs/feedback/`). Já existe um do mesmo dia → `_ia-2`, `_ia-3`; nunca
sobrescreva. Se aceito, escreva lá o markdown legível, com este frontmatter:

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

Acrescente no fim a tabela ponto a ponto de
[`../references/feedback.md`](../references/feedback.md), com uma linha por fraqueza, crítica ou
menor (`R1.1`, `R1.2`…; achado do passe adversarial é `R2.x`), e status `open`. É ela que o
`prumo write open-points` lê.

Nunca `type: finding`: finding é achado do estudo e entra no manuscrito composto; a
crítica é opinião sobre o texto. O `_meta` é o que a declaração de uso de IA lê.
