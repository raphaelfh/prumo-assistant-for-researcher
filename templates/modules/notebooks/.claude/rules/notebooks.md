---
paths:
  - "notebooks/**"
---

# Notebooks (módulo `notebooks`)

Notebook mora em `notebooks/<escopo>/`, fora de `docs/`. O escopo é o slug de `docs/studies/<slug>/` sem o
prefixo numérico e com `-` virando `_` (`01_estudo` vira `estudo`), igual ao subpacote em `src/<pacote>/`.

## Criar

```bash
prumo add notebook <nome> --kind eda|prep|model|figures [--scope <slug>] [--question "..."]
```

O comando escolhe o número, copia o modelo e atualiza o índice; copiar à mão deixa os dois errados. A ordem
dos números é a de execução.

| Faixa | Tipo | Para quê |
|---|---|---|
| 00–09 | `eda` | esquema, agregados, distribuições |
| 10–19 | `prep` | `content/01_raw/` → contrato → `content/02_processed/` |
| 20–29 | `model` | ajuste e rodada em `experiments/` (módulo `ml`) |
| 30–39 | `figures` | figuras e tabelas do manuscrito, a partir de uma rodada |

O padrão é marimo (`.py`), que dá diff legível e não guarda saída. Jupyter (`.ipynb`) também vale: `--ipynb`
com `--kind eda`. Notebook herdado não precisa ser convertido; se valer a pena:
`uv run marimo convert notebooks/<escopo>/00_velho.ipynb -o notebooks/<escopo>/01_velho.py`.

## Cabeçalho e índice

Todo notebook começa com três linhas, na docstring do `.py` ou na primeira célula markdown do `.ipynb`:

```python
"""
Pergunta: qual a distribuição da idade por desfecho?
Entrada: content/02_processed/coorte.parquet
Saída: nenhuma
"""
```

Mudou o que o notebook faz, mude o cabeçalho: dele sai o índice em `notebooks/<escopo>/README.md`, entre os
marcadores `prumo:notebooks`. Não edite dentro do bloco; `prumo update` o refaz e `prumo doctor` acusa o que
estiver fora do padrão.

## Rodar

```bash
uv run marimo edit --no-token notebooks/<escopo>/00_exploracao.py   # editor
uv run marimo run notebooks/<escopo>/00_exploracao.py               # só leitura
```

O marimo vem no grupo `dev` do módulo `code`; sem o módulo, `uvx marimo edit <arquivo>`.

Código próprio se importa pelo nome (`from <pacote>.cohort import load_raw`); se não resolver, `uv sync`,
nunca `sys.path.insert`. O que serve a mais de um notebook sobe para `src/<pacote>/`.

## marimo pair (opcional)

A skill [marimo pair](https://marimo.io/blog/marimo-pair) põe o agente dentro da sessão aberta: ele lê as
variáveis em memória e edita células. Com dado de paciente, consulte só esquema e agregados.

Instale uma vez com `npx skills add marimo-team/marimo-pair` (precisa de `bash`, `curl` e `jq`). Com o
notebook aberto pelo comando acima (`--no-token` permite achar o servidor; com autenticação, use
`MARIMO_TOKEN`), chame `/marimo-pair pair with me on notebooks/<escopo>/00_exploracao.py`.
