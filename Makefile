.PHONY: check

# Verificação rápida (segundos). A suíte completa é `uv run pytest`.
check:
	uv run --extra dev ruff check .
	uv run --extra dev ruff format --check .
	uv run --extra dev mypy
