"""Fixtures compartilhadas de `tests/unit`."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

import pytest

from par.core.deps import _BbtProbe

W_XMLNS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


@pytest.fixture(autouse=True)
def _no_real_user_dir(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A pasta pessoal do dono (``~/.config/prumo/``) nunca entra nos testes (ADR-0045).

    Os testes da pasta do usuário apontam ``XDG_CONFIG_HOME`` para um diretório sintético.
    """
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "_xdg_isolado"))


@pytest.fixture(autouse=True)
def _no_real_pandoc(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Nenhum teste executa pandoc real pelo doctor (regra de seams, `.claude/rules/code.md`).

    O Zettlr.app do dono e o pandoc 3.8.2 do CI ficam fora: `_ZETTLR_PANDOC`
    aponta para um caminho que não existe, e `_pandoc_version` não roda nada.
    Os testes da linha `pandoc` e de `pandoc_path()` sobrescrevem os dois.
    """
    monkeypatch.setattr("par.core.deps._ZETTLR_PANDOC", tmp_path / "sem-zettlr" / "pandoc")
    monkeypatch.setattr("par.core.deps._pandoc_version", lambda path, timeout=5.0: None)


@pytest.fixture(autouse=True)
def _no_real_bbt_probe(monkeypatch: pytest.MonkeyPatch) -> None:
    """Nenhum teste fala com o Zotero real pela sonda do doctor (regra de seams,
    `.claude/rules/code.md`). Os testes da sonda usam ``_REAL_BBT_PROBE`` de
    ``test_deps.py``; os da linha ``zotero`` fazem patch de ``_bbt_probe``."""
    monkeypatch.setattr("par.core.deps._bbt_probe", lambda timeout=2.0: _BbtProbe(None, None))


@pytest.fixture(autouse=True)
def _outside_claude_sandbox(monkeypatch: pytest.MonkeyPatch) -> None:
    """A suíte roda igual dentro e fora do sandbox do Claude Code (que define
    ``SANDBOX_RUNTIME=1``). Os testes das variantes de sandbox definem a variável."""
    monkeypatch.delenv("SANDBOX_RUNTIME", raising=False)


@pytest.fixture(autouse=True)
def _default_zotero_base(monkeypatch: pytest.MonkeyPatch) -> None:
    """O endereço do Zotero de quem roda a suíte não vaza para os testes."""
    monkeypatch.delenv("PRUMO_ZOTERO_BASE", raising=False)


@pytest.fixture(autouse=True)
def _wide_rich_console(monkeypatch: pytest.MonkeyPatch) -> None:
    """A saída do ``CliRunner`` não depende da largura do terminal de quem roda a suíte.

    Sem TTY, o Rich mede a largura pelo terminal herdado (ou cai em 80): num
    terminal estreito, uma mensagem com o ``tmp_path`` longo quebra no meio do
    comando de correção (``prumo \\nadd study``) e o ``assert ... in output``
    falha. ``COLUMNS`` é lido a cada ``core/output.Console`` construído, então
    vale para todo comando invocado no teste.
    """
    monkeypatch.setenv("COLUMNS", "300")


class InitProject(Protocol):
    """Tipo do factory devolvido pela fixture `init_project` (mypy --strict)."""

    def __call__(self, *, body: str = ...) -> tuple[Path, Path]: ...


@pytest.fixture
def init_project(tmp_path: Path) -> InitProject:
    """Monta `project_root` mínimo (`.claude/pj_config.toml` — marcador exigido
    por `pj_layout.find_pj_root`/`export.detect_project_root` — e
    `docs/references/_references.bib`) + `pagina.md` com `body`; devolve
    `(project_root, page)`. `project_root` é o próprio `tmp_path` do teste —
    caminhos auxiliares (docx sintético etc.) podem continuar usando
    `tmp_path` diretamente."""

    def _init(*, body: str = "Corpo da pagina de teste.") -> tuple[Path, Path]:
        project_root = tmp_path
        (project_root / ".claude").mkdir(parents=True, exist_ok=True)
        (project_root / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
        (project_root / "docs" / "references").mkdir(parents=True, exist_ok=True)
        (project_root / "docs" / "references" / "_references.bib").write_text("")
        page = project_root / "pagina.md"
        page.write_text(body)
        return project_root, page

    return _init
