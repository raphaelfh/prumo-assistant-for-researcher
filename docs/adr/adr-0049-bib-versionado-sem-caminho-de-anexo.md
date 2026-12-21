# ADR-0049 — `.bib` versionado sem o caminho de anexo, por filtro `clean` do git

- Status: proposto
- Data: 2026-12-13
- Origem: pedido do mantenedor, depois de uma auditoria em projetos reais achar caminho absoluto de máquina no `.bib` versionado

## Contexto

O Better BibTeX grava no campo `file` de cada entrada o caminho absoluto do anexo, dentro do `storage/` do Zotero. O `docs/references/_references.bib` é versionado, então o caminho, com o nome de usuário da máquina, entrava no histórico de todo projeto. Nada avisava: nem o `pj_base`, nem o `prumo doctor`, nem o `paper lint`. Numa auditoria, todo projeto com auto-export ligado tinha o campo versionado, e num deles apareciam dois usuários de máquina diferentes, sinal de que o `.bib` de uma máquina já chegava com caminho inválido na outra.

O campo não pode simplesmente sair do arquivo: `prumo paper pdfs` resolve os PDFs por ele, de propósito offline, e é o único comando de `paper` que roda com o Zotero fechado. O Better BibTeX também não resolve sozinho: a preferência de caminho relativo (`relativeFilePaths`) só vale para anexo dentro da pasta para onde o `.bib` é exportado, e o `storage/` do Zotero fica fora dela.

## Decisão

1. **Filtro `clean` do git** chamado `prumo-bib`, em `core/bib_filter.py`. A linha `*.bib filter=prumo-bib` vai no `.gitattributes` do projeto e a config `filter.prumo-bib.clean` vai na config local do clone. O filtro remove o campo `file` do conteúdo que entra no índice: a linha que o Better BibTeX escreve e também as formas que outro exportador ou formatador pode produzir (`File`, valor entre aspas, valor quebrado em várias linhas). Valor sem fim até o fim do arquivo fica como está, para o filtro nunca cortar o resto do `.bib`. Pelo mesmo motivo, `file` que divide a linha com outro campo também fica, e o `doctor` continua acusando `[caminho_no_bib]` até o campo ir para uma linha própria. O arquivo em disco fica como o Better BibTeX escreveu.
2. **O comando do filtro é `sed`, não `prumo`.** O git roda o filtro pelo `sh` em qualquer cliente (terminal, IDE, GUI), onde o `prumo` pode não estar no `PATH`; filtro que falha deixa o conteúdo passar sem limpeza. `strip_file_fields` é a mesma regra em Python, e um teste com git de verdade prova que as duas coincidem.
3. **`prumo init` e `prumo update` instalam o filtro.** A linha do `.gitattributes` é acrescentada sem tocar no resto do arquivo, que é do pesquisador; por isso ela não entra no payload do `pj_base`. A config só é gravada onde há repositório.
4. **`prumo doctor`** ganha duas issues: `[caminho_no_bib]`, quando o índice tem `.bib` com o campo (remédio: `git add --renormalize .` e commit), e `[filtro_bib_inativo]`, quando o filtro não vale para o `.bib` neste clone e o `.bib` em disco tem o campo (remédio: `prumo update`). "Vale" é a config com o comando atual e o atributo que o próprio git resolve (`git check-attr`), de modo que uma regra do `.gitattributes` que anule a do prumo também aparece. Clone sem o campo em disco, caso de sessão na nuvem, não recebe a segunda.

## Alternativas rejeitadas

- **Omitir `file` no export do Better BibTeX** e resolver os PDFs pela API local: exige o Zotero aberto, o que a spec `2026-08-23-ponte-zotero-auditoria-design` já tinha recusado.
- **Exportar para um arquivo ignorado e gerar o `.bib` versionado no `paper sync`**: o `.bib` que Zettlr e Pandoc leem ficaria defasado até alguém rodar o sync.
- **Só avisar no `doctor`**: o caminho voltaria a cada auto-export, e o remédio seria manual a cada commit.

## Consequências

- O `.bib` versionado deixa de carregar caminho de máquina e passa a ser igual em qualquer clone.
- A config do filtro é local e não vem no clone: clone novo com Zotero precisa de um `prumo update`, e o `doctor` cobra.
- O filtro não reescreve o que já foi enviado. Projeto que já versionou o campo tira do índice com `git add --renormalize .`; o histórico remoto só muda com reescrita, que fica a cargo do projeto.
- O que o git escreve no disco vem do índice, já sem o campo: `git checkout` de outro branch, `pull` que traga outra versão do `.bib`, `stash pop` ou `reset --hard` deixam o `.bib` em disco sem os caminhos até o Better BibTeX exportar de novo. Nesse intervalo `prumo paper pdfs` não acha os PDFs; reexportar a coleção no Zotero resolve.
- Clone remoto não tem mais nem a pista de onde o PDF estava. Ler PDF fora da máquina do pesquisador pede outro transporte, tratado em issue própria.
- O ADR-0048 foi numerado em outro branch; este pula para 0049 para não colidir.
