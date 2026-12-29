"""Caminhos das notas de paper, uma pasta por ``docs/references/papers/<citekey>/``:

- `_meta.md`: gerado por `prumo paper sync` (YAML CSL-JSON + corpo humano)
- `_extract.md`: gerado por `/par:paper extract` (callout estruturado)
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from par.core import pj_layout

_SLUG_MAX_LEN = 30


def note_dir(pj_path: Path, citekey: str) -> Path:
    """Retorna `<pj>/docs/references/papers/<citekey>/`."""
    return pj_layout.paper_dir(pj_path, citekey)


def meta_path(pj_path: Path, citekey: str) -> Path:
    """Retorna `<pj>/docs/references/papers/<citekey>/_meta.md`."""
    return note_dir(pj_path, citekey) / "_meta.md"


def extract_path(pj_path: Path, citekey: str) -> Path:
    """Retorna `<pj>/docs/references/papers/<citekey>/_extract.md`."""
    return note_dir(pj_path, citekey) / "_extract.md"


def iter_note_meta_files(pj_path: Path) -> list[Path]:
    """Os ``<citekey>/_meta.md`` do acervo, em ordem de citekey."""
    notes_dir = pj_layout.papers_dir(pj_path)
    if not notes_dir.exists():
        return []
    return sorted(notes_dir.glob("*/_meta.md"))


def citekey_from_meta_path(meta: Path) -> str:
    """Inverte: dado o path de metadata, devolve o citekey."""
    return meta.parent.name


def slugify(text: str) -> str:
    """kebab-case ASCII, ≤30 chars, sem hífens pendurados.

    Vazio ou só whitespace vira `"untitled"`.
    """
    text = text.strip()
    if not text:
        return "untitled"
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_only = nfkd.encode("ascii", "ignore").decode("ascii")
    lowered = ascii_only.lower()
    kebab = re.sub(r"[^a-z0-9]+", "-", lowered).strip("-")
    if not kebab:
        return "untitled"
    if len(kebab) > _SLUG_MAX_LEN:
        kebab = kebab[:_SLUG_MAX_LEN].rstrip("-")
    return kebab or "untitled"
