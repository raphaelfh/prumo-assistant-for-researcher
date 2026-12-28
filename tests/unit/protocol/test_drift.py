"""Tests para o drift determinístico manuscrito × protocolo."""

from __future__ import annotations

import shutil
from pathlib import Path

from par.domains.protocol.drift import (
    SourceText,
    collect,
    find_drift,
    named_tests,
    prespec_polarity,
    windows,
)
from par.domains.protocol.ops import manuscript_drift

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "protocol_drift"


def _src(name: str, text: str) -> SourceText:
    return SourceText(label=name, lines=tuple(text.splitlines()))


def _mk_writing(tmp_path: Path) -> Path:
    """Cria um ``pj_demo`` mínimo e devolve ``docs/studies/principal/writing``."""
    pj = tmp_path / "pj_demo"
    (pj / ".claude").mkdir(parents=True)
    (pj / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
    writing = pj / "docs" / "studies" / "principal" / "writing"
    writing.mkdir(parents=True)
    return writing


def test_windows_bilingual() -> None:
    assert windows("coleta entre abril e outubro de 2030") == [("04", "10", "2030")]
    assert windows("Janela: **abril a outubro de 2030**.") == [("04", "10", "2030")]
    assert windows("between April and September 2030") == [("04", "09", "2030")]


def test_named_tests_closed_vocabulary() -> None:
    line = "qui-quadrado ou exato de Fisher; Cochran–Armitage; Mann–Whitney"
    assert named_tests(line) == {"chi-square", "fisher", "cochran-armitage", "mann-whitney"}
    assert named_tests("Fisher exact and Mann-Whitney tests") == {"fisher", "mann-whitney"}


def test_prespec_polarity() -> None:
    assert prespec_polarity("**Estratificações exploratórias pré-declaradas**") is True
    assert prespec_polarity("by age group were exploratory and were not prespecified") is False
    assert prespec_polarity("Ajuste por família pré-declarada") is None


def test_fixture_detects_three_contradictions() -> None:
    protocol = _src("protocol.md", (FIXTURES / "protocol.md").read_text(encoding="utf-8"))
    question = _src("question.toml", (FIXTURES / "question.toml").read_text(encoding="utf-8"))
    draft = _src("draft.md", (FIXTURES / "draft.md").read_text(encoding="utf-8"))
    drifts = find_drift(collect([protocol, question]), draft)
    kinds = sorted(d.kind for d in drifts)
    assert kinds == ["prespecification", "test", "test", "window"]
    window = next(d for d in drifts if d.kind == "window")
    assert window.protocol_loc == "protocol.md:3"
    assert window.draft_locs == ("draft.md:3",)
    assert "04–10/2030" in window.protocol_value and "04–09/2030" in window.draft_value
    missing = {d.protocol_value for d in drifts if d.kind == "test"}
    assert missing == {"chi-square", "cochran-armitage"}
    prespec = next(d for d in drifts if d.kind == "prespecification")
    assert prespec.protocol_loc == "protocol.md:16"
    assert prespec.draft_locs == ("draft.md:5",)
    assert all(d.hint for d in drifts)


def test_agreeing_texts_report_no_drift() -> None:
    protocol = _src(
        "protocol.md",
        "Coleta entre abril e outubro de 2030, n=150.\n"
        "Qualitativas: exato de Fisher; quantitativas: Mann–Whitney.\n"
        "Estratificações exploratórias pré-declaradas.\n",
    )
    draft = _src(
        "draft.md",
        "Between April and October 2030, 150 respondents.\n"
        "We used the Fisher exact and Mann-Whitney tests.\n"
        "Subgroup comparisons were prespecified.\n",
    )
    assert find_drift(collect([protocol]), draft) == []


def test_absence_is_not_drift() -> None:
    protocol = _src(
        "protocol.md",
        "Coleta entre abril e outubro de 2030, n=180.\n"
        "Qui-quadrado.\nEstratificações exploratórias pré-declaradas.\n",
    )
    draft = _src("draft.md", "We describe perceptions of 200 records.\n")
    assert find_drift(collect([protocol]), draft) == []


def test_sample_size_stated_differently() -> None:
    protocol = _src("protocol.md", "n=180 no módulo sociodemográfico\n")
    draft = _src("draft.md", "Subgroup (n=60).\nSociodemographic module (n = 190).\n")
    drifts = find_drift(collect([protocol]), draft)
    assert [
        (d.kind, d.protocol_value, d.draft_value, d.protocol_loc, d.draft_locs) for d in drifts
    ] == [("sample_size", "n=180", "n=190", "protocol.md:1", ("draft.md:2",))]


def test_same_drift_in_several_drafts_is_reported_once(tmp_path: Path) -> None:
    writing = _mk_writing(tmp_path)
    (writing / "protocol.md").write_text("Coleta entre abril e outubro de 2030.\n")
    (writing / "a.md").write_text("Between April and September 2030.\n")
    (writing / "b.md").write_text("Intro.\nBetween April and September 2030.\n")
    drifts = manuscript_drift(writing.parent)
    assert len(drifts) == 1
    assert drifts[0].draft_locs == (
        "docs/studies/principal/writing/a.md:1",
        "docs/studies/principal/writing/b.md:2",
    )


def test_manuscript_drift_scans_writing_drafts(tmp_path: Path) -> None:
    writing = _mk_writing(tmp_path)
    shutil.copy(FIXTURES / "question.toml", tmp_path / "pj_demo" / ".claude" / "question.toml")
    shutil.copy(FIXTURES / "protocol.md", writing / "protocol.md")
    shutil.copy(FIXTURES / "draft.md", writing / "paper.md")
    scope = writing.parent

    drifts = manuscript_drift(scope)
    assert len(drifts) == 4
    assert drifts[0].draft_locs[0].startswith("docs/studies/principal/writing/paper.md:")
    assert manuscript_drift(scope, draft=writing / "protocol.md") == []
