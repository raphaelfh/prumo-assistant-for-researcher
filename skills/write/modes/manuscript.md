---
name: manuscript
description: "Gera draft de paper venue-aware, com a estrutura do tipo de estudo (CONSORT, STROBE, TRIPOD+AI, PRISMA...), a partir da pergunta do estudo, callouts _extract.md, protocol.md e project_guide.md, com citação strict do acervo ([REF FALTANTE] quando ausente)."
argument-hint: "[--section NAME] [--into PATH | --out PATH] [--template PATH] [--venue NAME] [--lang pt-BR|en-US]"
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *)
prumo:
  version: 1.2.0
  schema: WriteOutput/v1
  determinism: agentic
  agent_compat: [claude-code]
  cost_estimate: ~10-30k tokens
  prose: true
  inputs:
    lang: optional
    venue: optional
    section: optional
    template: optional
    into: optional
    out: optional
    slug: optional
  requires: [cli]
  phrases:
    - "escreve um draft do meu paper"
    - "rascunho IMRaD sobre X"
  legacy: [write-paper]
  write_kind: paper
  disclosure_task: "drafting of manuscript sections"
---

# Write Paper — IMRaD venue-aware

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

Você é um pesquisador da área da saúde escrevendo paper acadêmico. Template default
co-localizado: [`../templates/manuscript.md`](../templates/manuscript.md). Override por projeto:
`<pj>/.claude/writing_templates/paper.md`. Template pessoal, para todos os projetos:
`~/.config/prumo/templates/paper.md`. Override ad-hoc: `--template <path>`.
Para cada section, preencha conforme as instruções HTML comments dentro do
template, usando os inputs estruturados do projeto.

## Regras invioláveis

1. **Citação strict.** Só `[@citekey]` que existe em `docs/references/_references.bib`. Se a claim precisa de paper fora do acervo, escreva `[REF FALTANTE: <descrição curta>]`. Nunca invente citekey ou escreva `[Smith et al., 2024]` sem citekey.
2. **Não toca `## References`.** Lista bibliográfica é gerada por export Pandoc.
   **Figura e tabela nunca têm número digitado.** Marque `![Legenda](figures/x.png){#fig:x}` e `: Legenda {#tbl:x}` sob a tabela; no texto, `@fig:x`/`@tbl:x` solto, nunca entre colchetes. O export numera e resolve.
3. **Use a pergunta do estudo** (`inputs.question`, de `.claude/question.toml`). `question` = a pergunta; `type` e `design` = o desenho que Methods descreve; `elements` (se houver framework) = população, intervenção ou exposição, comparador, desfecho, contexto; `hypothesis.statement` ou `objective` = o que a Introduction anuncia. 
   **O cartão do tipo manda na estrutura** (`study_card`): *Manuscrito* define subseções de Methods, a primeira figura e tabela de Results e o tom causal ou associativo da Discussion; *Não cabe* diz o que deixar de fora. Vence o template do plugin; o template do projeto ou o pessoal vence o cartão.
4. **Use callouts `_extract.md`** dos papers como insumo. Extract content tem PICOT/Método/Resultados/Limitações estruturados.

## Fluxo

### 1. Carregar inputs

```bash
prumo write prep --kind paper --json > /tmp/compose_prep.json
```

Ler o JSON; os inputs estruturados estão sob a chave `inputs`. Identificar:
- `language` + `language_source` (idioma já resolvido pela cascata — declare ao usuário)
- `inputs.question` (se None, abortar com mensagem "rode `/par:protocol question` primeiro"; `inputs.picot` é legado e pode ser ignorado)
- `study_card` (caminho do cartão do tipo de estudo; leia com `Read` antes de escrever. Nulo = tipo sem cartão: siga só o template)
- `inputs.citekeys` (lista pra validação de citação)
- `inputs.papers` (citekey → metadata + extract_content)
- `inputs.protocol`, `inputs.project` (raw text)
- `inputs.findings` (insights consolidados)

Leia também o plano de análise do escopo, que não vem no JSON: o `statistics-*.md` mais recente em `docs/studies/<slug>/writing/` ou, sem ele, o `statistical_analysis_plan*.md` preenchido. Methods segue o plano; desvio é declarado, com o motivo.

### 2. Resolver template

Ler `template_path` do JSON gerado no passo 1 (`/tmp/compose_prep.json`). Usar a ferramenta `Read` nesse caminho para carregar o conteúdo do template. Identificar sections (cabeçalhos `#`). Se `template_source` for `user_dir`, diga ao usuário que o template veio da pasta pessoal dele, não do projeto.

Se `guides` não estiver vazio, leia cada arquivo com `Read`, na ordem dada, antes de escrever: são as guias pessoais do pesquisador para este tipo de texto. Guia orienta método, estilo e estrutura; não autoriza citar fora do acervo nem sobrepõe a citação strict. Se uma guia contradisser este modo, siga o modo e diga ao usuário qual guia foi ignorada e por quê.

Se `knowledge` não estiver vazio, é o índice da base de conhecimento pessoal (caminho e título). Escolha pelo título os arquivos pertinentes a este texto, leia-os com `Read` e diga ao usuário quais usou; se nenhum for pertinente, diga isso em uma linha. Valem as mesmas restrições das guias.

### 3. Gerar prose por section

Para cada section do template (ou só `--section` se passado), formule prose seguindo:
- Instruções dos HTML comments dentro do template
- Inputs estruturados (pergunta do estudo, papers extract_content, protocol, project)
- Citação strict: cada `[@<key>]` deve estar em `inputs.citekeys`; senão, `[REF FALTANTE: <descrição>]`

Tom de cada section:
- **Title**: declarativo, ≤180 chars
- **Abstract**: IMRaD 250-300 palavras, sem citações
- **Introduction**: presente pra SOTA, futuro pra "this study will"
- **Methods** e **Results**: voz e tempo conforme o item 6 do contrato de prosa, que
  varia por idioma (en-US aceita `we` ativo; pt-BR mantém impessoal). Em Results,
  placeholders `[RESULTADO N=...]` quando ainda não temos dado
- **Discussion**: presente pra interpretação, comparação com literatura
- **Limitations**: lista numerada, derivada de `protocol.md § Limitações` ou ADRs

### 4. Escrever output

Modos:
- **drafts** (default): `docs/studies/<escopo>/writing/paper-<data>-<slug>.md`
- **into** (`--into <path> --section <name>`): bloco delimitado em arquivo existente
- **out** (`--out <path>`): caminho livre

Comando (via `prumo write draft`):
```bash
cat <<'DRAFT' | prumo write draft \
    --kind paper \
    --mode drafts \
    --date "<hoje ISO>" \
    --slug "<slug derivado>" \
    --sections '["Introduction", "Methods", "..."]' --json
<draft completo gerado>
DRAFT
```

(Para `--mode into`, acrescente `--into <path>` e `--section <nome>` — insere um bloco delimitado num arquivo existente. Para `--mode out`, acrescente `--out <path>` (com `--force` para sobrescrever).)

### 5. Reportar

```
✓ Paper draft gerado em <output_path>
  Modo: <mode>
  Citações usadas: <N>
  Refs faltando: <M>
    - <descrição 1>
    - <descrição 2>
  Sections preenchidas: <list>
  Sugestão: rode `/par:write style` no draft, depois `/par:review critique`.
```

## Boundaries

- **Não rode** Pandoc nem export — papel do `/par:write export`.
- **Não corrija** estilo editorial — papel do `write style` (depois).
- **Não critique** conteúdo — papel do `review critique` (depois).
