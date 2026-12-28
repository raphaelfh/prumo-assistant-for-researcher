"""Autoridade única de caminho do layout de um ``pj_*``.

Dois conceitos:

- **projeto** (:func:`find_pj_root`) — marcado por ``.claude/pj_config.toml``.
  Guarda a bibliografia (``docs/references/``), ``build/exports/`` e ``reviews/``.
- **escopo** (:func:`find_scope_root`) — uma unidade de escrita, resolvida por
  POSIÇÃO: todo filho direto de ``docs/studies/`` é um escopo. Não há arquivo
  sentinela — nada a criar, nada a perder num ``git mv``.

A bibliografia é do PROJETO (uma só, um ``.bib``, um autoexport); ``notes/``,
``writing/`` e ``decisions/`` são do ESCOPO. Ver ADR-0022 e ADR-0024.
"""

from __future__ import annotations

import keyword
import re
from pathlib import Path

from par import PrumoError

PJ_CONFIG_RELPATH = Path(".claude") / "pj_config.toml"
REFERENCES_RELPATH = Path("docs") / "references"
STUDIES_RELPATH = Path("docs") / "studies"
NOTEBOOKS_RELPATH = Path("notebooks")

#: Prefixo numérico de ordenação do slug (``01_estudo``, ``02-coorte``).
_ORDER_PREFIX_RE = re.compile(r"^\d+[_-]?")
_IDENTIFIER_RE = re.compile(r"^[a-z_][a-z0-9_]*$")

SCOPE_DIRS = ("notes", "writing", "decisions")

#: Retorno sobre o texto (ADR-0052). Fora de ``SCOPE_DIRS`` de propósito: nascem sob
#: demanda, no escopo ou em ``docs/``, e não são página de conhecimento.
RESPONSE_DIRS = ("feedback", "submissions")


class PjRootNotFoundError(PrumoError):
    """Nem o projeto nem o escopo foram localizados a partir do caminho dado."""


def _as_dir(path: Path) -> Path:
    """Normaliza para diretório: arquivo devolve o pai."""
    resolved = path.resolve()
    return resolved.parent if resolved.is_file() else resolved


def find_pj_root(start: Path) -> Path:
    """Sobe de ``start`` até o diretório com ``.claude/pj_config.toml``."""
    cur = _as_dir(start)
    for candidate in (cur, *cur.parents):
        if (candidate / PJ_CONFIG_RELPATH).is_file():
            return candidate
    raise PjRootNotFoundError(
        f"Raiz de projeto não encontrada a partir de {start} "
        f"(esperado {PJ_CONFIG_RELPATH.as_posix()}). Rode `prumo init`, execute o "
        "comando de dentro do projeto, ou aponte a raiz pelo argumento que ele aceita."
    )


def find_scope_root(start: Path) -> Path:
    """Resolve o escopo de ``start``, em duas etapas com precedência.

    1. **POSIÇÃO** — se ``start`` está sob ``docs/studies/<slug>/``, o escopo é
       esse filho direto. Caminho explícito sempre ganha.
    2. **ESCOPO ÚNICO** — fora de ``docs/studies/`` (a raiz do ``pj_*``, que é
       o cwd do agente, é o caso comum), um escopo só resolve sozinho.

    Zero ou vários escopos exigem decisão explícita — mesma política de
    ``cli._resolve_module_scope``, com os slugs disponíveis na mensagem.
    """
    pj_root = find_pj_root(start)
    studies = (pj_root / STUDIES_RELPATH).resolve()
    cur = _as_dir(start)
    for candidate in (cur, *cur.parents):
        if candidate.parent == studies:
            return candidate

    scopes = iter_scopes(pj_root)
    if len(scopes) == 1:
        return scopes[0]
    if not scopes:
        raise PjRootNotFoundError(
            f"Nenhum escopo de escrita em {pj_root}. Todo texto vive em "
            "`docs/studies/<slug>/` — crie o primeiro com `prumo add study <slug>`."
        )
    slugs = ", ".join(s.name for s in scopes)
    raise PjRootNotFoundError(
        f"{start} não está dentro de um escopo e {pj_root} tem mais de um ({slugs}). "
        "Diga qual usar apontando o caminho do escopo, ex.: `docs/studies/"
        f"{scopes[0].name}`."
    )


def iter_scopes(pj_root: Path) -> list[Path]:
    """Lista os escopos do projeto, em ordem alfabética.

    Pastas ocultas não são escopo: o Claude Code cria ``.claude/`` em qualquer pasta
    onde uma sessão foi aberta, e o Finder/Zettlr deixam as suas.
    """
    studies = pj_root / STUDIES_RELPATH
    if not studies.is_dir():
        return []
    return sorted(p for p in studies.iterdir() if p.is_dir() and not p.name.startswith("."))


def code_scope_name(slug: str) -> str:
    """Nome de código do escopo ``slug``: pasta em ``notebooks/`` e subpacote em ``src/<pkg>/``.

    É o slug de ``docs/studies/`` sem o prefixo numérico de ordenação, com ``-`` virando
    ``_``, para valer como identificador Python (``01_estudo`` → ``estudo``,
    ``mortalidade-uti`` → ``mortalidade_uti``). Ver ADR-0047.
    """
    name = _ORDER_PREFIX_RE.sub("", slug).replace("-", "_").lower()
    if not _IDENTIFIER_RE.match(name) or keyword.iskeyword(name):
        raise PrumoError(
            f"O escopo '{slug}' não dá um nome de código válido ('{name or '(vazio)'}'): "
            "o nome sem o prefixo numérico precisa ser letras, números e `_`, começando por "
            "letra. Crie um escopo com nome de código, ex.: `prumo add study 01_estudo`."
        )
    return name


def notebooks_dir(pj_root: Path, slug: str) -> Path:
    """``<pj>/notebooks/<nome de código do escopo>/``."""
    return pj_root / NOTEBOOKS_RELPATH / code_scope_name(slug)


def references_dir(pj_root: Path) -> Path:
    """``<pj>/docs/references/`` — a bibliografia é do PROJETO."""
    return pj_root / REFERENCES_RELPATH


def bib_path(pj_root: Path) -> Path:
    """``<pj>/docs/references/_references.bib``."""
    return references_dir(pj_root) / "_references.bib"


def papers_dir(pj_root: Path) -> Path:
    """``<pj>/docs/references/papers/`` — uma pasta por paper (ADR-0008)."""
    return references_dir(pj_root) / "papers"


def paper_dir(pj_root: Path, citekey: str) -> Path:
    """``<pj>/docs/references/papers/<citekey>/``."""
    return papers_dir(pj_root) / citekey


def pdfs_dir(pj_root: Path) -> Path:
    """``<pj>/docs/references/pdfs/`` — symlinks pro storage do gerenciador."""
    return references_dir(pj_root) / "pdfs"


def note_template_path(pj_root: Path) -> Path:
    """``<pj>/docs/references/_note_template.md`` — modelo de nota de leitura."""
    return references_dir(pj_root) / "_note_template.md"


def notes_dir(scope: Path) -> Path:
    """``<escopo>/notes/`` — prosa humana, inclusive findings (``type: finding``)."""
    return scope / "notes"


def writing_dir(scope: Path) -> Path:
    """``<escopo>/writing/`` — o produto, com ``figures/`` e ``tables/`` ao lado."""
    return scope / "writing"


def decisions_dir(scope: Path) -> Path:
    """``<escopo>/decisions/`` — append-only."""
    return scope / "decisions"


def feedback_dir(base: Path) -> Path:
    """``<base>/feedback/``; ``base`` é um escopo ou ``docs/`` (ADR-0052)."""
    return base / "feedback"


def submissions_dir(base: Path) -> Path:
    """``<base>/submissions/``; ``base`` é um escopo ou ``docs/`` (ADR-0052)."""
    return base / "submissions"
