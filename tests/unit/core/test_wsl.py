"""WSL2 (ADR-0051): detecção e tradução de caminhos Windows ↔ WSL, sem WSL de verdade.

O kernel lido é o seam ``par.core.wsl._osrelease_path``; o distro vem de
``WSL_DISTRO_NAME``. O ``conftest`` deixa os dois vazios em todo teste.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from par.core import wsl


def _kernel(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, release: str) -> None:
    f = tmp_path / "osrelease"
    f.write_text(release + "\n", encoding="utf-8")
    monkeypatch.setattr("par.core.wsl._osrelease_path", f)


def test_fora_do_wsl() -> None:
    assert wsl.wsl_version() is None


def test_wsl2_pelo_kernel(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _kernel(monkeypatch, tmp_path, "5.15.153.1-microsoft-standard-WSL2")
    assert wsl.wsl_version() == 2


def test_wsl2_pela_variavel(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu")
    assert wsl.wsl_version() == 2


def test_wsl1_pelo_kernel(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _kernel(monkeypatch, tmp_path, "4.4.0-19041-Microsoft")
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu")
    assert wsl.wsl_version() == 1


def test_linux_comum(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _kernel(monkeypatch, tmp_path, "6.8.0-45-generic")
    assert wsl.wsl_version() is None


@pytest.mark.parametrize(
    ("win", "posix"),
    [
        (
            r"C:\Users\exemplo\Zotero\storage\AAA\artigo.pdf",
            "/mnt/c/Users/exemplo/Zotero/storage/AAA/artigo.pdf",
        ),
        ("D:/Pesquisa/a.pdf", "/mnt/d/Pesquisa/a.pdf"),
        ("c:\\", "/mnt/c"),
        (r"\\wsl.localhost\Ubuntu\home\exemplo\pj_exemplo", "/home/exemplo/pj_exemplo"),
        (r"\\wsl$\Ubuntu\home\exemplo", "/home/exemplo"),
    ],
)
def test_win_to_posix(win: str, posix: str) -> None:
    assert wsl.win_to_posix(win) == posix


@pytest.mark.parametrize(
    "path", ["/home/exemplo/a.pdf", "storage/AAA/a.pdf", r"\\servidor\share\a.pdf", ""]
)
def test_win_to_posix_ignora_o_que_nao_e_do_windows(path: str) -> None:
    assert wsl.win_to_posix(path) is None


def test_posix_to_windows_vira_unc_do_distro() -> None:
    got = wsl.posix_to_windows(
        Path("/home/exemplo/pj_exemplo/docs/references/_references.bib"), "Ubuntu-24.04"
    )
    assert (
        got
        == r"\\wsl.localhost\Ubuntu-24.04\home\exemplo\pj_exemplo\docs\references\_references.bib"
    )


def test_posix_to_windows_de_disco_do_windows() -> None:
    assert wsl.posix_to_windows(Path("/mnt/c/Pesquisa/x.bib"), "Ubuntu") == r"C:\Pesquisa\x.bib"


def test_ida_e_volta() -> None:
    p = Path("/home/exemplo/pj_exemplo/x.bib")
    assert wsl.win_to_posix(wsl.posix_to_windows(p, "Ubuntu")) == str(p)


@pytest.mark.parametrize(
    ("path", "expected"),
    [("/mnt/c/Users/x", True), ("/mnt/d", True), ("/mnt/wsl/x", False), ("/home/x", False)],
)
def test_on_drvfs(path: str, expected: bool) -> None:
    assert wsl.on_drvfs(Path(path)) is expected


def test_aviso_de_projeto_em_disco_do_windows(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu")
    (aviso,) = wsl.project_warnings(Path("/mnt/c/Users/exemplo/pj_exemplo"))
    assert aviso.startswith("[wsl_disco_windows]")
    assert "mv " in aviso


def test_sem_aviso_no_linux_do_wsl(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu")
    assert wsl.project_warnings(Path("/home/exemplo/pj_exemplo")) == []


def test_sem_aviso_fora_do_wsl() -> None:
    assert wsl.project_warnings(Path("/mnt/c/x")) == []
