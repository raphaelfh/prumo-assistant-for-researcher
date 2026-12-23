"""Cartões de fluxo por tipo de estudo (ADR-0054)."""

from __future__ import annotations

from pathlib import Path
from typing import get_args

import pytest

from par.core.paths import resolve_resource
from par.domains.protocol.question_io import study_card_path
from par.domains.protocol.schemas.v1 import QuestionType

_SKILLS = resolve_resource("skills")
_CARDS = sorted((_SKILLS / "protocol" / "references" / "study-types").glob("*.md"))
_SECTIONS = ("Fluxo", "Protocolo", "Plano de análise", "Manuscrito", "Revisão")


@pytest.mark.parametrize("card", _CARDS, ids=lambda p: p.stem)
def test_cartao_tem_tipo_valido_e_as_secoes_que_os_modos_leem(card: Path) -> None:
    assert card.stem in get_args(QuestionType)
    text = card.read_text(encoding="utf-8")
    assert [s for s in _SECTIONS if f"\n## {s}\n" not in text] == []


def test_question_lista_todos_os_cartoes() -> None:
    mode = (_SKILLS / "protocol" / "modes" / "question.md").read_text(encoding="utf-8")
    assert [c.name for c in _CARDS if f"study-types/{c.name}" not in mode] == []


@pytest.mark.parametrize(
    ("kind", "guideline"),
    [
        ("clinical", "CONSORT 2025"),
        ("observational", "STROBE"),
        ("prediction", "TRIPOD+AI"),
        ("review", "PRISMA 2020"),
    ],
)
def test_cada_tipo_aponta_a_propria_diretriz(kind: str, guideline: str) -> None:
    card = study_card_path(kind)
    assert card is not None and guideline in card.read_text(encoding="utf-8")


def test_tipo_sem_cartao_devolve_none() -> None:
    assert study_card_path("other") is None
