"""Templates de escrita prontos pro Zettlr (frontmatter bibliography + refs div)."""

from __future__ import annotations

from par.core.paths import resolve_resource

# kind → template do modo que declara ``prumo.write_kind``.
TEMPLATES = {
    "paper": "write/templates/paper.md",
    "projeto-cep": "protocol/templates/projeto-cep.md",
    "statistics": "protocol/templates/statistics.md",
    "scientific": "write/templates/scientific.md",
}


def test_all_write_templates_declare_bibliography() -> None:
    skills = resolve_resource("skills")
    for kind, rel in TEMPLATES.items():
        text = (skills / rel).read_text(encoding="utf-8")
        assert "bibliography: ../../../references/_references.bib" in text, kind


def test_manuscript_templates_have_refs_placeholder() -> None:
    skills = resolve_resource("skills")
    for kind in ("paper", "projeto-cep"):
        text = (skills / TEMPLATES[kind]).read_text(encoding="utf-8")
        assert "::: {#refs}" in text, kind
