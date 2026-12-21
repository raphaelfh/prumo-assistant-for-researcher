# ADR-0050 — Antigravity em primeira classe: regras geradas, sem hooks, prefixo dito pelo doctor

- Status: proposto
- Data: 2026-12-20
- Origem: pedido do mantenedor (adoção em equipe que usa o Antigravity ao lado do Claude e do Codex); spec `docs/superpowers/specs/2026-12-20-antigravity-e-wsl2-design.md`; revisa o item 3 e as consequências da ADR-0040

## Contexto

A ADR-0040 mediu o Antigravity 2.29.1: ele carrega as skills e o servidor MCP do PAR, mas ignora o `hooks/hooks.json` e o `AGENTS.md` da raiz (só lê `hooks.json` e `rules/` na raiz do plugin), nomeia o servidor pela pasta do plugin (`<pasta>_prumo`) e não registra os agents. Cada comando de terminal abre um shell novo, sem equivalente ao `CLAUDE_ENV_FILE`, então o `prumo` nunca está no `PATH`. O texto das skills tratava o Antigravity como caso de borda: a forma `sh` aparecia como fallback, o prefixo como "pasta do plugin" sem dizer qual, e os modos que despacham subagent só conheciam a tool `Agent` do Claude.

O `AGENTS.md` da raiz deste repo é o guia de quem desenvolve o PAR, não instrução do plugin: não há o que mover dali.

## Decisão

1. **`rules/AGENTS.md` gerado.** O bloco `prumo:antigravity-rules` sai de `gen_indexes.py::render_antigravity_rules` (Princípio VII), com a versão, a ordem de usar a skill do PAR antes de agir, a raiz do plugin, a forma `sh` e o prefixo MCP. É curto de propósito: as regras entram em toda conversa do Antigravity, inclusive as que não são de pesquisa, e o resto já vem no bloco `prumo:runtime` das skills.
2. **Nenhum `hooks.json` na raiz.** Um hook do Antigravity não tem como pôr o `prumo` no `PATH` (cada comando é um shell novo), e o servidor MCP já prepara o venv ao subir. O CI recusa o arquivo; adicioná-lo pede nova ADR, com o ganho medido.
3. **Forma `sh` como caminho normal.** O `prumo:runtime` diz que no Antigravity e no Codex o `prumo <args>` se escreve `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso, sem aviso sobre hooks.
4. **Prefixo pela pasta, dito pelo `prumo doctor`.** Quando a raiz do lançador fica em `~/.gemini/config/plugins/<pasta>`, o doctor imprime uma linha (e o campo `antigravity` do JSON) com o prefixo `<pasta>_prumo` e o comando de atualizar: `git -C "<raiz>" pull` num clone, `agy plugin install raphaelfh/prumo-assistant-for-researcher` fora dele. É leitura ao vivo do caminho, sem estado (Princípio VIII).
5. **Subagent opcional.** O `prumo:runtime` e os modos `paper support`, `paper extract` e `review critique` mandam, no Antigravity, definir um subagent com o corpo de `agents/<papel>.md` (`define_subagent`) e invocá-lo (`invoke_subagent`), para o PDF longo não entrar na conversa principal. Sem essas tools, vale o fallback da ADR-0040: a skill segue o agent ela mesma. O contrato do resultado não muda: `prumo validate` confere o `SupportReport`/`PeerReviewReport` vindo de qualquer caminho.
6. **CI.** `validate_manifests.py` confere o contrato do Antigravity: manifesto só com as chaves já medidas (ele recusa chave desconhecida), `logo` existente, `mcp_config.json` só com o `prumo`, `rules/` só com o `AGENTS.md` gerado e nenhum `hooks.json` na raiz. `test_plugin_layout.py` repete os mesmos invariantes.

## Alternativas rejeitadas

- **Copiar o `prumo:runtime` inteiro para `rules/AGENTS.md`:** custo de contexto em toda conversa, inclusive as que não são de pesquisa, para repetir o que a skill ativa já traz.
- **`hooks.json` só para pré-aquecer o venv:** o servidor MCP já faz isso ao subir, e um hook que falha atrasa a sessão.
- **Converter os agents em skills:** segunda fonte para o mesmo papel; o subagent do host recebe o corpo do arquivo, que continua único.

## Consequências

- O Antigravity recebe as mesmas instruções que o Claude e o Codex, numa fonte só.
- Não medido nesta ADR: se o Antigravity expande `${PLUGIN_ROOT}` dentro de `rules/`, a semântica exata de `define_subagent`/`invoke_subagent` (se o subagent lê arquivo e devolve o texto inteiro) e o comando de atualização pelo `agy`. O roteiro de medição está na spec. Se alguma medição falhar, o texto gerado muda; o desenho não.
- Mudança só de texto, manifesto e CI: não mexe no `uv.lock` nem no `shims/prumo`.
