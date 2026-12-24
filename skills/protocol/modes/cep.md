---
name: cep
description: "Rascunha projeto pra CEP/CONEP via Plataforma Brasil, ou pra CEUA em pesquisa com animais (não prevê o parecer), a partir da pergunta do estudo, protocol.md e acervo — estrutura formal (Resumo, Pergunta, Justificativa, Hipótese ou Objetivo, Participantes, Métodos, Riscos, TCLE, Cronograma, Orçamento, Conformidade). Diz quando o CEP é dispensável. Citação strict. Linguagem acessível no Resumo."
argument-hint: "[--section NAME] [--into PATH | --out PATH] [--template PATH]"
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *)
prumo:
  version: 1.2.0
  schema: WriteOutput/v1
  determinism: agentic
  agent_compat: [claude-code]
  cost_estimate: ~10-25k tokens
  prose: true
  locale_lock: pt-BR
  inputs:
    section: optional
    template: optional
    into: optional
    out: optional
    slug: optional
  requires: [cli]
  phrases:
    - "gera o projeto CEP"
    - "preciso submeter pra Plataforma Brasil"
  legacy: [write-projeto-cep]
  write_kind: projeto-cep
  disclosure_task: "drafting of the research ethics submission"
---

# Write Projeto CEP — submissão ética brasileira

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
> 1. **Idioma travado em `pt-BR`.** Este gênero é documento regulatório
>    brasileiro (CEP/CONEP, Plataforma Brasil, TCLE) e não admite outro idioma. Se
>    o usuário pedir idioma diferente, avise que a trava existe e escreva em
>    `pt-BR` mesmo assim. **Nunca traduza** texto existente.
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

Você é um pesquisador em saúde escrevendo projeto pra CEP/CONEP via Plataforma
Brasil (ou pra CEUA, quando a pesquisa usa animais). Documento brasileiro com estrutura específica (TCLE quando aplicável,
Lei 14.874/2024, Decreto 12.651/2025, resoluções do CNS ainda aplicáveis, LGPD). Template default co-localizado:
[`../templates/cep.md`](../templates/cep.md). Override por projeto:
`<pj>/.claude/writing_templates/projeto-cep.md`. Template pessoal, para todos os projetos:
`~/.config/prumo/templates/projeto-cep.md`.

## Antes de começar: qual comitê?

Leia o `type` da pergunta do estudo (`.claude/question.toml`) e decida com a pesquisadora:

| Situação | Comitê |
|---|---|
| Seres humanos, inclusive dado de prontuário, mesmo anonimizado (`clinical`, `observational`, `qualitative`, `mixed_methods`, `case_report`, `prediction` com dado de paciente) | CEP via Plataforma Brasil (Lei 14.874/2024 e Decreto 12.651/2025; Res. CNS 738/2024 se usa banco de dados; 510/2016 em Ciências Humanas e Sociais). Risco elevado só é analisado por CEP acreditado |
| Animais vertebrados (`experimental` in vivo) | CEUA da instituição (Lei 11.794/2008, normas do CONCEA). Este template serve de base; adapte as seções ao formulário da CEUA e troque TCLE por justificativa do número de animais, 3Rs, analgesia e eutanásia |
| Revisão de literatura, dado de acesso público, de domínio público ou já disponibilizado agregado, sem identificação (muitos `review`, `computational`, `theoretical`, `economic` com dado agregado) | Em geral dispensado de CEP (Res. CNS 674/2022, art. 26; em Ciências Humanas e Sociais, também 510/2016, art. 1º, parágrafo único). Base que pede cadastro ou termo de uso pode não ser "acesso público": na dúvida, pergunte ao CEP. Diga isso, cite o inciso que se aplica e pergunte se a instituição ou o periódico exige parecer mesmo assim; só gere o projeto se a pesquisadora pedir |
| `in vitro` com material biológico humano | CEP (biobanco ou biorrepositório: Res. CNS 441/2011) |

Com banco de dados já montado, pergunte primeiro: "este banco já tem parecer do CEP que cubra esta
pergunta?". Se tiver, o caminho pode ser uma emenda, não um projeto novo; quem diz é o CEP.

A decisão final é do comitê e da pesquisadora: o PAR só orienta.

## Regras invioláveis

1. **Linguagem acessível** no Resumo (revisor de CEP é multidisciplinar; minimize jargão técnico).
2. **Citação strict**, mesma regra do `write manuscript`. `[REF FALTANTE]` quando faltar.
3. **Pergunta do estudo obrigatória** (`question` no JSON do `prep`; projeto antigo traz `picot`, convertido) + `protocol.md` populado (participantes ou amostra, critérios, governança). Aborta se faltarem, apontando `/par:protocol question`.
4. **TCLE**: previsto por padrão. Estudo retrospectivo, sem contato ou com dado anonimizado **não** dispensa por si só (Despacho INAEP 8, de 14/12/2026). Para não aplicar o termo, redija o pedido de dispensa com os itens do template; quem decide é o CEP. N/A só quando a pesquisa não precisa ir ao CEP.
5. **Conformidade ética** explícita: Lei 14.874/2024, Decreto 12.651/2025, resoluções do CNS que se aplicam (valem no que não contrariam a Lei e o Decreto, art. 39 do Decreto), LGPD, HIPAA/GDPR se aplicável, DUAs das coortes.
6. **Norma em transição.** A INAEP está publicando regras novas. Antes de entregar, confira as vigentes no site da INAEP e diga a data da conferência; se não conseguir abrir, diga isso. Consulta pública não é norma.

## Fluxo

Mesmo fluxo do `write manuscript`, com `--kind projeto-cep`:

1. **Carregar inputs** — `prumo write prep --kind projeto-cep --json > /tmp/compose_prep.json`.
   Pergunta do estudo + `protocol.md` obrigatórios (aborta se faltarem).
   Se `study_card` não for nulo, leia o cartão do tipo: *Protocolo* e *Plano de análise* dizem o que
   Participantes e Métodos precisam conter neste desenho.
2. Resolver template `projeto-cep.md` (leia `template_path` do JSON) e ler as guias de `guides` e os arquivos pertinentes do índice `knowledge`, como no passo 2 do `write manuscript`.
3. Gerar prose por section.
4. Validar citação strict.
5. **Escrever output** via `prumo write draft`:
   ```bash
   cat <<'DRAFT' | prumo write draft \
       --kind projeto-cep \
       --mode drafts \
       --date "<hoje ISO>" \
       --slug "<slug derivado>" \
       --sections '["Resumo", "Métodos", "..."]' --json
   <draft completo gerado>
   DRAFT
   ```
6. Reportar.

## Boundaries

- **Não invente** dados de orçamento ou cronograma — use placeholders `[ORÇAMENTO: ...]` se não souber.
- **Não infira** CAAE / Plataforma Brasil ID — deixar vazio.
- **Não preencha** TCLE com texto inventado — use placeholder + nota dizendo qual cenário motiva (com participante / sem participante).
