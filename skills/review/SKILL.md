---
name: review
description: 'Revisão de texto acadêmico: crítica de draft como a de um revisor de periódico e reconciliação das marcas que voltaram do Word sem lugar certo. Use para "revisa este draft", "me dá um peer review", "seja o advogado do diabo", "reconcilia os eventos ambíguos da revisão". Para reescrever o texto, use write.'
allowed-tools: Read Glob Grep Bash(prumo validate *) Agent Bash(prumo write review events *) Bash(prumo doctor *) mcp__plugin_par_prumo__review_status mcp__plugin_par_prumo__review_events mcp__plugin_par_prumo__review_worklist mcp__plugin_par_prumo__propose_prose_edit
---

# review: revisão

**Resultado esperado.** O autor sabe o que mudaria a decisão de um revisor, onde está no texto e como corrigir.

Escolha o modo pelo argumento ou pelo pedido e leia o arquivo dele antes de agir. Se dois modos
servirem, faça uma pergunta só.

<!-- prumo:modes-table:begin -->
| Modo | Resultado | Você diz |
|---|---|---|
| [`critique`](modes/critique.md) | Parecer estruturado sobre um draft (paper, capítulo, projeto): forças, fraquezas com correção, afirmações sem evidência e citações conferidas. | "revisa este draft"; "me dá um peer review"; "quais buracos no meu argumento"; "seja o advogado do diabo"; "seja duro"; "revisa antes de submeter" |
| [`reconcile`](modes/reconcile.md) | Propõe no worklist da revisão as mudanças do Word que o CLI não conseguiu posicionar. Quem aceita é o pesquisador. | "reconcilia os eventos ambíguos da revisão"; "resolve as marcas sem âncora do docx" |
<!-- prumo:modes-table:end -->

<!-- prumo:guardrails:begin -->
**Objetivo do PAR.** Levar um estudo em saúde da pergunta ao manuscrito, no fluxo próprio do tipo de estudo, com cada afirmação ligada a uma fonte e cada decisão nas mãos do pesquisador.

**Guardrails**
1. **Fonte ou lacuna.** Cite só o que está no acervo ou o que você abriu. Sem fonte, escreva `[REF FALTANTE: <o que falta>]`.
2. **Nada inventado.** Número, resultado, registro e saída de comando vêm de dado ou execução real.
3. **O tipo de estudo manda.** Siga o cartão do tipo. Sem pergunta fechada, diga isso antes de seguir.
4. **O pesquisador decide.** Proponha e sinalize. Mudar a pergunta, aceitar revisão, apagar e sobrescrever texto dele pedem um "sim".
5. **O exato é do CLI.** O que o `prumo` faz não se refaz à mão, nem se simula quando falha.
6. **Cada arquivo tem dono.** O `.bib` é do Better BibTeX e os blocos `<!-- ...:begin -->` são do `prumo`. Não edite nenhum dos dois.
7. **Dado de paciente não sai do computador.** Fora do git, da busca web e do texto: só agregados.
8. **Ética em pesquisa fica fora.** O PAR organiza o documento com o que o pesquisador informa e não opina.
<!-- prumo:guardrails:end -->

<!-- prumo:runtime:begin -->
**PAR 0.72.11** · raiz do plugin: `${CLAUDE_PLUGIN_ROOT}` (se aparecer a variável em vez de um caminho, você está no Antigravity: a raiz é a pasta que contém este arquivo e o `shims/`)
- **CLI:** `prumo <args>`. No Antigravity, ou se `prumo` não existir, `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso em cada comando.
- **Falhou?** Uma linha `PAR:` traz a correção: repasse-a e pare. Se faltar o CLI ou um projeto `pj_*`, use `/par:start`.
- **Tools MCP:** `mcp__plugin_par_prumo__*` no Claude, `<pasta do plugin>_prumo` no Antigravity.
- **Skills:** `/par:<skill>` no Claude, `/<skill>` no Antigravity.
- **Agents:** em `<raiz>/agents/`. Se o host não registrar o agent, despache um subagent com o corpo do arquivo; sem subagent, siga-o você mesmo.
- **Base pessoal:** `~/.config/prumo/`, se existir. Ao escrever, planejar análise ou revisar, leia o que for pertinente e diga o que usou.
<!-- prumo:runtime:end -->
