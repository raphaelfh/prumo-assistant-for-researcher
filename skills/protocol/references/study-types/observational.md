# Estudo observacional (`observational`)

O pesquisador observa, não atribui a exposição. O alvo é uma associação, um efeito causal ou uma frequência, não um modelo de predição. Relato: STROBE. Dado rotineiro (prontuário, SUS, registro): + RECORD. Emulação de ensaio-alvo: TARGET (2025).

## Fluxo

1. Pergunta em PECO/PECOT (associação) ou CoCoPop (prevalência). Diga se o objetivo é **descritivo** ou **causal**.
2. Desenho: coorte, caso-controle, transversal ou ecológico.
3. DAG e lista de confundidores **antes** de olhar o desfecho por exposição.
4. Plano de análise datado; CEP (dado retrospectivo não dispensa TCLE por si só: justifique o pedido, e o CEP decide). Registro é opcional (OSF).
5. Montagem da amostra com fluxograma, análise, manuscrito (STROBE).

## Protocolo

| Desenho | O que precisa ficar definido |
|---|---|
| Coorte | tempo zero, seguimento, censura, perdas; alinhe elegibilidade, exposição e tempo zero para evitar viés de tempo imortal |
| Caso-controle | definição de caso, de onde vêm os controles, pareamento, janela de exposição |
| Transversal | amostragem, população-alvo, taxa de resposta, pesos |
| Ecológico | unidade de análise; o resultado não vale para o indivíduo |

- Exposição, desfecho e confundidores com definição operacional, inclusive códigos (CID, SIGTAP).

## Plano de análise

- **Estimando:** RR, HR, OR, diferença de risco ou prevalência, com IC 95%. Caso-controle estima OR; transversal, prefira razão de prevalência.
- **Tamanho amostral:** poder para a associação, ou **precisão** (largura do IC) no descritivo. Com amostra fixa, informe a precisão alcançável.
- **Ajuste** pelo DAG, nunca por stepwise nem por p-valor univariado; não ajuste por mediador nem colisor. Escore de propensão exige balanço e sobreposição.
- **Dados faltantes:** quantidade, mecanismo provável, imputação múltipla quando MAR é plausível.
- **Sensibilidade:** confundimento não medido (E-value, controle negativo), definições alternativas de exposição e desfecho.
- **Não cabe:** splits de treino e teste, AUROC, calibração e seleção de variáveis por desempenho. Se a pergunta é "quem vai ter o desfecho", o tipo é `prediction`.

## Manuscrito

- **Methods:** desenho já no título ou resumo, cenário, participantes, variáveis, fontes, vieses, tamanho, análise.
- **Results:** fluxograma de inclusão; Tabela 1 por exposição (coorte) ou por caso e controle; estimativa bruta e ajustada lado a lado, dizendo o ajuste.
- **Discussion:** direção provável de cada viés. "Associado a", não "causou" nem "reduziu"; objetivo causal exige declarar as suposições.

## Revisão

- Tempo imortal, usuário prevalente, seleção por evento futuro.
- "Falácia da Tabela 2": coeficiente de confundidor lido como efeito.
- Causalidade no título ou na conclusão sem estratégia causal.
- Risco de viés: ROBINS-I (intervenção) ou ROBINS-E (exposição).
