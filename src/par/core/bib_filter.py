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

#: Início do campo ``file`` (ERE POSIX): nome em qualquer caixa, valor entre chaves
#: ou aspas. O BBT escreve ``file = {...}`` numa linha só, mas outro exportador
#: (ou um formatador de ``.bib``) pode usar aspas, ``File`` ou quebrar o valor.
_FILE_START = r'^[[:space:]]*[Ff][Ii][Ll][Ee][[:space:]]*=[[:space:]]*[{"]'
#: Fim do valor: chave ou aspas no fim da linha, com vírgula opcional.
_FILE_END = r'[}"][[:space:]]*,?[[:space:]]*$'
#: Outro campo na mesma linha, depois do valor: apagar levaria o vizinho junto.
_NEXT_FIELD = r'[}"][[:space:]]*,[[:space:]]*[A-Za-z][A-Za-z0-9_-]*[[:space:]]*='

#: Comando do filtro. ``sed`` e não ``prumo``: o git roda o filtro pelo ``sh`` em
#: qualquer cliente (terminal, IDE, GUI), onde o ``prumo`` pode não estar no PATH,
#: e filtro que falha deixa o conteúdo passar sem limpeza. O laço junta as linhas
#: de um valor quebrado até achar o fim e apaga o bloco; sem fim até o EOF, nada
#: é apagado, nem quando outro campo divide a linha com o valor. Um ``-e`` por
#: comando: o ``sed`` do macOS só fecha rótulo em quebra.
CLEAN_COMMAND = " ".join(
    [
        "sed -E",
        f"-e '/{_FILE_START}/{{'",
        "-e ':a'",
        f"-e '/{_NEXT_FIELD}/b'",
        f"-e '/{_FILE_END}/d'",
        "-e '$!{'",
        "-e 'N'",
        "-e 'ba'",
        "-e '}'",
        "-e '}'",
    ]
)

_FILE_START_PY = re.compile(r"^\s*file\s*=\s*[{\"]", re.IGNORECASE)
_FILE_END_PY = re.compile(r"[}\"]\s*,?\s*\Z")
_NEXT_FIELD_PY = re.compile(r"[}\"]\s*,\s*[A-Za-z][A-Za-z0-9_-]*\s*=")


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
    """O que o filtro faz, em Python: remove o campo ``file``, mesmo quebrado em linhas."""
    saida: list[str] = []
    bloco: list[str] = []
    for line in text.splitlines(keepends=True):
        if not bloco and not _FILE_START_PY.match(line):
            saida.append(line)
            continue
        bloco.append(line)
        if _NEXT_FIELD_PY.search(line):
            saida += bloco
            bloco = []
            continue
        if _FILE_END_PY.search(line):
            bloco = []
    return "".join(saida + bloco)


def _has_file_field(text: str) -> bool:
    return any(_FILE_START_PY.match(line) for line in text.splitlines())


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


def _filter_active(root: Path) -> bool:
    """O filtro vale de fato para o ``.bib`` do projeto neste clone?

    Pergunta ao git (``check-attr``) em vez de ler o ``.gitattributes``: uma
    regra posterior (``*.bib -filter``, outro ``filter=``) ou um
    ``.gitattributes`` de subpasta pode anular a linha do prumo.
    """
    if _git(root, "config", "--local", "--get", _CONFIG_KEY, ok_codes=(0, 1)) != CLEAN_COMMAND:
        return False
    rel = pj_layout.bib_path(root).relative_to(root).as_posix()
    atributo = _git(root, "check-attr", "filter", "--", rel)
    return atributo is not None and atributo.endswith(f": filter: {FILTER_NAME}")


def bib_filter_issues(root: Path) -> list[str]:
    """Issues ``[caminho_no_bib]`` e ``[filtro_bib_inativo]``. Fora de git, silêncio."""
    if _git(root, "rev-parse", "--git-dir") is None:
        return []
    issues: list[str] = []
    ativo = _filter_active(root)

    # Conteúdo do índice, não do disco: é o índice que vira commit.
    rastreados = _git(
        root, "grep", "--cached", "-l", "-E", _FILE_START, "--", "*.bib", ok_codes=(0, 1)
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
    if (
        not ativo
        and bib.is_file()
        and _has_file_field(bib.read_text(encoding="utf-8", errors="replace"))
    ):
        issues.append(
            "[filtro_bib_inativo] o filtro que tira o caminho de anexo do `.bib` no commit não "
            "está ativo neste clone (a config do git é local e não vem no clone, ou está "
            "desatualizada). Rode `prumo update`; se o aviso continuar, alguma regra do "
            f"`.gitattributes` anula `{ATTRIBUTES_LINE}` para este `.bib`."
        )
    return issues
