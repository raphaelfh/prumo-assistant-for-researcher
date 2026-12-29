# Decisões do PAR

As decisões que ainda valem e que o código sozinho não explica. O número é o da ADR
original, para que `ADR-NNNN` citado no código ou no CHANGELOG continue achável aqui; o
texto completo está no histórico do git (`git log --all -- docs/adr`). Decisão nova entra
como uma linha; decisão revista troca a linha.

## Princípios

1. **Um lugar só.** Cada operação mora em `domains/<X>/`; CLI e skills são fachadas.
2. **Determinístico antes de agêntico.** O que o CLI resolve, a skill não refaz.
3. **Objetivo e limites, não passo a passo.** Skill diz o resultado esperado, os guardrails
   e o que o modelo não tem como saber. O resto é ruído.
4. **Formato muda junto com os projetos.** Primeiro se levam os `pj_*` em uso ao formato novo; depois a
   leitura antiga sai. Não se guarda compatibilidade.
5. **Proveniência no artefato.** Todo arquivo gerado leva o bloco `_meta`.
6. **Só entra o que dói.** Recurso novo exige uso real; recurso sem uso sai.
7. **Derivado é gerado.** Versão e índices têm uma fonte e um script.

## Plugin e distribuição

- **0002, 0010** A raiz do plugin é a raiz do repo; `skills/`, `agents/` e `templates/` entram no wheel.
- **0003, 0032** O frontmatter é a única metadata; são o `start` e cinco skills com modos.
- **0004** O pacote Python nunca chama LLM.
- **0038** Um lançador só (`shims/prumo`), com o venv chaveado por `uv.lock` + lançador. Não criar `bin/`: chat e Cowork recusam o plugin.
- Sem painel nem mod: a etapa do estudo sai no `prumo status`. O painel existiu e não foi usado.
- **0040, 0050** Um manifesto por host, todos apontando para as mesmas skills. Sem hooks no Antigravity.
- **0033** Os três agents só leem. O `_extract.md` orienta, mas nunca é evidência: quem julga lê o PDF.
- **0051** `~/.config/prumo/config.toml` inválido nunca derruba o comando: a mensagem diz a correção.
- **0015** Pré-1.0: PATCH para tudo; MINOR só quando quebra algo.

## Código

- **0005** `core/` não importa `domains/`; os domínios não se importam, exceto `write` → `protocol`.
- **0017** `status.py` fica no topo do pacote porque compõe domínios.
- Sem servidor MCP: repetia o CLI, nenhuma skill o chamava e trazia mais dependências que todo o resto.
- **0006** Schemas versionados em `domains/<X>/schemas/`.
- **0009** A máquina só escreve dentro de blocos `<!-- x:begin -->` / `<!-- x:end -->`.
- **0036** Proveniência só no `_meta` do artefato; não há trace separado.

## Zotero e citação

- **0007** Zotero por `urllib` em `127.0.0.1`; `localhost` pode cair no IPv6 e falhar.
- **0018** Só DOI e PMID saem da máquina na verificação de referências.
- **0020, 0028** `connect` nunca cria coleção sem `--create`: não há como desfazer pelo CLI.
- **0037** Anotações e notas do Zotero ficam fora do PAR. O export exige Pandoc 3.8.2 ou mais novo.
- **0044** O vínculo com o Zotero é gravado pela chave da coleção, não pelo nome.
- **0049** Um filtro git tira o caminho do anexo do `.bib` versionado; é `sed` porque o `prumo` pode não estar no PATH.

## Projeto `pj_*`

- **0008, 0022, 0024** `docs/` é a raiz de leitura; um paper por pasta (citekey); o escopo é definido por posição em `docs/studies/<slug>/`.
- **0023, 0025, 0030** O tipo da página é o campo `type:`, não a pasta.
- **0027** O `pj_*` com código é um pacote instalável: import por `uv sync`, nunca por `sys.path`.
- **0029** `prumo update` compara com o template ao vivo e só pergunta onde difere.
- **0031, 0047** Rodadas em `experiments/`, sem bundle no git; notebook nasce por `prumo add notebook`.
- **0045** A base pessoal do pesquisador fica em `~/.config/prumo/`, fora de qualquer repo.
- **0046** O texto do PAR no `AGENTS.md` do projeto é todo um bloco gerado, com os valores da config; fora dele só o que é do projeto.
- **0055** Dado de paciente é anonimizado por padrão. Célula mínima 5 e veto a linha individual só com
  `identifiable = true`; `min_cell` gravado vence. Agente que achar identificador para e avisa.
- **0052** `feedback/` e `submissions/` não são evidência.

## Protocolo e escrita

- **0041, 0042, 0054** A pergunta do estudo é o centro; PICOT é um framework opcional; cada tipo de estudo tem um cartão que manda no fluxo.
- **0056** `gaps` vem antes da pergunta, orienta e não bloqueia; o FINER não vira nota nem soma.
- Na volta do Word, o modelo aplica as mudanças no `.md` e o CLI confere: a página exportada tem de ficar igual
  ao docx com tudo aceito. O ciclo com marcas e mapas (0016) saiu: recusava tabela e não via mudança sem marca.
- Manuscrito que nasce em Word entra uma vez por `write import`; dali em diante o texto de trabalho é o `.md`.
- **0019, 0021** O idioma de escrita vem por cascata (argumento, documento, config), padrão en-US.
- **0035** Figuras e tabelas são numeradas por filtro Lua, antes do citeproc.

## Fora de escopo

- Orientar sobre ética em pesquisa: o PAR organiza o documento, não opina.
- IDE, framework de modelagem, orquestrador de pipeline de dados.
- Escrever no Zotero além do vínculo da coleção.
