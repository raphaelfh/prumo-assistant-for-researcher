# Release

- Pré-1.0: PATCH para tudo; MINOR só quando quebra algo, com "⚠ Breaking" no CHANGELOG.
- Mudança que o usuário não percebe (`docs/`, `.github/`, refator) não gera versão.
- A versão mora em `src/par/_version.py`. Os manifests e os blocos são escritos por script.

1. `make release V=x.y.z`.
2. No CHANGELOG, mova "Não publicado" para a versão nova. Se `uv.lock` ou `shims/prumo` mudou, avise
   que o ambiente será baixado de novo.
3. PR, CI verde, merge.
4. Tag e release `vx.y.z` no GitHub.
