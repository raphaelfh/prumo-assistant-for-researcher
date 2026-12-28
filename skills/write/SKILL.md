---
name: write
description: 'Escrita científica do projeto pj_*: rascunho do manuscrito, seção avulsa, convenções de estilo, docx com citações vivas do Zotero e declaração de uso de IA. Use para "escreve um draft do meu paper", "escreve essa seção", "aplica as convenções de escrita científica", "exporta o docx para o coautor revisar". Para criticar um texto, use review.'
allowed-tools: Read Bash(prumo write disclosure *) Bash(prumo write export *) Write Edit Glob Grep Bash(prumo write *) Bash(cat *) Bash(git *) Bash(rg *)
---

# write: escrita

**Resultado esperado.** Texto fiel aos dados e ao plano de análise, com toda afirmação citada ou marcada como lacuna.

Escolha o modo pelo argumento ou pelo pedido e leia o arquivo dele antes de agir. Se dois modos
servirem, faça uma pergunta só.

<!-- prumo:modes-table:begin -->
| Modo | Resultado | Você diz |
|---|---|---|
| [`disclosure`](modes/disclosure.md) | Declaração de uso de IA do projeto, montada a partir da proveniência gravada nos artefatos. | "gera a declaração de uso de IA"; "disclosure de IA pro periódico" |
| [`export`](modes/export.md) | Docx do manuscrito com citações vivas do Zotero, travado para a revisão do coautor ou final para editar no Word. | "exporta o docx para o coautor revisar"; "gera a versão final em Word"; "quero usar o Zotero no Word" |
| [`manuscript`](modes/manuscript.md) | Rascunho do manuscrito na estrutura do tipo de estudo, com citação só do acervo. | "escreve um draft do meu paper"; "rascunho IMRaD sobre X" |
| [`section`](modes/section.md) | Uma seção ou um parágrafo avulso, a partir do texto-base do autor. | "escreve essa seção"; "expande este parágrafo" |
| [`style`](modes/style.md) | Passe editorial de forma num draft em Markdown: citação, pontuação, léxico, voz e inglês americano, sem mudar o que o texto afirma. | "aplica as convenções de escrita científica"; "tira os travessões"; "passa pro inglês americano" |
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
