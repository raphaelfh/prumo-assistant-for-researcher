"""Retorno sobre um texto: ``feedback/`` e ``submissions/`` (ADR-0052).

- ``feedback/<AAAA-MM-DD>_<origem>.md``: opinião de coautor, orientador, colega ou IA.
  Com anexo, vira pasta de mesmo nome com ``README.md``.
- ``submissions/<destino>/``: pacote formal que um órgão externo decide, em rodadas
  (``r0/sent/``, ``r1/{decision.*,response.md,sent/}``).

As duas moram no escopo ou, quando o alvo é de mais de um escopo ou está fora de
``docs/studies/``, em ``docs/``. Quem grava, o lint e o ``open-points`` leem o formato daqui.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from par.core import pj_layout
from par.core.citations import body_lines
from par.core.markdown import split_frontmatter
from par.core.note_paths import slugify

FEEDBACK_SOURCES = ("coauthor", "advisor", "peer", "ai")
FEEDBACK_STATUS = ("open", "closed")
SUBMISSION_STATUS = ("draft", "submitted", "revision", "accepted", "rejected", "withdrawn")
POINT_STATUS = ("open", "done", "declined")

POINTS_HEADER = (
    "| ID | Comentário | Resposta | Mudança | Local | Status |\n|---|---|---|---|---|---|"
)

_CELL_SEP_RE = re.compile(r"(?<!\\)\|")


@dataclass(frozen=True)
class Point:
    """Uma linha da tabela ponto a ponto."""

    id: str
    comment: str
    status: str

    @property
    def is_open(self) -> bool:
        """Status desconhecido conta como aberto: na dúvida, o ponto aparece."""
        return self.status not in ("done", "declined")


@dataclass(frozen=True)
class OpenItem:
    """Um arquivo com ponto em aberto, ou um feedback aberto sem tabela."""

    path: str
    kind: str  # "feedback" | "submission"
    origin: str
    points: tuple[Point, ...]


def base_for_targets(pj_root: Path, targets: Sequence[Path]) -> Path:
    """O escopo, se todos os alvos são dele; senão ``docs/``."""
    studies = (pj_root / pj_layout.STUDIES_RELPATH).resolve()
    scopes: set[Path | None] = set()
    for target in targets:
        resolved = target.resolve()
        parts = resolved.relative_to(studies).parts if resolved.is_relative_to(studies) else ()
        scope = studies / parts[0] if parts else None
        scopes.add(scope if scope is not None and scope.is_dir() else None)
    only = scopes.pop() if len(scopes) == 1 else None
    return only or pj_root / "docs"


def new_feedback_path(folder: Path, date: str, origin: str) -> Path:
    """``<folder>/<date>_<origin>.md``, com sufixo ``-2``, ``-3``… se já houver um."""
    stem = f"{date}_{slugify(origin)}"
    n = 1
    while True:
        name = stem if n == 1 else f"{stem}-{n}"
        if not (folder / f"{name}.md").exists() and not (folder / name).exists():
            return folder / f"{name}.md"
        n += 1


def point_row(point_id: str, comment: str) -> str:
    """Linha de um ponto ainda sem resposta."""
    text = " ".join(comment.split()).replace("|", "\\|")
    return f"| {point_id} | {text} |  |  |  | open |"


def _cells(line: str) -> list[str]:
    inner = line.strip().removeprefix("|")
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [c.strip().replace("\\|", "|") for c in _CELL_SEP_RE.split(inner)]


def parse_points(text: str) -> list[Point]:
    """Pontos de toda tabela que tenha as colunas ``ID`` e ``Status``."""
    points: list[Point] = []
    columns: list[str] | None = None
    for line in body_lines(text):
        if not line.lstrip().startswith("|"):
            columns = None
            continue
        cells = _cells(line)
        if columns is None:
            columns = [c.lower() for c in cells]
            continue
        if "id" not in columns or "status" not in columns:
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        row = dict(zip(columns, cells, strict=False))
        point_id = row["id"].strip("`* ")
        status = row.get("status", "").strip("`* ").lower()
        comment = row.get("comentário") or row.get("comment") or ""
        if point_id or comment:
            points.append(Point(point_id, comment, status))
    return points


def is_response_page(base: Path, page: Path) -> bool:
    """``page`` está em ``feedback/`` ou ``submissions/`` de ``base``?"""
    return page.relative_to(base).parts[0] in pj_layout.RESPONSE_DIRS


def is_sent_copy(base: Path, page: Path) -> bool:
    """Cópia congelada do pacote enviado (``submissions/<destino>/<rodada>/sent/``)."""
    parts = page.relative_to(base).parts
    return len(parts) > 4 and parts[0] == "submissions" and parts[3] == "sent"


def response_bases(pj_root: Path) -> list[Path]:
    """Onde ``feedback/`` e ``submissions/`` podem existir: ``docs/`` e cada escopo."""
    return [pj_root / "docs", *pj_layout.iter_scopes(pj_root)]


def feedback_pages(base: Path) -> list[Path]:
    """Página de cada feedback de ``base``: o ``.md`` ou o ``README.md`` da pasta."""
    folder = pj_layout.feedback_dir(base)
    return sorted([*folder.glob("*.md"), *folder.glob("*/README.md")])


def submission_dirs(base: Path) -> list[Path]:
    folder = pj_layout.submissions_dir(base)
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.iterdir() if p.is_dir() and not p.name.startswith("."))


def _frontmatter(text: str) -> dict[str, Any] | None:
    try:
        fm, _ = split_frontmatter(text)
    except yaml.YAMLError:
        return None
    return fm if isinstance(fm, dict) and fm else None


def open_items(pj_root: Path) -> list[OpenItem]:
    """O que ainda pede resposta no projeto, submissões e feedback."""
    items: list[OpenItem] = []
    for base in response_bases(pj_root):
        for dest in submission_dirs(base):
            for response in sorted(dest.glob("*/response.md")):
                points = _open_points(response.read_text(encoding="utf-8"))
                if points:
                    rel = response.relative_to(pj_root).as_posix()
                    items.append(OpenItem(rel, "submission", dest.name, points))
        for page in feedback_pages(base):
            text = page.read_text(encoding="utf-8")
            fm = _frontmatter(text) or {}
            points = _open_points(text)
            # Sem tabela, o status da página é o que há; com tudo respondido, falta fechar.
            if points or fm.get("status") == "open":
                rel = page.relative_to(pj_root).as_posix()
                items.append(OpenItem(rel, "feedback", str(fm.get("source") or "?"), points))
    return items


def _open_points(text: str) -> tuple[Point, ...]:
    return tuple(p for p in parse_points(text) if p.is_open)


def format_problems(base: Path) -> Iterator[tuple[Path, str, str]]:
    """``(página, código, mensagem)`` do que foge do formato em ``base``."""
    for page in feedback_pages(base):
        text = page.read_text(encoding="utf-8")
        fm = _frontmatter(text)
        if fm is None:
            yield page, "no_frontmatter", "sem frontmatter válido"
            continue
        if problems := [*_feedback_problems(fm, text), *_point_problems(text)]:
            yield page, "feedback_format", "; ".join(problems)
    for dest in submission_dirs(base):
        readme = dest / "README.md"
        if not readme.is_file():
            yield readme, "feedback_format", "submissão sem `README.md`"
        else:
            fm = _frontmatter(readme.read_text(encoding="utf-8"))
            if fm is None:
                yield readme, "no_frontmatter", "sem frontmatter válido"
            elif problems := _submission_problems(fm):
                yield readme, "feedback_format", "; ".join(problems)
        for response in sorted(dest.glob("*/response.md")):
            if problems := _point_problems(response.read_text(encoding="utf-8")):
                yield response, "feedback_format", "; ".join(problems)


def _one_of(fm: dict[str, Any], field: str, allowed: Sequence[str]) -> list[str]:
    if fm.get(field) in allowed:
        return []
    return [f"`{field}` deve ser {' | '.join(allowed)}"]


def _feedback_problems(fm: dict[str, Any], text: str) -> list[str]:
    problems = [
        *_one_of(fm, "type", ("feedback",)),
        *_one_of(fm, "source", FEEDBACK_SOURCES),
        *_one_of(fm, "status", FEEDBACK_STATUS),
    ]
    targets = fm.get("targets")
    if not isinstance(targets, list) or not targets:
        problems.append("`targets` deve listar os arquivos comentados")
    if fm.get("source") == "ai":
        if not isinstance(fm.get("_meta"), dict):
            problems.append("feedback de IA sem `_meta`")
        if not isinstance(fm.get("human_reviewed"), bool):
            problems.append("feedback de IA sem `human_reviewed`")
    if fm.get("status") == "closed" and (n := len(_open_points(text))):
        problems.append(f"`status: closed` com {n} ponto(s) em aberto")
    return problems


def _submission_problems(fm: dict[str, Any]) -> list[str]:
    return [
        *_one_of(fm, "type", ("submission",)),
        *_one_of(fm, "status", SUBMISSION_STATUS),
    ]


def _point_problems(text: str) -> list[str]:
    points = parse_points(text)
    problems: list[str] = []
    if any(not p.id for p in points):
        problems.append("ponto sem ID")
    ids = [p.id for p in points if p.id]
    if repeated := sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"ID repetido: {', '.join(repeated)}")
    if invalid := [p.id or "?" for p in points if p.status not in POINT_STATUS]:
        problems.append(f"status fora de {' | '.join(POINT_STATUS)}: {', '.join(invalid)}")
    return problems


def legacy_feedback_warnings(pj_root: Path) -> list[str]:
    """Aviso ``[feedback_antigo]``: saídas do PAR nos lugares anteriores à ADR-0052."""
    found: list[str] = []
    old = [
        p
        for p in sorted((pj_root / "docs" / "comments").glob("*.md"))
        if (_frontmatter(p.read_text(encoding="utf-8")) or {}).get("type") == "review-checklist"
    ]
    if old:
        found.append(f"{len(old)} checklist(s) em docs/comments/")
    for scope in pj_layout.iter_scopes(pj_root):
        if n := len(list(pj_layout.notes_dir(scope).glob("_peer_review_*.md"))):
            found.append(f"{n} crítica(s) em {scope.relative_to(pj_root).as_posix()}/notes/")
    if not found:
        return []
    return [
        f"[feedback_antigo] {'; '.join(found)}. Continuam legíveis, e o lugar novo é "
        "`feedback/` do escopo (ADR-0052). Se quiser mover, peça ao agente: `leve o feedback "
        "antigo deste projeto para feedback/`."
    ]
