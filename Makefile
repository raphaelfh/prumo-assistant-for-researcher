.PHONY: check test release

# Lint, formato, tipos e blocos gerados (segundos).
check:
	uv run --extra dev ruff check .
	uv run --extra dev ruff format --check .
	uv run --extra dev mypy
	uv run python .github/scripts/gen_indexes.py --check
	uv run python .github/scripts/sync_manifest_version.py --check
	uv run --with jsonschema==4.23.0 python .github/scripts/validate_manifests.py

test:
	uv run --extra dev pytest

# make release V=0.73.0: carimba a versão. Depois: CHANGELOG, PR, merge, tag.
release:
	@test -n "$(V)" || { echo "uso: make release V=x.y.z"; exit 1; }
	printf '"""Versão do pacote e do plugin."""\n\n__version__ = "%s"\n' "$(V)" > src/par/_version.py
	uv run python .github/scripts/sync_manifest_version.py
	uv run python .github/scripts/gen_indexes.py
	$(MAKE) check
