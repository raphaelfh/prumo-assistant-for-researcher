"""Testes do gerador de declaração de uso de IA."""

from __future__ import annotations

from pathlib import Path

from par.domains.write.schemas.v1 import AIDisclosure, AIToolUse


def test_aitooluse_defaults() -> None:
    u = AIToolUse(tool="par:paper-extract", task="t")
    assert u.count == 1
    assert u.human_reviewed is False
    assert u.model is None


def test_aidisclosure_schema_version() -> None:
    d = AIDisclosure(generated_at="t", statement_pt="p", statement_en="e")
    assert d.schema_version == "AIDisclosure/v1"
    assert d.tools == []


def test_record_from_paper_meta() -> None:
    from par.domains.write.disclosure import _record_from_fm

    rec = _record_from_fm({"extracted_model": "claude-opus-4", "extracted_at": "2026-05-01"})
    assert rec is not None
    assert rec.skill == "paper-extract"
    assert rec.model == "claude-opus-4"


def test_generator_solto_nao_e_mais_lido() -> None:
    from par.domains.write.disclosure import _record_from_fm

    # 0 ocorrências nos pj_* (spec 2026-09-12-proveniencia-ligada): sem fallback.
    assert _record_from_fm({"type": "finding", "generator": "wiki-query"}) is None


def test_fixture_mista_canonica_e_legada(tmp_path: Path) -> None:
    from par.domains.wiki.findings import archive_as_finding
    from par.domains.write.compose import write_output
    from par.domains.write.disclosure import generate_disclosure

    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
    scope = tmp_path / "docs" / "studies" / "principal"
    archive_as_finding(scope=scope, slug="f1", title="F1", body="b", sources=[], date="2026-09-12")
    write_output(
        content="# D\n", scope=scope, kind="paper", mode="drafts", date="2026-09-12", slug="d"
    )
    _paper(tmp_path / "docs/references/papers/a/_meta.md", "claude-opus-4")  # legado

    disc = generate_disclosure(root=tmp_path)

    tools = {u.tool: u for u in disc.tools}
    assert set(tools) == {
        "par:paper extract",
        "par:wiki query",
        "par:write manuscript",
    }
    assert tools["par:paper extract"].model == "claude-opus-4"
    assert disc.date_from == "2026-05-01"


def test_record_from_plain_frontmatter_is_none() -> None:
    from par.domains.write.disclosure import _record_from_fm

    assert _record_from_fm({"title": "just a note"}) is None


def test_collect_records_walks_and_skips_dotdirs(tmp_path: Path) -> None:
    from par.domains.write.disclosure import collect_records

    (tmp_path / "docs" / "references" / "papers" / "a").mkdir(parents=True)
    (tmp_path / "docs" / "references" / "papers" / "a" / "_meta.md").write_text(
        "---\nextracted_model: m1\nextracted_at: 2026-05-01\n---\n", encoding="utf-8"
    )
    (tmp_path / ".prumo").mkdir()
    (tmp_path / ".prumo" / "leak.md").write_text(
        "---\nextracted_model: leak\n---\n", encoding="utf-8"
    )
    recs = collect_records(tmp_path)
    assert [r.model for r in recs] == ["m1"]


def _paper(p: Path, model: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        f"---\nextracted_model: {model}\nextracted_at: 2026-05-01\n---\n", encoding="utf-8"
    )


def test_generate_disclosure_names_tool_and_model(tmp_path: Path) -> None:
    from par.domains.write.disclosure import generate_disclosure

    _paper(tmp_path / "docs/references/papers/a/_meta.md", "claude-opus-4")
    _paper(tmp_path / "docs/references/papers/b/_meta.md", "claude-opus-4")
    disc = generate_disclosure(root=tmp_path)
    assert len(disc.tools) == 1
    assert disc.tools[0].count == 2
    assert disc.tools[0].tool == "par:paper extract"
    assert "claude-opus-4" in disc.statement_en
    assert "responsibility" in disc.statement_en
    assert "responsabilidade" in disc.statement_pt


def test_generate_disclosure_empty(tmp_path: Path) -> None:
    from par.domains.write.disclosure import generate_disclosure

    disc = generate_disclosure(root=tmp_path)
    assert disc.tools == []
    assert "No generative AI" in disc.statement_en


def test_generate_disclosure_missing_root_raises() -> None:
    import pytest

    from par import PrumoError
    from par.domains.write.disclosure import generate_disclosure

    with pytest.raises(PrumoError):
        generate_disclosure(root=Path("/no/such/dir/xyz123"))


def test_reexported() -> None:
    from par.domains.write.api import generate_disclosure

    assert callable(generate_disclosure)


def test_cli_disclosure_json(tmp_path: Path) -> None:
    from typer.testing import CliRunner

    from par.domains.write.cli import write_app

    (tmp_path / "docs" / "references" / "papers" / "a").mkdir(parents=True)
    (tmp_path / "docs" / "references" / "papers" / "a" / "_meta.md").write_text(
        "---\nextracted_model: claude-opus-4\nextracted_at: 2026-05-01\n---\n", encoding="utf-8"
    )
    result = CliRunner().invoke(write_app, ["disclosure", str(tmp_path), "--json"])
    assert result.exit_code == 0
    assert "AIDisclosure/v1" in result.stdout


def test_record_from_canonical_meta_block() -> None:
    from par.domains.write.disclosure import _record_from_fm

    rec = _record_from_fm(
        {
            "_meta": {
                "skill": "peer-review",
                "model": "claude-opus-4",
                "timestamp_utc": "2026-05-03T00:00:00Z",
                "human_reviewed": True,
            }
        }
    )
    assert rec is not None
    assert rec.skill == "peer-review"
    assert rec.model == "claude-opus-4"
    assert rec.date == "2026-05-03T00:00:00Z"
    assert rec.human_reviewed is True


def test_aggregate_human_reviewed_is_and_across_group(tmp_path: Path) -> None:
    from par.domains.write.disclosure import generate_disclosure

    base = tmp_path / "docs" / "references" / "papers"
    # Two paper-extract artifacts, same model → one aggregated tool group.
    # One reviewed, one not → the group must NOT be marked human_reviewed.
    (base / "a").mkdir(parents=True)
    (base / "a" / "_meta.md").write_text(
        "---\nextracted_model: m\nextracted_at: 2026-05-01\nhuman_reviewed: true\n---\n",
        encoding="utf-8",
    )
    (base / "b").mkdir(parents=True)
    (base / "b" / "_meta.md").write_text(
        "---\nextracted_model: m\nextracted_at: 2026-05-02\nhuman_reviewed: false\n---\n",
        encoding="utf-8",
    )
    disc = generate_disclosure(root=tmp_path)
    assert len(disc.tools) == 1
    assert disc.tools[0].count == 2
    assert disc.tools[0].human_reviewed is False


def test_legado_e_novo_agregam_numa_linha(tmp_path: Path) -> None:
    from par.domains.write.disclosure import generate_disclosure

    notes = tmp_path / "docs" / "studies" / "principal" / "notes"
    notes.mkdir(parents=True)
    (notes / "a.md").write_text(
        "---\ntype: finding\n_meta:\n  skill: wiki-query\n---\n", encoding="utf-8"
    )
    (notes / "b.md").write_text(
        "---\ntype: finding\n_meta:\n  skill: wiki/query\n---\n", encoding="utf-8"
    )

    disc = generate_disclosure(root=tmp_path)

    assert len(disc.tools) == 1
    assert disc.tools[0].tool == "par:wiki query"
    assert disc.tools[0].count == 2
    assert disc.tools[0].task == "synthesis of answers grounded in the project knowledge base"


def test_skill_desconhecida_mantem_o_valor(tmp_path: Path) -> None:
    from par.domains.write.disclosure import generate_disclosure

    (tmp_path / "x.md").write_text("---\n_meta:\n  skill: minha-skill\n---\n", encoding="utf-8")
    disc = generate_disclosure(root=tmp_path)
    assert disc.tools[0].tool == "par:minha-skill"
    assert disc.tools[0].task == "assistive text generation"


def test_meta_carimbado_pelo_extract_vira_paper_extract_sem_sombrear_revisao(
    tmp_path: Path,
) -> None:
    from par.domains.write.disclosure import generate_disclosure

    meta = tmp_path / "docs" / "references" / "papers" / "a" / "_meta.md"
    meta.parent.mkdir(parents=True)
    meta.write_text(
        "---\nextracted_model: m\nextracted_at: 2026-09-12\nhuman_reviewed: true\n"
        "_meta:\n  skill: paper/extract\n  model: m\n  schema: PaperCallout/v1\n"
        "  timestamp_utc: '2026-09-12T10:00:00Z'\n---\n",
        encoding="utf-8",
    )
    disc = generate_disclosure(root=tmp_path)
    assert len(disc.tools) == 1
    assert disc.tools[0].tool == "par:paper extract"
    assert disc.tools[0].human_reviewed is True


_DRAFT_FM = "---\n_meta:\n  skill: write/manuscript\n  model: m1\n---\n\ncorpo\n"


def test_review_md_de_trabalho_nao_conta_o_draft_duas_vezes(tmp_path: Path) -> None:
    """O ingest copia o frontmatter da página para ``reviews/<slug>/review.md``."""
    from par.domains.write.disclosure import collect_records

    draft = tmp_path / "docs/studies/a/writing/d.md"
    copia = tmp_path / "reviews/studies__a__writing__d/review.md"
    for p in (draft, copia):
        p.parent.mkdir(parents=True)
        p.write_text(_DRAFT_FM, encoding="utf-8")

    assert len(collect_records(tmp_path)) == 1


def test_so_o_reviews_da_raiz_e_ignorado(tmp_path: Path) -> None:
    from par.domains.write.disclosure import collect_records

    humano = tmp_path / "docs/studies/a/reviews/r.md"
    humano.parent.mkdir(parents=True)
    humano.write_text(_DRAFT_FM, encoding="utf-8")

    assert len(collect_records(tmp_path)) == 1


def test_projeto_dentro_de_pasta_ignorada_ainda_e_varrido(tmp_path: Path) -> None:
    """A exclusão vale para o que está dentro do projeto, não para onde ele mora."""
    from par.domains.write.disclosure import collect_records

    pj = tmp_path / "build" / "pj_exemplo"
    draft = pj / "docs/studies/a/writing/d.md"
    draft.parent.mkdir(parents=True)
    draft.write_text(_DRAFT_FM, encoding="utf-8")

    assert len(collect_records(pj)) == 1


def test_critica_arquivada_entra_na_declaracao() -> None:
    """O frontmatter que o modo ``review critique`` manda gravar é lido como proveniência."""
    import re

    import yaml

    from par.domains.write.disclosure import _canonical, _load_registry, _record_from_fm

    skill = Path(__file__).parents[3] / "skills/review/modes/critique.md"
    bloco = re.search(r"```yaml\n(.*?)```", skill.read_text(encoding="utf-8"), re.DOTALL)
    assert bloco is not None
    fm = yaml.safe_load(bloco.group(1))

    assert (fm["type"], fm["source"]) == ("feedback", "ai")
    rec = _record_from_fm(fm)
    assert rec is not None
    assert rec.human_reviewed is False
    assert _canonical(rec.skill, _load_registry()) == (
        "par:review critique",
        "critical review of draft sections",
    )
