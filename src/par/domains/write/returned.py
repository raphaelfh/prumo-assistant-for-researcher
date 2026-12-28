"""Docx que voltou do coautor: o que mudou nele e o que ainda falta aplicar na página.

Quem aplica as mudanças é o modelo, no ``.md``, com o "sim" do pesquisador. Aqui fica só o
que precisa ser exato, sempre pelo leitor de docx do pandoc (``docx+citations``, que
devolve cada campo do Zotero como ``[@citekey]``):

- :func:`read`: o texto com inserções, exclusões e comentários marcados, e o que foi
  alterado **sem** controle de alterações;
- :func:`pending`: a página atual contra o docx com tudo aceito. Vazio quer dizer que cada
  mudança entrou e nada mais mudou.

Os dois lados da comparação saem do mesmo export, então numeração de tabela e estilo de
citação não aparecem como diferença.
"""

from __future__ import annotations

import difflib
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from par.domains.write import export
from par.domains.write.errors import WriteError

_CONTEXT_WORDS = 6
_MARK_RE = re.compile(r"\{\.(insertion|deletion|comment-start|paragraph-\w+)\b")
_PIPE = "markdown-simple_tables-multiline_tables-grid_tables"


@dataclass(frozen=True)
class Returned:
    text: str
    insertions: int
    deletions: int
    comments: int
    #: Mudanças feitas sem controle de alterações, uma por item.
    untracked: tuple[str, ...]


def _pandoc(docx: Path, track: str, to: str) -> str:
    proc = subprocess.run(
        [
            export._check_pandoc(),
            "--from=docx+citations",
            f"--to={to}",
            f"--track-changes={track}",
            "--wrap=none",
            str(docx),
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        raise WriteError(
            f"o pandoc não leu {docx.name}: {proc.stderr.strip() or 'sem mensagem'}. "
            "Confirme que é um .docx (não um .doc renomeado) e que o arquivo está completo."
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


def _page_as_docx(page: Path, folder: Path) -> Path:
    return export.export(page, out=folder / "page.docx", on_warning=lambda _msg: None)


def read(docx: Path, page: Path) -> Returned:
    """O docx revisado como Markdown marcado, e o que mudou sem marca."""
    text = _pandoc(docx, "all", "markdown")
    kinds = _MARK_RE.findall(text)
    with tempfile.TemporaryDirectory() as td:
        # `plain`: uma citação apagada perde a citekey, e em Markdown viraria falso positivo.
        original = _pandoc(_page_as_docx(page, Path(td)), "reject", "plain")
    return Returned(
        text=text,
        insertions=sum(k in ("insertion", "paragraph-insertion") for k in kinds),
        deletions=sum(k in ("deletion", "paragraph-deletion") for k in kinds),
        comments=kinds.count("comment-start"),
        untracked=tuple(word_changes(original, _pandoc(docx, "reject", "plain"))),
    )


def pending(docx: Path, page: Path) -> list[str]:
    """O que separa a página do docx com todas as mudanças aceitas (``[-página-] {+docx+}``)."""
    with tempfile.TemporaryDirectory() as td:
        current = _pandoc(_page_as_docx(page, Path(td)), "accept", _PIPE)
    return word_changes(current, _pandoc(docx, "accept", _PIPE))
