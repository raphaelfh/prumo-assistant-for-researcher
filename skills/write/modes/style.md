---
name: style
description: "Passe editorial de forma num draft em Markdown: citação, pontuação, léxico, voz e inglês americano, sem mudar o que o texto afirma."
allowed-tools: Read Edit Grep Glob Bash(git *) Bash(rg *)
prumo:
  phrases:
    - "aplica as convenções de escrita científica"
    - "tira os travessões"
    - "passa pro inglês americano"
  legacy: [scientific-writing]
---

# style: passe editorial

**Pronto quando** o texto segue o *Contrato de prosa* de
[`../references/drafting.md`](../references/drafting.md), as citações são as mesmas de antes e toda
dúvida de sentido está marcada com `<!-- REVER: <motivo> -->`. Rodar de novo não muda nada.

O idioma é o do texto. Se ele divergir do pedido ou de `[writing].language` em
`.claude/pj_config.toml`, avise e não traduza. Draft com seções em idiomas diferentes é sinalizado.

Escopo, se a pessoa pedir menos que o passe completo: só pontuação, só citações, ou só auditoria, que
conta e não edita. Texto colado num chat dispensa os comandos: devolva o texto editado e as marcas.

## Fluxo

1. Guarde as citekeys de antes da edição e meça os problemas com os comandos de *Auditoria*.
2. Mostre a contagem, com o que vai editar separado do que vai só sinalizar. Em draft com mais de 500
   linhas, avance por seção e confirme cada uma.
3. Edite em blocos pequenos, para o diff continuar legível.
4. Compare as citekeys. Qualquer diferença: pare e relate.
5. Entregue o idioma, a contagem antes e depois, os `REVER` com linha e motivo, e o resultado do passo 4.

## Editar ou sinalizar

Na dúvida, sinalize.

| Edite | Sinalize com `REVER` |
|---|---|
| Citação fora do fim do período, narrativa (`@a propõe X.` vira `X foi proposto [@a].`) ou em colchetes vizinhos da mesma afirmação | Contraste entre fontes numa frase só (`enquanto X [@a] encontrou, Y [@b] não`) |
| Período com duas fontes para afirmações distintas: quebre em dois | Afirmação sem fonte. Não acrescente citação |
| Intensificador e hype (`highly`, `robusto` sem métrica, `state-of-the-art`, `inédito`): remova, ou use o número que já está no draft | Causa em desenho associativo (`causes`, `leads to`, `melhora o desfecho`). Sugira `is associated with` |
| `significant` fora do sentido estatístico | `significant` estatístico sem p nem IC no período |
| Frase morta: `in order to` vira `to`; `it is worth noting that` e `nos últimos anos` saem | Certeza além do desenho (`proves`, `confirma`) e modelo que `understands` ou `believes` |
| Nominalização: `performed an evaluation of` vira `evaluated` | Quantificador vago sem fonte (`many studies`) |
| Sigla sem definição no primeiro uso, quando o draft a define adiante; sigla usada uma vez só vai por extenso | Dois termos para o mesmo conceito. Mantenha o primeiro e marque os outros |

**Coesão.** Um eixo por parágrafo, com conectivo explícito. Período com mais de 60 palavras e mais de
4 vírgulas é candidato a quebra.

**Além do contrato, em en-US.** `that` restritivo sem vírgula e `which` não restritivo com vírgula;
numeral em algarismos, exceto em início de período; `35%` sem espaço e unidade SI com espaço não
separável. **Em pt-BR.** `0,89` e `1.200`; termo técnico consagrado em inglês fica em inglês e em itálico.

**Não mexa** em YAML, código, notação matemática, URL, DOI, lista de referências, tabelas e
cabeçalhos com subtítulo. Em legenda e item de lista, a citação pode fechar o item sem ponto.

## Auditoria

São triagens largas: confira cada achado antes de editar. Não use `rg -E`, que é `--encoding` e
aborta a busca. Mantenha as aspas simples, que preservam `\` e `$`.

```bash
# citação que não está logo antes do fim do período
rg -nP '\[[^\]]*@[^\]]+\]\s*+(?![.?!])' <draft>
# citação narrativa: @a fora de colchete, menos e-mail, @fig: e @tbl:
rg -nP '(?:\[[^\]]*\])(*SKIP)(*F)|(?<![@\p{L}\p{N}])@(?!fig:|tbl:)\w' <draft>
# colchetes de citação vizinhos
rg -n '[^\\]\]\s*,?\s*\[@' <draft>
# travessão, dois-pontos e ponto e vírgula, fora de colchete e de fórmula
rg -nP '(?:\[[^\]]*\]|\$[^$]+\$)(*SKIP)(*F)| [—–] |;|:(?=\s|\*|$)' <draft>
# léxico a editar
rg -n -i 'highly|extremely|dramatically|drastically|radically|considerabl|crucial|critical|vital|essential|robust|powerful|novel|inédit|unprecedented|sem precedentes|seminal|definitiv|state-of-the-art|revolutioni|pave the way|shed light|significan|significativ|in order to|due to the fact|it is (well known|worth noting)|in recent years|altamente|particularmente|extremamente|drasticamente|consideravelmente|fundamental|é sabido que|nos últimos anos' <draft>
# léxico a sinalizar
rg -n -i 'causes|caused by|leads to|proves|demonstrates conclusively|the model (understands|believes|thinks|learns to reason)|many studies|comprova|confirma|vários (estudos|trabalhos)' <draft>
```

Citekeys, com repetição, antes da primeira edição e depois da última:

```bash
rg -oNP '(?<![@\p{L}\p{N}])@\w(?:\w|[:.#$%&+\-?<>~/]\w)*' <draft> | sort > /tmp/cites_before
rg -oNP '(?<![@\p{L}\p{N}])@\w(?:\w|[:.#$%&+\-?<>~/]\w)*' <draft> | sort > /tmp/cites_after
diff /tmp/cites_before /tmp/cites_after
```

**Limites.** Este modo não avalia argumento, que é de `review critique`, e não converte o formato.
