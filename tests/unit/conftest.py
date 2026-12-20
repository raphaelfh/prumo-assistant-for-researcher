"""Fixtures compartilhadas de `tests/unit` (achado do /simplify, 2026-07-25).

`_init_project` era VERBATIM em `test_review_ingest.py`/`test_review_apply.py`/
`test_mcp_server.py` (cada cópia citava "mesmo padrão de..." na docstring), e
os builders de sidecar sintético (`_write_sidecars` no ingest,
`_write_review_dir` no apply, `_write_review_artifacts` no mcp) sobrepunham o
mesmo bloco citemap/"deadbee"/span-map-vazio ou review.md+events.yaml —
consolidados aqui num único builder parametrizado por quais artefatos emitir.

A convenção "cada arquivo de teste tem seu próprio builder" SEGUE VALENDO
para os builders de docx-zip (`_write_docx`/`_write_docx_with_fields`/...),
genuinamente diferentes por módulo — campos de citação, regiões estruturais,
comentários; só `W_XMLNS`, idêntico em todos, mora aqui (constante importável,
não fixture: é usado em nível de módulo, ex. `test_review_guards._DOC_XMLNS`).
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Protocol

import pytest
import yaml

from par.core.deps import _BbtProbe
from par.domains.write.export import slugify
from par.domains.write.schemas.v1 import (
    CiteMapFile,
    CiteOccurrence,
    ReviewComment,
    ReviewCommentsFile,
    ReviewEvent,
    ReviewEventsFile,
    SpanMapFile,
)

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
def _outside_wsl(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A suíte roda igual dentro e fora do WSL (ADR-0051): sem distro no ambiente e com
    um kernel inexistente. Os testes de WSL definem os dois."""
    monkeypatch.delenv("WSL_DISTRO_NAME", raising=False)
    monkeypatch.delenv("PRUMO_ZOTERO_BASE", raising=False)
    monkeypatch.setattr("par.core.wsl._osrelease_path", tmp_path / "_sem_osrelease")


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


class WriteReviewArtifacts(Protocol):
    """Tipo do builder devolvido por `write_review_artifacts` (mypy --strict)."""

    def __call__(
        self,
        project_root: Path,
        page: Path,
        *,
        review_md: str | None = ...,
        events: list[ReviewEvent] | None = ...,
        comments: list[ReviewComment] | None = ...,
        occurrences: list[CiteOccurrence] | None = ...,
        source_text: str = ...,
        docx_sha256: str = ...,
    ) -> Path: ...


@pytest.fixture
def write_review_artifacts() -> WriteReviewArtifacts:
    """Grava `reviews/<slug>/` sintético à mão, parametrizado por quais
    artefatos emitir — nunca roda pandoc/BBT/adeu de verdade:

    - `citemap.json` + `span-map.json`: SEMPRE (simulam a saída de
      `export._emit_review_sidecars`). `span_map.fragments` fica vazio de
      propósito: `ingest()` recalcula `norm_text`/`span_frags` na hora via
      `normalize_markdown_with_map` (mesma chamada do export) e `apply_review`
      nunca reinverte offsets (I5) — os sidecars só precisam de
      `source_sha256`/`docx_sha256` para os preflights.
    - `review.md` + `events.yaml`: quando `review_md` é passado (simulam a
      saída de `review.ingest()` — worklist pós-ingest).
    - `review-comments.yaml`: quando `comments` é passado (lista vazia conta).

    `page` é resolvido antes do slug (mesmo comportamento do builder original
    de `test_mcp_server.py` — as tools MCP resolvem o path recebido como str).
    """

    def _write(
        project_root: Path,
        page: Path,
        *,
        review_md: str | None = None,
        events: list[ReviewEvent] | None = None,
        comments: list[ReviewComment] | None = None,
        occurrences: list[CiteOccurrence] | None = None,
        source_text: str = "irrelevante para apply_review",
        docx_sha256: str = "cd" * 32,
    ) -> Path:
        page_resolved = page.resolve()
        rel_page = str(page_resolved.relative_to(project_root))
        review_dir = project_root / "reviews" / slugify(page_resolved, project_root)
        review_dir.mkdir(parents=True, exist_ok=True)

        citemap = CiteMapFile(
            page=rel_page,
            export_git_sha="deadbee",
            bib_sha256="ab" * 32,
            docx_sha256=docx_sha256,
            occurrences=occurrences or [],
        )
        (review_dir / "citemap.json").write_text(citemap.model_dump_json())

        span_map = SpanMapFile(
            page=rel_page,
            source_sha256=hashlib.sha256(source_text.encode("utf-8")).hexdigest(),
            fragments=[],
        )
        (review_dir / "span-map.json").write_text(span_map.model_dump_json())

        if review_md is not None:
            (review_dir / "review.md").write_text(review_md, encoding="utf-8")
        if review_md is not None or events is not None:
            events_file = ReviewEventsFile(page=rel_page, events=events or [])
            (review_dir / "events.yaml").write_text(
                yaml.safe_dump(
                    events_file.model_dump(mode="json"), allow_unicode=True, sort_keys=False
                ),
                encoding="utf-8",
            )
        if comments is not None:
            comments_file = ReviewCommentsFile(page=rel_page, comments=comments)
            (review_dir / "review-comments.yaml").write_text(
                yaml.safe_dump(
                    comments_file.model_dump(mode="json"), allow_unicode=True, sort_keys=False
                ),
                encoding="utf-8",
            )
        return review_dir

    return _write
