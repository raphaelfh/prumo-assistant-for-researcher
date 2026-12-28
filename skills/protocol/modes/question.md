---
name: question
description: "Pergunta do estudo fechada, versionada e igual no protocolo e no guia do projeto, em qualquer desenho."
allowed-tools: Read Write Edit Glob Grep Bash(cat *) Bash(prumo protocol *)
prumo:
  phrases:
    - "fecha a pergunta do estudo"
    - "formaliza a pergunta de pesquisa"
    - "qual o desenho do meu estudo"
    - "a pergunta do estudo mudou"
    - "registra o número do registro do estudo"
    - "fecha a PICOT"
    - "a PICOT mudou"
  legacy: [formulate-picot]
---

# question: a pergunta do estudo

**Pronto quando** a pesquisadora confirmou a pergunta e o CLI gravou `.claude/question.toml`
(`QuestionSpec/v1`), os blocos em `protocol.md` e `docs/project_guide.md` e o ADR da versão.

Rode `prumo protocol detect-mode`:

- `init`: feche a pergunta em conversa.
- `formalize`: há `protocol.md`. Extraia dele e do `project_guide.md` o que já está decidido e mostre
  campo, valor e origem para confirmação. Se só houver o esqueleto, trate como `init`.
- `propagate` ou `diff`: a pergunta já existe. Siga
  [`operations-advanced.md`](../references/operations-advanced.md).

Projeto antigo, só com `.claude/picot.toml`: o CLI lê, converte e troca o arquivo na próxima gravação.
Confirme o tipo, porque o formato antigo só tinha três.

## O que decidir

Parta da nota `lacunas-*.md` em `notes/`, se houver, e do wiki. Se a pergunta ainda estiver aberta,
ofereça uma vez o modo [`gaps`](gaps.md).

1. **Tipo e desenho.** Pergunte o que ela vai fazer e proponha `type` e `design`, sem despejar a lista.
2. **Pergunta em uma frase respondível**: quem, o quê, comparado a quê, medido como, em que prazo.
3. **Framework**, opcional: só se ajudar a decompor. Se ela pediu a PICOT, já proponha `PICOT`, ou
   `PICO` sem prazo.
4. **Objetivo ou hipótese**, conforme a coluna "Exige". "Ou" quer dizer ao menos um; estudo descritivo
   usa objetivo. Hipótese tem `statement` testável, `rationale` e `metrics`.

| `type` | Quando | Exige | Framework sugerido | Relato |
|---|---|---|---|---|
| `clinical` | intervenção em humanos: ensaio, quase-experimento | hipótese | PICOT | CONSORT 2025, SPIRIT 2025 |
| `experimental` | animais, bancada, in vitro | hipótese | PICOT | ARRIVE 2.0 |
| `observational` | coorte, caso-controle, transversal, prevalência, ecológico | objetivo ou hipótese | PECO, PECOT, CoCoPop | STROBE, RECORD |
| `prediction` | modelo, escore, biomarcador, teste diagnóstico ou prognóstico | hipótese | PICOT, PIRD | TRIPOD+AI, STARD 2015, STARD-AI |
| `review` | sistemática, meta-análise, escopo, rápida, umbrella | objetivo ou hipótese | PICOS, PECO, PCC, SPIDER | PRISMA 2020, PRISMA-ScR |
| `qualitative` | entrevistas, grupos focais, etnografia | objetivo | PICo, SPIDER | COREQ, SRQR |
| `mixed_methods` | quanti e quali integrados | objetivo ou hipótese | livre | GRAMMS |
| `economic` | custo-efetividade, custo-utilidade, impacto orçamentário | objetivo ou hipótese | PICO, PICOT | CHEERS 2022 |
| `computational` | simulação, bioinformática, modelagem, ML metodológico | objetivo ou hipótese | livre | conforme a aplicação |
| `theoretical` | modelo conceitual, ensaio teórico, política de saúde | `contribution` e objetivo | nenhum | nenhum |
| `methodological` | método estatístico ou de pesquisa novo | `contribution`, `hypothesis_validity_condition` e hipótese | nenhum | nenhum |
| `case_report` | relato ou série de casos | objetivo | nenhum | CARE |
| `other` | o que não couber acima | objetivo ou hipótese | livre | nenhum |

**Tipos que se confundem.** O tipo sai do alvo da pergunta, não da origem do dado.

- Decidir quem recebe a intervenção e medir o efeito é `clinical`, inclusive testar se **usar** um
  modelo melhora o cuidado.
- Comparar tratamentos ou exposições que já aconteceram, ou medir frequência, é `observational`.
- Estimar risco ou diagnóstico de cada indivíduo é `prediction`, mesmo com coorte retrospectiva.
- Resumir estudos publicados é `review`, inclusive sobre modelos.
- Na dúvida entre `observational` e `prediction`: "o resultado principal é o efeito de um fator ou o
  acerto da previsão?".

**Elementos por framework** (`comparison` é opcional em todos com I ou E, menos em `clinical`, que o exige):

| `framework` | `elements` |
|---|---|
| `PICOT`, `PICO`, `PICOS` | population, intervention, outcome; mais time em PICOT e study_design em PICOS |
| `PECO`, `PECOT`, `PEO` | population, exposure, outcome; mais time em PECOT; PEO não tem comparison |
| `PCC` | population, concept, context |
| `PICo` | population, phenomenon, context |
| `SPIDER` | sample, phenomenon, design, evaluation, research_type |
| `PIRD` | population, index_test, reference_standard, diagnosis |
| `CoCoPop` | condition, context, population |

Em `prediction`, `intervention` guarda o preditor, teste ou escore, e `time` o horizonte.

## Gravar

Mostre o JSON e, com o "sim", grave. Campo vazio fica de fora.

```bash
cat <<'JSON' | prumo protocol init --date <AAAA-MM-DD> --json
{"type": "observational", "design": "coorte retrospectiva",
 "question": "Em adultos com DM2, iniciar iSGLT2 está associado a menos DRC em 5 anos que sulfonilureia?",
 "objective": "Estimar a associação entre iSGLT2 e DRC incidente.",
 "created_at": "<AAAA-MM-DD>", "last_updated": "<AAAA-MM-DD>", "version": 1,
 "framework": "PECOT",
 "elements": {"population": "...", "exposure": "...", "comparison": "...", "outcome": "...", "time": "5 anos"}}
JSON
```

Hipótese: `"hypothesis": {"statement": "...", "rationale": "...", "metrics": ["HR", "IC 95%"]}`.
Com mais de um escopo, acrescente `--path docs/studies/<slug>`.

Depois leia o cartão do tipo e diga em até cinco linhas o fluxo deste estudo e o que não cabe nele:
[case_report](../references/study-types/case_report.md), [clinical](../references/study-types/clinical.md), [economic](../references/study-types/economic.md),
[experimental](../references/study-types/experimental.md), [mixed_methods](../references/study-types/mixed_methods.md), [observational](../references/study-types/observational.md),
[prediction](../references/study-types/prediction.md), [qualitative](../references/study-types/qualitative.md), [review](../references/study-types/review.md).
Não há cartão para `computational`, `theoretical`, `methodological` e `other`.

## Registro público

`clinical` e `review` pedem registro prévio; quem registra é a pesquisadora. Com o número em mãos,
grave `registration = "PROSPERO <número>"` em `[question]` de `.claude/question.toml`, ou o motivo
(`"não se aplica: ..."`), e rode `prumo protocol propagate`. Não muda a versão nem gera ADR.

**Limites**
- ADR existente não se edita.
- Fora dos blocos `question:begin/end`, a prosa é da pesquisadora: ofereça `/par:write section`.
