---
name: sap
description: "Rascunho do plano de análise estatística, com as seções que o tipo de estudo pede."
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *)
prumo:
  guidelines_reviewed: "2026-12-21"
  phrases:
    - "gera o plano de análise estatística"
    - "justifica o tamanho amostral"
    - "planeja as análises de sensibilidade"
  legacy: [write-statistics]
  write_kind: statistics
  disclosure_task: "drafting of the statistical analysis plan"
---

# sap: plano de análise estatística

**Pronto quando** outra pessoa conseguiria rodar a análise só com o plano: desfecho primário com
métrica ou estimador, tamanho amostral justificado, dados faltantes e análises de sensibilidade.
É rascunho; a palavra final é do estatístico do estudo.

Siga [`../../write/references/drafting.md`](../../write/references/drafting.md) com
`--kind statistics`. Particularidades:

- **Sem pergunta fechada, pare** e aponte `/par:protocol question`: sem o tipo, o plano sai genérico.
- **O cartão do tipo manda** (seção *Plano de análise*): acrescente as seções que ele pede e apague as
  que ele diz que não cabem.

  | `type` | Plano |
  |---|---|
  | `qualitative`, `theoretical`, `case_report` | não há; ofereça descrever a análise em `/par:write section` |
  | `review` | síntese: heterogeneidade, viés de publicação, GRADE; sem amostra de pacientes |
  | `mixed_methods` | só a parte quantitativa, com a integração em prosa |
  | `computational`, `methodological`, `other` | sem cartão: cenários, validação, sementes, critério de sucesso |

- **Tamanho amostral** tem cálculo formal (poder, precisão ou o critério do cartão) e cita um paper
  metodológico. Faltou o tamanho de efeito, pergunte; não estime por conta própria. Alfa 0,05 e poder
  0,8 são padrão, declarado como tal. Não se aplica a `review` nem a `economic` por modelo.
- **Calibração** entra sempre em predição. Fora dela, nada de treino e teste, AUROC ou calibração.
- **Relato.** Predição segue TRIPOD+AI; se o modelo é um LLM, TRIPOD-LLM, ou CHART para chatbot de
  orientação em saúde. Ensaio segue CONSORT 2025; avaliação clínica inicial de IA, DECIDE-AI.
- Cada método estatístico cita sua fonte metodológica, do acervo ou como `[REF FALTANTE]`.
