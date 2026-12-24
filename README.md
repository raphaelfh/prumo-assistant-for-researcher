# PAR — prumo-assistant-for-researcher

> **Knowledge, bibliography & academic writing assistant for health research.**
> Lives between Zotero, your wiki (Markdown; Zettlr front), and your agent-host.

Plugin de pesquisa em saúde para agentes de IA: **Claude** (app Claude, aba Code, ou
Claude Code no terminal, ou o agente Claude dentro do Zed e dos IDEs JetBrains),
**Antigravity** e **ChatGPT** (Codex, no app ChatGPT ou no terminal). Serve a estudos clínicos, observacionais, experimentais (animais, bancada),
revisões, pesquisa qualitativa, computacional e teórica, e relatos de caso. Cobre cinco domínios: gerir conhecimento (wiki), gerir bibliografia
(Zotero ↔ notas), destrinchar fontes, formalizar protocolos e escrever/revisar
documentos. As mesmas skills, o mesmo CLI `prumo` e o mesmo servidor MCP em todos.

Arquitetura em [`ARCHITECTURE.md`](ARCHITECTURE.md); princípios em [`docs/constitution.md`](docs/constitution.md); decisões em [`docs/adr/`](docs/adr/); status e próximas fases em [`ROADMAP.md`](ROADMAP.md).

## Começar (sem terminal)

Escolha o agente que você já usa. Em todos, o único pré-requisito é o `uv`, que o
próprio PAR oferece instalar no primeiro uso.

| Agente | Instalar (uma vez) | Começar |
|---|---|---|
| **App Claude**, aba **Code** (plano Pro ou Max) | Cole `/plugin marketplace add raphaelfh/prumo-assistant-for-researcher` e depois `/plugin install par@prumo-assistant-for-researcher`; escolha **Instalar para você**. Pela interface: **+** → **Plugins** → **Add plugin**, endereço `raphaelfh/prumo-assistant-for-researcher`. | sessão nova → `/par:start` |
| **ChatGPT** (Codex, no app ChatGPT do Mac) | Numa conversa do Codex, peça: "rode `codex plugin marketplace add raphaelfh/prumo-assistant-for-researcher` e depois `codex plugin add par@prumo-assistant-for-researcher`" (aprove o acesso à rede). Ou, na aba **Plugins**, escolha o catálogo do PAR e clique em **+**. | reinicie o app → `$par:start` |
| **Antigravity** | Peça ao agente: "rode `git clone https://github.com/raphaelfh/prumo-assistant-for-researcher ~/.gemini/config/plugins/par`" (aprove quando ele pedir para sair do sandbox). O plugin aparece em **Customizations**, sem reiniciar. Quem tem o CLI `agy`: `agy plugin install https://github.com/raphaelfh/prumo-assistant-for-researcher`. | próxima mensagem → `/start` |
| **Zed** ou **JetBrains** (PyCharm, IntelliJ…), com o agente **Claude** pelo ACP | Instale no Claude primeiro, como na primeira linha: o agente Claude do editor lê a mesma configuração (`~/.claude`) e traz o PAR junto. Depois, no Zed: painel do agente → **+** → **Claude Agent**. No JetBrains: **AI Chat** → **Install From ACP Registry** → **Claude Agent**. | conversa nova → `/par:start` |

O `start` confere o que falta e pede seu consentimento a cada comando. Depois dele,
fale normalmente ("sincroniza minha bibliografia", "revisa este draft"): o agente
escolhe a skill.

> [!note]
> **Zed e JetBrains.** O ACP (Agent Client Protocol) é a porta pela qual esses
> editores conversam com agentes de fora; o editor não instala plugin, quem carrega
> o PAR é o agente. Use o **Claude Agent**: o **Codex** pelo ACP ainda não carrega
> as skills de plugins do Codex. Quem prefere o terminal do editor pode rodar
> `claude` nele, com o PAR completo.

**Onde funciona.** No Mac (Apple Silicon ou Intel), no Linux e no Windows pelo
WSL2, nos agentes acima. No Windows, o agente roda no terminal do WSL2, os projetos
ficam em `~/` e o Zotero fica no Windows; ligue `networkingMode=mirrored` no
`%USERPROFILE%\.wslconfig` (Windows 11 22H2 ou mais novo) para o PAR alcançar o
Zotero. Sem rede espelhada, aponte o endereço em `~/.config/prumo/config.toml`
(`[zotero] base = "http://<endereço>:23119"`). Num chat web (claude.ai,
chatgpt.com) ou no Cowork, só o julgamento sobre texto colado (por exemplo, a
revisão crítica) é garantido. Windows fora do WSL: sem suporte.

Passo a passo em linguagem simples:
[`docs/onboarding-pesquisador.md`](docs/onboarding-pesquisador.md).

## Conteúdo

### Skills

<!-- prumo:skills-table:begin -->
| Você diz | Invocação | O que faz |
|---|---|---|
| "resuma o paper X" | `/par:paper extract` | Extrai conteúdo estruturado do PDF de um paper (TL;DR, Problema com PICOT, Método, Resultados, Limitações) e escreve em callout delimitado em docs/references/papers/<citekey>/_extract.md. Pressupõe /par:paper library sync executado + symlinks via prumo paper sync-pdfs. |
| "sincroniza minha bibliografia" | `/par:paper library` | Gerencia o acervo bibliográfico do pj_* (docs/references/): sincroniza .bib do Zotero/BBT, atualiza grafo de citação passivo, marca paper principal, lista bibliografia, busca por palavra-chave, vê quem cita quem, audita consistência .bib↔notas. |
| "as referências batem com o que eu afirmo?" | `/par:paper support` | Classifica se cada citação de uma página sustenta a frase que a cita (Fully/Partially/Unsubstantiated/No-source) com o subagent verifier lendo o PDF — SINALIZA apenas, nunca edita nem bloqueia. Roda `prumo paper verify-refs` antes (base determinística: existência/retração/título). |
| "gera o projeto CEP" | `/par:protocol cep` | Rascunha projeto pra CEP/CONEP via Plataforma Brasil, ou pra CEUA em pesquisa com animais (não prevê o parecer), a partir da pergunta do estudo, protocol.md e acervo — estrutura formal (Resumo, Pergunta, Justificativa, Hipótese ou Objetivo, Participantes, Métodos, Riscos, TCLE, Cronograma, Orçamento, Conformidade). Diz quando o CEP é dispensável. Citação strict. Linguagem acessível no Resumo. |
| "quais lacunas existem sobre X" | `/par:protocol gaps` | Antes de fechar a pergunta do estudo: busca na literatura e nos registros o que já se sabe, as lacunas e as tendências do tema, compara de 2 a 4 perguntas candidatas pelo FINER (factível, interessante, nova, ética, relevante) e arquiva a síntese como finding em docs/studies/<slug>/notes/. Orienta, não bloqueia. Não é revisão sistemática. |
| "fecha a PICOT" | `/par:protocol picot` | Apelido de `question` (ADR-0041): a PICOT agora é um dos frameworks opcionais da pergunta do estudo. Leia modes/question.md e siga-o. |
| "fecha a pergunta do estudo" | `/par:protocol question` | Fecha, propaga e versiona a pergunta do estudo em qualquer desenho de pesquisa em saúde (clínico, experimental, observacional, predição, revisão, qualitativo, métodos mistos, econômico, computacional, teórico, metodológico, relato de caso). PICOT, PECO, PCC, PICo, SPIDER e outros entram como estrutura opcional. Grava .claude/question.toml (QuestionSpec/v1), blocos em protocol.md e project_guide.md e ADR append-only quando muda. |
| "gera o plano de análise estatística" | `/par:protocol sap` | Gera Plano de Análise Estatística (PAE) — outcome operacional, sample size justification, métricas primárias/secundárias, sensitivity analyses. As seções seguem o tipo de estudo (ensaio, observacional, predição, revisão...). Usa o desfecho e as métricas da pergunta do estudo e protocol.md. Rascunho que referencia TRIPOD+AI/SPIRIT-AI, TRIPOD-LLM quando o pipeline usa LLM e CONSORT 2025/DECIDE-AI conforme o desenho; conformidade final é do estatístico. |
| "revisa este draft" | `/par:review critique` | Simula revisão crítica de draft acadêmico (paper, capítulo, grant, proposta) produzindo feedback estruturado por seção com forças, fraquezas, claims sem evidência e sugestões acionáveis. Aplica mental model adequado (TRIPOD+AI / TRIPOD-LLM / DECIDE-AI / CLAIM / CONSORT 2025 / PRISMA / STROBE). |
| "reconcilia os eventos ambíguos da revisão" | `/par:review reconcile` | Reconcilia eventos ambíguos do round-trip de revisão (unanchored/ambiguous/non-identity) propondo marcas CriticMarkup pendentes no worklist via prumo — o humano decide com `prumo write review apply`. NUNCA propõe/move/cunha citação (citação é decisão humana). |
| — | `/par:start` | Porta de entrada do par: instala o que falta e roteia para a skill e o modo certos (paper, wiki, protocol, write, review). |
| "adiciona esta fonte ao wiki" | `/par:wiki ingest` | Ingere fonte nova (paper, blog, tutorial, doc, slide, video, transcript, decisão) no wiki de um pj_* ativo. Cria a nota da fonte (type: source) em docs/studies/<escopo>/notes/, atualiza docs/_index.md, anexa em docs/_log.md, reindexa qmd. Para papers DOI/arXiv delega a /par:paper library. |
| "audita o wiki" | `/par:wiki lint` | Health-check do wiki de um pj_*: detecta páginas órfãs, citekeys quebradas, contradições, stale claims, conceitos sem página, links mortos, prefixo de log inválido, múltiplos role:primary. Gera relatório timestamped como finding (type: finding) em docs/studies/<slug>/notes/_lint_<data>.md. |
| "o que a literatura diz sobre X" | `/par:wiki query` | Responde pergunta ancorada no wiki do pj_* (docs/ + docs/references/) usando qmd + leitura de páginas, sempre com citações ([[wikilinks]] e [@citekeys]). Oferece arquivar a resposta como finding (type: finding) em docs/studies/<slug>/notes/ quando útil. NÃO é para perguntas de código. |
| "me ensina X" | `/par:wiki study` | Conduz sessão Socrática de estudo em 5 steps (Recall → Anchor → Connect → Apply → Reflect) ancorada nas fontes do projeto (wiki + acervo). Sessão curta (15-25 min) com citação strict. Log estruturado em docs/studies/<slug>/notes/. No Reflect, oferece arquivar insight como finding. |
| "gera a declaração de uso de IA" | `/par:write disclosure` | Gera a declaração de uso de IA do projeto a partir da proveniência gravada nos artefatos (determinístico, pt ou en). |
| "exporta o docx para o coautor revisar" | `/par:write export` | Gera o docx do manuscrito com citações vivas do Zotero: travado para a rodada de revisão do coautor, ou final para editar no Word com o Zotero. |
| "escreve um draft do meu paper" | `/par:write manuscript` | Gera draft de paper venue-aware, com a estrutura do tipo de estudo (CONSORT, STROBE, TRIPOD+AI, PRISMA...), a partir da pergunta do estudo, callouts _extract.md, protocol.md e project_guide.md, com citação strict do acervo ([REF FALTANTE] quando ausente). |
| "escreve essa seção" | `/par:write section` | Gera prose acadêmica genérica quando o usuário tem texto-base ou só uma seção isolada e não cabe em paper/CEP/statistics. Aceita --seed, --section, --template. Citação strict do acervo. |
| "aplica as convenções de escrita científica" | `/par:write style` | Aplica convenções editoriais de escrita científica em drafts Markdown/Quarto/Pandoc, em pt-BR ou inglês americano (idioma resolvido por cascata, default en-US) — citação sempre imediatamente antes do ponto final, múltiplas citações num único colchete ([@a; @b]), pontuação sem travessão/dois-pontos/ponto-e-vírgula em texto corrido, remoção de superlativo, economia lexical, coesão entre períodos. Mexe na forma, não na substância; o diff confere as citações, o sentido fica para o autor revisar. |
<!-- prumo:skills-table:end -->

### MCP

- **`prumo`** — servidor MCP do PAR, sempre pelo lançador `shims/prumo mcp serve`. As tools aparecem como `mcp__plugin_par_prumo__*` no Claude e `mcp__prumo__*` no Codex. Não há nada a instalar além do `uv`.

qmd é CLI opcional (ver [Pré-requisitos externos](#pré-requisitos-externos)); não há servidor MCP do qmd no plugin.

## Como o plugin roda

O CLI `prumo` vem no plugin: o lançador `shims/prumo` roda o código da raiz do
plugin num ambiente montado pelo `uv` a partir do `uv.lock` (na 1ª vez, cerca de
60 MB em `~/.cache/prumo`), sem instalar nada no sistema. Cada agente lê o próprio
manifesto, todos apontando para as mesmas `skills/` e o mesmo lançador:

| Agente | Manifesto | Servidor MCP | Skills aparecem como |
|---|---|---|---|
| Claude (inclusive Zed e JetBrains pelo ACP) | `.claude-plugin/` | `.mcp.json` | `/par:<skill>` |
| ChatGPT / Codex | `.codex-plugin/`, catálogo em `.agents/plugins/` | `mcp.json` | `$par:<skill>` |
| Antigravity | `.antigravity-plugin/` | `mcp_config.json` | `/<skill>` |

## Pré-requisitos externos

O plugin orquestra ferramentas que vivem fora do pacote Python. Rode
`prumo doctor` a qualquer momento para checar o estado delas.

| Dependência | Necessária para | Como instalar / habilitar |
|---|---|---|
| **`uv`** | o CLI `prumo` e o servidor MCP do PAR (o lançador monta o ambiente com ele) | Instalador oficial em [docs.astral.sh/uv](https://docs.astral.sh/uv/); o `/par:start` oferece instalar. Sem versão mínima a decorar: o PAR avisa se o seu for antigo e diz como atualizar. |
| **`qmd`** (CLI de busca, opcional) | busca semântica em `/par:wiki query`, `/par:wiki ingest`, `/par:wiki study` | `npm install -g @tobilu/qmd` (repo: [github.com/tobi/qmd](https://github.com/tobi/qmd)). Precisa estar no `PATH`. É CLI: não há servidor MCP do qmd no plugin. |
| **Zotero 9+ e Better BibTeX ≥ 9.0.65** | `paper connect`; vínculo das citações no `write export --to docx` | Abra o Zotero com o [Better BibTeX](https://retorque.re/zotero-better-bibtex/) instalado (`.xpi`). O PAR fala com ele em `127.0.0.1:23119` e não precisa da opção 'Allow other applications'. Sem o Zotero, o resto do PAR funciona, e o docx sai com as citações sem vínculo. |
| **Pandoc ≥ 3.8.2** | `write export`, `write compose` | macOS: `brew install pandoc` (ou o Zettlr, cujo pandoc o PAR usa quando não há um no PATH); Linux: pacote oficial em https://github.com/jgm/pandoc/releases (o do apt costuma ser antigo); confira com `prumo doctor`. |

> [!tip]
> `prumo doctor` lista o estado de cada dependência (`✓` presente / `○` ausente)
> com a dica de instalação. Dependência ausente é apenas um aviso — não impede
> o uso das partes do plugin que não dependem dela.

> [!note]
> Por padrão o prumo fala com o Zotero em `http://127.0.0.1:23119`.
> `PRUMO_ZOTERO_BASE` (ex.: `export PRUMO_ZOTERO_BASE=http://localhost:23200`)
> é variável de dev: o servidor MCP aberto pelo app não herda variáveis do
> perfil do shell.

## Pressupostos de projeto

Este plugin assume a estrutura de projeto `pj_*`, com `docs/` como raiz única de leitura:

```
pj_<nome>/
├── .claude/                pj_config.toml = sentinela do projeto
├── build/exports/          reviews/<slug>/ — saída de máquina, gitignored
└── docs/                   raiz única de leitura
    ├── _index.md, _log.md, project_guide.md, templates/
    ├── references/          DO PROJETO — _references.bib, _index.md, .gitignore,
    │                        papers/<citekey>/, pdfs/<citekey>.pdf
    └── studies/<slug>/      O ESCOPO — notes/, writing/, decisions/
```

Camadas opcionais com gatilho (`prumo add <módulo>`): `code`, `data`, `notebooks` (marimo `.py` ou Jupyter `.ipynb`), `ml`, `protocol` (aceita `clinical` como apelido). Detalhes em [`docs/Research Project Structure.md`](docs/Research%20Project%20Structure.md).

## Stack implícita

- **Tabular:** Polars/pandas, Pandera, scikit-learn `Pipeline`; opcional XGBoost/LightGBM
- **Deep learning:** PyTorch Lightning + timm + TorchMetrics + albumentations
- **Visualização:** seaborn + matplotlib (padrão de publicação); Plotly apenas em dashboards
- **Bibliografia:** Zotero + Better BibTeX (auto-export do `.bib`); notas e PDFs sincronizados pelo `prumo paper`

## Releases

- Histórico completo em [`CHANGELOG.md`](CHANGELOG.md).
- Política de versionamento e processo de release em [`RELEASING.md`](RELEASING.md).

**Atualizar.** Depois de atualizar, abra uma sessão nova.

| Agente | Automático? | Manual |
|---|---|---|
| Claude (app, terminal, Zed e JetBrains pelo ACP) | Sim, nos projetos `pj_*` criados ou atualizados a partir da 0.71.0 (o `.claude/settings.json` do projeto liga o `autoUpdate` do catálogo). Para valer em qualquer pasta, ligue a atualização automática do catálogo `prumo-assistant-for-researcher` em `/plugin` → **Marketplaces**. | + → **Plugins** → atualizar, ou `claude plugin marketplace update prumo-assistant-for-researcher` |
| ChatGPT (Codex) | Sim: a cada abertura do app ChatGPT ou do `codex`, o Codex confere o catálogo do GitHub e reinstala o PAR se houver versão nova. Com o app aberto por dias, feche e abra de novo. | `codex plugin marketplace upgrade`, ou `/plugins` → catálogo do PAR → Ctrl+U |
| Antigravity | Não: só os plugins da loja oficial do Antigravity se atualizam sozinhos, e o PAR entra por clone do GitHub. | Peça ao agente: "rode `git -C ~/.gemini/config/plugins/par pull`" (ou `agy plugin install` de novo) |

### Projetos criados por versões antigas

Atualizar o PAR é só aceitar a atualização do plugin (automática, ou em + →
Plugins). Um projeto `pj_*` não guarda cópia de nada que o plugin traz:
skills, agents, scripts do CLI e instruções do plugin vêm sempre da versão
instalada. O `/par:start` (via `prumo doctor`) aponta as cópias que sobraram de
versões antigas e as referências obsoletas nas instruções do projeto; o `prumo
update` move as cópias para `.prumo/legacy-copies/`, sem apagar nada, e as
linhas obsoletas o agente oferece editar.

## Desinstalar

No Claude: `/plugin uninstall par`. No Codex: `codex plugin remove par@prumo-assistant-for-researcher`.
No Antigravity: **Customizations** → `par` → desinstalar (ou `rm -rf ~/.gemini/config/plugins/par`). Depois, em qualquer um: `rm -rf ~/.cache/prumo`.

Só se nada mais os usa: `uv cache clean` e `uv python uninstall 3.12` (cerca
de 70 MB).

## Licença

MIT — ver [LICENSE](LICENSE).
