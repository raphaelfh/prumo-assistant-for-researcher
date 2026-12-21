"""WSL2: detecção e tradução de caminhos entre o Windows e o Linux do WSL (ADR-0051).

No Windows, o PAR roda dentro do WSL2, que é Linux de verdade; o Zotero e o Better
BibTeX ficam no Windows. Dois caminhos cruzam a fronteira:

- o campo ``file`` do ``.bib`` que o Better BibTeX do Windows exporta traz
  ``C:\\Users\\...\\Zotero\\storage\\...``, que o ``paper pdfs`` precisa ler no WSL
  (``/mnt/c/Users/...``);
- o destino do auto-export que o ``paper connect`` registra no Better BibTeX do
  Windows precisa ser um caminho que o Windows alcança
  (``\\\\wsl.localhost\\<distro>\\home\\...``).

A tradução é determinística (Princípio II), sem chamar ``wslpath``: dá o mesmo
resultado em teste e em qualquer máquina. Limite conhecido: um ``[automount] root``
customizado no ``/etc/wsl.conf`` (padrão ``/mnt/``) não é seguido.

Seams: ``_osrelease_path`` (kernel lido) e o ambiente (``WSL_DISTRO_NAME``).
"""

from __future__ import annotations

import os
import re
from pathlib import Path, PurePosixPath

#: Kernel lido para saber se é WSL. Monkeypatchável em teste.
_osrelease_path = Path("/proc/sys/kernel/osrelease")

_DRIVE = re.compile(r"^([A-Za-z]):[\\/]")
_UNC_WSL = re.compile(
    r"^(?:\\\\|//)(?:wsl\.localhost|wsl\$)[\\/][^\\/]+(?P<rest>(?:[\\/].*)?)$", re.I
)
_DRVFS = re.compile(r"^/mnt/([a-z])(?:/|$)")


def wsl_version() -> int | None:
    """``2`` no WSL2, ``1`` no WSL1, ``None`` fora do WSL.

    O kernel do WSL1 diz ``Microsoft`` com maiúscula; o do WSL2, ``microsoft`` com
    minúscula. Sem o arquivo do kernel, ``WSL_DISTRO_NAME`` basta para dizer WSL2 (o
    lançador já recusou o WSL1 antes, ADR-0051).
    """
    try:
        release = _osrelease_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        release = ""
    if "Microsoft" in release:
        return 1
    if "microsoft" in release or os.environ.get("WSL_DISTRO_NAME"):
        return 2
    return None


def win_to_posix(path: str) -> str | None:
    """Caminho do Windows visto de dentro do WSL, ou ``None`` se ``path`` não é do Windows.

    ``C:\\Users\\a\\x.pdf`` → ``/mnt/c/Users/a/x.pdf``; um UNC do próprio WSL
    (``\\\\wsl.localhost\\Ubuntu\\home\\a``) volta a ``/home/a``.
    """
    if m := _DRIVE.match(path):
        rest = path[3:].replace("\\", "/").rstrip("/")
        return f"/mnt/{m.group(1).lower()}" + (f"/{rest}" if rest else "")
    if m := _UNC_WSL.match(path):
        return m.group("rest").replace("\\", "/") or "/"
    return None


def posix_to_windows(path: Path, distro: str) -> str:
    """Caminho do WSL visto do Windows: ``/mnt/c/x`` → ``C:\\x``; o resto vira UNC do distro."""
    posix = str(PurePosixPath(path))
    if m := _DRVFS.match(posix):
        rest = posix[len(m.group(0)) :].replace("/", "\\")
        return f"{m.group(1).upper()}:\\{rest}"
    return f"\\\\wsl.localhost\\{distro}{posix.replace('/', chr(92))}"


def on_drvfs(path: Path) -> bool:
    """``True`` se ``path`` está num disco do Windows montado no WSL (``/mnt/<letra>/...``)."""
    return _DRVFS.match(str(PurePosixPath(path))) is not None


def distro_name() -> str | None:
    """Nome do distro do WSL (``WSL_DISTRO_NAME``), se houver."""
    return os.environ.get("WSL_DISTRO_NAME") or None


def project_warnings(pj_path: Path) -> list[str]:
    """Avisos do doctor sobre o projeto no WSL2 (ADR-0051); vazio fora do WSL."""
    if wsl_version() != 2 or not on_drvfs(pj_path):
        return []
    return [
        f"[wsl_disco_windows] o projeto está num disco do Windows ({pj_path}): no WSL2 isso "
        "é lento e quebra links simbólicos e travas do git. Mova-o para a sua pasta no Linux "
        f'e abra a sessão lá: mv "{pj_path}" ~/ (se o .bib vem do Zotero, troque também o '
        "destino em Zotero → Settings → Better BibTeX → Automatic export)."
    ]
