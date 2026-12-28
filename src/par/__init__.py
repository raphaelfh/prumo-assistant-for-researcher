"""PAR — knowledge, bibliography & academic writing for health research.

O CLI ``prumo`` (``par.cli``) e o servidor MCP (``par.mcp_server``) são as portas de entrada.
"""

from __future__ import annotations

from par._version import __version__

__all__ = ["ConfigError", "ManifestError", "PrumoError", "__version__"]


class PrumoError(Exception):
    """Raiz da hierarquia de exceções de PAR.

    ``core/cli_op.cli_run`` captura qualquer ``PrumoError`` nas fachadas
    (mensagem limpa + exit code). Aqui na raiz vivem as cross-cutting
    (ConfigError, ManifestError); domínio com exceções
    próprias define sua base em ``domains/<X>/errors.py`` (WriteError,
    PaperError)."""


class ConfigError(PrumoError):
    """Configuração ausente, mal-formada ou inválida (pj_config.toml, ~/.prumo/...)."""


class ManifestError(PrumoError):
    """SKILL.md / pack.toml / manifest com frontmatter ou metadata inválido."""
