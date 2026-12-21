# PAR no Antigravity

O Antigravity carrega este arquivo em toda conversa com o plugin instalado (as regras
do plugin, ADR-0050). No Claude e no Codex o mesmo conteúdo chega pelo bloco
`prumo:runtime` das skills.

<!-- prumo:antigravity-rules:begin -->
**PAR 0.72.10**: plugin de pesquisa em saúde (Zotero, wiki, protocolo, escrita e revisão).
- Pedido de bibliografia, paper, wiki, pergunta do estudo, protocolo, draft ou revisão: use a skill do PAR antes de agir (`/start` quando não souber qual); ela traz o passo a passo.
- Raiz do plugin: a pasta em `~/.gemini/config/plugins/` que contém este `rules/`. CLI: `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso, porque cada comando abre um shell novo.
- Tools MCP do PAR: servidor `<pasta>_prumo` (`par_prumo` na pasta `par`).
- O PAR não instala hooks no Antigravity: não avise nada sobre hooks.
<!-- prumo:antigravity-rules:end -->
