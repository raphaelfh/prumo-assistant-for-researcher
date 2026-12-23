# ADR-0055 — Lacunas, tendências e FINER antes de fechar a pergunta

- Status: proposto
- Data: 2026-12-23
- Origem: pedido do mantenedor (buscar lacunas e tendências junto com o FINER); estende a [ADR-0041](adr-0041-pergunta-do-estudo.md) e a [ADR-0054](adr-0054-fluxo-por-tipo-de-estudo.md)

## Contexto

O PAR formaliza a pergunta do estudo, mas não ajuda a escolhê-la. O `protocol question` parte de uma ideia pronta, e o `wiki query` só lê o acervo, que mostra o que a pesquisadora já leu e não o que existe. Nada no plugin citava o FINER, e a palavra "gap" só aparecia nos templates de manuscrito e de CEP, quando a pergunta já estava fechada.

## Decisão

1. **Modo novo `protocol gaps`**, antes de `question`: busca, lacunas, tendências, FINER e nota.
2. **Lacuna tem motivo**, na classificação de Robinson et al. (2011): informação insuficiente ou imprecisa, enviesada, inconsistente, ou que não é a certa. "Não encontrei" não é lacuna.
3. **A busca sustenta "nova" e "relevante".** "Factível", "interessante" e "ética" dependem de quem pesquisa: o modo pergunta e aceita "não sei". Não há nota nem soma, que esconderiam um "não" em ética.
4. **O resultado é um finding comum** (`prumo wiki finding`), com a busca registrada. Sem schema, campo em `question.toml` ou comando novo.
5. **Não bloqueia.** `question` oferece o modo uma vez, e o `prumo status` não o cobra.
6. **Sem ferramenta de busca, a nota diz "novidade não verificada".**

## Alternativas rejeitadas

- **FINER dentro do `question`:** faria toda pergunta passar por uma busca longa, inclusive a de quem só quer registrar o que já decidiu.
- **Campo `finer` em `QuestionSpec`:** a avaliação envelhece com a literatura, e estado gravado dessincroniza (Princípio VIII).
- **Estender o `wiki query`:** ele promete resposta só com fontes do acervo; buscar fora quebraria essa promessa.
- **Busca em bases dentro do CLI:** as ferramentas de literatura da sessão já fazem isso (Princípio VI).

## Consequências

- Um modo a mais para aprender, compensado por não exigir configuração.
- A qualidade da busca depende das ferramentas da sessão. A nota registra quais foram usadas.
- A busca é exploratória. Afirmar que "nenhum estudo" fez algo continua pedindo uma revisão.
