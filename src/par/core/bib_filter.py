"""Filtro ``clean`` do git que tira o campo ``file`` do ``.bib`` versionado (ADR-0049).

O Better BibTeX grava em ``file`` o caminho absoluto de cada anexo
(``/Users/<nome>/Zotero/storage/...``). O arquivo em disco precisa dele: é por
esse campo que ``prumo paper pdfs`` acha os PDFs com o Zotero fechado. O
histórico não: o caminho expõe o usuário da máquina e não vale em outra.

O filtro resolve os dois lados: o ``.bib`` em disco fica como o BBT escreveu e
só o conteúdo que vai para o commit perde a linha. São duas peças, e as duas
precisam existir: a linha do ``.gitattributes`` (versionada) e a config
``filter.<nome>.clean`` (local de cada clone, o git não a versiona).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from par.core import pj_layout

FILTER_NAME = "prumo-bib"
ATTRIBUTES_LINE = f"*.bib filter={FILTER_NAME}"
_CONFIG_KEY = f"filter.{FILTER_NAME}.clean"

#: Regex POSIX estendida da linha do campo ``file`` (o BBT escreve um campo por linha).
_FILE_LINE = r"^[[:space:]]*file[[:space:]]*=[[:space:]]*\{.*\},?[[:space:]]*$"

#: Comando do filtro. ``sed`` e não ``prumo``: o git roda o filtro pelo ``sh`` em
#: qualquer cliente (terminal, IDE, GUI), onde o ``prumo`` pode não estar no PATH,
#: e filtro que falha deixa o conteúdo passar sem limpeza.
CLEAN_COMMAND = f"sed -E '/{_FILE_LINE}/d'"

_FILE_LINE_PY = re.compile(r"^\s*file\s*=\s*\{.*\},?\s*$")


def _git(root: Path, *args: str, ok_codes: tuple[int, ...] = (0,)) -> str | None:
    """Roda ``git`` em ``root``; stdout, ou ``None`` se falhou ou não há git.

    Seam dos testes: nenhum teste unitário chama o binário de verdade.
    """
    try:
        proc = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False)
    except OSError:
        return None
    return proc.stdout.strip() if proc.returncode in ok_codes else None


def strip_file_fields(text: str) -> str:
    """O que o filtro faz, em Python: remove as linhas do campo ``file``."""
    return "".join(line for line in text.splitlines(keepends=True) if not _FILE_LINE_PY.match(line))


def _has_file_field(text: str) -> bool:
    return any(_FILE_LINE_PY.match(line) for line in text.splitlines())


def _attributes_declared(root: Path) -> bool:
    path = root / ".gitattributes"
    if not path.is_file():
        return False
    return ATTRIBUTES_LINE in (
        line.strip() for line in path.read_text(encoding="utf-8").splitlines()
    )


def install_bib_filter(root: Path, *, write: bool = True) -> list[str]:
    """Garante as duas peças do filtro; devolve o que mudou (ou mudaria).

    ``"gitattributes"``: a linha foi acrescentada ao ``.gitattributes`` (o resto
    do arquivo é do pesquisador e fica como está). ``"config"``: a config local
    do clone foi gravada; fora de git ela é pulada, e o ``prumo update`` a grava
    quando o repositório existir.
    """
    feito: list[str] = []
    if not _attributes_declared(root):
        feito.append("gitattributes")
        if write:
            path = root / ".gitattributes"
            atual = path.read_text(encoding="utf-8") if path.is_file() else ""
            if atual and not atual.endswith("\n"):
                atual += "\n"
            path.write_text(
                atual
                + "# Tira do commit o caminho de anexo que o Better BibTeX grava no .bib (prumo).\n"
                + ATTRIBUTES_LINE
                + "\n",
                encoding="utf-8",
            )
    if _git(root, "rev-parse", "--git-dir") is None:
        return feito
    if _git(root, "config", "--local", "--get", _CONFIG_KEY, ok_codes=(0, 1)) != CLEAN_COMMAND:
        feito.append("config")
        if write:
            _git(root, "config", "--local", _CONFIG_KEY, CLEAN_COMMAND)
    return feito


def bib_filter_issues(root: Path) -> list[str]:
    """Issues ``[caminho_no_bib]`` e ``[filtro_bib_inativo]``. Fora de git, silêncio."""
    if _git(root, "rev-parse", "--git-dir") is None:
        return []
    issues: list[str] = []
    ativo = not install_bib_filter(root, write=False)

    # Conteúdo do índice, não do disco: é o índice que vira commit.
    rastreados = _git(
        root, "grep", "--cached", "-l", "-E", _FILE_LINE, "--", "*.bib", ok_codes=(0, 1)
    )
    sujos = [p for p in (rastreados or "").splitlines() if p]
    if sujos:
        amostra = ", ".join(sujos[:3]) + (" …" if len(sujos) > 3 else "")
        preparo = "" if ativo else "`prumo update`, depois "
        issues.append(
            f"[caminho_no_bib] {len(sujos)} .bib versionado(s) com caminho de anexo da máquina "
            f"no campo `file` ({amostra}). Rode {preparo}`git add --renormalize .` e faça "
            "commit; o que já foi enviado continua no histórico remoto."
        )

    bib = pj_layout.bib_path(root)
    if not ativo and bib.is_file() and _has_file_field(bib.read_text(encoding="utf-8")):
        issues.append(
            "[filtro_bib_inativo] o filtro que tira o caminho de anexo do `.bib` no commit não "
            "está ativo neste clone (a config do git é local e não vem no clone). "
            "Rode: prumo update"
        )
    return issues
