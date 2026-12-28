---
name: cep
description: "Rascunho do projeto para CEP (Plataforma Brasil) ou CEUA, com o que o pesquisador informou."
allowed-tools: Read Write Edit Glob Grep Bash(prumo write *) Bash(cat *)
prumo:
  phrases:
    - "gera o projeto CEP"
    - "preciso submeter pra Plataforma Brasil"
  legacy: [write-projeto-cep]
  write_kind: projeto-cep
  locale_lock: pt-BR
  disclosure_task: "drafting of the research ethics submission"
---

# cep: projeto para o comitê

**Pronto quando** há um draft com todas as seções do template, e cada informação que faltou está marcada
para a pesquisadora preencher.

Siga o fluxo e o contrato de prosa de [`drafting.md`](../../write/references/drafting.md), com
`--kind projeto-cep`. O que muda aqui:

- **Idioma:** sempre pt-BR.
- **Destino:** pergunte se é CEP ou CEUA. Para CEUA, adapte as seções ao formulário da instituição.
- **Insumos:** a pergunta fechada (`inputs.question`) e o `protocol.md` preenchido, com participantes ou
  amostra e critérios. O `prep` não falha sem eles: se faltarem, pare e aponte
  `/par:protocol question`.
- **Participantes e Métodos** trazem o que o cartão do tipo pede em *Protocolo* e *Plano de análise*.
- **Resumo** em linguagem acessível, porque quem avalia vem de várias áreas. Sem citação.

O PAR não diz se o estudo precisa de parecer, se cabe dispensa de TCLE, qual o grau de risco nem que
norma se aplica. TCLE, riscos e conformidade saem do que ela informar ou do `protocol.md`; o que faltar
fica `[A CONFIRMAR COM O COMITÊ: ...]`. Não cite lei nem resolução de memória.

Orçamento e cronograma que ela não informou ficam `[ORÇAMENTO: ...]` e `[CRONOGRAMA: ...]`. CAAE e número
da Plataforma Brasil ficam vazios até ela informar.
