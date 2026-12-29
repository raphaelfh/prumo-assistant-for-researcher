---
name: gaps
description: "Lacunas e tendências de um tema, com fonte, e de 2 a 4 perguntas candidatas comparadas pelo FINER."
allowed-tools: Read Glob Grep WebSearch WebFetch Bash(qmd *) Bash(prumo wiki *) Bash(prumo paper find *) Bash(prumo status *) Bash(cat *)
prumo:
  phrases:
    - "quais lacunas existem sobre X"
    - "quais as tendências de pesquisa em X"
    - "avalia minha pergunta pelo FINER"
    - "essa pergunta já foi respondida?"
  disclosure_task: "literature scoping and appraisal of candidate research questions"
---

# gaps: lacunas, tendências e FINER

**Pronto quando** a pesquisadora tem uma síntese com fontes que sustente a escolha da pergunta, e sabe o
que não foi buscado. Orienta, não bloqueia: não fecha a pergunta (isso é `/par:protocol question`) nem
substitui revisão sistemática ou de escopo.

Comece pelo que o projeto já tem: `prumo status --json`, `docs/project_guide.md`,
`prumo paper find "<tema>"` e o wiki. Pergunta já fechada é uma das candidatas. Pergunte de uma vez o
que faltar sobre população e problema, dado disponível e prazo.

## Busca

Use o conector do PubMed, se houver; senão, a busca na web. Sem nenhum, siga com o acervo e escreva
"novidade não verificada". Na consulta vão só termos do tema: nunca dado de paciente, resultado não
publicado ou nome de projeto.

Termos em inglês, sinônimos e nomes antigos com OR dentro do conceito, AND entre conceitos, em título e
resumo. Não filtre por data para achar os recentes: artigo online pode ter data de fascículo futura.

1. **Revisões e diretrizes**, primeiro as dos últimos 5 anos. Abra a mais pertinente: o que responde, até
   quando buscou, com que certeza. Se já responde bem e está atual, diga isso antes de seguir. Em
   predição isso não encerra: modelo bom ainda pede validação onde vai ser usado.
2. **Estudos primários** da mesma pergunta ou muito próximos. Se um incluído na revisão recente faltar na
   sua lista, falta um termo na busca.
3. **Em andamento**, nos registros da tabela abaixo. Registro que não abrir: dê o link e os termos, e
   escreva "registro não verificado".

Repita numa segunda fonte; sem ela, escreva "novidade verificada só em <fonte>". Pare quando outros termos
não trouxerem estudo pertinente novo. Guarde base, termos, data e número de resultados. Leia o texto
completo aberto; do resto, marque "só resumo" e liste em *A importar no Zotero*. Peça o PDF só do artigo
que decide a escolha.

## Lacunas

Lacuna é um ponto que as fontes mostram em aberto, com o motivo (Robinson et al., 2011,
[doi:10.1016/j.jclinepi.2011.06.009](https://doi.org/10.1016/j.jclinepi.2011.06.009)). O que cada motivo
pede é orientação do PAR, não dos autores:

| Motivo | Pede em geral |
|---|---|
| Informação insuficiente ou imprecisa | estudo maior, ou síntese do que existe |
| Informação enviesada | desenho melhor, não mais um igual |
| Resultados inconsistentes, ou consistência desconhecida | replicação, ou explicar a diferença |
| Não é a informação certa (população, desfecho, comparador, contexto) | estudo no que falta |

- "Enviesada" e "imprecisa" exigem ter lido métodos e intervalos. Motivo tirado do resumo é "provável".
- "Não encontrei" não é lacuna: diga o que foi buscado e onde.
- "Nunca foi feito no Brasil" só é lacuna se houver razão para o resultado mudar aqui.

| Tipo provável | Confira antes de chamar de nova |
|---|---|
| `prediction` | modelos para o mesmo desfecho; se um tem baixo risco de viés (PROBAST+AI), validar ou atualizar costuma valer mais que criar outro |
| `clinical` | ClinicalTrials.gov, ReBEC e ICTRP |
| `review` | revisões publicadas e protocolos no PROSPERO e na OSF; o que a nova acrescenta |
| `observational` | se já houve estudo com controle melhor de confundimento |
| Demais | o próximo passo recomendado pela revisão mais recente |

**Tendências** são o que a busca mostra, com fonte: assuntos, métodos e populações que cresceram, pedidos
de revisões e diretrizes, estudos registrados. Contagem por ano só com a mesma consulta, e o ano corrente
é parcial. Tema em alta não favorece a pergunta: outro grupo pode publicar antes.

## FINER

Compare de 2 a 4 perguntas, cada uma ligada a uma lacuna. A dela entra sempre; diga quais são suas.
Critérios de Hulley et al. (*Designing Clinical Research*):

| Critério | Pergunta | Quem responde |
|---|---|---|
| **F**actível | há participantes ou eventos, competência, tempo e dinheiro, e o escopo cabe? | ela |
| **I**nteressante | interessa a ela, aos pares e à comunidade? | ela |
| **N**ova | confirma, refuta ou amplia o que se sabe? | a busca mostra os mais próximos; ela julga |
| **É**tica | campo dela: deixe em branco, sem sugerir nem comentar | só ela |
| **R**elevante | quem usa a resposta? Muda prática, política ou pesquisa futura? | a busca e ela |

- Cada célula traz sim, em parte, não ou não sei, com o motivo. N e R trazem fonte.
- Sem nota nem soma: um "não" em Factível não se compensa com novidade.
- Em N, até 3 estudos mais próximos e o que cada um deixa em aberto. Sem base bibliográfica, "não sei".
  Replicar conta como novo quando confirma ou refuta algo incerto.
- Antes de recomendar, busque algo que derrube a sua favorita e diga o que achou.
- Termine com uma recomendação e o que a faria mudar. A escolha é dela.

## Arquivar

Mostre a síntese e ofereça arquivar. O comando sobrescreve nota de mesmo slug, por isso a data:

```bash
cat <<'BODY' | prumo wiki finding --slug "lacunas-<tema>-<AAAA-MM-DD>" \
    --title "Lacunas e tendências: <tema>" --date <AAAA-MM-DD> --tags '["lacunas", "finer"]' \
    --sources '["[@citekey]", "[[pagina]]"]' --generator protocol/gaps --json
<corpo>
BODY
```

Seções do corpo: Pergunta; O que já se sabe; Lacunas (lacuna, motivo, fonte); Tendências; Perguntas
candidatas (FINER), com a recomendação e a escolha dela ou "em aberto"; Como foi a busca (base, termos,
data, resultados); A importar no Zotero (título, ano, DOI ou PMID); Limitações, dizendo que a busca é
exploratória. Em `--sources` vai só o que está no acervo ou no wiki.

Feita a escolha, ofereça `/par:protocol question`, que também registra mudança de pergunta já fechada.

**Limites**
- Fora do acervo, cite autor, ano e link do DOI ou PMID, só do que você abriu.
- Não edite `question.toml`, `project_guide.md` nem `protocol.md`.
- Para afirmar que "nenhum estudo" fez algo, ou mapear o campo inteiro, é preciso uma revisão (`review`).
