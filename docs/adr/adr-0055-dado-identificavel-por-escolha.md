# ADR-0055 — Restrição de exposição só com dado identificável, por escolha do projeto

- Status: proposto
- Data: 2026-12-23
- Origem: pedido do mantenedor; emenda os defaults de `[safe_outputs]` da [ADR-0046](adr-0046-regras-do-projeto-no-agents-md.md)

## Contexto

A ADR-0046 tornou a célula mínima configurável, mas manteve o default restritivo: todo projeto com dado de paciente suprimia contagem de 1 a 4 e evitava mostrar linhas, mesmo com dado já anonimizado, que é o caso mais comum. A regra atrapalhava tabela, figura e inspeção do dado sem proteger ninguém, e `patient_data = false` não servia de saída, porque o dado é de paciente.

## Decisão

1. **Chave nova `[safe_outputs].identifiable`** (bool, default `false`). `true` com `patient_data = false` é config inválida.
2. **`min_cell` sem valor gravado segue o tipo de dado:** 5 com dado identificável, 0 com anonimizado. Valor gravado vence, inclusive no anonimizado: CEP e quem cede o dado podem exigir limiar.
3. **O bloco do `AGENTS.md` muda com a chave:**

   | Regra | Anonimizado | Identificável |
   |---|---|---|
   | Identificador direto em texto, figura ou conversa | nunca | nunca além do que a tarefa exige |
   | Linha ou ponto individual | pode | não |
   | Célula mínima | só se gravada | 5, ajustável |
   | Dado fora do git | sempre | sempre |

4. **Agente que achar identificador em projeto anonimizado para e avisa.** É a rede de proteção do default novo.
5. **`prumo update` avisa** quando a célula mínima sai de um projeto que a tinha só por default. `prumo init` pergunta, e ganha a flag `--identifiable`. `[celula_minima_baixa]` só vale com dado identificável.

## Alternativas rejeitadas

- **Só baixar o default de `min_cell` para 0.** A proibição de linha e ponto individual continuaria em todo projeto.
- **Manter o default restritivo e pedir `anonymized = true`.** Deixa a exceção como regra: quase todo projeto teria de declarar.

## Consequências

- O default fica menos restritivo. Quem tem dado identificável precisa declarar; o `init` pergunta e o `update` avisa.
- "Anonimizado" é declaração do projeto. O CLI não verifica o dado, e combinação rara de atributos ainda pode reidentificar alguém.
- Projeto que não roda `prumo update` continua com o bloco antigo, mais restritivo, e o `doctor` aponta.
