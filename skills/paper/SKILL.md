---
name: paper
description: 'Bibliografia do projeto pj_*: sincroniza a coleção do Zotero, extrai o PDF em resumo com página e trecho, e checa se cada citação sustenta a frase. Use para "sincroniza minha bibliografia", "resuma o paper X", "encontra paper sobre Y", "as referências batem com o que eu afirmo?". Para responder uma pergunta a partir do acervo, use wiki.'
allowed-tools: Read Glob Grep Bash(prumo paper extract-prep *) Bash(prumo paper extract *) Bash(prumo paper sync-pdfs *) Bash(cat *) Agent Edit Bash(prumo paper sync *) Bash(prumo paper graph *) Bash(prumo paper find *) Bash(prumo paper lint *) Bash(prumo paper set-primary *) Bash(prumo paper verify-refs *) Bash(prumo validate *)
---

# paper: bibliografia

**Resultado esperado.** Um acervo em que cada afirmação pode ser rastreada até a página do paper.

Escolha o modo pelo argumento ou pelo pedido e leia o arquivo dele antes de agir. Se dois modos
servirem, faça uma pergunta só.

<!-- prumo:modes-table:begin -->
| Modo | Resultado | Você diz |
|---|---|---|
| [`extract`](modes/extract.md) | Resumo estruturado de um PDF do acervo, com página e trecho de cada afirmação central. | "resuma o paper X"; "extraia os principais pontos do paper"; "processa todos os papers novos" |
| [`library`](modes/library.md) | Acervo do projeto em dia com o Zotero: notas, PDFs, busca, grafo de citações e auditoria. | "sincroniza minha bibliografia"; "o que eu anotei no Zotero sobre este paper"; "encontra paper sobre Y"; "quem cita Z"; "marca o paper principal"; "liga o projeto à coleção do Zotero" |
| [`support`](modes/support.md) | Diz se cada citação de uma página sustenta a frase que a cita, lendo o PDF. Só sinaliza. | "as referências batem com o que eu afirmo?"; "checa se as citações sustentam as frases" |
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
7. **Dado de paciente não sai do computador.** Fora do git e da busca web. No texto, só agregados; linha individual, só se o `AGENTS.md` do projeto disser que o dado é anonimizado.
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
