# PAR (prumo-assistant-for-researcher)

Plugin para pesquisa em saúde, no Claude e no Antigravity, com um CLI Python (`prumo`). Leva um
estudo da pergunta ao manuscrito. Prosa em pt-BR; identificadores e comandos em inglês.

**Menos é mais.** Antes de acrescentar, veja o que dá para tirar. Skill diz o resultado, os limites e
o que o modelo não tem como saber; o que é exato vai para o CLI.

## Onde está cada coisa

| Caminho | O quê |
|---|---|
| `skills/<skill>/SKILL.md` | porta de cada domínio; `modes/<modo>.md` tem a instrução do modo |
| `agents/` | `reader`, `verifier` e `reviewer`, só leitura |
| `src/par/domains/` | `paper`, `wiki`, `protocol`, `write`: a lógica, exposta pelo CLI e pelo MCP |
| `src/par/core/` | o que os domínios compartilham |
| `templates/` | o que `prumo init` e `prumo add` copiam para um `pj_*`. É produto, não regra deste repo |
| `.claude-plugin/`, `.mcp.json`, `hooks/` | Claude |
| `.antigravity-plugin/`, `mcp_config.json`, `rules/` | Antigravity |
| `shims/prumo` | lançador do CLI |
| `docs/decisoes.md` | princípios e decisões que o código não explica. Leia antes de mudar estrutura |

## Regras

- @.claude/rules/code.md
- @.claude/rules/release.md
- @.claude/rules/privacy.md

## Armadilhas

- **Blocos `<!-- prumo:... -->`** são gerados. O texto dos guardrails e do bloco PAR mora em
  `.github/scripts/gen_indexes.py`; edite lá e rode o script.
- **A raiz do repo é a raiz do plugin.** Não mova as pastas da tabela. `skills/`, `agents/` e
  `templates/` também entram no wheel (`pyproject.toml` e `core/paths.py`).
- **Nunca crie `bin/` na raiz**: o chat e o Cowork recusam o plugin.
- **`uv.lock` e `shims/prumo`** são a chave do ambiente. Mudar um deles baixa cerca de 60 MB de novo.
- **Mudou o formato de um arquivo do `pj_*`?** Leve os projetos em uso ao novo com `prumo update` e só então
  apague a leitura antiga. O PAR não guarda compatibilidade.

## Antes de terminar

`make check` e `make test`, com a saída à vista. Para testar o plugin local: `claude --plugin-dir .`.
