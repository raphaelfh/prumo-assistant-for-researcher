---
name: write
description: "Escrita do manuscrito: draft IMRaD, seção avulsa, convenções editoriais de escrita científica, declaração de uso de IA e export para docx."
when_to_use: |
  Modos: disclosure, export, manuscript, section, style. Frases típicas:
  - disclosure: "gera a declaração de uso de IA"; "disclosure de IA pro periódico"
  - export: "exporta o docx para o coautor revisar"; "gera a versão final em Word"; "quero usar o Zotero no Word"
  - manuscript: "escreve um draft do meu paper"; "rascunho IMRaD sobre X"
  - section: "escreve essa seção"; "expande este parágrafo"
  - style: "aplica as convenções de escrita científica"; "tira os travessões"; "passa pro inglês americano"
argument-hint: "[disclosure|export|manuscript|section|style] [argumentos do modo]"
allowed-tools: Read Bash(prumo write disclosure *) Bash(prumo write export *) Write Edit Glob Grep Bash(prumo write *) Bash(cat *) Bash(git *) Bash(rg *) Bash(prumo --version)
prumo:
  version: 2.0.0
  agent_compat: [claude-code]
---

# write — escrita do manuscrito

<!-- prumo:runtime:begin -->
**PAR 0.72.10** · raiz do plugin: `${CLAUDE_PLUGIN_ROOT}` (se ali aparecer a variável `CLAUDE_PLUGIN_ROOT` em vez de um caminho, você está no Antigravity ou no Codex: a raiz é a pasta que contém o `skills/` ou o `agents/` deste arquivo)
- CLI: `prumo`. Se `prumo` não existir nesta sessão (fora do Claude, ou hooks bloqueados pela organização), use `sh "${CLAUDE_PLUGIN_ROOT}/shims/prumo"` com a raiz acima: funciona igual, mas cada comando pode pedir permissão. No Antigravity e no Codex esse é o caminho normal: cada comando abre um shell novo, então escreva sempre a raiz por extenso, sem avisar nada sobre hooks. Onde o texto disser `prumo <args>`, rode `sh "<raiz>/shims/prumo" <args>`.
- Tools MCP do PAR (servidor `prumo`): `mcp__plugin_par_prumo__*` no Claude, `mcp__prumo__*` no Codex; no Antigravity o prefixo é o nome da pasta do plugin, `<pasta>_prumo` (`par_prumo` na pasta `par`; o `prumo doctor` diz qual).
- Invocação: o texto escreve `/par:<skill>` (Claude); no Codex e no app ChatGPT é `$par:<skill>`, no Antigravity `/<skill>`.
- Agents: `${CLAUDE_PLUGIN_ROOT}/agents/`. No Antigravity, se houver as tools `define_subagent` e `invoke_subagent`, defina um subagent com o corpo do agent como instrução e invoque-o com a tarefa: o PDF longo fica fora desta conversa. Sem tool de subagent no host, leia o agent e siga-o você mesmo.
- Base de conhecimento do pesquisador: `~/.config/prumo/` (ou `$XDG_CONFIG_HOME/prumo/`), se existir. Em pergunta ou tarefa de redação, método, análise de dados ou machine learning, ANTES de responder liste a base (`ls -R`), leia os arquivos pertinentes e diga ao usuário qual usou, ou que nenhum era pertinente. Nos modos que rodam `prumo write prep`, o índice já vem em `knowledge` (caminho e título).
<!-- prumo:runtime:end -->

Escolha o modo antes de agir:

1. **Argumento explícito vence.** `/par:write style drafts/intro.md` → modo `style`.
2. **Senão, pela intenção**, usando a tabela abaixo.
3. **Ambíguo entre modos → faça UMA pergunta** listando os candidatos com uma frase de exemplo cada. Na dúvida entre gerar e orientar, oriente.
4. **Leia `modes/<modo>.md` inteiro antes de qualquer operação.** Este arquivo não contém instrução operacional; o preflight e o procedimento de cada modo estão lá.

<!-- prumo:modes-table:begin -->
| Você diz | Modo |
|---|---|
| "gera a declaração de uso de IA" | `disclosure` |
| "disclosure de IA pro periódico" | `disclosure` |
| "exporta o docx para o coautor revisar" | `export` |
| "gera a versão final em Word" | `export` |
| "quero usar o Zotero no Word" | `export` |
| "escreve um draft do meu paper" | `manuscript` |
| "rascunho IMRaD sobre X" | `manuscript` |
| "escreve essa seção" | `section` |
| "expande este parágrafo" | `section` |
| "aplica as convenções de escrita científica" | `style` |
| "tira os travessões" | `style` |
| "passa pro inglês americano" | `style` |
<!-- prumo:modes-table:end -->
