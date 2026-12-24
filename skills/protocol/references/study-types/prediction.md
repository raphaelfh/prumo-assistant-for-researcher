# Estudo de predição (`prediction`)

O alvo é estimar o risco ou o diagnóstico de um indivíduo, não o efeito de uma variável. Há dois casos com fluxos diferentes; decida pelo `design`:

| Caso | Relato | Risco de viés |
|---|---|---|
| Desenvolver, validar ou atualizar modelo ou escore, diagnóstico ou prognóstico | TRIPOD+AI | PROBAST+AI |
| Acurácia de um teste contra padrão de referência | STARD 2015 (teste com IA: STARD-AI) | QUADAS-3 |

Imagem: + CLAIM. LLM: TRIPOD-LLM. Avaliação clínica inicial em uso real: DECIDE-AI.

## Fluxo

1. Pergunta em PICOT (`time` = horizonte) ou PIRD. Defina o **momento da predição** e quem usa o resultado.
2. Só entram preditores disponíveis nesse momento.
3. Tamanho amostral e plano de validação fechados antes de treinar.
4. CEP (dado de paciente); registro recomendado antes de analisar (OSF).
5. Desenvolvimento, validação interna, validação externa, manuscrito.

## Protocolo

- População de uso pretendido, momento da predição, horizonte e definição do desfecho, avaliado sem ver os preditores.
- Unidade de separação: paciente, nunca exame ou lâmina. Centro ou período quando houver.
- Comparador: escore em uso ou regressão simples.
- Acurácia: padrão de referência, intervalo entre testes, cegamento, amostra consecutiva (não caso-controle).

## Plano de análise

- **Tamanho amostral:** critérios de Riley (desenvolvimento e validação externa), não "10 eventos por variável". Acurácia: precisão de sensibilidade e especificidade.
- **Vazamento:** imputação, escala, seleção de variáveis e reamostragem ajustadas só no treino, dentro de cada dobra.
- **Validação interna** por bootstrap ou validação cruzada (aninhada se há ajuste de hiperparâmetros); divisão única só com amostra grande. **Externa** temporal ou geográfica.
- **Desempenho:** discriminação (AUROC ou C, com IC 95%), **calibração** (curva, intercepto e inclinação) e **utilidade clínica** (curva de decisão). Desfecho raro: AUPRC com a prevalência. Acurácia global não é métrica principal.
- Desbalanceamento: evite SMOTE e reamostragem, que descalibram; escolha o limiar pelo custo clínico.
- Desfecho no tempo: censura e riscos competitivos.
- **Equidade:** desempenho por subgrupo relevante.
- **Não cabe:** DAG para escolher preditor, OR lido como efeito, p-valor como critério de entrada.

## Manuscrito

- **Methods:** fonte dos dados, participantes, desfecho, preditores, tamanho, faltantes, modelo, validação, código e modelo disponíveis.
- **Results:** fluxo dos participantes com número de eventos; modelo completo (ou acesso a ele); discriminação e calibração na mesma tabela. Acurácia: tabela 2×2 e fluxograma STARD.
- **Discussion:** onde o modelo pode ser usado e o que falta para isso. Importância de variável (SHAP) descreve o modelo, não causa.

## Revisão

- Preditor medido depois do momento da predição, ou que define o desfecho.
- Só AUROC, sem calibração; ganho sobre o comparador sem IC.
- "Validação externa" que é divisão aleatória da mesma base.
- Recomendação de uso clínico sem estudo de impacto.
