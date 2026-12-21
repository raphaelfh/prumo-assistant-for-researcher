"""Tests pro extrator de comentários de .docx."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest
from click.testing import Result
from typer.testing import CliRunner

from par.cli import app
from par.domains.write.comments import (
    Comment,
    Revision,
    render_checklist,
)


def test_render_checklist_with_no_items() -> None:
    md = render_checklist(comments=[], revisions=[], source="x.docx")
    assert "## Comentários" in md
    assert "## Track changes" in md
    assert md.count("(nenhum)") == 2


def test_render_checklist_includes_comments_and_revisions() -> None:
    comments = [
        Comment(
            id="0", author="Alice", text="Sugestão de revisão.", anchor_text="frase X", date=None
        ),
    ]
    revisions = [
        Revision(kind="insertion", author="Bob", text="texto novo", date=None),
        Revision(kind="deletion", author="Bob", text="velho", date=None),
    ]
    md = render_checklist(comments=comments, revisions=revisions, source="paper.docx")
    assert "**Alice**" in md
    assert "frase X" in md
    assert "Inserção" in md
    assert "Deleção" in md


def test_extract_from_docx_handles_minimal_file(tmp_path: Path) -> None:
    """Smoke test: cria docx mínimo (sem comments) e verifica que não crasha."""
    docx = tmp_path / "minimal.docx"
    minimal_doc = (
        '<?xml version="1.0"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body><w:p><w:r><w:t>Hello</w:t></w:r></w:p></w:body>"
        "</w:document>"
    )
    with zipfile.ZipFile(docx, "w") as z:
        z.writestr("word/document.xml", minimal_doc)
    from par.domains.write.comments import extract_from_docx

    result = extract_from_docx(docx)
    assert result.comments == []
    assert result.revisions == []


def _minimal_docx(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(
            "word/document.xml",
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>',
        )
    return path


def _pj(root: Path) -> Path:
    (root / ".claude").mkdir(parents=True)
    (root / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
    return root


def _run_extract(*args: str) -> Result:
    return CliRunner().invoke(app, ["write", "extract-comments", *args])


def test_checklist_vai_para_o_projeto_do_docx(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj = _pj(tmp_path / "pj_exemplo")
    docx = _minimal_docx(pj / "docs" / "r.docx")
    fora = tmp_path / "fora"
    fora.mkdir()
    monkeypatch.chdir(fora)

    res = _run_extract(str(docx))

    assert res.exit_code == 0, res.output
    assert len(list((pj / "docs" / "comments").glob("*_r.md"))) == 1
    assert list(fora.iterdir()) == []


def test_docx_fora_de_projeto_usa_a_raiz_do_projeto_atual(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj = _pj(tmp_path / "pj_exemplo")
    docx = _minimal_docx(tmp_path / "downloads" / "r.docx")
    sub = pj / "docs" / "studies" / "a"
    sub.mkdir(parents=True)
    monkeypatch.chdir(sub)

    res = _run_extract(str(docx))

    assert res.exit_code == 0, res.output
    assert len(list((pj / "docs" / "comments").glob("*_r.md"))) == 1
    assert list(sub.iterdir()) == []


def test_sem_projeto_pede_out_dir_e_nao_grava(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    docx = _minimal_docx(tmp_path / "downloads" / "r.docx")
    monkeypatch.chdir(tmp_path)

    res = _run_extract(str(docx))
    assert res.exit_code == 1
    assert "--out-dir" in res.output
    assert not (tmp_path / "docs").exists()

    res = _run_extract(str(docx), "--out-dir", "saida")
    assert res.exit_code == 0, res.output
    assert len(list((tmp_path / "saida").glob("*_r.md"))) == 1
