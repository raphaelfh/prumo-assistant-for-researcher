<!-- Gerado por .github/scripts/gen_indexes.py -->
<!-- prumo:antigravity-rules:begin -->
**PAR 0.72.11**, plugin de pesquisa em saúde. Para bibliografia, wiki, pergunta do estudo, protocolo, escrita ou revisão, use a skill correspondente antes de agir; `/start` quando não souber qual.
- **Raiz:** a pasta em `~/.gemini/config/plugins/` que contém este `rules/`.
- **CLI:** `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso em cada comando.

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
<!-- prumo:antigravity-rules:end -->
