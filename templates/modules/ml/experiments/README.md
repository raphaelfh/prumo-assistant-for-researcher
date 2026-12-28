# Rodadas

Uma pasta por rodada; as superadas vão para `_archive/`.

```
experiments/
├── _archive/
└── 2026-09-07_baseline/
    ├── README.md       # o que mudou, o que mostrou e a decisão
    ├── run.json        # parâmetros, semente, escopo, commit, versões
    ├── metrics.csv
    ├── figs/
    └── model.joblib    # fora do git: regenerável
```

A rodada nasce do helper, no fim do notebook de ajuste (`prumo add notebook <nome> --kind model` já traz a
célula):

```python
from __pkg__.runs import start_run

run = start_run("baseline", seed=42, scope="<escopo>")
run.log_params({"C": 0.1})
run.log_metrics([{"metrica": "auc", "valor": 0.81}])
run.save_fig(fig, "calibracao")
run.finish("O que mudou nesta rodada e o que ela mostrou.")
```
