"""Tests pro extrator de comentários de .docx."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest
from click.testing import Result
from typer.testing import CliRunner

from par.cli import app
from par.core.feedback import format_problems, parse_points
from par.domains.write.comments import (
    Comment,
    Revision,
    render_feedback,
)


def test_render_feedback_with_no_items() -> None:
    md = render_feedback(comments=[], revisions=[], document="x.docx", source="peer", targets=[])
    assert "## Comentários" in md
    assert "## Track changes" in md
    assert md.count("(nenhum)") == 2


def test_render_feedback_includes_comments_and_revisions() -> None:
    comments = [
        Comment(
            id="0", author="Alice", text="Sugestão de revisão.", anchor_text="frase X", date=None
        ),
    ]
    revisions = [
        Revision(kind="insertion", author="Bob", text="texto novo", date=None),
        Revision(kind="deletion", author="Bob", text="velho", date=None),
    ]
    md = render_feedback(
        comments=comments,
        revisions=revisions,
        document="paper.docx",
        source="peer",
        targets=["docs/a.md"],
    )
    assert "### R1 — Alice" in md
    assert '| R1.1 | (sobre: "frase X") Sugestão de revisão. |  |  |  | open |' in md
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
    assert len(list((pj / "docs" / "feedback").glob("*_r.md"))) == 1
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
    assert len(list((sub / "feedback").glob("*_r.md"))) == 1
    assert not (pj / "docs" / "feedback").exists()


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


def _reviewed_docx(path: Path, authors: list[str]) -> Path:
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    items = "".join(
        f'<w:comment w:id="{i}" w:author="{a}"><w:p><w:r><w:t>ponto {i} | x</w:t></w:r></w:p>'
        "</w:comment>"
        for i, a in enumerate(authors)
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {ns}/>")
        z.writestr("word/comments.xml", f"<w:comments {ns}>{items}</w:comments>")
    return path


def test_feedback_do_docx_passa_no_lint_e_nao_sobrescreve_resposta(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj = _pj(tmp_path / "pj_exemplo")
    alvo = pj / "docs" / "studies" / "b" / "writing" / "draft.md"
    alvo.parent.mkdir(parents=True)
    alvo.write_text("---\ntype: draft\n---\n", encoding="utf-8")
    (pj / "docs" / "studies" / "a").mkdir()
    docx = _reviewed_docx(tmp_path / "downloads" / "v2.docx", ["Pessoa Um", "Pessoa Dois"])
    monkeypatch.chdir(pj)
    args = (str(docx), "--source", "advisor", "--from", "Orientação", "--target", str(alvo))

    for _ in range(2):
        res = _run_extract(*args)
        assert res.exit_code == 0, res.output

    first, second = sorted(
        (pj / "docs" / "studies" / "b" / "feedback").iterdir(), key=lambda p: len(p.name)
    )
    assert first.name.endswith("_orientacao.md") and second.name.endswith("_orientacao-2.md")
    text = first.read_text(encoding="utf-8")
    assert "source: advisor" in text and "- docs/studies/b/writing/draft.md" in text
    assert [p.id for p in parse_points(text)] == ["R1.1", "R2.1"]
    assert parse_points(text)[0].comment == "ponto 0 | x"
    assert list(format_problems(pj / "docs" / "studies" / "b")) == []


def test_origem_padrao_e_o_autor_unico_e_source_ai_e_recusado(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj = _pj(tmp_path / "pj_exemplo")
    docx = _reviewed_docx(tmp_path / "v2.docx", ["Pessoa Um", "Pessoa Um"])
    monkeypatch.chdir(pj)
    assert _run_extract(str(docx)).exit_code == 0
    assert len(list((pj / "docs" / "feedback").glob("*_pessoa-um.md"))) == 1
    res = _run_extract(str(docx), "--source", "ai")
    assert res.exit_code == 1 and "coauthor|advisor|peer" in res.output
    assert _run_extract(str(docx), "--target", "nada.md").exit_code == 1
