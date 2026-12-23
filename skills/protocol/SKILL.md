---
name: protocol
description: "Protocolo do estudo em qualquer desenho de pesquisa em saúde: achar lacunas e avaliar a pergunta pelo FINER, fechar e versionar a pergunta do estudo (PICOT, PECO, PCC e outros frameworks, opcionais), gerar o plano de análise e o projeto para CEP/CEUA."
when_to_use: |
  Modos: cep, gaps, picot, question, sap. Frases típicas:
  - cep: "gera o projeto CEP"; "preciso submeter pra Plataforma Brasil"
  - gaps: "quais lacunas existem sobre X"; "quais as tendências de pesquisa em X"; "avalia minha pergunta pelo FINER"; "essa pergunta já foi respondida?"
  - picot: "fecha a PICOT"; "a PICOT mudou"
  - question: "fecha a pergunta do estudo"; "formaliza a pergunta de pesquisa"; "qual o desenho do meu estudo"; "a pergunta do estudo mudou"; "registra o número do registro do estudo"
  - sap: "gera o plano de análise estatística"; "justifica o tamanho amostral"; "planeja as análises de sensibilidade"
argument-hint: "[cep|gaps|picot|question|sap] [argumentos do modo]"
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *) WebSearch WebFetch Bash(qmd *) Bash(prumo wiki *) Bash(prumo paper find *) Bash(prumo status *) Bash(prumo protocol *) Bash(prumo --version)
prumo:
  version: 2.0.0
  agent_compat: [claude-code]
---

# protocol — protocolo do estudo

<!-- prumo:runtime:begin -->
**PAR 0.72.11** · raiz do plugin: `${CLAUDE_PLUGIN_ROOT}` (se ali aparecer a variável `CLAUDE_PLUGIN_ROOT` em vez de um caminho, você está no Antigravity ou no Codex: a raiz é a pasta que contém o `skills/` ou o `agents/` deste arquivo)
- CLI: `prumo`. Se `prumo` não existir nesta sessão (fora do Claude, ou hooks bloqueados pela organização), use `sh "${CLAUDE_PLUGIN_ROOT}/shims/prumo"` com a raiz acima: funciona igual, mas cada comando pode pedir permissão. No Antigravity e no Codex esse é o caminho normal: cada comando abre um shell novo, então escreva sempre a raiz por extenso, sem avisar nada sobre hooks. Onde o texto disser `prumo <args>`, rode `sh "<raiz>/shims/prumo" <args>`.
- Tools MCP do PAR (servidor `prumo`): `mcp__plugin_par_prumo__*` no Claude, `mcp__prumo__*` no Codex; no Antigravity o prefixo é o nome da pasta do plugin, `<pasta>_prumo` (`par_prumo` na pasta `par`; o `prumo doctor` diz qual).
- Invocação: o texto escreve `/par:<skill>` (Claude); no Codex e no app ChatGPT é `$par:<skill>`, no Antigravity `/<skill>`.
- Agents: `${CLAUDE_PLUGIN_ROOT}/agents/`. No Antigravity, se houver as tools `define_subagent` e `invoke_subagent`, defina um subagent com o corpo do agent como instrução e invoque-o com a tarefa: o PDF longo fica fora desta conversa. Sem tool de subagent no host, leia o agent e siga-o você mesmo.
- Base de conhecimento do pesquisador: `~/.config/prumo/` (ou `$XDG_CONFIG_HOME/prumo/`), se existir. Em pergunta ou tarefa de redação, método, análise de dados ou machine learning, ANTES de responder liste a base (`ls -R`), leia os arquivos pertinentes e diga ao usuário qual usou, ou que nenhum era pertinente. Nos modos que rodam `prumo write prep`, o índice já vem em `knowledge` (caminho e título).
<!-- prumo:runtime:end -->

Escolha o modo antes de agir:

1. **Argumento explícito vence.** `/par:protocol question formalize` → modo `question`.
2. **Senão, pela intenção**, usando a tabela abaixo.
3. **Ambíguo entre modos → faça UMA pergunta** listando os candidatos com uma frase de exemplo cada. Na dúvida entre gerar e orientar, oriente.
4. **Leia `modes/<modo>.md` inteiro antes de qualquer operação.** Este arquivo não contém instrução operacional; o preflight e o procedimento de cada modo estão lá.

<!-- prumo:modes-table:begin -->
| Você diz | Modo |
|---|---|
| "gera o projeto CEP" | `cep` |
| "preciso submeter pra Plataforma Brasil" | `cep` |
| "quais lacunas existem sobre X" | `gaps` |
| "quais as tendências de pesquisa em X" | `gaps` |
| "avalia minha pergunta pelo FINER" | `gaps` |
| "essa pergunta já foi respondida?" | `gaps` |
| "fecha a PICOT" | `picot` |
| "a PICOT mudou" | `picot` |
| "fecha a pergunta do estudo" | `question` |
| "formaliza a pergunta de pesquisa" | `question` |
| "qual o desenho do meu estudo" | `question` |
| "a pergunta do estudo mudou" | `question` |
| "registra o número do registro do estudo" | `question` |
| "gera o plano de análise estatística" | `sap` |
| "justifica o tamanho amostral" | `sap` |
| "planeja as análises de sensibilidade" | `sap` |
<!-- prumo:modes-table:end -->
