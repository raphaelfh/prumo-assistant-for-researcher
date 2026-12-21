# Feedback e submissões: onde guardar e em que formato

Vale para todo retorno sobre um produto do projeto (texto, código, figura) que pede resposta.
Resposta de participante, entrevista e questionário são dado de pesquisa e nunca entram aqui.

## Onde

| Situação | Lugar |
|---|---|
| Pacote formal que um órgão externo decide: periódico, CEP ou CEUA, registro, banca, fomento | `submissions/<destino>/` |
| Todo o resto: coautor, orientador, colega, IA, crítica simulada "para o periódico X" | `feedback/<AAAA-MM-DD>_<origem>.md` |
| Decisão tomada numa reunião | `decisions/` do escopo |

As pastas ficam em `docs/studies/<slug>/`. Se os alvos são de mais de um escopo, ou estão fora de
`docs/studies/`, ficam em `docs/`. Crie sob demanda. Segundo feedback da mesma origem no mesmo dia:
sufixo `-2`. Nunca sobrescreva um feedback. Com anexo, o feedback vira pasta de mesmo nome, com o
texto em `README.md`. Antes de commitar um anexo, confira que ele não traz dado de paciente.

## Feedback

```yaml
type: feedback
source: advisor          # coauthor | advisor | peer | ai
title: "Comentários da reunião"
date: "2026-01-31"
targets: [docs/studies/principal/writing/draft.md]
status: open             # open | closed
```

Com `source: ai`, também `_meta` e `human_reviewed`. Docx com comentários:
`prumo write extract-comments <docx> --source advisor --target <texto comentado>` cria o arquivo.

## Submissão

```
submissions/periodico-x/
├── README.md      # frontmatter abaixo e o histórico em prosa
├── r0/sent/       # o pacote enviado, congelado: não edite
└── r1/            # decision.* (carta recebida), response.md, sent/
```

```yaml
type: submission
title: "Periódico X"
identifier: ""           # número do manuscrito, CAAE, registro
status: submitted        # draft | submitted | revision | accepted | rejected | withdrawn
deadline: ""             # AAAA-MM-DD, se houver
```

## Resposta ponto a ponto

Igual nos dois: no próprio arquivo de feedback ou no `response.md` da rodada.

| ID | Comentário | Resposta | Mudança | Local | Status |
|---|---|---|---|---|---|
| R2.3 | texto do revisor | o que respondemos | o que mudou | seção ou arquivo | open |

- `R2.3` é o terceiro ponto do revisor 2. O ID não muda nem é reaproveitado.
- Status: `open`, `done` ou `declined` (com o motivo na resposta).
- Barra vertical dentro do texto: `\|`.
- Só o pesquisador decide recusar um ponto ou fechar o feedback.
- `prumo write open-points` lista o que falta responder; `prumo wiki lint` confere o formato.
