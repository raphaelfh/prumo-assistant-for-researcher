---
name: gaps
description: "Antes de fechar a pergunta do estudo: busca na literatura e nos registros o que já se sabe, as lacunas e as tendências do tema, compara de 2 a 4 perguntas candidatas pelo FINER (factível, interessante, nova, ética, relevante) e arquiva a síntese como finding em docs/studies/<slug>/notes/. Orienta, não bloqueia. Não é revisão sistemática."
argument-hint: "<tema ou pergunta candidata>"
allowed-tools: Read Glob Grep WebSearch WebFetch Bash(qmd *) Bash(prumo wiki *) Bash(prumo paper find *) Bash(prumo status *) Bash(cat *)
prumo:
  version: 1.0.0
  determinism: agentic
  agent_compat: [claude-code]
  cost_estimate: ~15-30k tokens (depende da busca)
  inputs:
    topic: required (tema ou pergunta candidata)
  requires: [cli]
  phrases:
    - "quais lacunas existem sobre X"
    - "quais as tendências de pesquisa em X"
    - "avalia minha pergunta pelo FINER"
    - "essa pergunta já foi respondida?"
  disclosure_task: "literature scoping and appraisal of candidate research questions"
---

# Lacunas, tendências e FINER: antes de fechar a pergunta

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
<!-- prumo:preflight:end -->

O resultado é uma nota que sustenta a escolha da pergunta. Ela não fecha a pergunta (isso é
`/par:protocol question`) e não substitui revisão sistemática nem de escopo.

## Fluxo

### 1. Ponto de partida

1. Rode `prumo status --json`. Com `question.closed`, a pergunta existente é uma das candidatas; leia
   `.claude/question.toml`. Com `question.study_card`, leia o cartão.
2. Leia `docs/project_guide.md` e veja o que o projeto já tem: `prumo paper find "<tema>"` e
   `docs/_index.md` (com qmd, também `qmd query "<tema>"`).
3. Pergunte de uma vez, só o que faltar: a população e o problema, o dado ou o acesso que ela já
   tem, e o prazo. Essas respostas decidem o "factível"; não as suponha.

### 2. Busca

Use o conector do PubMed, se a sessão tiver; senão `WebSearch` e `WebFetch`. **Sem nenhuma ferramenta
de busca, diga isso, siga só com o acervo e escreva "novidade não verificada"**: acervo é o que ela já
leu, não o que existe. A consulta sai do computador dela: use só termos do tema. Nunca dado de
paciente, resultado ainda não publicado nem nome de projeto.

Monte os termos em inglês antes de buscar: os sinônimos de cada conceito, inclusive nomes antigos da
condição, com OR dentro do conceito e AND entre conceitos, no título e no resumo. Não filtre por data
de publicação para chegar aos recentes: artigo já online pode ter a data do fascículo, meses à frente.

Procure nesta ordem:

1. **Revisões** sistemáticas, de escopo e diretrizes, primeiro as dos últimos 5 anos; se não houver, sem
   limite. Abra a mais pertinente e veja o que ela responde, até quando buscou e com que certeza. Se ela
   já responde à mesma pergunta, com boa qualidade e busca atual para o ritmo da área, diga isso antes
   de seguir. Em predição isso não encerra: modelo bom ainda pede validação onde vai ser usado.
2. **Estudos primários** que já responderam a mesma pergunta ou uma muito próxima. Confira se os
   incluídos na revisão mais recente aparecem na sua lista; o que faltar mostra o termo que você não usou.
3. **O que está em andamento** nos registros da tabela do passo 3. Se a página do registro não abrir para
   você, dê a ela o link e os termos, e escreva "registro não verificado".

Repita a busca numa segunda fonte, se a sessão tiver. Senão, escreva "novidade verificada só em
<fonte>". Resposta pronta de ferramenta de IA ajuda a começar, mas não prova que algo não existe. Pare
quando uma rodada com outros termos não trouxer estudo pertinente novo. Guarde de cada busca a base, os
termos, a data e o número de resultados.

**Texto completo:** leia o que estiver aberto (PMC, SciELO, site da revista). Do resto, use o resumo,
marque "só resumo" e liste em *A importar no Zotero*: lá, a busca de PDF do Zotero procura cópia aberta e
usa o acesso da instituição dela, se houver. Peça o PDF só do artigo que decide a escolha da pergunta.

### 3. Lacunas

Uma lacuna é um ponto que as fontes mostram estar em aberto, com o motivo. Classifique pelo motivo
(Robinson et al., 2011, [doi:10.1016/j.jclinepi.2011.06.009](https://doi.org/10.1016/j.jclinepi.2011.06.009)):

O que cada motivo pede é orientação do PAR, não dos autores:

| Motivo | Pede em geral |
|---|---|
| Informação insuficiente ou imprecisa | estudo maior, ou síntese do que existe |
| Informação enviesada | desenho melhor, não mais um igual |
| Resultados inconsistentes, ou consistência desconhecida | replicação, ou explicar a diferença |
| Não é a informação certa (outra população, desfecho, comparador ou contexto) | estudo no que falta |

"Enviesada" e "imprecisa" exigem ter lido métodos e intervalos de confiança. Motivo tirado só do
resumo é "provável".

"Não encontrei" não é lacuna: diga o que foi buscado e onde. "Nunca foi feito no Brasil" só é lacuna
se houver razão para o resultado mudar aqui.

O que olhar antes de chamar de nova, conforme o tipo provável do estudo:

| Tipo | Confira |
|---|---|
| `prediction` | modelos que já existem para o mesmo desfecho. Se houver um com baixo risco de viés (PROBAST+AI) que sirva à pergunta, validar ou atualizar costuma valer mais que criar outro |
| `clinical` | ensaios em andamento no ClinicalTrials.gov, no ReBEC e na ICTRP |
| `review` | revisões publicadas e protocolos no PROSPERO e na OSF; se houver uma recente, o que a nova acrescenta |
| `observational` | se a associação já foi estudada com controle melhor de confundimento |
| Demais | o que a revisão mais recente do tema recomenda como próximo passo |

### 4. Tendências

Descreva o que a busca mostra, com fonte: assuntos, métodos ou populações que cresceram, perguntas
que as revisões e diretrizes recentes pedem, estudos registrados. Contagem por ano só com a mesma
consulta em todos os anos, e o ano corrente é parcial. Tema em alta não é argumento a favor da
pergunta: pode querer dizer que outro grupo publica antes. Não preveja o futuro.

### 5. FINER

Proponha de 2 a 4 perguntas candidatas, cada uma ligada a uma lacuna (a dela entra sempre), e avalie
cada uma, dizendo quais foram sugeridas por você, pelos critérios de Hulley et al. (*Designing Clinical Research*):

| Critério | Pergunta | Quem responde |
|---|---|---|
| **F**actível | Há participantes ou eventos suficientes, competência, tempo e dinheiro, e o escopo cabe? | ela |
| **I**nteressante | A resposta interessa a ela, aos pares e à comunidade? | ela |
| **N**ova | Confirma, refuta ou amplia o que se sabe? | a busca mostra os estudos mais próximos; ela julga |
| **É**tica | Um comitê de ética aprovaria? | ela; quem decide é o CEP |
| **R**elevante | Quem vai usar a resposta, e como se sabe que importa para essas pessoas? Muda a prática, a política de saúde ou a pesquisa futura? | a busca e ela |

- Em cada célula: **sim**, **em parte**, **não** ou **não sei**, com o motivo em uma frase. "Nova" e
  "Relevante" trazem a fonte. Onde quem responde é ela, pergunte; sem resposta, fica "não sei".
- **Sem nota nem soma.** Um "não" em Ética ou em Factível não se compensa com novidade.
- Em "Nova", liste até 3 estudos mais próximos e o que cada um deixa em aberto. Sem busca em base
  bibliográfica, o máximo é "não sei". Modelo de linguagem não é juiz confiável de novidade.
- Antes de recomendar, faça uma busca para derrubar a sua favorita e diga o que achou.
- Replicar conta como novo quando confirma ou refuta algo incerto. Não desvalorize a replicação.
- Termine com uma recomendação e o que faria mudar de ideia. **A escolha é dela**, inclusive contra a
  recomendação.

### 6. Arquivar e seguir

Mostre a síntese e pergunte uma vez se quer arquivar. Se sim, use um slug com data (o comando
sobrescreve nota com o mesmo nome):

```bash
cat <<'BODY' | prumo wiki finding \
    --slug "lacunas-<tema>-<hoje ISO>" \
    --title "Lacunas e tendências: <tema>" \
    --date "<hoje ISO>" \
    --tags '["lacunas", "finer"]' \
    --sources '[<só [@citekey] do acervo e [[páginas]], em JSON>]' \
    --generator protocol/gaps --json
## Pergunta

<tema e contexto em duas linhas>

## O que já se sabe

<síntese com fonte>

## Lacunas

| Lacuna | Motivo | Fonte |
|---|---|---|

## Tendências

<o que a busca mostra, com fonte>

## Perguntas candidatas (FINER)

| Pergunta | F | I | N | É | R |
|---|---|---|---|---|---|

**Recomendação:** <qual e por quê> **Escolha da pesquisadora:** <qual, ou "em aberto">

## Como foi a busca

| Base | Termos | Data | Resultados |
|---|---|---|---|

## A importar no Zotero

<título, ano e DOI ou PMID do que ainda não está no acervo>

## Limitações

Busca exploratória, não sistemática. <o que não foi buscado>
BODY
```

Com a escolha feita, ofereça seguir para `/par:protocol question`. Se a pergunta já estava fechada e
a escolha a muda, a mudança também passa por lá, que grava a versão nova.

## Boundaries

- **Orienta, não bloqueia.** Quem já tem a pergunta decidida segue direto para `/par:protocol question`.
- **Toda afirmação tem fonte que você abriu** (resumo, no mínimo). Paper do acervo: `[@citekey]`. Fora
  do acervo: autor, ano e link do DOI ou PMID. Nunca invente citekey, DOI nem número de registro.
- Não grave `.claude/question.toml` nem edite `project_guide.md` ou `protocol.md`.
- Se ela precisa afirmar que "nenhum estudo" fez algo, ou quer mapear o campo inteiro, diga que isso
  pede uma revisão (tipo `review`), com protocolo e estratégia de busca.
