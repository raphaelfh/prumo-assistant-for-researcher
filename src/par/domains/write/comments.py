"""Extrai comentários + revisões (track changes) de ``.docx`` revisado.

Saída: um feedback (ADR-0052) com a tabela ponto a ponto dos comentários e a lista
das alterações sugeridas."""

from __future__ import annotations

import zipfile
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date as _date
from pathlib import Path
from xml.etree import ElementTree as ET

import yaml

from par.core import feedback, pj_layout

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


@dataclass
class Comment:
    id: str
    author: str
    text: str
    anchor_text: str | None
    date: str | None


@dataclass
class Revision:
    kind: str  # "insertion" | "deletion"
    author: str | None
    text: str
    date: str | None


@dataclass
class ExtractResult:
    comments: list[Comment]
    revisions: list[Revision]


def _text_of(element: ET.Element) -> str:
    parts = [t.text or "" for t in element.iter(f"{W_NS}t")]
    return "".join(parts).strip()


def extract_from_docx(path: Path) -> ExtractResult:
    """Lê ``.docx`` e retorna comentários + revisões encontrados."""
    with zipfile.ZipFile(path) as z:
        document_xml = ET.fromstring(z.read("word/document.xml"))
        try:
            comments_xml: ET.Element | None = ET.fromstring(z.read("word/comments.xml"))
        except KeyError:
            comments_xml = None

    anchors = _extract_anchors_simple(document_xml)

    comments: list[Comment] = []
    if comments_xml is not None:
        for c in comments_xml.iter(f"{W_NS}comment"):
            cid = c.get(f"{W_NS}id") or ""
            comments.append(
                Comment(
                    id=cid,
                    author=c.get(f"{W_NS}author") or "(autor desconhecido)",
                    text=_text_of(c),
                    anchor_text=anchors.get(cid),
                    date=c.get(f"{W_NS}date"),
                )
            )

    revisions: list[Revision] = []
    for ins in document_xml.iter(f"{W_NS}ins"):
        revisions.append(
            Revision(
                kind="insertion",
                author=ins.get(f"{W_NS}author"),
                text=_text_of(ins),
                date=ins.get(f"{W_NS}date"),
            )
        )
    for de in document_xml.iter(f"{W_NS}del"):
        revisions.append(
            Revision(
                kind="deletion",
                author=de.get(f"{W_NS}author"),
                text=_text_of(de),
                date=de.get(f"{W_NS}date"),
            )
        )

    return ExtractResult(comments=comments, revisions=revisions)


def _extract_anchors_simple(doc_xml: ET.Element) -> dict[str, str]:
    """Anchors: percorre parágrafos buscando ``commentRangeStart/End`` com mesmo id."""
    anchors: dict[str, str] = {}
    for p in doc_xml.iter(f"{W_NS}p"):
        active_ids: list[str] = []
        for child in p.iter():
            tag = child.tag
            if tag == f"{W_NS}commentRangeStart":
                cid = child.get(f"{W_NS}id")
                if cid:
                    active_ids.append(cid)
            elif tag == f"{W_NS}commentRangeEnd":
                cid = child.get(f"{W_NS}id")
                if cid in active_ids:
                    active_ids.remove(cid)
            elif tag == f"{W_NS}t" and active_ids and child.text:
                for cid in active_ids:
                    anchors.setdefault(cid, "")
                    anchors[cid] += child.text
        full = _text_of(p)
        for cid in {c.get(f"{W_NS}id") for c in p.iter(f"{W_NS}commentRangeStart")}:
            if cid and not anchors.get(cid):
                anchors[cid] = full
    return anchors


def render_feedback(
    *,
    comments: list[Comment],
    revisions: list[Revision],
    document: str,
    source: str,
    targets: Sequence[str],
) -> str:
    """Página ``type: feedback``: tabela ponto a ponto + track changes como checklist.

    O número do revisor em ``R<n>.<m>`` é a ordem de aparição do autor no docx.
    """
    frontmatter = yaml.safe_dump(
        {
            "type": "feedback",
            "source": source,
            "title": f"Revisão recebida ({document})",
            "date": _date.today().isoformat(),
            "document": document,
            "targets": list(targets),
            "status": "open",
        },
        sort_keys=False,
        allow_unicode=True,
    ).strip()
    lines = ["---", frontmatter, "---", "", f"# Revisão recebida ({document})", ""]
    by_author: dict[str, list[Comment]] = {}
    for c in comments:
        by_author.setdefault(c.author, []).append(c)
    lines += ["## Comentários", ""]
    if not by_author:
        lines += ["(nenhum)", ""]
    for n, (author, items) in enumerate(by_author.items(), start=1):
        lines += [f"### R{n} — {author}", "", feedback.POINTS_HEADER]
        for m, c in enumerate(items, start=1):
            anchor = f'(sobre: "{c.anchor_text}") ' if c.anchor_text else ""
            lines.append(feedback.point_row(f"R{n}.{m}", anchor + c.text))
        lines.append("")
    lines += ["## Track changes", ""]
    if not revisions:
        lines.append("(nenhum)")
    for r in revisions:
        label = "Inserção" if r.kind == "insertion" else "Deleção"
        who = f" por {r.author}" if r.author else ""
        lines.append(f'- [ ] **{label}**{who}: "{r.text}"')
    lines.append("")
    return "\n".join(lines)


def default_base(docx_path: Path, cwd: Path, targets: Sequence[Path]) -> Path:
    """Onde o feedback mora: escopo dos alvos, do docx ou o único do projeto; senão ``docs/``."""
    root = find_root(docx_path, cwd)
    if targets:
        return feedback.base_for_targets(root, targets)
    for start in (docx_path, cwd):
        try:
            if pj_layout.find_pj_root(start) == root:
                return pj_layout.find_scope_root(start)
        except pj_layout.PjRootNotFoundError:
            continue
    return root / "docs"


def find_root(docx_path: Path, cwd: Path) -> Path:
    """Projeto do docx; sem projeto ali, o de ``cwd``."""
    for start in (docx_path, cwd):
        try:
            return pj_layout.find_pj_root(start)
        except pj_layout.PjRootNotFoundError:
            continue
    raise pj_layout.PjRootNotFoundError(
        f"Nem {docx_path} nem a pasta atual estão num projeto. Rode de dentro do projeto "
        "ou diga onde gravar: `prumo write extract-comments <docx> --out-dir <pasta>`."
    )


def extract_to_file(
    docx_path: Path,
    out_dir: Path,
    *,
    source: str = "coauthor",
    origin: str | None = None,
    targets: Sequence[str] = (),
) -> Path:
    """Extrai o docx para ``<out_dir>/<AAAA-MM-DD>_<origem>.md``, sem sobrescrever nada.

    ``origin`` omitido é o autor, quando o docx tem um só; senão, o nome do arquivo.
    """
    if not docx_path.is_file():
        raise FileNotFoundError(f"{docx_path} não existe.")
    result = extract_from_docx(docx_path)
    authors = {c.author for c in result.comments}
    authors |= {r.author for r in result.revisions if r.author}
    if origin is None:
        origin = authors.pop() if len(authors) == 1 else docx_path.stem
    text = render_feedback(
        comments=result.comments,
        revisions=result.revisions,
        document=docx_path.name,
        source=source,
        targets=targets,
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    out = feedback.new_feedback_path(out_dir, _date.today().isoformat(), origin)
    out.write_text(text, encoding="utf-8")
    return out
