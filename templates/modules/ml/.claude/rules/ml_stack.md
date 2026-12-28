---
paths:
  - "**/*.py"
  - "**/*.ipynb"
---

# Dados e código de ML (módulo `ml`)

O ajuste de modelo segue `.claude/rules/ml_modeling.md`.

## Dado

- `content/01_raw/` é somente leitura. Todo derivado vai para `content/02_processed/`, em subpasta por
  data, de preferência em Parquet (Polars, ou pandas com PyArrow) e com contrato Pandera.
- DICOM: pydicom para metadados e arrays; SimpleITK ou NiBabel conforme a modalidade.
- Caminhos relativos à raiz do projeto.
- O notebook declara inclusão e exclusão, definição do label e janela temporal na primeira célula.

## Sem vazamento

1. Fixe a janela temporal e a ordem dos eventos antes de qualquer split.
2. Separe por `patient_id` (`GroupKFold`). Duplicata ou paciente em dois splits é erro: verifique.
3. Imputação, encoding e escala ficam num `Pipeline` com `ColumnTransformer`, ajustado só no treino.
4. Ao juntar tabela e imagem, confira os IDs entre a tabela e o manifesto antes de treinar.

## Stack

- Tabular: scikit-learn; XGBoost ou LightGBM se o plano pedir. Imagem: PyTorch Lightning, timm,
  TorchMetrics e albumentations.
- Dependências em grupos do `pyproject.toml`: `uv sync --group tabular --group viz`, mais `imaging` e
  `deep-learning` conforme o estudo.
- `ruff format` e `ruff check`; type hints em função pública; nomes do domínio (`patient_id`,
  `label_positive`). Comentário em português, só para o porquê.

## Figuras

- seaborn e matplotlib, `sns.set_theme(style="whitegrid", context="paper")`; Plotly só em dashboard pedido.
- Título, eixos com unidade clínica e legenda nomeada.
- Figura de rodada: `run.save_fig`, em `experiments/<rodada>/figs/`. Figura do manuscrito:
  `docs/studies/<slug>/writing/figures/`, com `fig.savefig(path, dpi=300, bbox_inches="tight")`.
