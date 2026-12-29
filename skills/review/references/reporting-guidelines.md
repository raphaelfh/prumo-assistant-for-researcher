# Reporting guidelines por gênero de draft

Servem de modelo mental: não cite a checklist no parecer, salvo se for útil.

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
Os erros típicos de cada desenho estão no cartão do tipo (`skills/protocol/references/study-types/`).

## O que cobrar nos guidelines recentes

- **TRIPOD-LLM** (Nature Medicine, jan/2025). Estende o TRIPOD+AI a quem desenvolve ou avalia LLM em
  saúde: 19 itens principais e 50 subitens, em módulos por tarefa. É uma guideline viva: confira a versão
  em https://tripod-llm.vercel.app/ antes de citar contagem. Cobre modelo, versão e data de acesso,
  prompts e temperatura, avaliação própria da tarefa, alucinações e omissões, confiabilidade,
  explicabilidade, reprodutibilidade, privacidade, viés a jusante e supervisão humana.
- **CHART** (ago/2025). Chatbot de IA generativa que resume evidência clínica ou orienta sobre saúde: 12
  itens, 39 subitens e um diagrama do método. Cobre identificação do modelo, prompts, estratégia de
  perguntas e como o desempenho foi definido e avaliado. LLM em outra tarefa é TRIPOD-LLM.
- **STARD-AI** (Nature Medicine, set/2025). Teste índice de IA. Estende o STARD 2015, não o substitui: 18
  itens novos ou modificados, com ênfase em conjuntos de dados, teste índice e viés algorítmico. Estudo
  que só desenvolve o modelo segue o TRIPOD+AI.
- **DECIDE-AI.** Avaliação clínica precoce, em pequena escala e ao vivo, de apoio à decisão por IA: o
  estágio entre o desenvolvimento (TRIPOD+AI) e o ensaio (CONSORT 2025). São 17 itens específicos de IA e
  10 genéricos, com ênfase em fatores humanos, segurança e desempenho em uso real.
- **CONSORT 2025.** Substitui o de 2010: 30 itens e diagrama de fluxo, com seção de ciência aberta. Com
  IA, combine com o CONSORT-AI. CONSORT-AI e SPIRIT-AI são de 2020, feitos sobre o CONSORT 2010 e o SPIRIT
  2013: a numeração dos itens não bate com a das versões de 2025.
- **PRISMA 2020** segue vigente. Há uma atualização parcial em preparo sobre IA generativa na revisão
  (doi:10.1016/j.jclinepi.2026.112599); confira em prisma-statement.org se já saiu. Se a revisão usou IA
  na busca, triagem ou extração, cobre ferramenta, versão, etapa e verificação humana.
