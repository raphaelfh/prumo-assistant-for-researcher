# Changelog

Todas as mudanças relevantes deste plugin.

Versões anteriores à 0.72.0: `git log` e as [releases do GitHub](https://github.com/raphaelfh/prumo-assistant-for-researcher/releases).

## [Não publicado]

## [0.73.1] - 2026-12-29

### Adicionado

- **Manuscrito que só existe em Word entra no projeto.** `prumo write import <docx> --to <página.md>` cria a
  página, com tabelas, imagens e as citações do Zotero ligadas ao `.bib`; `write manuscript` liga as
  escritas à mão. O `prumo status` reconhece esse manuscrito em vez de dizer "sem draft".

### Alterado

- **`prumo update` atualiza todo o texto do PAR no `AGENTS.md` do projeto**, não só idioma e dado de
  paciente. Fora do bloco fica o que é só do projeto; o texto antigo que sobrar abaixo do bloco pode sair.

### Corrigido

- **`prumo status` avisa das referências do `.bib` que ainda não têm nota.** Antes elas não apareciam.

## [0.73.0] - 2026-12-29

### ⚠ Breaking

- **O PAR ficou menor.** Saem o que ninguém usava: os comandos `prumo capture`, `prumo skills`,
  `prumo write compose`, `prumo write list-styles` e `prumo wiki stats`, e o modo `protocol picot`
  (use `protocol question`, que continua aceitando PICOT).
- **O suporte ao Codex e ao app ChatGPT saiu.** Ficam o Claude e o Antigravity.
- **O painel "Projeto" saiu**, com o `/projeto`, a linha de status, a pergunta do estudo no system prompt e
  as tools MCP dele. A etapa do estudo continua em `prumo status`.
- **`wiki study` saiu**, com `prumo wiki study-start`, `study-step` e `study-finish`.
- **Modos juntados.** `write section` virou parte de `write manuscript`, e a declaração de uso de IA, de
  `write export`. O comando `prumo write disclosure` continua igual.
- **A compatibilidade com projeto antigo saiu:** `.claude/picot.toml`, nota de paper solta em
  `papers/<citekey>.md` (e o `prumo paper migrate-layout`), feedback fora de `feedback/` e os nomes
  antigos de skill. Antes de atualizar, rode `prumo update` e `prumo paper migrate-layout` com a 0.72.11.
- **A volta do Word ficou direta.** Saem `prumo write review ingest`, `events` e `apply`, o modo
  `review reconcile`, a pasta `reviews/`, `prumo write extract-comments`, a opção `--final` e a dependência
  `adeu`. No lugar, `review word` e `prumo write returned`: o modelo lê o que mudou no Word,
  aplica o que você aceitar e o CLI confere o resultado. Agora valem mudança em tabela, nota e equação, e
  aparece o que foi mudado sem controle de alterações, inclusive dentro
  de uma citação. O docx é um só, com o Zotero liberado.
- **O servidor MCP saiu.** Repetia o CLI, e nenhuma skill o chamava. O ambiente do plugin será baixado de
  novo, bem menor.
- **Também saíram, por falta de uso:** `prumo paper graph` e o campo `cites:` das notas, `prumo protocol
  detect-mode`, `prumo write list-templates` e o export em Typst e PDF. A comparação do draft com o
  protocolo, que era por palavras-chave no `prumo protocol diff`, passou para o parecer do `review critique`.
- **Dado de paciente passa a ser anonimizado por padrão.** Célula mínima e proibição de linha ou ponto
  individual só valem em projeto com `[safe_outputs].identifiable = true`; nome, prontuário e outros
  identificadores continuam proibidos em todos. Projeto que tinha a célula mínima 5 só por default a perde
  no próximo `prumo update`, que avisa e diz como mantê-la: `identifiable = true` ou `min_cell = 5`
  (exigência do CEP ou de quem cedeu o dado). `prumo init` pergunta; sem wizard, use `--identifiable`.

### Reescrito

- **Todas as skills, com menos texto.** Cada modo diz quando está pronto, os limites e o que o modelo não
  tem como saber. Os guardrails são os mesmos em toda skill e no Antigravity.
- **A documentação do repositório.** Specs, planos e ADRs antigos ficam no histórico do git; o que ainda
  vale está em `docs/decisoes.md`.

### Adicionado

- **`/par:protocol gaps`: lacunas, tendências e FINER antes de fechar a pergunta.** Busca o que já se
  sabe e o que está em andamento, diz por que cada lacuna existe e compara de 2 a 4 perguntas pelo
  FINER (factível, interessante, nova, ética, relevante). A síntese vira uma nota do estudo, com a
  busca registrada. Orienta e não bloqueia: `protocol question` a oferece uma vez (ADR-0056).
- **O manuscrito ganhou uma seção de declarações:** disponibilidade de dados e de código, ética,
  contribuição dos autores, financiamento e conflitos.

### Alterado

- **O PAR deixa de orientar sobre ética em pesquisa.** Saem as regras de quando o CEP ou o TCLE é
  dispensável, algumas erradas. `protocol cep` só organiza o documento com o que a pesquisadora
  informar.
- **O registro de estudo de predição passou de opcional a recomendado** no cartão do tipo.

### Corrigido

- **`write export` avisa quando o pandoc é anterior a 3.8.2.** O erro culpava a legenda da tabela, e
  o docx podia sair com citações que o Zotero não lê, sem aviso.
- **Plano de análise e projeto CEP não contam mais como draft do manuscrito** no `prumo status`.
- **O esqueleto do plano estatístico não fixa mais caso completo como análise primária** nem manda
  excluir seguimento curto contra viés de tempo imortal, o que podia criar viés. Projeto já criado
  guarda o texto antigo: revise os itens 0.4 e S2 do plano.
- **O plano gerado por `protocol sap` e o projeto de `protocol cep` contam no `prumo status`**, e o
  plano passa a ser lido na escrita e no ajuste de modelo.

## [0.72.11] - 2026-12-23

### Adicionado

- **O fluxo segue o tipo de estudo.** Ensaio clínico, observacional, predição, revisão,
  experimental, qualitativo, métodos mistos, avaliação econômica e relato de caso têm cada um um
  cartão com os passos, o que entra no protocolo, no plano de análise e no manuscrito, os erros que
  a revisão procura e o que não cabe naquele desenho. `protocol`, `write`, `review` e `start` leem o
  cartão do tipo gravado em `.claude/question.toml` (ADR-0054).
- **`protocol question` separa os tipos que se confundem:** modelo feito em coorte retrospectiva é
  predição, não observacional; comparar tratamentos que já aconteceram é observacional, não clínico.
- **Etapa Registro no painel e no `prumo status`**, só em estudo clínico e revisão. Avisa, sem
  bloquear, até o número entrar em `registration` na pergunta do estudo.

### Alterado

- **O plano de análise e o manuscrito deixam de pedir splits, treino e calibração** fora de estudo
  de predição.
- **O `prumo status` não cobra mais** projeto CEP de revisão e estudo teórico, nem plano estatístico
  de estudo qualitativo, teórico e relato de caso.
- **A crítica aceita ARRIVE, COREQ, SRQR, GRAMMS, CHEERS e CARE** como diretriz aplicada.

## [0.72.10] - 2026-12-21

### Corrigido

- **`prumo doctor` volta a passar.** As diretrizes de relato de `review critique` e `protocol sap`
  tinham mais de 180 dias sem revisão, e isso derrubava o exit code em todo projeto. Revisadas em
  2026-12-21.

### Alterado

- **Diretrizes de relato atualizadas:** entram STARD-AI (acurácia diagnóstica com IA), CHART
  (avaliação de chatbot em saúde), CHEERS-AI e SPIRIT 2025; CLAIM passa a citar a versão de 2024.
  O relatório da crítica aceita STARD, STARD-AI e CHART como diretriz aplicada.
  O guia avisa que CONSORT-AI e SPIRIT-AI ainda seguem a numeração antiga e que o PRISMA 2020 terá
  atualização sobre IA generativa.

## [0.72.9] - 2026-12-21

### Adicionado

- **`feedback/` e `submissions/` no escopo.** Retorno de coautor, orientador, colega ou IA fica em
  `docs/studies/<slug>/feedback/<data>_<origem>.md`; pacote enviado a periódico, CEP ou banca, em
  `submissions/<destino>/`, por rodada. Os dois usam a mesma tabela ponto a ponto (`R2.3`; `open`,
  `done`, `declined`). O `prumo wiki lint` confere o formato (`feedback_format`) (ADR-0052).
- **`prumo write open-points`** lista os pontos ainda sem resposta do projeto.

### Alterado

- **`prumo write extract-comments` grava em `feedback/`**, não mais em `docs/comments/`: uma linha
  da tabela por comentário. `--source` diz quem revisou, `--from` dá o nome da origem e `--target`,
  o texto comentado. Rodar de novo no mesmo dia cria `-2` em vez de sobrescrever as respostas.
- **`review critique` arquiva em `feedback/`**, com a tabela ponto a ponto, não mais em `notes/`.
- Arquivos nos lugares antigos continuam legíveis; o `prumo doctor` avisa com `[feedback_antigo]`,
  sem mudar o exit code.

## [0.72.8] - 2026-12-21

### Corrigido

- **`prumo update` não deixa mais o Claude sem a regra de dado de paciente.** Em projeto cujo
  `CLAUDE.md` não importava o `AGENTS.md`, o comando apagava `.claude/rules/safe_outputs.md` e
  punha a regra num arquivo que o Claude Code não lia. Agora o `CLAUDE.md` passa a importar o
  `AGENTS.md` antes: cópia intacta do template vira só o import, e a editada mantém o texto. O
  `prumo doctor` avisa em `[fora_do_padrao]`. Se você rodou o `update` desde a 0.72.1, rode de novo
  (ADR-0046, Princípio VIII).

## [0.72.7] - 2026-12-21

### Alterado

- **O `AGENTS.md` do projeto diz como verificar antes de encerrar.** O `pj_base` ganha a linha
  "Antes de dizer que terminou" (`prumo doctor`; com código, `ruff check` e `pytest`), que vale
  para todo agente. Projeto existente não é alterado: copie a linha do template se quiser.

### Corrigido

- **Filtro do `.bib` cobre mais formas do campo `file`.** Além da linha que o Better BibTeX
  escreve, o filtro tira do commit `File`/`FILE`, valor entre aspas e valor quebrado em várias
  linhas. O `[filtro_bib_inativo]` do `prumo doctor` passa a perguntar ao git se o filtro vale
  para o `.bib`, e um `.bib` fora de UTF-8 não derruba mais o comando. O comando do filtro mudou:
  rode `prumo update` em cada projeto para regravá-lo (ADR-0049).

## [0.72.6] - 2026-12-21

### Corrigido

- **A crítica do draft não entra mais no manuscrito composto.** O modo `review critique`
  arquivava o relatório como `type: finding`, e a composição junta todo finding de `notes/`. O
  relatório agora sai com `type: feedback` e `source: ai`, e a composição ignora também os
  `_peer_review_*` já gravados como finding (ADR-0052).
- **Declaração de uso de IA.** O `reviews/<slug>/review.md`, cópia de trabalho do ciclo de
  revisão, não conta mais o mesmo draft duas vezes, e a crítica arquivada passa a gravar o
  `_meta` que a declaração lê (Princípio V). Crítica arquivada antes desta versão continua sem
  `_meta`: arquive de novo ou acrescente o bloco. Projeto guardado dentro de uma pasta chamada
  `build` (ou outra da lista de exclusão) deixa de ser ignorado por inteiro.
- **`prumo write extract-comments` grava no projeto.** O padrão `docs/comments/` era relativo à
  pasta onde o comando rodava. Agora é o do projeto que contém o docx ou, se ele estiver fora
  (Downloads, por exemplo), o do projeto atual. Fora de qualquer projeto o comando para e pede
  `--out-dir`.

## [0.72.5] - 2026-12-21

### Adicionado

- **WSL2 no Windows.** O PAR passa a rodar dentro do WSL2, com o Zotero e o Better BibTeX no
  Windows. O lançador só recusa o Windows nativo e o WSL1, cada um com o remédio. O `prumo paper
  pdfs` traduz os caminhos `C:\...` do Better BibTeX para `/mnt/c/...`, e o `prumo paper connect`
  registra o destino do auto-export como `\\wsl.localhost\<distro>\...`, que o Windows alcança.
  Com o Zotero fora de alcance, o `prumo doctor` ensina a rede espelhada
  (`networkingMode=mirrored`) e avisa com `[wsl_disco_windows]` quando o projeto está em
  `/mnt/<letra>/` (ADR-0051, Princípios I e II). O roteiro do piloto está na spec
  `2026-12-20-antigravity-e-wsl2-design`.
- **Base do Zotero em arquivo.** `[zotero] base = "http://…:23119"` em
  `~/.config/prumo/config.toml` vale também para o servidor MCP aberto pelo app, que não herda a
  variável `PRUMO_ZOTERO_BASE` do shell. A variável continua vencendo (ADR-0051, Princípio VIII).
- **Antigravity em primeira classe.** `rules/AGENTS.md`, gerado, diz ao Antigravity como chamar o
  CLI e qual o prefixo das tools; o bloco `prumo:runtime` trata a forma `sh` como o caminho
  normal fora do Claude; o `prumo doctor` diz o prefixo `<pasta>_prumo` e o comando de atualizar;
  os modos `paper support`, `paper extract` e `review critique` usam o subagent do Antigravity
  (`define_subagent`/`invoke_subagent`) quando ele existe. O CI confere o contrato do Antigravity
  em `validate_manifests.py` (ADR-0050, Princípios I e VII).

### Alterado

- O lançador `shims/prumo` mudou: cada pesquisadora baixa o ambiente de novo na primeira vez
  (cerca de 60 MB, uma vez), inclusive no Mac e no Linux.

### Corrigido

- **O painel "Projeto" não chama mais `project_status` fora de um `pj_*`.** Numa sessão aberta
  numa pasta que não é projeto (um repositório de índice, por exemplo), a chamada falhava a
  cada abertura e a cada turno, e o app mostrava "Error executing tool project_status". O
  painel agora pergunta antes ao `project_list`, que não falha, e só lê as etapas quando há um
  projeto. Aberto por `/projeto` fora de um `pj_*`, o painel diz que a pasta não é um projeto
  e como resolver (ADR-0043).
- **O `.bib` versionado não leva mais o caminho de anexo da máquina.** O Better BibTeX grava
  no campo `file` o caminho absoluto de cada PDF, e ele ia para o histórico. `prumo init` e
  `prumo update` passam a instalar um filtro do git que tira essa linha só do que entra no
  commit; o arquivo em disco não muda, e `prumo paper pdfs` continua funcionando com o Zotero
  fechado. O `prumo doctor` avisa com `[caminho_no_bib]` e `[filtro_bib_inativo]`. Projeto
  existente: rode `prumo update`, depois `git add --renormalize .` e faça commit (ADR-0049,
  Princípio II).

## [0.72.4] - 2026-11-20

### Adicionado

- **Logotipo do PAR** em `assets/logo.svg` (um fio de prumo, quadrado 1:1), declarado no
  manifesto do Antigravity (`logo`), que a loja do Antigravity exige para publicar o plugin.

### Documentação

- README: instalação no Zed e nos IDEs JetBrains pelo agente Claude (ACP) e tabela de
  atualização por agente (o Codex já se atualiza sozinho a cada abertura; o Antigravity,
  só pela loja oficial).

## [0.72.3] - 2026-11-19

### Corrigido

- **O grupo `viz` instala e roda em Python 3.14.** O `pyproject.toml` do módulo `code` aceita
  Python 3.13 ou mais novo, e o uv pode escolher 3.14, onde `uv sync --group viz` falhava ao
  compilar o `numba` puxado pelo `ydata-profiling`. Agora o `ydata-profiling` só entra abaixo de
  3.14, e em 3.14 o `matplotlib` mínimo é 3.10.5 (antes disso, legenda e curva de calibração
  entram em recursão infinita). Para o relatório de profiling em 3.14, fixe o projeto em 3.13
  com `uv python pin 3.13`. Projeto que já aplicou o módulo não é alterado: troque, no grupo
  `viz` do seu `pyproject.toml`, `"matplotlib>=3.9"` e `"ydata-profiling>=4.18.1"` por

  ```toml
  "matplotlib>=3.9; python_version < '3.14'",
  "matplotlib>=3.10.5; python_version >= '3.14'",
  "ydata-profiling>=4.18.1; python_version < '3.14'",
  ```

  e rode `uv sync --group viz`.

## [0.72.2] - 2026-11-19

### Adicionado

- **`prumo add notebook <nome> --kind eda|prep|model|figures`** (ADR-0047). Cria o notebook já
  numerado pela etapa (00–09 explorar, 10–19 preparar, 20–29 modelo, 30–39 figuras), a partir de
  um modelo por tipo, e atualiza o índice `notebooks/<escopo>/README.md`, um bloco gerado
  `prumo:notebooks` (ADR-0009) com pergunta, entrada e saída de cada notebook. `--question`
  preenche a pergunta; `--ipynb` cria um Jupyter de exploração. Aplica o módulo `notebooks`
  na primeira vez.
- **Notebook de modelo pronto para rodar.** O tipo `model` traz split por paciente,
  `Pipeline`, validação cruzada aninhada, teste usado uma vez, AUC com IC por bootstrap,
  calibração e a célula que grava a rodada. Roda de ponta a ponta com dado sintético até você
  trocar a carga.
- **Rodadas no mesmo formato.** O módulo `ml` copia `src/<pacote>/runs.py`: `start_run(...)`
  grava em `experiments/<data>_<nome>/` o `run.json` (parâmetros, semente, escopo, commit,
  versões), o `metrics.csv`, as figuras e o `README.md` da rodada. É código do projeto: o
  estudo não depende do `prumo` para reproduzir.
- **Rule `ml_modeling.md`** no módulo `ml`: checklist de ajuste (plano de análise, modelo de
  referência, split por paciente, tuning sem tocar no teste, discriminação, calibração,
  incerteza, semente, TRIPOD+AI).
- **O `prumo doctor` olha os notebooks**: `[notebook_fora_do_lugar]`,
  `[notebook_escopo_prefixado]`, `[notebook_sem_numero]` e `[notebook_indice_desatualizado]`,
  cada um com o `git mv` ou o comando que conserta; cabeçalho incompleto é aviso
  (`[notebook_sem_cabecalho]`). O `prumo update` regrava os índices.

### Alterado

- **A pasta de notebook usa o nome de código do escopo**: o slug sem o prefixo numérico, com
  `-` virando `_` (`01_estudo` → `notebooks/estudo/`), como a rule já pedia e o subpacote em
  `src/<pacote>/` já usava. Projeto com `notebooks/01_estudo/` não é movido; o `doctor` mostra o
  `git mv`.
- **`prumo add ml` aplica o módulo `code` antes**, se faltar: o helper de rodada mora no pacote
  do projeto. Módulos podem declarar `requires` no `_module.toml`.
- **O módulo `notebooks` só instala a rule** e cria `00_exploracao.py` pelo mesmo caminho do
  `prumo add notebook`; o projeto que já o tinha continua contando como aplicado.

### Removido

- **`eda.ipynb` sai do módulo `ml`.** Ele caía na raiz do projeto, contra a própria regra de
  notebook. Quem já tem o arquivo fica com ele; o `doctor` sugere movê-lo.

## [0.72.1] - 2026-11-18

### Adicionado

- **Idioma da conversa por projeto.** `[interaction].language` em `.claude/pj_config.toml`
  (`pt-BR` ou `en-US`). O `prumo init` pergunta no wizard e aceita `--lang en-US`; a skill
  `start` pergunta antes de criar o projeto. Inglês leva junto o idioma do callout de extração.
- **Saídas seguras ajustáveis por projeto.** `[safe_outputs].patient_data` e
  `[safe_outputs].min_cell` substituem a célula mínima fixa em 5: o projeto pode subir o limiar,
  baixar, desligar (`min_cell = 0`) ou declarar que não tem dado de paciente
  (`prumo init --no-patient-data`). Os defaults repetem o comportamento anterior.
- **O `prumo doctor` avisa `[celula_minima_baixa]`** quando há dado de paciente e o limiar está
  abaixo de 5, e reprova config inválida com `[config_invalida]`.

### Alterado

- **As regras do projeto moram no `AGENTS.md`** (ADR-0046). Idioma e saídas seguras passam a um
  bloco gerado, `prumo:project-rules`, escrito a partir do `pj_config.toml`. Codex e Antigravity,
  que não leem `.claude/rules/`, passam a receber a regra de célula mínima. Depois de editar a
  config, rode `prumo update`; o `doctor` acusa `[fora_do_padrao]` enquanto o bloco estiver
  atrás (Princípio VIII: mesmo remédio, mesma issue).
- **`.claude/rules/safe_outputs.md` sai do `pj_base`.** O `prumo update` apaga a cópia intacta e
  insere o bloco; cópia que você editou fica, com aviso. Quem subiu o limiar pelo
  `project_guide.md` deve passá-lo para `[safe_outputs].min_cell`.

## [0.72.0] - 2026-11-17

### Adicionado

- **A Bibliografia mostra a coleção do Zotero** (ADR-0044). `prumo paper connect` grava
  biblioteca e coleção em `.claude/zotero.toml` (`ZoteroLink/v1`), e o painel "Projeto" e o
  `prumo status` passam a mostrar "<biblioteca> › <coleção> · N entrada(s)". `ProjectStatus/v1`
  ganha `library.zotero` (Princípio IV).
- **`prumo paper connect "<coleção>" --record`.** Para projeto conectado antes desta versão:
  registra a coleção sem mexer no Zotero. Rode uma vez para o painel mostrar a coleção.
- **`prumo paper connect --selected`** (ADR-0044). Clique na coleção do projeto no Zotero e
  conecte sem digitar o nome; vale com `--record`, e a tool MCP `paper_connect` ganha
  `selected`. Usa o servidor do conector do Zotero, sem o toggle "Allow other applications".
  Só coleção que existe chega ao `autoexport.add`, então não há coleção-fantasma.
- **O `prumo doctor` confere o vínculo com o Zotero.** Com o Zotero aberto, puxa a coleção
  gravada pelo Better BibTeX e avisa quando as citekeys diferem das do `.bib`, quando a coleção
  sumiu ou quando o vínculo não tem a chave. O payload ganha `zotero_link`.
- **Aviso de coleção errada no Zotero.** O painel "Projeto" e o `prumo status` avisam "o Zotero
  está em …" quando a coleção selecionada no Zotero não é a do projeto, porque é nela que o
  Zotero Connector do navegador salva os papers. `ProjectStatus/v1` ganha
  `library.zotero_elsewhere` (Princípio IV).
- **Base de conhecimento pessoal, opcional.** Se a pasta `~/.config/prumo/` existir (pode ser um
  symlink para onde a sua base já mora), o PAR passa a usá-la: `templates/<kind>.md` vale como
  template para todos os projetos, depois do template do projeto e antes do default do plugin;
  `guides/<kind>/*.md` são guias que `write manuscript`, `write section`, `protocol cep` e
  `protocol sap` leem antes de escrever; o resto da pasta vira um índice (`knowledge` no
  `prumo write prep`) de onde as skills escolhem o que ler, e toda skill lista a base antes de
  responder pergunta de redação, método, análise ou ML. A skill
  `start` conecta uma base existente a pedido. `prumo write prep` devolve `template_source` e
  `guides`, e `prumo write list-templates` mostra o degrau `user_dir`. Sem a pasta, nada muda
  (Princípio VIII, ADR-0045). O ambiente do PAR não é baixado de novo.

### Alterado

- **Painel "Projeto" com cartão de próximo passo e etapas agrupadas.** O próximo passo sai da
  lista e vira um cartão no topo, com a etapa, o motivo e a frase inteira (o botão cortava a
  frase); "Usar esta frase" preenche o prompt. As etapas aparecem em dois grupos, "Projeto"
  (Pergunta, Bibliografia, Leitura) e "Estudo · <escopo>" (Protocolo, Escrita, Revisão, Entrega),
  sem repetir o escopo em cada linha. Com tudo em dia, o cartão diz "Nada pendente".

### Corrigido

- **Painel "Projeto" mostrava `.claude` como estudo.** Pasta oculta em `docs/studies/` (o
  Claude Code cria `.claude/` onde uma sessão é aberta) virava escopo, com etapas "Escrita
  (.claude)" no painel e no `prumo status`. Pastas que começam com `.` não são mais escopo.
- **Etapas feitas apareciam como "por fazer".** Toda etapa depois da atual ficava ○, mesmo com a
  bibliografia sincronizada ou a leitura em dia. Agora cada uma mostra ✓ (ou !) pelo próprio
  estado. Leitura sem nenhum paper no acervo não conta mais como feita e aponta para o sync.

[Não publicado]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.11...HEAD
[0.72.11]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.10...v0.72.11
[0.72.10]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.9...v0.72.10
[0.72.9]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.8...v0.72.9
[0.72.8]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.7...v0.72.8
[0.72.7]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.6...v0.72.7
[0.72.6]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.5...v0.72.6
[0.72.5]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.4...v0.72.5
[0.72.4]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.3...v0.72.4
[0.72.3]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.2...v0.72.3
[0.72.2]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.1...v0.72.2
[0.72.1]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.72.0...v0.72.1
[0.72.0]: https://github.com/raphaelfh/prumo-assistant-for-researcher/compare/v0.71.6...v0.72.0
