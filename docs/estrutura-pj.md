# Estrutura de um projeto `pj_*`

`prumo init` cria o núcleo; `prumo add <módulo>` acrescenta o resto quando fizer falta.

```
pj_<nome>/
├── AGENTS.md, CLAUDE.md         instruções do projeto
├── .claude/pj_config.toml       marca a raiz do projeto
├── .claude/question.toml        pergunta do estudo (`protocol question`)
├── build/exports/               docx e pdf exportados (fora do git)
├── reviews/<slug>/              estado da revisão docx ↔ CriticMarkup
└── docs/                        raiz única de leitura
    ├── _index.md, _log.md       catálogo e diário do wiki
    ├── project_guide.md         objetivo, hipótese, perguntas
    ├── references/              _references.bib, papers/<citekey>/, pdfs/
    └── studies/<slug>/          o escopo de um estudo
        ├── notes/               prosa e achados (`type: finding`)
        ├── writing/             drafts, protocolo, plano de análise
        ├── decisions/           decisões do estudo
        ├── feedback/            retorno que pede resposta (sob demanda)
        └── submissions/<destino>/  pacotes enviados, por rodada (sob demanda)
```

## Módulos

| Módulo | Traz | Quando |
|---|---|---|
| `code` | pacote em `src/<pkg>/`, `tests/`, `pyproject.toml` | o projeto terá código Python |
| `data` | `content/01_raw/` (só leitura), `content/02_processed/` | entra o primeiro dataset |
| `notebooks` | `notebooks/<estudo>/`, numerados por etapa | primeira análise exploratória |
| `ml` | regras de modelagem e `experiments/` (aplica `code`) | vai treinar modelos |
| `protocol` | `writing/protocol.md` e dicionário de dados | estudo com protocolo formal |

## Onde o código mora

| O quê | Onde |
|---|---|
| Usado por dois ou mais estudos | `src/<pkg>/<modulo>.py` |
| De um estudo só | `src/<pkg>/<estudo>/<modulo>.py` |
| Notebook | `notebooks/<estudo>/` |
| Prosa, draft, decisão | `docs/studies/<slug>/` |

O `<estudo>` é o slug sem o prefixo numérico (`01_estudo` vira `estudo`). Import resolve por
`uv sync`; não crie `scripts/` nem mexa em `sys.path`.
