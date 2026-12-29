"""Docx que voltou do coautor: o que mudou nele e o que ainda falta aplicar na página.

Quem aplica as mudanças é o modelo, no ``.md``, com o "sim" do pesquisador. Aqui fica só o
que precisa ser exato, sempre pelo leitor de docx do pandoc (``docx+citations``, que
devolve cada campo do Zotero como ``[@citekey]``):

- :func:`read`: o texto com inserções, exclusões e comentários marcados, e o que foi
  alterado **sem** controle de alterações;
- :func:`import_docx`: a página nova de um manuscrito que só existia em Word;
- :func:`pending`: a página atual contra o docx com tudo aceito. Vazio quer dizer que cada
  mudança entrou e nada mais mudou.

Os dois lados da comparação saem do mesmo export, então numeração de tabela e estilo de
citação não aparecem como diferença.
"""

from __future__ import annotations

import difflib
import json
import re
import subprocess
import tempfile
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from par.core import pj_layout
from par.core.bib import extract_field, parse_bib
from par.core.citations import scan_marked_citekeys
from par.domains.write import export
from par.domains.write.errors import WriteError

_CONTEXT_WORDS = 6
_CSL_MARKER = "CSL_CITATION"
_MARK_RE = re.compile(r"\{\.(insertion|deletion|comment-start|paragraph-\w+)\b")
#: ``[@citekey]`` digitado no Word, que o pandoc devolve escapado.
_LITERAL_CITE_RE = re.compile(r"\\\[(-?\\?@[^\[\]]+?)\\\]")
_PIPE = "markdown-simple_tables-multiline_tables-grid_tables"


@dataclass(frozen=True)
class Imported:
    page: Path
    #: Referências do ``.bib`` citadas na página como ``[@citekey]``.
    citations: int
    #: Títulos citados pelo Zotero que não estão no ``.bib`` do projeto.
    unmatched: tuple[str, ...]
    #: Marcas de revisão aceitas e comentários que ficaram só no docx.
    tracked: int
    comments: int


@dataclass(frozen=True)
class Returned:
    text: str
    insertions: int
    deletions: int
    comments: int
    #: Mudanças feitas sem controle de alterações, uma por item.
    untracked: tuple[str, ...]


def _citation_items(docx: Path) -> Iterator[dict[str, Any]]:
    """Itens de cada campo do Zotero, no texto e nas notas.

    O Word parte o código do campo em vários ``w:instrText``, e o de um campo apagado vira
    ``w:delInstrText``: por isso se junta tudo entre ``begin`` e ``separate``/``end``.
    """
    with zipfile.ZipFile(docx) as z:
        parts = [n for n in z.namelist() if re.fullmatch(r"word/(document|\w+notes)\.xml", n)]
        roots = [ET.fromstring(z.read(n)) for n in parts]
    for root in roots:
        code: list[str] = []
        for el in root.iter():
            tag = el.tag.rsplit("}", 1)[-1]
            if tag in ("instrText", "delInstrText"):
                code.append(el.text or "")
            elif tag == "fldChar":
                _, marker, payload = "".join(code).partition(_CSL_MARKER)
                code = []
                if marker:
                    try:
                        # `raw_decode`: o Zotero pode deixar texto depois do JSON.
                        data, _end = json.JSONDecoder().raw_decode(payload.strip())
                    except json.JSONDecodeError:
                        continue  # sem citekey; a citação ainda aparece como texto
                    yield from data.get("citationItems") or []


def _title(text: str) -> str:
    return "".join(c for c in text.casefold() if c.isalnum())


def citekeys_by_field_id(docx: Path, bib_text: str) -> dict[str, str]:
    """``{id no campo do Zotero: citekey}``.

    O export grava a citekey no id. Um Refresh a troca pelo número do item: aí vale a
    ``citation-key`` que o Zotero embute ou, sem ela, o título igual ao de uma entrada só.
    """
    entries = parse_bib(bib_text)
    known = {e.citekey for e in entries}
    titles: dict[str, list[str]] = {}
    for e in entries:
        titles.setdefault(_title(extract_field(e.body, "title") or ""), []).append(e.citekey)
    keys: dict[str, str] = {}
    for item in _citation_items(docx):
        field_id = str(item.get("id", ""))
        data = item.get("itemData") or {}
        same_title = titles.get(_title(str(data.get("title", ""))), [])
        candidates = [field_id, str(data.get("citation-key", ""))]
        if len(same_title) == 1:
            candidates += same_title
        key = next((c for c in candidates if c in known), None)
        if key:
            keys[field_id] = key
    return keys


def _pandoc(
    docx: Path, track: str, to: str, bib: Path, *extra: str, cwd: Path | None = None
) -> str:
    """Lê o docx; ``returned.lua`` devolve a citekey e mostra a citação que foi mexida."""
    broken = export._validate_docx_structure(docx)
    if broken:
        raise WriteError(
            f"{docx.name} não é um .docx válido: {'; '.join(broken)}. "
            "Peça o arquivo de novo ao coautor (não um .doc renomeado)."
        )
    with tempfile.TemporaryDirectory() as td:
        keys = Path(td) / "keys.json"
        keys.write_text(
            json.dumps(citekeys_by_field_id(docx, _bib_text(bib))),
            encoding="utf-8",
        )
        lua = resources.files("par._filters").joinpath("returned.lua")
        proc = subprocess.run(
            [
                export._check_pandoc(),
                "--from=docx+citations",
                f"--to={to}",
                f"--track-changes={track}",
                "--wrap=none",
                f"--metadata=returned_keys:{keys}",
                f"--lua-filter={lua}",
                *extra,
                str(docx),
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            cwd=cwd,
        )
    if proc.returncode != 0:
        raise WriteError(
            f"o pandoc não leu {docx.name}: {proc.stderr.strip() or 'sem mensagem'}. "
            "Peça o arquivo de novo ao coautor."
        )
    return proc.stdout


def _words(text: str) -> list[str]:
    # Régua de tabela varia com a largura; espaço antes de ponto sobra de citação apagada.
    return re.sub(r"\s+(?=[.,;:])", "", re.sub(r"-{3,}", "---", text)).split()


def word_changes(before: str, after: str) -> list[str]:
    """Cada diferença entre os textos, com contexto: ``… era [-12-] {+6+} meses …``."""
    a, b = _words(before), _words(after)
    out: list[str] = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        parts = [*a[max(0, i1 - _CONTEXT_WORDS) : i1]]
        if i2 > i1:
            parts.append(f"[-{' '.join(a[i1:i2])}-]")
        if j2 > j1:
            parts.append(f"{{+{' '.join(b[j1:j2])}+}}")
        out.append(" ".join([*parts, *a[i2 : i2 + _CONTEXT_WORDS]]))
    return out


def _bib(page: Path) -> Path:
    return pj_layout.bib_path(export.detect_project_root(page))


def _bib_text(bib: Path) -> str:
    return bib.read_text(encoding="utf-8") if bib.is_file() else ""


def _page_as_docx(page: Path, folder: Path) -> Path:
    return export.export(page, out=folder / "page.docx", on_warning=lambda _msg: None)


def read(docx: Path, page: Path) -> Returned:
    """O docx revisado como Markdown marcado, e o que mudou sem marca."""
    bib = _bib(page)
    text = _pandoc(docx, "all", "markdown", bib)
    kinds = _MARK_RE.findall(text)
    with tempfile.TemporaryDirectory() as td:
        # `plain`: uma citação apagada perde a citekey, e em Markdown viraria falso positivo.
        original = _pandoc(_page_as_docx(page, Path(td)), "reject", "plain", bib)
    return Returned(
        text=text,
        insertions=sum(k in ("insertion", "paragraph-insertion") for k in kinds),
        deletions=sum(k in ("deletion", "paragraph-deletion") for k in kinds),
        comments=kinds.count("comment-start"),
        untracked=tuple(word_changes(original, _pandoc(docx, "reject", "plain", bib))),
    )


def pending(docx: Path, page: Path) -> list[str]:
    """O que separa a página do docx com todas as mudanças aceitas (``[-página-] {+docx+}``)."""
    bib = _bib(page)
    with tempfile.TemporaryDirectory() as td:
        current = _pandoc(_page_as_docx(page, Path(td)), "accept", _PIPE, bib)
    return word_changes(current, _pandoc(docx, "accept", _PIPE, bib))


def import_docx(docx: Path, page: Path) -> Imported:
    """Grava ``page`` a partir de ``docx``, com tudo aceito; nunca sobrescreve.

    As imagens vão para ``figures/<página>/media/``, ao lado da página. Citação que não é campo
    do Zotero continua texto: quem a troca por ``[@citekey]`` é o modelo, pela lista de referências.
    """
    if page.exists():
        raise WriteError(f"{page} já existe. Escolha outro nome em --to: importar não sobrescreve.")
    bib = _bib(page)
    kinds = _MARK_RE.findall(_pandoc(docx, "all", "markdown", bib))
    page.parent.mkdir(parents=True, exist_ok=True)
    media = f"--extract-media=figures/{page.stem}"
    text = _pandoc(docx, "accept", "markdown", bib, media, cwd=page.parent)
    text = _LITERAL_CITE_RE.sub(lambda m: "[" + re.sub(r"\\(.)", r"\1", m[1]) + "]", text)
    keys = citekeys_by_field_id(docx, _bib_text(bib))
    cited = {str(i.get("id", "")): i.get("itemData") or {} for i in _citation_items(docx)}
    page.write_text(text, encoding="utf-8")
    return Imported(
        page=page,
        citations=len(
            {e.citekey for e in parse_bib(_bib_text(bib))} & set(scan_marked_citekeys(text))
        ),
        unmatched=tuple(str(d.get("title", k)) for k, d in cited.items() if k not in keys),
        tracked=sum(k != "comment-start" for k in kinds),
        comments=kinds.count("comment-start"),
    )
