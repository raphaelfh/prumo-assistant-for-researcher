"""Tests de ``feedback/`` e ``submissions/`` (ADR-0052). Fixtures sintéticas."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from par.cli import app
from par.core import feedback as fb
from par.domains.wiki.lint import lint
from par.domains.wiki.stats import stats
from par.domains.write.disclosure import collect_records

FM = "---\ntype: feedback\nsource: peer\ntargets: [docs/a.md]\nstatus: {status}\n---\n\n"


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _table(*rows: tuple[str, str]) -> str:
    body = "\n".join(f"| {i} | comentário {i} | r | m | l | {s} |" for i, s in rows)
    return f"{fb.POINTS_HEADER}\n{body}\n"


@pytest.fixture
def pj(tmp_path: Path) -> Path:
    root = tmp_path / "pj_exemplo"
    _write(root / ".claude" / "pj_config.toml", "")
    _write(root / "docs" / "_index.md", "# i")
    _write(root / "docs" / "_log.md", "# l")
    for slug in ("a", "b"):
        (root / "docs" / "studies" / slug / "writing").mkdir(parents=True)
    return root


def test_lugar_sai_dos_alvos(pj: Path) -> None:
    a, b = (pj / "docs" / "studies" / s for s in ("a", "b"))
    assert fb.base_for_targets(pj, [a / "writing" / "x.md", a / "notes" / "y.md"]) == a.resolve()
    assert fb.base_for_targets(pj, [a / "writing" / "x.md", b / "writing" / "x.md"]) == pj / "docs"
    assert fb.base_for_targets(pj, [a / "writing" / "x.md", pj / "src" / "m.py"]) == pj / "docs"
    assert fb.base_for_targets(pj, []) == pj / "docs"


def test_nome_novo_respeita_arquivo_e_pasta_existentes(tmp_path: Path) -> None:
    _write(tmp_path / "2026-01-01_ana.md", "")
    (tmp_path / "2026-01-01_ana-2").mkdir()
    assert fb.new_feedback_path(tmp_path, "2026-01-01", "Ana").name == "2026-01-01_ana-3.md"


def test_tabela_ignora_codigo_e_outras_tabelas() -> None:
    text = (
        "| modelo | auc |\n|---|---|\n| x | 0.8 |\n\n```\n"
        + _table(("R9.9", "open"))
        + "```\n\n"
        + _table(("R1.1", "done"), ("R1.2", "`open`"))
        + "\n"
        + fb.POINTS_HEADER
        + "\n"
        + fb.point_row("R2.1", "a | b\nc")
    )
    points = fb.parse_points(text)
    assert [(p.id, p.is_open) for p in points] == [("R1.1", False), ("R1.2", True), ("R2.1", True)]
    assert points[-1].comment == "a | b c"


def test_open_points_junta_submissao_e_feedback(pj: Path) -> None:
    a = pj / "docs" / "studies" / "a"
    _write(a / "submissions" / "periodico-x" / "r1" / "response.md", _table(("R2.3", "open")))
    _write(
        a / "feedback" / "2026-01-01_x.md", FM.format(status="closed") + _table(("R1.1", "done"))
    )
    _write(pj / "docs" / "feedback" / "2026-01-02_y" / "README.md", FM.format(status="open"))

    res = CliRunner().invoke(app, ["write", "open-points", str(a), "--json"])

    assert res.exit_code == 0, res.output
    out = json.loads(res.output)
    assert out["open"] == 1
    assert [(i["path"], [p["id"] for p in i["points"]]) for i in out["items"]] == [
        ("docs/feedback/2026-01-02_y/README.md", []),
        ("docs/studies/a/submissions/periodico-x/r1/response.md", ["R2.3"]),
    ]
    texto = CliRunner().invoke(app, ["write", "open-points", str(pj)]).output
    assert "R2.3  comentário R2.3" in texto


def _codes(pj: Path) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for i in lint(pj)["issues"]:
        out.setdefault(i["code"], []).append(f"{i['page']}: {i['message']}")
    return out


def test_lint_cobra_o_formato(pj: Path) -> None:
    a = pj / "docs" / "studies" / "a"
    _write(a / "feedback" / "1.md", "sem frontmatter")
    _write(a / "feedback" / "2.md", "---\ntype: feedback\nsource: ai\nstatus: x\n---\n")
    _write(
        a / "feedback" / "3.md",
        FM.format(status="closed") + _table(("R1.1", "open"), ("R1.1", "feito")),
    )
    (a / "submissions" / "x").mkdir(parents=True)
    _write(pj / "docs" / "submissions" / "y" / "README.md", "---\ntype: submission\n---\n")

    codes = _codes(pj)

    assert len(codes["no_frontmatter"]) == 1
    dois, tres, y, x = (
        next(m for m in codes["feedback_format"] if k in m)
        for k in ("feedback/2.md", "feedback/3.md", "submissions/y", "submissions/x")
    )
    assert all(t in dois for t in ("`status`", "`targets`", "`_meta`", "`human_reviewed`"))
    assert "2 ponto(s) em aberto" in tres and "ID repetido: R1.1" in tres and "status fora" in tres
    assert "`status`" in y and "sem `README.md`" in x


def test_lint_isenta_retorno_e_ignora_a_copia_enviada(pj: Path) -> None:
    a = pj / "docs" / "studies" / "a"
    meta = "---\ntype: draft\n_meta: {skill: write/section}\n---\n"
    _write(a / "writing" / "draft.md", meta + "[[draft]] [r](README.md)")
    _write(a / "README.md", "[d](writing/draft.md)")
    sub = a / "submissions" / "periodico-x"
    _write(sub / "README.md", "---\ntype: submission\nstatus: submitted\n---\n")
    _write(sub / "r0" / "sent" / "writing" / "draft.md", meta + "[@nada2020]")
    _write(
        a / "feedback" / "2026-01-01_x.md",
        FM.format(status="open") + "[[termo]] [[termo]] [[termo]] 10/20 (90%)",
    )

    assert _codes(pj) == {}
    assert len(collect_records(pj)) == 1
    by_scope = stats(pj)["by_scope"]
    assert by_scope["a"]["submissions"]["pages"] == 1 and by_scope["a"]["feedback"]["pages"] == 1
    assert "feedback" not in by_scope["b"]


def test_doctor_avisa_do_lugar_antigo_sem_virar_issue(pj: Path) -> None:
    assert fb.legacy_feedback_warnings(pj) == []
    _write(pj / "docs" / "comments" / "meu.md", "nota minha")
    assert fb.legacy_feedback_warnings(pj) == []
    _write(pj / "docs" / "comments" / "2026-01-01_r.md", "---\ntype: review-checklist\n---\n")
    _write(pj / "docs" / "studies" / "a" / "notes" / "_peer_review_d_2026-01-01.md", "x")
    (aviso,) = fb.legacy_feedback_warnings(pj)
    assert "1 checklist(s)" in aviso and "1 crítica(s) em docs/studies/a/notes/" in aviso
    out = json.loads(CliRunner().invoke(app, ["doctor", str(pj), "--json"]).output.splitlines()[0])
    assert aviso in out["warnings"]
    assert not any("feedback_antigo" in i for i in out["issues"])


def test_frontmatter_ensinado_na_critica_passa_no_lint(pj: Path) -> None:
    skill = Path(__file__).parents[3] / "skills" / "review" / "modes" / "critique.md"
    block = skill.read_text(encoding="utf-8").split("```yaml\n")[-1].split("```")[0]
    _write(
        pj / "docs" / "feedback" / "2026-01-01_ia.md",
        f"---\n{block}---\n" + _table(("R1.1", "open")),
    )
    assert _codes(pj) == {}
