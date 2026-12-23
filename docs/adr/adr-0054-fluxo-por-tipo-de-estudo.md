# ADR-0054 — O fluxo segue o tipo de estudo, por um cartão por tipo

- Status: proposto
- Data: 2026-12-23
- Origem: pedido do mantenedor (ensaio clínico, predição e observacional pedem fluxos diferentes); estende a [ADR-0041](adr-0041-pergunta-do-estudo.md) e a [ADR-0043](adr-0043-painel-de-etapas.md)

## Contexto

A ADR-0041 deu à pergunta do estudo um `type` com treze valores, mas ele quase só escolhia o framework e o nome da diretriz de relato. O resto era igual para todos. O template do plano de análise pedia ECE, Brier e splits até num estudo observacional, o do manuscrito trazia "Training" até numa revisão, e o `prumo status` cobrava projeto CEP de revisão de literatura e plano estatístico de estudo qualitativo. Também faltava dizer como separar tipos que se confundem: um modelo feito em coorte retrospectiva parece observacional, e um estudo com dado de paciente parece clínico.

## Decisão

1. **Um cartão por tipo**, em `skills/protocol/references/study-types/<type>.md`, sempre com as seções Fluxo, Protocolo, Plano de análise, Manuscrito e Revisão. Cada um diz também o que **não cabe** naquele desenho. O nome do arquivo é o próprio `type`: não há mapa em Python (Princípio VII). Tipo sem cartão (`computational`, `theoretical`, `methodological`, `other`) segue o fluxo genérico.
2. **O CLI entrega o caminho do cartão:** `study_card` no `prumo write prep` e em `question` no `prumo status`. `sap`, `cep`, `manuscript`, `section`, `critique` e `start` o leem.
3. **Precedência:** template do projeto ou da pasta do usuário > cartão > template do plugin.
4. **Etapas por tipo no `prumo status`:** o plano de análise não é cobrado de `qualitative`, `theoretical` e `case_report`; o projeto CEP não é cobrado de `review` e `theoretical`. Na dúvida sobre ética, a cobrança fica.
5. **Etapa Registro** só em `clinical` e `review`, como aviso que não bloqueia. Lê o campo novo e opcional `registration` da pergunta (`QuestionSpec/v1` aditivo, Princípio IV); `"não se aplica: ..."` o encerra. O campo não é estrutural: preenchê-lo não gera versão nem ADR.
6. **`PeerReviewReport/v1`** aceita os gêneros e diretrizes que faltavam (ARRIVE, COREQ, SRQR, GRAMMS, CHEERS, CARE).
7. **O tipo continua só em `question.toml`.** Projeto sem pergunta fechada não tem tipo, e o `start` diz isso em vez de presumir um.

## Alternativas rejeitadas

- **Um modo ou skill por tipo** (`protocol trial`, `protocol cohort`): multiplica a superfície que o pesquisador aprende (Princípio VIII).
- **Um template de manuscrito e de plano por tipo:** dezoito arquivos quase iguais, e o template pessoal teria de se multiplicar junto.
- **Tipo em `pj_config.toml`:** segunda fonte, que pode divergir da pergunta.
- **Separar acurácia diagnóstica de `prediction`:** a ADR-0041 já rejeitou; o cartão trata os dois casos.

## Consequências

- Mudar o fluxo de um tipo é editar um arquivo Markdown.
- O tipo vale para o projeto inteiro. Projeto com estudos de tipos diferentes ainda usa um só; tipo por escopo fica para quando houver pedido.
- O cartão é revisto junto com as diretrizes de relato (`guidelines_reviewed`).
