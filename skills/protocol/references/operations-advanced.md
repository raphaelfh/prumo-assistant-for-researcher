# Pergunta já fechada: propagar ou mudar de versão

## `propagate`: os blocos estão atrasados

`prumo protocol propagate --json` refaz os blocos de `protocol.md` e `docs/project_guide.md` e devolve,
por destino, `inserted`, `updated`, `unchanged` ou `missing`. `detect-mode` também devolve `propagate`
quando não há ADR da pergunta: propague e registre a versão atual como inicial, com `prumo protocol adr`.

## `diff`: a pergunta mudou, ou pode ter mudado

Se a mudança veio em conversa, edite antes `.claude/question.toml` com o "sim" da pesquisadora. Então
`prumo protocol diff --json`:

- `changes` vazio: nada mudou.
- `has_structural: false`: rode só `prumo protocol propagate`, sem ADR.
- `has_structural: true`: pergunte o motivo, some 1 a `version`, atualize `last_updated` e grave:

  ```bash
  prumo protocol adr --motivation "<motivo>" --slug <slug-curto> --date <AAAA-MM-DD> --json
  ```

- `drift`: pontos em que um draft contradiz o protocolo ou a pergunta (janela, `n`, testes, subgrupos),
  com `protocol_loc`, `draft_locs` e `hint`. Mostre cada um; não edite o manuscrito. Para checar um só
  draft, passe o caminho dele ao comando.

Se `type` ou `framework` mudou, confirme de novo antes de gravar e liste em **Notas** do ADR recém-criado
os campos abandonados: o fluxo do estudo inteiro muda com o tipo.
