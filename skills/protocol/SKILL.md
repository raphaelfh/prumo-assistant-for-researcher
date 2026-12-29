---
name: protocol
description: 'Protocolo de um estudo em saúde, em qualquer desenho: lacunas e FINER, pergunta do estudo (PICOT, PECO, PCC e outros), plano de análise estatística e projeto para CEP ou CEUA. Use para "quais lacunas existem sobre X", "fecha a pergunta do estudo", "fecha a PICOT", "gera o plano de análise estatística", "gera o projeto CEP".'
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *) WebSearch WebFetch Bash(qmd *) Bash(prumo wiki *) Bash(prumo paper find *) Bash(prumo status *) Bash(prumo protocol *)
---

# protocol: protocolo do estudo

**Resultado esperado.** Uma pergunta fechada e versionada, e um plano coerente com ela e com o tipo de estudo.

Escolha o modo pelo argumento ou pelo pedido e leia o arquivo dele antes de agir. Se dois modos
servirem, faça uma pergunta só.

<!-- prumo:modes-table:begin -->
| Modo | Resultado | Você diz |
|---|---|---|
| [`cep`](modes/cep.md) | Rascunho do projeto para CEP (Plataforma Brasil) ou CEUA, com o que o pesquisador informou. | "gera o projeto CEP"; "preciso submeter pra Plataforma Brasil" |
| [`gaps`](modes/gaps.md) | Lacunas e tendências de um tema, com fonte, e de 2 a 4 perguntas candidatas comparadas pelo FINER. | "quais lacunas existem sobre X"; "quais as tendências de pesquisa em X"; "avalia minha pergunta pelo FINER"; "essa pergunta já foi respondida?" |
| [`question`](modes/question.md) | Pergunta do estudo fechada, versionada e igual no protocolo e no guia do projeto, em qualquer desenho. | "fecha a pergunta do estudo"; "formaliza a pergunta de pesquisa"; "qual o desenho do meu estudo"; "a pergunta do estudo mudou"; "registra o número do registro do estudo"; "fecha a PICOT"; "a PICOT mudou" |
| [`sap`](modes/sap.md) | Rascunho do plano de análise estatística, com as seções que o tipo de estudo pede. | "gera o plano de análise estatística"; "justifica o tamanho amostral"; "planeja as análises de sensibilidade" |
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
