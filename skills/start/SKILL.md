---
name: start
description: 'Porta de entrada do PAR: confere a instalação, cria ou diagnostica o projeto pj_* e indica o próximo passo. Use para "por onde eu começo?", "o que dá pra fazer aqui?", "que skill eu uso pra X?", "conecta minha base de conhecimento". Não executa a tarefa: encaminha para paper, wiki, protocol, write ou review.'
---

# start: por onde começar

**Resultado esperado.** O PAR funcionando nesta sessão e a pessoa sabendo qual é o próximo passo.

## 1. O CLI responde?

Rode `prumo --version`; a versão esperada está no bloco PAR, no fim desta página.

- **Sem terminal** (chat web, Cowork): só `review critique` e `write style` funcionam, sobre texto
  colado. Diga isso, indique o app Claude na aba Code ou o Antigravity, e pare.
- **`PAR: falta o uv`**: explique que o uv prepara o ambiente do PAR e, com um "sim", rode
  `curl -LsSf https://astral.sh/uv/install.sh | sh`. A primeira execução baixa cerca de 60 MB.
- **Sandbox** (saída 77): ofereça repetir o comando fora dele.
- **Outra versão, vinda de `~/.local/bin`**: é um CLI antigo instalado à parte. Ofereça uma vez
  `uv tool uninstall prumo-assistant-for-researcher`.
- **Outra versão, vinda de `shims/prumo`**: o plugin mudou nesta sessão. Peça uma sessão nova.

## 2. Em que pé está o projeto?

Rode `prumo doctor --json`.

**Dentro de um `pj_*`**, rode também `prumo status --json`. Diga em uma linha o tipo de estudo
(`question.kind`) e ofereça `next.say`, com o motivo `next.why`. Sem pergunta fechada, o próximo
passo é `/par:protocol question`, ou `/par:protocol gaps` se a pessoa ainda procura a pergunta.
Do doctor, trate só o que atrapalha agora:

- dependência ausente: mostre o `hint`.

**Fora de um `pj_*`**, pergunte que estudo será feito, em que idioma conversar, se há dado de
paciente e se ele identifica alguém (nome, prontuário, CPF, texto livre, DICOM com cabeçalho). Depois, um comando por vez e com um "sim" para cada:

1. `prumo init pj_<nome>`, com `--lang en-US` se for em inglês e `--no-patient-data` se não houver
   dado de paciente ou `--identifiable` se o dado identifica alguém. Para predição, `--with code,ml`. Nunca crie a estrutura à mão.
2. Sessão nova na pasta do projeto.
3. Zotero 9 ou mais novo aberto, com Better BibTeX 9.0.65 ou mais novo. Então
   `prumo paper connect "<coleção>"` e `prumo paper sync`. `--create` só se a pessoa pedir a
   criação da coleção: o CLI não desfaz.
4. Opcional: `npm install -g @tobilu/qmd` e `prumo wiki index`, para busca semântica.

## Base de conhecimento pessoal

Pasta da pessoa, fora dos projetos, lida em `~/.config/prumo/`:

- `templates/<tipo>.md`: template pessoal (`paper`, `projeto-cep`, `statistics`, `scientific`). O do
  projeto, em `.claude/writing_templates/`, vence.
- `guides/<tipo>/*.md`: guias lidos antes de escrever aquele tipo de texto.
- O resto é livre e consultado quando pertinente.

Para conectar uma pasta existente, confira que ela existe e que `~/.config/prumo` ainda não existe.
Com um "sim", `mkdir -p ~/.config && ln -s "<pasta>" ~/.config/prumo`. Se o destino já existir, diga
para onde aponta e pergunte.

<!-- prumo:guardrails:begin -->
**Objetivo do PAR.** Levar um estudo em saúde da pergunta ao manuscrito, no fluxo próprio do tipo de estudo, com cada afirmação ligada a uma fonte e cada decisão nas mãos do pesquisador.

**Guardrails**
1. **Fonte ou lacuna.** Cite só o que está no acervo ou o que você abriu. Sem fonte, escreva `[REF FALTANTE: <o que falta>]`.
2. **Nada inventado.** Número, resultado, registro e saída de comando vêm de dado ou execução real.
3. **O tipo de estudo manda.** Siga o cartão do tipo. Sem pergunta fechada, diga isso antes de seguir.
4. **O pesquisador decide.** Proponha e sinalize. Mudar a pergunta, aceitar revisão, apagar e sobrescrever texto dele pedem um "sim".
5. **O exato é do CLI.** O que o `prumo` faz não se refaz à mão, nem se simula quando falha.
6. **Cada arquivo tem dono.** O `.bib` é do Better BibTeX e os blocos `<!-- ...:begin -->` são do `prumo`. Não edite nenhum dos dois.
7. **Dado de paciente não sai do computador.** Fora do git e da busca web. No texto, só agregados; linha individual, só se o `AGENTS.md` do projeto disser que o dado é anonimizado.
8. **Ética em pesquisa fica fora.** O PAR organiza o documento com o que o pesquisador informa e não opina.
<!-- prumo:guardrails:end -->

<!-- prumo:runtime:begin -->
**PAR 0.72.11** · raiz do plugin: `${CLAUDE_PLUGIN_ROOT}` (se aparecer a variável em vez de um caminho, você está no Antigravity: a raiz é a pasta que contém este arquivo e o `shims/`)
- **CLI:** `prumo <args>`. No Antigravity, ou se `prumo` não existir, `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso em cada comando.
- **Falhou?** Uma linha `PAR:` traz a correção: repasse-a e pare. Se faltar o CLI ou um projeto `pj_*`, use `/par:start`.
- **Tools MCP:** `mcp__plugin_par_prumo__*` no Claude, `<pasta do plugin>_prumo` no Antigravity.
- **Skills:** `/par:<skill>` no Claude, `/<skill>` no Antigravity.
- **Agents:** em `<raiz>/agents/`. Se o host não registrar o agent, despache um subagent com o corpo do arquivo; sem subagent, siga-o você mesmo.
- **Base pessoal:** `~/.config/prumo/`, se existir. Ao escrever, planejar análise ou revisar, leia o que for pertinente e diga o que usou.
<!-- prumo:runtime:end -->
