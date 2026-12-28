"""Tests para ComposeInputs/v1 + WriteOutput/v1."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from par.domains.write.schemas.v1 import (
    ComposeInputs,
    FindingSummary,
    PaperSummary,
    WriteOutput,
)


def test_paper_summary_minimal() -> None:
    p = PaperSummary(citekey="smith2024", title="X", authors="Smith, J.")
    assert p.year is None
    assert p.extract_content is None


def test_paper_summary_requires_citekey() -> None:
    with pytest.raises(ValidationError):
        PaperSummary(citekey="", title="X", authors="Smith")


def test_compose_inputs_default_empty() -> None:
    c = ComposeInputs()
    assert c.citekeys == []
    assert c.papers == {}
    assert c.protocol is None
    assert c.findings == []
    assert c.schema_version == "ComposeInputs/v1"


def test_compose_inputs_with_data() -> None:
    paper = PaperSummary(citekey="a", title="T", authors="A")
    finding = FindingSummary(path=Path("docs/studies/principal/notes/x.md"), title="F", body="B")
    c = ComposeInputs(
        citekeys=["a"],
        papers={"a": paper},
        protocol="contexto",
        project="proj",
        findings=[finding],
    )
    assert c.papers["a"].citekey == "a"
    assert len(c.findings) == 1


def test_write_output_minimal() -> None:
    out = WriteOutput(
        output_path=Path("docs/drafts/paper-2026-05-03-x.md"),
        mode="drafts",
        kind="paper",
        sections_filled=["Introduction", "Methods"],
        sections_skipped=[],
        citations_used=["smith2024"],
        references_missing=["validação externa"],
        words_generated=1500,
    )
    assert out.schema_version == "WriteOutput/v1"


def test_write_output_invalid_mode() -> None:
    with pytest.raises(ValidationError):
        WriteOutput(
            output_path=Path("x.md"),
            mode="bogus",  # type: ignore[arg-type]
            kind="paper",
            sections_filled=[],
            sections_skipped=[],
            citations_used=[],
            references_missing=[],
            words_generated=0,
        )


def test_write_output_invalid_kind() -> None:
    with pytest.raises(ValidationError):
        WriteOutput(
            output_path=Path("x.md"),
            mode="drafts",
            kind="bogus",  # type: ignore[arg-type]
            sections_filled=[],
            sections_skipped=[],
            citations_used=[],
            references_missing=[],
            words_generated=0,
        )


# ---------------------------------------------------------------------------
# PeerReviewReport/v1 — contrato do modo `review critique` (spec D3)
# ---------------------------------------------------------------------------


def test_sample_report_do_plugin_valida_contra_o_contrato() -> None:
    import json

    from par.domains.write.schemas.v1 import PeerReviewReport

    sample = Path(__file__).resolve().parents[2] / "fixtures" / "sample_report.json"
    report = PeerReviewReport.model_validate(json.loads(sample.read_text(encoding="utf-8")))
    assert report.schema_version == "PeerReviewReport/v1"
    assert report.critical_weaknesses and all(w.fix for w in report.critical_weaknesses)


def _citation(**over: object) -> dict[str, object]:
    base: dict[str, object] = {
        "citekey": "k",
        "section": "Intro",
        "verdict": "supports",
        "evidence_level": "extract",
        "justification": "j",
    }
    return {**base, **over}


def test_citation_check_supports_no_extract_valida_sem_source_quote() -> None:
    from par.domains.write.schemas.v1 import CitationCheck

    assert CitationCheck.model_validate(_citation()).source_quote is None


def test_citation_check_recusa_acusacao_so_com_extract() -> None:
    import pytest
    from pydantic import ValidationError

    from par.domains.write.schemas.v1 import CitationCheck

    for verdict in ("partial", "contradicts", "not_found"):
        with pytest.raises(ValidationError, match="abstract ou fulltext"):
            CitationCheck.model_validate(_citation(verdict=verdict, source_quote="x"))


def test_citation_check_fonte_primaria_exige_source_quote() -> None:
    import pytest
    from pydantic import ValidationError

    from par.domains.write.schemas.v1 import CitationCheck

    with pytest.raises(ValidationError, match="source_quote"):
        CitationCheck.model_validate(_citation(verdict="contradicts", evidence_level="fulltext"))
    ok = _citation(verdict="not_found", evidence_level="abstract")
    assert CitationCheck.model_validate(ok).verdict == "not_found"


def test_citation_check_no_source_exige_evidence_level_none() -> None:
    import pytest
    from pydantic import ValidationError

    from par.domains.write.schemas.v1 import CitationCheck

    with pytest.raises(ValidationError, match="none"):
        CitationCheck.model_validate(_citation(verdict="no_source"))
    ok = _citation(verdict="no_source", evidence_level="none")
    assert CitationCheck.model_validate(ok).evidence_level == "none"


def test_peer_review_report_recusa_recomendacao_fora_da_lista() -> None:
    import pytest
    from pydantic import ValidationError

    from par.domains.write.schemas.v1 import PeerReviewReport

    with pytest.raises(ValidationError):
        PeerReviewReport.model_validate(
            {
                "draft_path": "d.md",
                "draft_genre": "other",
                "thesis_in_one_sentence": "t",
                "recommendation": "talvez",
                "executive_summary": "e",
                "mental_model_applied": "none",
            }
        )
