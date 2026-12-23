# Revisão da literatura (`review`)

A unidade de análise é o estudo, não o paciente.

| Caso | Pergunta | Relato | Registro |
|---|---|---|---|
| Sistemática, com ou sem meta-análise | PICOS, PECO, PIRD | PRISMA 2020 (acurácia: PRISMA-DTA; em rede: PRISMA-NMA) | PROSPERO |
| De escopo | PCC | PRISMA-ScR | OSF (o PROSPERO não aceita) |
| Sistemática de modelos de predição | população, modelo, comparador, desfecho, tempo, cenário | TRIPOD-SRMA | PROSPERO |
| Umbrella | PICOS | PRIOR | PROSPERO |

## Fluxo

1. Pergunta e critérios de elegibilidade.
2. Protocolo (PRISMA-P) e registro **antes de começar a triagem**.
3. Busca em duas ou mais bases, com a estratégia completa salva e datada.
4. Deduplicação, triagem e extração por duas pessoas, com regra para desacordo.
5. Risco de viés, síntese, certeza da evidência, manuscrito.

Dado publicado em geral dispensa CEP: confira em `/par:protocol cep`.

## Protocolo

- Bases, datas, idiomas, literatura cinzenta e a string de busca de cada base.
- Ferramenta de risco de viés pelo desenho incluído: RoB 2, ROBINS-I, QUADAS-3, PROBAST+AI. Em revisão de escopo é opcional.
- Formulário de extração (predição: CHARMS).
- Uso de IA na busca, triagem ou extração: ferramenta, versão, etapa e verificação humana.

## Plano de análise

Aqui o plano é de **síntese**. Não há tamanho amostral de pacientes.

- Medida de efeito, e como converter as que vierem em outra escala.
- **Meta-análise só se** os estudos forem comparáveis; senão, síntese narrativa relatada por SWiM.
- Efeitos aleatórios com intervalo de predição; heterogeneidade por tau² e I², sem escolher o modelo pelo I².
- Subgrupos e metarregressão pré-especificados (cerca de 10 estudos por covariável).
- Viés de publicação: funil e teste só com 10 estudos ou mais.
- Certeza por GRADE, por desfecho.
- **De escopo:** mapa e contagens, sem efeito combinado nem GRADE.
- **Não cabe:** splits, dados faltantes de paciente, poder por contagem de participantes.

## Manuscrito

- **Methods:** protocolo e registro, elegibilidade, fontes, busca (string completa no suplemento), seleção, extração, risco de viés, síntese.
- **Results:** fluxograma PRISMA como Figura 1; tabela de características; risco de viés por estudo; forest plot se houver meta-análise.
- **Discussion:** força da evidência antes da direção do efeito; limites da evidência separados dos limites da revisão.

## Revisão

- Desvio do protocolo registrado sem declaração.
- Contagem de votos ("5 de 7 estudos mostraram") no lugar de síntese.
- Risco de viés avaliado e ignorado na conclusão.
- Números do fluxograma que não fecham.
