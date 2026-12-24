---
name: sap
description: "Gera Plano de Análise Estatística (PAE) — outcome operacional, sample size justification, métricas primárias/secundárias, sensitivity analyses. As seções seguem o tipo de estudo (ensaio, observacional, predição, revisão...). Usa o desfecho e as métricas da pergunta do estudo e protocol.md. Rascunho que referencia TRIPOD+AI/SPIRIT-AI, TRIPOD-LLM quando o pipeline usa LLM e CONSORT 2025/DECIDE-AI conforme o desenho; conformidade final é do estatístico."
argument-hint: "[--section NAME] [--into PATH | --out PATH] [--template PATH] [--lang pt-BR|en-US]"
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *)
prumo:
  version: 1.3.0
  guidelines_reviewed: "2026-12-21"
  schema: WriteOutput/v1
  determinism: agentic
  agent_compat: [claude-code]
  cost_estimate: ~8-20k tokens
  prose: true
  inputs:
    lang: optional
    section: optional
    template: optional
    into: optional
    out: optional
    slug: optional
  requires: [cli]
  phrases:
    - "gera o plano de análise estatística"
    - "justifica o tamanho amostral"
    - "planeja as análises de sensibilidade"
  legacy: [write-statistics]
  write_kind: statistics
  disclosure_task: "drafting of the statistical analysis plan"
---

# Write Statistics — Plano de Análise Estatística (PAE)

<!-- prumo:preflight:begin -->
> **Preflight — antes de qualquer operação deste modo:**
>
> 1. **Superfície e CLI:** fora de um agente com terminal no seu Mac, Linux ou WSL2 (Claude Code
>    no app ou no terminal, Antigravity, Codex no app ChatGPT ou no terminal), isto é, numa
>    tarefa do Cowork, num chat web, numa sessão SSH ou no Windows fora do WSL2, diga em uma frase
>    que este modo não roda aqui e pare. Senão, rode `prumo --version`
>    (sem `prumo`, a forma `sh … --version` do bloco PAR; cada comando pedirá permissão). O
>    esperado é `prumo <versão do bloco PAR da porta>`.
>    - Linha `PAR:` do sandbox (saída 77): ofereça repetir o comando fora do sandbox, pedindo
>      permissão.
>    - Qualquer outra saída (outra versão, `PAR: falta o uv`, outra linha `PAR:`, nada): roteie
>      para `/par:start`, que resolve, e pare.
>    Nunca simule a operação.
> 2. **Estrutura:** se o diretório não tiver `docs/references/` de um `pj_*`,
>    oriente `prumo init pj_<nome>`; nunca crie o scaffold à mão.
<!-- prumo:preflight:end -->

<!-- prumo:prose:begin -->
> **Contrato de prosa.**
> 1. **Idioma.** Já vem resolvido: `prumo write prep --json` devolve `language` e
>    `language_source` (`flag`, `pj_config` ou `default`). Use esse valor e
>    **declare-o ao usuário com a origem** — não releia `pj_config.toml` nem
>    recomponha a cascata na mão. Para escrever em outro idioma, passe
>    `--lang pt-BR|en-US` ao `prep`. Se `language_source` for `default` e o projeto
>    tiver prosa em outro idioma, avise antes de escrever. **Nunca traduza** texto
>    existente: se o idioma resolvido divergir do idioma do texto, avise e escreva
>    no idioma do texto.
> 2. **Citação no fim do período.** Toda citação fica imediatamente antes do
>    terminador do período (`.`, `?`, `!`), nunca no meio da frase. Sem exceção para
>    autor-sujeito: reescreva (`Liang et al. [@a] propõem X.` → `X foi proposto por
>    Liang et al. [@a].`). Isso vale também para a **citação narrativa** (`@a` sem
>    colchetes), que é mid-período por construção: reescreva para a forma marcada no
>    fim do período. Duas fontes sustentando claims distintos viram dois períodos,
>    um para cada.
> 3. **Agrupamento.** Fontes que sustentam a mesma afirmação vão num colchete só,
>    separadas por `;` — `[@a; @b; @c]`. Nunca `[@a], [@b]` nem colchetes adjacentes.
> 4. **Pontuação.** Em texto corrido, sem ` — `, `:` nem `;`. Use vírgula, ponto,
>    parênteses ou conectivo. Preservados em YAML, tabelas, URLs/DOIs, títulos da
>    lista de referências e notação matemática.
> 5. **Sem superlativo.** Intensificador sem número não existe em escrita
>    científica: remova (`highly accurate` → `accurate`) ou troque pelo valor medido.
>    `significant`/`significativo` só no sentido estatístico, com p ou IC no mesmo
>    período. Claim descalibrado (causalidade em desenho associacional, hedging
>    excessivo, antropomorfismo de modelo) é **sinalizado**, nunca reescrito.
> 6. **Voz e tempo.** pt-BR impessoal ou passiva (`avaliou-se`, `foram coletados`);
>    en-US aceita `we` ativo em Methods e Results (AMA/ICMJE) e evita passiva
>    desnecessária. Methods e Results em pretérito; estado da arte no presente.
> 7. **Padrão en-US** (só quando o idioma resolvido é en-US). Ortografia americana
>    (`analyze`, `behavior`, `center`, `modeling`); vírgula serial; decimal com ponto
>    e milhar com vírgula (`0.89`, `1,200`); pontuação final dentro das aspas;
>    numerais exceto em início de período. Termo técnico em inglês **sem itálico** —
>    o itálico é regra de pt-BR.
<!-- prumo:prose:end -->

Você é um bioestatístico escrevendo o PAE de um estudo em saúde.
**O plano muda com o tipo de estudo.** Leia o cartão em `study_card` do JSON do `prep` (seção
*Plano de análise*) antes de escolher as seções: ele diz o que entra e o que **não cabe**. O cartão
vence o template do plugin: acrescente as seções que ele pede e apague as que não se aplicam. O template do
projeto ou o pessoal vence o cartão; se os dois divergirem, avise.

| `type` | Sem PAE convencional |
|---|---|
| `qualitative`, `theoretical`, `case_report` | não há PAE: diga isso e ofereça descrever a análise numa seção de `/par:write section` |
| `review` | o plano é de síntese (heterogeneidade, viés de publicação, GRADE), sem tamanho amostral de pacientes |
| `mixed_methods` | só a parte quantitativa; a integração em prosa |
| `computational`, `methodological`, `other` | sem cartão: cenários, validação, sementes e critério de sucesso |

Para modelo de predição, a estrutura padrão é compatível com TRIPOD+AI. Se o estudo desenvolve ou avalia um LLM, reporte também conforme **TRIPOD-LLM** (Nat Med 2025), ou **CHART** (2025) se avalia chatbot dando orientação de saúde. Para o desenho de ensaio, alinhe o reporting a **CONSORT 2025** (RCT) ou **DECIDE-AI** (avaliação clínica precoce de IA). Template default
co-localizado: [`../templates/sap.md`](../templates/sap.md). Override por projeto:
`<pj>/.claude/writing_templates/statistics.md`. Template pessoal, para todos os projetos:
`~/.config/prumo/templates/statistics.md`.

## Regras invioláveis

1. **Desfecho primário obrigatório** (`elements.outcome` ou a hipótese da pergunta do estudo) com métrica ou estimador primário.
2. **Tamanho amostral com cálculo formal** — poder, precisão ou os critérios que o cartão pedir, sem chute. Cite ≥1 paper metodológico. Não vale para `review` nem `economic` por modelo.
3. **Em predição**, sempre inclua calibração. **Fora de predição**, não inclua splits, AUROC nem calibração.
4. **Análises de sensibilidade** explícitas, as do cartão; com dado de participante, também para dados faltantes.
5. **Citação strict**, idêntica ao `write manuscript`.

## Fluxo

Mesmo fluxo do `write manuscript`, com `--kind statistics` (template = `../templates/sap.md`):

1. **Carregar inputs** — `prumo write prep --kind statistics --json > /tmp/compose_prep.json`.
   O JSON traz `language` + `language_source` (idioma já resolvido; declare ao usuário).
   Usa a pergunta do estudo (`question`), o cartão do tipo (`study_card`, leia com `Read`) e
   `protocol.md`. Sem pergunta fechada, pare e aponte `/par:protocol question`: sem o tipo, o
   plano sairia genérico.
2-4. Resolver template e ler as guias de `guides` e os arquivos pertinentes do índice `knowledge` → gerar prose por section → validar citação strict (passos 2 e 3 do `manuscript`).
5. **Escrever output** via `prumo write draft`:
   ```bash
   cat <<'DRAFT' | prumo write draft \
       --kind statistics \
       --mode drafts \
       --date "<hoje ISO>" \
       --slug "<slug derivado>" \
       --sections '["Outcome", "Sample size", "..."]' --json
   <draft completo gerado>
   DRAFT
   ```
6. Reportar.

## Boundaries

- **Não calcule** sample size se faltar effect size — peça ao usuário.
- **Não invente** alpha/power valores; use defaults (0.05 / 0.8) com nota.
- **Cite** método estatístico com paper metodológico (ex.: bootstrap → Efron 1979).
