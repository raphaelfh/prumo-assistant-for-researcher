---
name: lint
description: "Relatório de saúde do wiki: links e citekeys quebrados, páginas órfãs, contradições e afirmações desatualizadas."
allowed-tools: Read Glob Grep Bash(prumo wiki *)
prumo:
  phrases:
    - "audita o wiki"
    - "encontra páginas órfãs"
    - "o wiki está consistente?"
  legacy: [wiki-lint]
---

# lint: auditar o wiki

**Pronto quando** o relatório está arquivado, com os achados do CLI e os de leitura separados, e o
pesquisador sabe o que corrigir primeiro. Nenhuma página auditada foi alterada ou apagada.

## 1. O que o CLI acha

`prumo wiki lint --json`. Relate os achados como vieram, sem refazer a checagem. O que os códigos não
dizem sozinhos:

- `orphan_page`: nenhuma página do escopo aponta para ela. Pode ser um rascunho. Para órfãs em
  tabelas, figuras e drafts, sugira um `docs/studies/<escopo>/README.md` que aponte para elas.
- `broken_citekey`: só vê a forma `[@chave]`, de propósito.
- `dead_link` e `ambiguous_link`: wikilink só resolve dentro do próprio escopo.
- `concept_candidate`: termo citado três vezes ou mais sem página; candidato a `/par:wiki ingest`.
- `stat_mismatch`: %, IC de Wilson ou q de BH que não bate com o recálculo. Vem primeiro na lista.

Bibliografia (órfãs do `.bib`, `primary` duplicado) é `prumo paper lint`, em `/par:paper library`.

## 2. O que só a leitura acha

Pule esta parte se o pedido for rápido (`--quick`) e registre que ela foi pulada. Leia as notas
`type: finding` e `type: concept`, até 30 por rodada. Se houver mais, liste as que ficaram de fora.

- **Contradição**: duas páginas afirmam coisas incompatíveis sobre a mesma população e o mesmo
  desfecho.
- **Desatualizada**: uma fonte com `date:` posterior contradiz a fonte em que o finding se apoia.
- **Substituída sem ligação**: finding com `status: superseded` sem a linha
  `- Superseded by [[<finding-novo>]]` em `## Ressalvas`.

Cite as duas páginas e o trecho de cada uma. Diferença explicada por coorte, métrica ou horizonte não
é contradição.

## 3. Relatório

O comando cria a nota e atualiza `_index.md` e `_log.md`. Com mais de um escopo, acrescente
`--path docs/studies/<escopo>`. O mesmo `--slug` sobrescreve o relatório do dia.

```bash
prumo wiki finding --slug "_lint_<AAAA-MM-DD>" --title "Wiki lint, <AAAA-MM-DD>" \
  --date "<AAAA-MM-DD>" --tags '["lint"]' --generator wiki/lint --json <<'MD'
## Pergunta
O wiki está consistente em <AAAA-MM-DD>?

## Resposta curta
<sem achados, ou quantos e quais importam>

## Evidências
<achados do CLI por código; depois contradições, desatualizadas e substituídas>

## Ressalvas
<o que é julgamento de leitura; o que não foi lido>
MD
```
