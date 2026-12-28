---
name: library
description: "Acervo do projeto em dia com o Zotero: notas, PDFs, busca, grafo de citações e auditoria."
allowed-tools: Read Edit Glob Grep Bash(prumo paper sync *) Bash(prumo paper sync-pdfs *) Bash(prumo paper graph *) Bash(prumo paper find *) Bash(prumo paper lint *) Bash(prumo paper set-primary *) Bash(prumo paper migrate-layout *)
prumo:
  phrases:
    - "sincroniza minha bibliografia"
    - "o que eu anotei no Zotero sobre este paper"
    - "encontra paper sobre Y"
    - "quem cita Z"
    - "marca o paper principal"
    - "liga o projeto à coleção do Zotero"
  legacy: [paper-manager]
---

# library: o acervo do projeto

**Pronto quando** o que foi pedido saiu de um comando do `prumo` ou do frontmatter das notas, e as
pendências (órfãs, PDFs ausentes, erros do lint) foram ditas ao pesquisador.

O Zotero é a fonte dos metadados e dos PDFs. O Better BibTeX exporta
`docs/references/_references.bib`, e o `prumo` gera dele uma nota por paper, em
`docs/references/papers/<citekey>/_meta.md`. O citekey também é do Better BibTeX: se colidir ou estiver
errado, a correção é no Zotero, nunca na nota.

## Operações

```bash
prumo paper sync                      # .bib para as notas; não toca no corpo nem na curadoria
prumo paper graph                     # refaz o campo cites: das notas; rode sempre depois do sync
prumo paper sync-pdfs                 # liga docs/references/pdfs/<citekey>.pdf ao PDF do Zotero
prumo paper lint                      # audita .bib, notas, PDFs, citekeys e primary duplicado
prumo paper find "<busca>" --top-k 10 # autor, título, ano e TL;DR; o padrão são 5 resultados
prumo paper set-primary <citekey>     # no máximo um primary; o papel do anterior fica vazio
prumo paper migrate-layout            # projeto antigo, com notas em <citekey>.md
```

- **Sincronizar** é `sync`, `graph` e `sync-pdfs`, nessa ordem. Órfã é nota sem entrada no `.bib`:
  liste e deixe a decisão com o pesquisador, porque pode ser um citekey renomeado no Zotero.
- **Listar o acervo**: leia `id`, `role`, `status`, `issued`, `tldr` e `tags` do frontmatter das notas.
- **Quem cita quem**: `cites:` da nota diz quem ela cita; as notas com o citekey em `cites:` são as que
  a citam. O campo vem das citações escritas nas notas deste acervo, não da lista de referências do
  artigo. Diga isso ao responder.
- **Paper principal**: depois do `set-primary`, atualize a seção "Paper principal" de
  `docs/references/_index.md`, que o comando não toca.
- **Editar uma nota**: metadado só no frontmatter, na forma de `docs/references/_note_template.md`.
  Campo solto no corpo polui a busca do wiki.

## Ligar o projeto a uma coleção

Uma vez por projeto, com o Zotero aberto:

```bash
prumo paper connect "<coleção>"       # --library "<biblioteca>" se o nome for ambíguo
prumo paper connect --selected        # usa a coleção selecionada na janela do Zotero
prumo paper connect "<coleção>" --record   # projeto já ligado: só registra o nome da coleção
```

- Se a coleção não existir, mostre as sugestões do comando e pergunte. `--create` só quando a pessoa
  pedir a criação com as palavras dela: cria no Zotero real e não tem desfazer. Mostre o caminho
  que o comando imprime e deixe a confirmação com ela; não use `--yes`.
- O comando recusa um `.bib` que já tem entradas. Se elas vêm do Better BibTeX, siga com
  `prumo paper sync`.
- Aviso de que o Zotero está em outra coleção: o Zotero Connector salva na que está selecionada.
  Clique na coleção do projeto ou, se ela mudou mesmo, use `--selected --record`.
- Depois de ligar, sincronize.

### Anotações, notas e a biblioteca inteira do Zotero (fora do PAR)

Diga: "Isso fica fora do PAR: o PAR não lê destaques nem notas do Zotero." Ofereça ler o PDF do
projeto. A ferramenta de terceiros `54yyyu/zotero-mcp`, não validada pelo PAR, faz essa leitura: se a
sessão já a tiver, use-a; se não, só mencione, sem instalar. Escrever no Zotero por ela só a pedido
explícito, e nunca peça chave da Web API, que dá acesso à biblioteca inteira.

Paper novo entra pelo Zotero Connector ou pelo botão "Add Item by Identifier". Depois, sincronize.
