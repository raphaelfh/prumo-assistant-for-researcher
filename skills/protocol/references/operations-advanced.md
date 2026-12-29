# Pergunta já fechada: propagar ou mudar de versão

## `propagate`: os blocos estão atrasados

`prumo protocol propagate --json` refaz os blocos de `protocol.md` e `docs/project_guide.md` e devolve,
por destino, `inserted`, `updated`, `unchanged` ou `missing`. Se não
houver ADR da pergunta em `decisions/`, registre a versão atual como inicial, com `prumo protocol adr`.

## `diff`: a pergunta mudou, ou pode ter mudado

Se a mudança veio em conversa, edite antes `.claude/question.toml` com o "sim" da pesquisadora. Então
`prumo protocol diff --json`:

- `changes` vazio: nada mudou.
- `has_structural: false`: rode só `prumo protocol propagate`, sem ADR.
- `has_structural: true`: pergunte o motivo, some 1 a `version`, atualize `last_updated` e grave:

  ```bash
  prumo protocol adr --motivation "<motivo>" --slug <slug-curto> --date <AAAA-MM-DD> --json
  ```

Depois de mudar a pergunta, compare os drafts de `writing/` com ela e com o protocolo (janela, `n`,
desfecho, testes, subgrupos) e mostre o que ficou diferente. Não edite o manuscrito.

Se `type` ou `framework` mudou, confirme de novo antes de gravar e liste em **Notas** do ADR recém-criado
os campos abandonados: o fluxo do estudo inteiro muda com o tipo.
