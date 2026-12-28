---
name: wiki
description: 'Base de conhecimento do projeto pj_*: guarda fontes, responde perguntas com citação, audita o wiki e conduz sessões de estudo. Use para "adiciona esta fonte ao wiki", "o que a literatura diz sobre X", "audita o wiki", "me ensina X". Para PDF ou coleção do Zotero, use paper.'
allowed-tools: Read Write Edit Glob Grep WebFetch Bash(qmd *) Bash(prumo wiki *) Bash(prumo paper find *) Bash(cat *)
---

# wiki: base de conhecimento

**Resultado esperado.** Respostas e notas em que cada afirmação leva à página ou ao paper de origem.

Escolha o modo pelo argumento ou pelo pedido e leia o arquivo dele antes de agir. Se dois modos
servirem, faça uma pergunta só.

<!-- prumo:modes-table:begin -->
| Modo | Resultado | Você diz |
|---|---|---|
| [`ingest`](modes/ingest.md) | Fonte nova (blog, tutorial, vídeo, relatório, decisão) guardada no wiki e ligada às páginas existentes. | "adiciona esta fonte ao wiki"; "salva este link no wiki"; "registra este tutorial" |
| [`lint`](modes/lint.md) | Relatório de saúde do wiki: links e citekeys quebrados, páginas órfãs, contradições e afirmações desatualizadas. | "audita o wiki"; "encontra páginas órfãs"; "o wiki está consistente?" |
| [`query`](modes/query.md) | Resposta a uma pergunta a partir do wiki e do acervo, com citação em cada afirmação. | "o que a literatura diz sobre X"; "compara Y e Z"; "quais decisões tomamos sobre W" |
| [`study`](modes/study.md) | Sessão de estudo socrática de 15 a 25 minutos, ancorada nas fontes do projeto e registrada em log. | "me ensina X"; "me coloca à prova sobre Y"; "preciso fixar Z" |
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
