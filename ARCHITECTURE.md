# Architecture

> Documento de orientação para quem chega novo ao repo: **o quê** e **onde**. Os **porquês** moram em [`docs/constitution.md`](docs/constitution.md) (princípios) e [`docs/adr/`](docs/adr/) (decisões registradas). Status e fases em [`ROADMAP.md`](ROADMAP.md); histórico narrativo em [`CHANGELOG.md`](CHANGELOG.md).

## Tagline e escopo

> **PAR (prumo-assistant-for-researcher)** — Knowledge, bibliography & academic writing assistant for scientific research. Lives between Zotero, your wiki (Markdown; Zettlr front), and your agent-host.

**É:** um assistente de pesquisa pra pesquisador. Cobre gerir conhecimento (wiki), gerir bibliografia (Zotero ↔ notas), formalizar (escrever e/ou revisar) protocolos e templates, capturar fontes e escrever documentos (export docx + revisão crítica).

**Não é:** uma IDE de código, um framework de modelagem, um runner de pipelines de dados.

## Princípios

Os princípios não-negociáveis (lógica em um lugar só, determinístico antes de agêntico, skills universais, forward-only schemas, provenance, YAGNI, derivados gerados) estão na [`docs/constitution.md`](docs/constitution.md) — fonte única, numeração romana I–VII, com processo formal de emenda. Este arquivo não os duplica.

## Cinco domínios + core

```
┌──────────────┐ ┌──────────────┐ ┌────────────┐ ┌──────────────┐ ┌──────────────┐
│ 📚 paper     │ │ 🧠 wiki      │ │ 📥 capture │ │ 🧪 protocol  │ │ ✍️ write      │
│ (Zotero+BBT) │ │ (Markdown)†  │ │ (router)   │ │(pergunta+ADR)│ │ (Pandoc/Typst)│
│              │ │              │ │            │ │              │ │              │
│ sync · graph │ │ lint · index │ │ capture    │ │ propagate    │ │ export       │
│ find · lint  │ │ stats        │ │ <input>    │ │ diff         │ │ compose      │
│ verify-refs  │ │              │ │            │ │              │ │              │
│ set-primary  │ │              │ │            │ │              │ │ list-styles  │
│ sync-pdfs    │ │              │ │            │ │              │ │ extract-     │
│ migrate-     │ │              │ │            │ │              │ │   comments   │
│  layout      │ │              │ │            │ │              │ │ disclosure   │
│              │ │              │ │            │ │              │ │ list-        │
│              │ │              │ │            │ │              │ │   templates  │
│              │ │              │ │            │ │              │ │zettlr-profile│
│              │ │              │ │            │ │              │ │              │
└──────┬───────┘ └──────┬───────┘ └─────┬──────┘ └──────┬───────┘ └──────┬───────┘
       └────────────────┴───────────────┼────────────────┴────────────────┘
                                 ┌──────▼──────┐
                                 │   prumo     │  ← CLI (Typer); raiz: init ·
                                 │             │     doctor · update · status · validate · skills · add · mcp (+ capture)
                                 └──────┬──────┘
                                 ┌──────▼──────────────────────┐
                                 │ core/ (transversal)         │
                                 │ bib · csl · markdown ·      │
                                 │ citations · skills · paths ·│
                                 │ cli_op · output · deps ·    │
                                 │ note_paths · scaffold ·     │
                                 │ config · project_rules ·    │
                                 │ provenance*                 │
                                 └─────────────────────────────┘
```

\* `core/provenance.py` está desenhado mas ainda não ligado em todos os produtores — ver constitution V e ROADMAP.

† front do wiki: Zettlr — domínio `wiki` é flavor-agnóstico (lê Markdown puro), ver ROADMAP.

## Layout do repositório

```
prumo-assistant-for-researcher/
├── pyproject.toml             ← entry point: prumo = par.cli:app;
│                                 force-include: templates/ e skills/ no wheel (ADR-0002)
├── AGENTS.md / CLAUDE.md      ← guia do repo pra agentes (CLAUDE.md só importa o AGENTS.md)
├── Makefile                   ← `make check`: lint, formato e tipos
├── .claude/rules/             ← regras modulares (code, release)
├── ARCHITECTURE.md            ← este arquivo (what/where)
├── ROADMAP.md · CHANGELOG.md · RELEASING.md · README.md · CITATION.cff · LICENSE
│
├── .claude-plugin/            ← plugin.json + marketplace.json (self-hosting, ADR-0010)
├── .mcp.json                  ← servidor MCP `prumo` do plugin no Claude, via `shims/prumo`
├── .antigravity-plugin/ · mcp_config.json        ← manifesto e MCP do Antigravity (ADR-0040)
├── .codex-plugin/ · mcp.json · .agents/plugins/  ← manifesto, MCP e catálogo do Codex/ChatGPT (ADR-0040)
├── shims/                     ← lançador do CLI, único arquivo
├── hooks/                     ← SessionStart: PATH do lançador · mods/: painel de etapas do projeto e pergunta do estudo no system prompt (ADR-0039, ADR-0043)
├── types/                     ← contrato de $.state dos mods (plugin.json "types")
├── .github/
│   ├── workflows/             ← ci.yml (lint+types+test+índices) · validate-manifests.yml
│   ├── schemas/               ← schemas vivos do validador de plugin (ADR-0010)
│   └── scripts/               ← sync_manifest_version.py · validate_manifests.py · gen_indexes.py
│
├── src/par/
│   ├── _version.py            ← FONTE ÚNICA de versão (constitution VII)
│   ├── __init__.py            ← hierarquia de exceções (PrumoError + cross-cutting;
│                                 bases por domínio em domains/<X>/errors.py)
│   ├── api.py                 ← Python API pública (SemVer)
│   ├── cli.py                 ← Typer root: init · doctor · update · status · validate · skills · add · mcp (+ capture)
│   ├── mcp_server.py          ← servidor MCP local (stdio) `prumo`; vive no TOPO
│                                 do pacote por design (nunca em domains/) — importa
│                                 domains/ livremente (ADR-0017)
│   ├── status.py              ← `prumo status`: compõe leituras de domínios e só lê o
│                                 disco; mesmo precedente do mcp_server (ADR-0017)
│   ├── contracts.py           ← `prumo validate`: registry dos contratos devolvidos por subagents
│   ├── _filters/              ← filtros Lua vendorados do Pandoc (crossref.lua, zotero_live_docx.lua)
│   ├── core/                  ← transversal; NUNCA importa domains/ (ADR-0005)
│   └── domains/               ← paper · wiki · capture · protocol · write
│       └── <X>/               ← cli.py + api.py + <op>.py + schemas/v1.py
│                                 + errors.py (write, paper) (ADR-0006);
│                                 exceção: capture é mínimo (cli.py + route.py, sem api/schemas)
│
├── skills/                    ← start + 5 skills por domínio; cada uma com modes/<modo>.md
│                                 (frontmatter = única metadata, ADR-0003, ADR-0032)
├── agents/                    ← subagents read-only: reader · verifier · reviewer (ADR-0033);
│                                 force-include no wheel; lido da raiz do plugin; `init` não copia
├── rules/AGENTS.md            ← regras do plugin no Antigravity, bloco gerado (ADR-0050)
├── templates/
│   ├── pj_base/               ← núcleo mínimo copiado por `prumo init`
│   ├── modules/             ← overlays opt-in (`prumo add`), self-describing (_module.toml):
│   │   {protocol,ml,data,notebooks,code}/ — `code` traz o pacote instalável (ADR-0027);
│   │   `requires` aplica dependências antes (`ml` → `code`, ADR-0047)
│   └── notebook_kinds/      ← modelos por tipo do `prumo add notebook` (eda, prep, model,
│                               figures); fora do payload dos módulos (core/notebooks.py)
│
├── tests/unit/                ← espelha domains/ 1:1
└── docs/                      ← vault Markdown: constitution · adr/ ·
    └── superpowers/           ← specs/ (não-perecíveis) + plans/ + plans/archive/
```

## Como dados fluem (caso típico: extrair um paper)

```
/par:paper extract @smith2024
        ▼
Claude Code carrega skills/paper/SKILL.md, que manda ler skills/paper/modes/extract.md
        ▼
A skill valida pré-requisitos (Bash), lê config (core/config.py),
despacha o subagent `reader` (agents/reader.md), que lê o PDF com Read
        ▼
O reader grava via `prumo paper extract`: o JSON é validado por PaperCallout/v1 e aplicado pelo backend determinístico
(domains/paper/callout.py) dentro do bloco delimitado (ADR-0009) em
docs/references/papers/smith2024/_extract.md  — layout α (ADR-0008)
        ▼
_meta.md ganha extracted_* (staleness por hash) e o bloco `_meta` de proveniência (Princípio V)
```

## Como contribuir

1. **Modo novo:** crie `skills/<skill>/modes/<modo>.md` com frontmatter rico (`prumo:`, inclusive `phrases`); não precisa tocar Python. Rode `uv run python .github/scripts/gen_indexes.py` — ele deriva o frontmatter e a tabela frase → modo da skill. Renomear um modo exige manter o nome anterior em `prumo.legacy` (ADR-0032).
2. **Comando determinístico novo:** `domains/<X>/<op>.py` + exposição em `domains/<X>/cli.py` (via `cli_run`) + re-export em `domains/<X>/api.py` + teste em `tests/unit/<X>/test_<op>.py`.
3. **Host novo (Cursor, Codex, ...):** adapter fino criado junto com o 1º host novo (trigger 3.0). Skills universais: zero mudança.
4. **Decisão estrutural:** registre em `docs/adr/adr-NNNN-slug.md` e cite no PR.

## Glossário rápido

- **Skill** — porta de um domínio (`paper`, `wiki`, `protocol`, `write`, `review`) empacotada como `SKILL.md` universal; `start` é o roteador.
- **Modo** — uma capability dentro da skill (`paper extract`), em `modes/<modo>.md`; é o que o pesquisador invoca.
- **`pj_*`** — projeto de pesquisa do usuário; vault Zettlr + `.claude/` scaffoldado por `prumo init`.
- **Determinismo** — `agentic` | `deterministic` | `hybrid` (frontmatter `prumo.determinism`).
- **Layout α** — `docs/references/papers/<citekey>/` com `_meta` e `_extract` (ADR-0008); `_annotations` e `note__*` como legado legível (ADR-0037).
- **Bloco delimitado** — região machine-owned `<!-- x:begin -->…<!-- x:end -->` (ADR-0009).
- **Pasta do usuário** — `~/.config/prumo/`, opcional: base de conhecimento pessoal fora de qualquer repo. O PAR reconhece `templates/<kind>.md` e `guides/<kind>/`; o resto é consulta livre das skills. Achada por `core/paths.py::user_dir` (ADR-0045). O `config.toml` dali guarda só o que é da máquina (`[zotero].base`, ADR-0051).
- **WSL2** — o PAR roda dentro do WSL2 com o Zotero no Windows; a fronteira de caminhos (`C:\` ↔ `/mnt/c/`, UNC `\\wsl.localhost\…`) mora só em `core/wsl.py` (ADR-0051).
