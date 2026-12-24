---
name: library
description: "Gerencia o acervo bibliográfico do pj_* (docs/references/): sincroniza .bib do Zotero/BBT, atualiza grafo de citação passivo, marca paper principal, lista bibliografia, busca por palavra-chave, vê quem cita quem, audita consistência .bib↔notas."
argument-hint: "[sync | update-cites | set-primary <citekey> | list | graph <citekey> | sync-bib | find <query> | connect <coleção>]"
allowed-tools: Read Write Edit Glob Grep Bash(prumo paper sync *) Bash(prumo paper sync-pdfs *) Bash(prumo paper graph *) Bash(prumo paper find *) Bash(prumo paper lint *) Bash(prumo paper set-primary *) Bash(prumo paper migrate-layout *) Bash(rg *)
prumo:
  version: 1.0.0
  determinism: deterministic
  agent_compat: [claude-code]
  cost_estimate: ~1-3k tokens
  inputs:
    operation: required (sync | update-cites | set-primary | list | graph | sync-bib | find | connect)
    args: optional (operation-specific)
  requires: [cli, zotero]
  phrases:
    - "sincroniza minha bibliografia"
    - "o que eu anotei no Zotero sobre este paper"
    - "encontra paper sobre Y"
    - "quem cita Z"
    - "marca o paper principal"
    - "liga o projeto à coleção do Zotero"
  legacy: [paper-manager]
---

# Paper Manager — acervo bibliográfico de `pj_*/docs/references/`

<!-- prumo:preflight:begin -->
> **Preflight — antes de qualquer operação deste modo:**
>
> 1. **Superfície e CLI:** fora de um agente com terminal no seu Mac, Linux ou WSL2 (Claude Code
>    no app ou no terminal, Antigravity, Codex no app ChatGPT ou no terminal), isto é, numa
>    tarefa do Cowork, num chat web, numa sessão SSH ou no Windows fora do WSL2, diga em uma frase
>    que este modo não roda aqui e pare. Senão, rode `prumo --version`
>    (sem `prumo`, a forma `sh … --version` do bloco PAR; cada comando pedirá permissão). O
>    esperado é `prumo <versão do bloco PAR da porta>`.
>    - Linha `PAR:` do sandbox (saída 77): ofereça repetir o comando fora do sandbox, pedindo
>      permissão.
>    - Qualquer outra saída (outra versão, `PAR: falta o uv`, outra linha `PAR:`, nada): roteie
>      para `/par:start`, que resolve, e pare.
>    Nunca simule a operação.
> 2. **Estrutura:** se o diretório não tiver `docs/references/` de um `pj_*`,
>    oriente `prumo init pj_<nome>`; nunca crie o scaffold à mão.
> 3. **Zotero:** confira `prumo doctor --json` → `external_deps[name=zotero].present`;
>    ausente/fechado → recuse operações que dependem dele citando o hint do doctor
>    (abrir o Zotero; instalar Better BibTeX).
<!-- prumo:preflight:end -->

Skill para manter o acervo de papers como motor file-based: 1 `.md` por paper, 1 BibTeX central, PDFs em `pdfs/` (gitignored).

Pressuposto: o diretório corrente é um `pj_*` com a estrutura padrão em `docs/references/`. Se `docs/references/` não existir, orientar `prumo init pj_<nome>` (via /par:start se o CLI não existir) — nunca retrofit manual.

## Layout esperado

```
pj_*/docs/references/
├── .gitignore
├── _index.md
├── _note_template.md            # template base (vai virar _meta.md)
├── _references.bib
├── pdfs/<citekey>.pdf           # gitignored
└── papers/<citekey>/            # 1 PASTA por paper (layout α)
    ├── _meta.md                 # YAML CSL-JSON + body humano
    ├── _extract.md              # callout estruturado (gerado pelo modo `paper extract`)
    ├── _annotations.md          # legado, não gerado
    └── note__<itemKey>__<slug>.md  # legado, não gerado
```

Notas legadas (`notes/<key>.md` plano, `_annotations.md`, `note__*.md`) podem ser lidas; nenhum comando as atualiza. Para migrar: `prumo paper migrate-layout`.

## YAML é a única fonte de verdade

Toda metadata vive no **frontmatter** da nota. Metadata inline no corpo (campo solto,
tabela de propriedades, `key: value` em parágrafo) é proibida em nota versionada — polui
o RAG file-based que o `wiki query` e o `qmd` varrem.

A forma canônica da nota de paper é `docs/references/_note_template.md`, no próprio
projeto: campos, valores permitidos e seções fixas saem de lá, não da sua memória.

## Citation key — Better BibTeX

Formato: `<sobrenomeMinúsculo><ano><primeiraPalavraTítuloMinúscula>` em ASCII puro (sem acentos, sem espaços, sem hífen). Desempate com sufixo `a/b/c` se colidir com nota existente.

Exemplo: autor Smith, 2024, título "Combinado model for risk grading" → `smith2024combinado`.

Regras:
- Sobrenome do **primeiro autor** em minúsculo ASCII.
- Ano de publicação (issued.date-parts[0][0] no CSL-JSON).
- Primeira palavra "significativa" do título (ignorar `a`, `an`, `the`, `on`, `of`, `and`, `in`).
- Se a nota `papers/<citekey>/_meta.md` já existir, adicionar sufixo: `smith2024combinadoa`, `smith2024combinadob`, etc.

## Operações

O Zotero é a fonte única de metadata e PDF. PDFs do projeto: `prumo paper sync-pdfs`.

### 1. `sync`

Propaga o estado do `_references.bib` (exportado pelo Better BibTeX do Zotero) para `docs/references/papers/<key>/_meta.md` (layout α). Idempotente; pode ser rodado a qualquer momento.

Passos:
1. Executar via `Bash`:
   ```bash
   prumo paper sync <pj_path_absoluto>
   ```
   (cwd tipicamente é o próprio `pj_*`, então `<pj_path_absoluto>` é `$PWD`.)

2. Em seguida, sempre rodar `update-cites` (operação 2) — o grafo passivo é parte do contrato de `sync`:
   ```bash
   prumo paper graph <pj_path_absoluto>
   ```

3. Relatar ao usuário:
   ```
   ✓ N notas novas, M atualizadas, K órfãs.
   ✓ Grafo: +X arestas, -Y removidas.
   Para extrair conteúdo dos PDFs: /par:paper extract
   ```

4. **Órfãs** (citekey em `papers/` mas ausente do `.bib`) **não são deletadas** automaticamente — é aviso para o usuário renomear no Zotero ou deletar a nota à mão.

### Anotações, notas e a biblioteca inteira do Zotero (fora do PAR)

O PAR trabalha com o `.bib` do projeto e com os PDFs de `docs/references/pdfs/`. Ficam fora dele: destaques, comentários e notas-filhas do Zotero, busca na biblioteca inteira e cadastro de itens.

1. Se esta sessão tiver uma dessas ferramentas, use-a:
   - Com a skill `zotero-cli`: do citekey ao item, `zotero-cli --json search --mode citekey <citekey>`; depois `zotero-cli --json annotations list --item-key <KEY>` ou `zotero-cli --json notes list --item-key <KEY>`.
   - Com as tools `mcp__zotero__*`: use as equivalentes de busca por citekey, de anotações e de notas do item, só de leitura.
   - Cada comando ou tool pede permissão; não tente evitar essa confirmação.
2. Escrever no Zotero (adicionar por DOI, notas, tags, anotações) só quando o usuário pedir com as palavras dele.
   - Se aparecer "Cannot perform write operations", repasse: é preciso o Zotero 10 e `zotero-mcp authorize-local`.
   - Nunca sugira chave da Web API do Zotero.
3. Sem essas ferramentas, diga em 1 linha: "Isso fica fora do PAR: o PAR não lê destaques nem notas do Zotero." Depois ofereça ler o PDF do projeto e aponte a seção "Perguntar ao seu Zotero" de https://github.com/raphaelfh/prumo-assistant-for-researcher/blob/main/docs/onboarding-pesquisador.md. Não instale nada.
4. Para adicionar um paper: Zotero Connector no navegador, ou a varinha "Add Item by Identifier" no Zotero. O Better BibTeX atualiza o `.bib`; depois rode `prumo paper sync`.

### 2. `update-cites`

Invocar separadamente se o usuário quiser re-rodar só o grafo (ex.: acabou de escrever wikilinks novos). Idempotente; zero custo.

```bash
prumo paper graph <pj_path_absoluto>
```

### 3. `set-primary <citekey>`

Marca um paper como `role: primary` (apenas 1 por projeto).

Passos:
1. `rg "^role: primary" docs/references/papers/` para achar o `primary` atual.
2. Se existir, editar esse `.md` trocando `role: primary` → `role: supporting`.
3. Editar `papers/<citekey>/_meta.md` trocando `role: supporting` (ou `background`/`replaced`) → `role: primary`.
4. Atualizar a seção "Paper principal" do `_index.md` com a citação `[@<citekey>]` + título + venue + ano.
5. Confirmar ao usuário com diff das mudanças.

### 4. `list`

Lista tabular dos papers do acervo.

Passos:
1. `Glob docs/references/papers/*/_meta.md`.
2. Para cada nota, `Read` e extrair do YAML: `id`, `role`, `status`, `year`, `tldr`, `tags`.
3. Imprimir tabela markdown: `| citekey | role | status | year | tldr |`.

### 5. `graph <citekey>`

Mostra vizinhos do paper no grafo de citações.

Passos:
1. `Read docs/references/papers/<citekey>/_meta.md` → campo `cites: [...]` → lista de quem este paper cita (dentro do acervo).
2. `rg "@<citekey>\b" docs/references/papers/ -l` (gramática Pandoc: `[@k]` e `@k`) + `rg "^\s*-\s*<citekey>\s*$" docs/references/papers/ -l` (campo `cites:`, em bloco) → quem cita este paper.

   > O `\b` final evita colisão de prefixo (`@smith2025review` casaria também
   > `@smith2025reviewX`). Citekey Pandoc admite `-`, `.`, `:` e `_`, então
   > `\b` não é infalível — confira a lista antes de reportar.
3. Imprimir duas listas: **cita** (forward) e **citado por** (reverse).
4. Se o paper cita algo que não tem `.md` correspondente, reportar como "paper conhecido mas sem nota — está só no `.bib`".

### 6. `sync-bib`

Audita consistência entre `papers/*/_meta.md` e `_references.bib`.

Passos:
1. Coletar citekeys em `papers/`: `rg "^id: " papers/ -N` → set A.
2. Coletar citekeys em `_references.bib`: `rg "^@\w+\{([^,]+)," _references.bib -o -r '$1'` → set B.
3. Reportar:
   - Notas sem entrada BibTeX: A \ B.
   - Entradas BibTeX sem nota: B \ A (paper conhecido mas sem literature note).
4. Não fazer nada automaticamente — apenas listar. Usuário decide se quer criar a nota (`prumo paper sync`) ou remover a entrada do `.bib`.

### 7. `find <query>`

Fuzzy lookup no acervo por autor + título + ano + tldr. Útil para o usuário obter o citekey rapidamente quando quer citar num notebook/IDE sem abrir o editor.

Passos:

1. Executar:
   ```bash
   prumo paper find "<query>" --path <pj_path_absoluto>
   ```

2. Mostrar o output integral (já vem formatado: citekey, role, status, author, title, year, tldr).

3. Se o usuário estiver claramente querendo inserir uma citação em um arquivo aberto, oferecer proativamente "quer que eu edite o arquivo `<nome>` e insira `[@<citekey>]` na linha <N>?".

### 8. `connect <coleção>`

Liga o `.bib` do projeto a uma coleção do Zotero via autoexport do Better BibTeX. Normalmente é rodado uma única vez, logo depois de `prumo init`.

Quando o usuário pedir algo como "conecta minha coleção X" (ou "liga meu projeto na coleção X do Zotero"). Se ele disser que a coleção está selecionada no Zotero ("a que está aberta no Zotero", "essa que eu cliquei"), use `--selected` no lugar do nome (passo 2b).

Passos:

1. **Pré-condição**: Zotero aberto (com Better BibTeX instalado). Se não estiver, o comando falha com mensagem clara e exit code 2 — não insista sem reabrir o Zotero.
2. Executar via `Bash`:
   ```bash
   prumo paper connect "X"
   ```
   2b. Com a coleção selecionada no Zotero, sem digitar o nome:
   ```bash
   prumo paper connect --selected
   ```
   Se o comando responder que a biblioteca inteira está selecionada, peça ao usuário que clique na coleção do projeto na coluna da esquerda do Zotero e repita. `--selected` não combina com nome, `--create` nem `--library`.
3. Se o CLI responder que o nome é ambíguo (mesma coleção em mais de uma biblioteca), rodar de novo acrescentando `--library`:
   ```bash
   prumo paper connect "X" --library "<nome da biblioteca>"
   ```
4. Se o CLI responder que a coleção **não existe**, NÃO improvise: mostre as sugestões parecidas que o próprio comando devolveu e pergunte ao usuário se ele quis dizer uma delas **ou** se quer criar a coleção. Só com a resposta dele em mãos vá para o passo 5.
5. **Somente se o usuário pedir a criação em palavras dele** ("cria essa coleção", "ela ainda não existe, pode criar"), rode com `--create`:
   ```bash
   prumo paper connect "X" --create
   ```
   O comando imprime o caminho completo que vai materializar, segmento por segmento, e pede confirmação. Repasse esse eco ao usuário como veio — é a última barreira antes de a coleção nascer de verdade no acervo dele.
6. Em caso de sucesso, sugerir o próximo passo ao usuário:
   ```bash
   prumo paper sync
   ```
   Se `exported` vier `false`, repasse a dica do comando (o BBT pode levar alguns segundos; BBT ≥ 9.0.65).
7. O `connect` grava a coleção em `.claude/zotero.toml`; é o que o `prumo status` e o painel "Projeto" mostram. Projeto conectado antes disso (o comando recusa com "já tem entradas") e o usuário quer ver ou corrigir a coleção mostrada: registre sem mexer no Zotero:
   ```bash
   prumo paper connect "X" --record
   ```
   (ou `prumo paper connect --selected --record`, com a coleção selecionada no Zotero). O comando não confere o export automático; repasse o pedido de conferir no Zotero.
8. Avisos que aparecem depois do connect: o `prumo doctor` confere o vínculo pelo Better BibTeX e avisa quando o `.bib` difere da coleção gravada; o `prumo status` e o painel avisam "o Zotero está em …" quando a coleção selecionada no Zotero não é a do projeto, porque é nela que o Zotero Connector do navegador salva. Repasse o aviso; o remédio é clicar na coleção certa no Zotero (ou, se a bibliografia mudou mesmo de coleção, `prumo paper connect --selected --record`).

Regras duras:

- **NUNCA** criar ou editar `_references.bib` à mão para "ajudar" — o autoexport é responsabilidade exclusiva do Better BibTeX; a skill não simula esse trabalho.
- **NUNCA acrescente `--create` ou `--yes` por iniciativa própria**, nem para "resolver" um typo ou desatolar um comando que falhou: `--create` cria coleção no acervo real e **não tem desfazer** (limpar é manual na UI do Zotero).
- O comando recusa conectar quando o `.bib` já tem entradas, para não sobrescrevê-lo; se ele já vem do Better BibTeX, siga com `prumo paper sync`.

## Erros comuns

- **Citekey colide**: adicionar sufixo `a/b/c` automaticamente (ex.: `smith2024combinado` já existe → `smith2024combinadoa`).
- **`docs/references/` não existe**: orientar `prumo init pj_<nome>`.
- **PDF presente mas sem nota**: rodar `prumo paper sync` para gerar a nota a partir da entrada do `.bib`; o campo `pdf:` vai apontar para o arquivo correto.

## Boundaries

- Skill **não** edita o `.gitignore` nem arquivos fora de `docs/references/`.
- Skill **não** faz commits — deixa isso para o usuário.
