# Código do projeto

O projeto é um pacote instalável: `uv sync` o instala em modo editable no `.venv`, e o import é pelo nome,
de qualquer lugar.

```python
from __pkg__.cohort import load_raw
from __pkg__.estudo.prep import build_cohort
```

Import que não resolve se conserta com `uv sync` e com o editor apontado para o `.venv`, nunca com
`sys.path.insert`, `PROJECT_ROOT`, `# noqa: E402` ou `extraPaths` na IDE.

| O que | Onde |
|---|---|
| Usado por mais de um estudo ou notebook | `src/__pkg__/<modulo>.py` |
| Usado por um estudo só | `src/__pkg__/<estudo>/<modulo>.py` |
| Teste | `tests/`, espelhando `src/__pkg__/` |
| Notebook | `notebooks/<estudo>/` |
| Prosa, draft, ADR | `docs/studies/<slug>/` |

`<estudo>` é o slug de `docs/studies/` sem o prefixo numérico (`01_estudo` vira `estudo`). Não crie
`scripts/` nem `studies/` na raiz.

## Bundle serializado guarda dado, não objeto

`pickle` e `joblib` gravam o caminho de import da classe, e o arquivo deixa de abrir quando o módulo muda
de lugar. Salve dado e versão de schema; se mover um módulo, regenere os bundles.

```python
joblib.dump({"schema": 1, "X": X, "y": y, "feature_names": cols}, path)
```
