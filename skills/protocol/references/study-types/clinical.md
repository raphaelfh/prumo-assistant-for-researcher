# Estudo clínico de intervenção (`clinical`)

O pesquisador decide quem recebe a intervenção. Relato: CONSORT 2025. Protocolo: SPIRIT 2025. Com IA na intervenção: CONSORT-AI e SPIRIT-AI. Quase-experimento sem randomização: TREND.

## Fluxo

1. Pergunta em PICOT, com um único desfecho primário.
2. Protocolo e plano de análise (SPIRIT) fechados.
3. CEP aprovado, com TCLE.
4. Registro público (ReBEC ou ClinicalTrials.gov) **antes do primeiro participante**.
5. Recrutamento, análise conforme o plano, manuscrito (CONSORT).

## Protocolo

- Desenho (paralelo, cruzado, cluster, fatorial) e hipótese: superioridade, não inferioridade (com margem justificada) ou equivalência.
- Geração da sequência, ocultação da alocação e quem é cegado.
- Intervenção e comparador replicáveis (TIDieR): dose, frequência, quem aplica, adesão.
- Eventos adversos: como se coletam, quem monitora, regra de parada.

## Plano de análise

- **Estimando** do desfecho primário: população, tratamentos, variável, eventos intercorrentes, medida-resumo.
- **Tamanho amostral** pelo desfecho primário: diferença clinicamente relevante, alfa, poder, perda esperada; cluster exige efeito de desenho.
- **Análise primária** por intenção de tratar, ajustada pelas variáveis de estratificação; por protocolo é sensibilidade (na não inferioridade, reporte as duas).
- Multiplicidade, análises interinas e subgrupos (por teste de interação) pré-especificados.
- Dados faltantes: suposição da análise primária e sensibilidade sob MNAR.
- **Não cabe:** splits de treino e teste, AUROC, calibração. Só entram se a intervenção for um modelo, e aí descrevem o modelo, não o efeito.

## Manuscrito

- **Methods:** desenho, participantes, intervenções, desfechos (e mudanças após o início), tamanho amostral, randomização, cegamento, análise, registro.
- **Results:** fluxograma CONSORT como Figura 1; Tabela 1 basal por braço, sem p-valor; efeito absoluto e relativo com IC 95%; danos por braço.
- **Discussion:** efeito contra a diferença clinicamente relevante. Linguagem causal é aceitável em ensaio randomizado.

## Revisão

- Desfecho primário igual ao do registro? Mudança não declarada é fraqueza crítica.
- "Sem diferença significativa" lido como equivalência.
- Conclusão apoiada em subgrupo, desfecho secundário ou comparação antes-depois dentro do braço.
- Risco de viés: RoB 2 (randomizado) ou ROBINS-I (não randomizado).
