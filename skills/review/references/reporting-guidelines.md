# Reporting guidelines — mental-model reference

Mental model por gênero do draft; não cite a checklist no review final salvo se útil.

| Gênero do draft | Guideline(s) |
|---|---|
| Modelo de predição (regressão ou ML) | **TRIPOD+AI** (2024; 27 itens) |
| Estudo que desenvolve/avalia um **LLM** em saúde | **TRIPOD-LLM** (Nat Med, jan/2025) |
| Avaliação de **chatbot** que resume evidência ou dá orientação de saúde | **CHART** (2025; 12 itens) |
| Avaliação clínica **precoce** de sistema de apoio à decisão por IA | **DECIDE-AI** |
| RCT (geral) | **CONSORT 2025** |
| RCT com IA no pipeline | **CONSORT 2025** + **CONSORT-AI** |
| Protocolo de ensaio | **SPIRIT 2025** (com IA: + **SPIRIT-AI**) |
| Imaging AI | **CLAIM 2024 Update** (44 itens); **MI-CLAIM** para modelagem clínica |
| Revisão sistemática | **PRISMA 2020** |
| Revisão de escopo | **PRISMA-ScR** |
| Observacional que emula um ensaio-alvo | **TARGET** (2025), além do STROBE |
| Estudo observacional | **STROBE** (dado rotineiro: **RECORD**) |
| Acurácia diagnóstica | **STARD 2015** (teste com IA: **STARD-AI**, 2025) |
| Experimento com animais | **ARRIVE 2.0** |
| Estudo qualitativo | **COREQ** (entrevista/grupo focal) ou **SRQR** |
| Métodos mistos | **GRAMMS** |
| Avaliação econômica em saúde | **CHEERS 2022** (intervenção com IA: **CHEERS-AI**) |
| Relato de caso | **CARE** |
| Melhoria da qualidade | **SQUIRE 2.0** |

O `type` da pergunta do estudo (`.claude/question.toml`) indica o gênero: `clinical` → CONSORT;
`experimental` → ARRIVE; `observational` → STROBE; `prediction` → TRIPOD+AI, STARD ou STARD-AI;
`review` → PRISMA ou PRISMA-ScR; `qualitative` → COREQ/SRQR; `mixed_methods` → GRAMMS;
`economic` → CHEERS; `case_report` → CARE. `computational`, `theoretical` e
`methodological` não têm checklist única: critique pela clareza da contribuição.
Os erros típicos de cada desenho estão no cartão do tipo (`protocol/references/study-types/`).

## TRIPOD-LLM (Nature Medicine, jan/2025)

Extensão do TRIPOD+AI para estudos que desenvolvem ou avaliam LLMs em saúde.
19 itens principais / 50 subitens; formato modular por tarefa de LLM.
Guideline **viva**: confira a versão no site antes de citar contagem de itens. Foco: alucinações,
omissões, confiabilidade, explicabilidade, **reprodutibilidade**, privacy,
viés downstream, e **supervisão humana**. Checklist interativa:
https://tripod-llm.vercel.app/ . Ao revisar um paper que usa LLM, cobrar:
modelo + versão + data de acesso, prompts/temperatura, estratégia de
avaliação task-specific, e a etapa de verificação humana.

## CHART (ago/2025)

Para estudos que avaliam chatbots de IA generativa resumindo evidência clínica ou
dando orientação de saúde: 12 itens, 39 subitens e um diagrama do método. Cobrar
identificação do modelo, prompts, estratégia de perguntas e como o desempenho foi
definido e avaliado. Se o estudo desenvolve ou avalia o LLM em outra tarefa, TRIPOD-LLM.

## STARD-AI (Nat Med, set/2025)

Acurácia diagnóstica com teste índice de IA. **Estende** o STARD 2015, não o substitui:
18 itens novos ou modificados sobre os do STARD 2015, com ênfase em conjuntos de dados,
teste índice e viés algorítmico. Estudo que só desenvolve o modelo segue o TRIPOD+AI.

## DECIDE-AI

Reporting da avaliação clínica **precoce** (small-scale, live) de sistemas de
apoio à decisão baseados em IA — o estágio entre desenvolvimento do modelo
(TRIPOD+AI) e o RCT completo (CONSORT 2025, + CONSORT-AI se houver IA no
pipeline). 17 itens específicos de IA e 10 genéricos; ênfase em fatores humanos, segurança, e desempenho em
uso real.

## CONSORT 2025

Atualiza o CONSORT 2010 (não usar mais o 2010). 30 itens + diagrama de fluxo;
adiciona uma seção de **open science** e integra itens de extensões. Para
RCTs com componente de IA, combinar com CONSORT-AI. O CONSORT-AI e o SPIRIT-AI são de
2020, feitos sobre o CONSORT 2010 e o SPIRIT 2013: a numeração dos itens não bate com a
das versões de 2025.

## PRISMA 2020 e IA generativa

O PRISMA 2020 segue vigente. O grupo prepara uma atualização parcial sobre uso de IA
generativa na revisão (doi:10.1016/j.jclinepi.2026.112599). Se a revisão usou IA na busca,
triagem ou extração, cobrar ferramenta, versão, etapa e verificação humana, e conferir em
prisma-statement.org se a atualização já saiu.
