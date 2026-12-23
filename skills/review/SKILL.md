---
name: review
description: "Revisão: crítica substantiva do draft por seção e reconciliação dos eventos ambíguos do round-trip docx↔CriticMarkup."
when_to_use: |
  Modos: critique, reconcile. Frases típicas:
  - critique: "revisa este draft"; "me dá um peer review"; "quais buracos no meu argumento"; "seja o advogado do diabo"; "seja duro"; "revisa antes de submeter"
  - reconcile: "reconcilia os eventos ambíguos da revisão"; "resolve as marcas sem âncora do docx"
argument-hint: "[critique|reconcile] [argumentos do modo]"
allowed-tools: Read Glob Grep Bash(prumo validate *) Agent Bash(prumo write review events *) Bash(prumo doctor *) mcp__plugin_par_prumo__review_status mcp__plugin_par_prumo__review_events mcp__plugin_par_prumo__review_worklist mcp__plugin_par_prumo__propose_prose_edit Bash(prumo --version)
prumo:
  version: 2.0.0
  agent_compat: [claude-code]
---

# review — revisão

<!-- prumo:runtime:begin -->
**PAR 0.72.11** · raiz do plugin: `${CLAUDE_PLUGIN_ROOT}` (se ali aparecer a variável `CLAUDE_PLUGIN_ROOT` em vez de um caminho, você está no Antigravity ou no Codex: a raiz é a pasta que contém o `skills/` ou o `agents/` deste arquivo)
- CLI: `prumo`. Se `prumo` não existir nesta sessão (fora do Claude, ou hooks bloqueados pela organização), use `sh "${CLAUDE_PLUGIN_ROOT}/shims/prumo"` com a raiz acima: funciona igual, mas cada comando pode pedir permissão. No Antigravity e no Codex esse é o caminho normal: cada comando abre um shell novo, então escreva sempre a raiz por extenso, sem avisar nada sobre hooks. Onde o texto disser `prumo <args>`, rode `sh "<raiz>/shims/prumo" <args>`.
- Tools MCP do PAR (servidor `prumo`): `mcp__plugin_par_prumo__*` no Claude, `mcp__prumo__*` no Codex; no Antigravity o prefixo é o nome da pasta do plugin, `<pasta>_prumo` (`par_prumo` na pasta `par`; o `prumo doctor` diz qual).
- Invocação: o texto escreve `/par:<skill>` (Claude); no Codex e no app ChatGPT é `$par:<skill>`, no Antigravity `/<skill>`.
- Agents: `${CLAUDE_PLUGIN_ROOT}/agents/`. No Antigravity, se houver as tools `define_subagent` e `invoke_subagent`, defina um subagent com o corpo do agent como instrução e invoque-o com a tarefa: o PDF longo fica fora desta conversa. Sem tool de subagent no host, leia o agent e siga-o você mesmo.
- Base de conhecimento do pesquisador: `~/.config/prumo/` (ou `$XDG_CONFIG_HOME/prumo/`), se existir. Em pergunta ou tarefa de redação, método, análise de dados ou machine learning, ANTES de responder liste a base (`ls -R`), leia os arquivos pertinentes e diga ao usuário qual usou, ou que nenhum era pertinente. Nos modos que rodam `prumo write prep`, o índice já vem em `knowledge` (caminho e título).
<!-- prumo:runtime:end -->

Escolha o modo antes de agir:

1. **Argumento explícito vence.** `/par:review critique drafts/paper.md` → modo `critique`.
2. **Senão, pela intenção**, usando a tabela abaixo.
3. **Ambíguo entre modos → faça UMA pergunta** listando os candidatos com uma frase de exemplo cada. Na dúvida entre gerar e orientar, oriente.
4. **Leia `modes/<modo>.md` inteiro antes de qualquer operação.** Este arquivo não contém instrução operacional; o preflight e o procedimento de cada modo estão lá.

<!-- prumo:modes-table:begin -->
| Você diz | Modo |
|---|---|
| "revisa este draft" | `critique` |
| "me dá um peer review" | `critique` |
| "quais buracos no meu argumento" | `critique` |
| "seja o advogado do diabo" | `critique` |
| "seja duro" | `critique` |
| "revisa antes de submeter" | `critique` |
| "reconcilia os eventos ambíguos da revisão" | `reconcile` |
| "resolve as marcas sem âncora do docx" | `reconcile` |
<!-- prumo:modes-table:end -->

**Chegou retorno de alguém** (orientador, coautor, periódico, CEP) ou o usuário pergunta o que falta
responder: não é um modo. Siga [`references/feedback.md`](references/feedback.md).
