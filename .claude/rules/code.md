# Código

- **Camadas.** `core/` não importa `domains/`; os domínios não se importam entre si, exceto `write` →
  `protocol`, guardado por ImportError em `compose.py`.
- **CLI fino.** `cli.py` só lê argumentos, chama o domínio e imprime por `core/output.Console`. Todo
  subcomando passa por `core/cli_op.cli_run`.
- **Tipos.** `mypy --strict`; dataclass `frozen=True` para valores; Pydantic só em
  `domains/<X>/schemas/v1.py`, onde campo nunca é removido nem renomeado.
- **Markdown do usuário.** A máquina só escreve dentro de `<!-- x:begin -->` / `<!-- x:end -->`.
- **Testes** espelham o layout e simulam Zotero, qmd e pandoc nos seams (`_binary_on_path`,
  `_port_open`, `check_external_deps`).
- **Mensagens** em pt-BR, com o comando que corrige o erro.
- **Comentário** diz o que o código não mostra: invariante, armadilha, porquê. História fica no git.
