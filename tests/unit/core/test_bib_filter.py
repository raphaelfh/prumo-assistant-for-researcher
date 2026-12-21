"""Filtro do `.bib` (ADR-0049): o campo `file` não entra no commit."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

import pytest

from par.core import bib_filter

FILTER = bib_filter.FILTER_NAME

# Sintético: nenhum caminho, autor ou título de projeto real.
BIB = """@article{silva2020exemplo,
  title = {Um título {com} chaves},
  author = {Silva, Ana},
  date = {2020},
  file = {/Users/pessoa/Zotero/storage/ABCD1234/Silva 2020.pdf}
}

@book{souza2019exemplo,
  title = {Outro título},
  file = {Texto:/home/pessoa/Zotero/storage/EFGH5678/a.pdf:application/pdf;/home/pessoa/b.html},
  date = {2019}
}
"""


def _fake_git(
    *, repo: bool = True, config: str | None = None, tracked_dirty: list[str] | None = None
) -> Callable[..., str | None]:
    estado = {"config": config}

    def fake(root: Path, *args: str, ok_codes: tuple[int, ...] = (0,)) -> str | None:
        if not repo:
            return None
        if args[0] == "rev-parse":
            return ".git"
        if args[:3] == ("config", "--local", "--get"):
            return estado["config"] or ""
        if args[:2] == ("config", "--local"):
            estado["config"] = args[3]
            return ""
        if args[0] == "check-attr":
            valor = FILTER if bib_filter._attributes_declared(root) else "unspecified"
            return f"{args[-1]}: filter: {valor}"
        if args[0] == "grep":
            return "\n".join(tracked_dirty or [])
        raise AssertionError(args)

    return fake


def _write_bib(root: Path, text: str = BIB) -> None:
    refs = root / "docs" / "references"
    refs.mkdir(parents=True)
    (refs / "_references.bib").write_text(text, encoding="utf-8")


def test_strip_tira_so_o_campo_file() -> None:
    limpo = bib_filter.strip_file_fields(BIB)
    assert "Zotero" not in limpo
    assert "file =" not in limpo
    assert "title = {Um título {com} chaves}" in limpo
    assert "date = {2019}" in limpo
    assert limpo.count("@") == 2


def test_strip_preserva_bib_sem_file() -> None:
    sem = "@misc{x,\n  title = {profile of a file = {system}},\n  note = {a}\n}\n"
    assert bib_filter.strip_file_fields(sem) == sem


def test_install_fora_de_git_so_escreve_o_gitattributes(tmp_path: Path) -> None:
    with patch.object(bib_filter, "_git", side_effect=_fake_git(repo=False)):
        assert bib_filter.install_bib_filter(tmp_path) == ["gitattributes"]
        assert bib_filter.install_bib_filter(tmp_path) == []
    assert bib_filter.ATTRIBUTES_LINE in (tmp_path / ".gitattributes").read_text(encoding="utf-8")


def test_install_preserva_gitattributes_do_pesquisador(tmp_path: Path) -> None:
    (tmp_path / ".gitattributes").write_text("*.png binary", encoding="utf-8")
    with patch.object(bib_filter, "_git", side_effect=_fake_git()):
        assert bib_filter.install_bib_filter(tmp_path) == ["gitattributes", "config"]
        assert bib_filter.install_bib_filter(tmp_path) == []
    linhas = (tmp_path / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert linhas[0] == "*.png binary"
    assert linhas[-1] == bib_filter.ATTRIBUTES_LINE


def test_install_dry_run_nao_escreve(tmp_path: Path) -> None:
    with patch.object(bib_filter, "_git", side_effect=_fake_git()):
        assert bib_filter.install_bib_filter(tmp_path, write=False) == ["gitattributes", "config"]
        assert bib_filter.install_bib_filter(tmp_path, write=False) == ["gitattributes", "config"]
    assert not (tmp_path / ".gitattributes").exists()


def test_install_corrige_config_antiga(tmp_path: Path) -> None:
    (tmp_path / ".gitattributes").write_text(bib_filter.ATTRIBUTES_LINE + "\n", encoding="utf-8")
    with patch.object(bib_filter, "_git", side_effect=_fake_git(config="cat")):
        assert bib_filter.install_bib_filter(tmp_path) == ["config"]
        assert bib_filter.install_bib_filter(tmp_path) == []


def test_issues_fora_de_git_silencia(tmp_path: Path) -> None:
    _write_bib(tmp_path)
    with patch.object(bib_filter, "_git", side_effect=_fake_git(repo=False)):
        assert bib_filter.bib_filter_issues(tmp_path) == []


def test_issues_filtro_inativo_com_caminho_em_disco(tmp_path: Path) -> None:
    _write_bib(tmp_path)
    with patch.object(bib_filter, "_git", side_effect=_fake_git()):
        issues = bib_filter.bib_filter_issues(tmp_path)
    assert len(issues) == 1
    assert issues[0].startswith("[filtro_bib_inativo]")
    assert "prumo update" in issues[0]


def test_issues_filtro_inativo_sem_caminho_em_disco_silencia(tmp_path: Path) -> None:
    # Clone na nuvem: não há Zotero, o .bib veio limpo do histórico.
    _write_bib(tmp_path, bib_filter.strip_file_fields(BIB))
    with patch.object(bib_filter, "_git", side_effect=_fake_git()):
        assert bib_filter.bib_filter_issues(tmp_path) == []


def test_issues_bib_versionado_com_caminho(tmp_path: Path) -> None:
    _write_bib(tmp_path)
    (tmp_path / ".gitattributes").write_text(bib_filter.ATTRIBUTES_LINE + "\n", encoding="utf-8")
    fake = _fake_git(
        config=bib_filter.CLEAN_COMMAND, tracked_dirty=["docs/references/_references.bib"]
    )
    with patch.object(bib_filter, "_git", side_effect=fake):
        issues = bib_filter.bib_filter_issues(tmp_path)
    assert len(issues) == 1
    assert issues[0].startswith("[caminho_no_bib]")
    assert "git add --renormalize ." in issues[0]
    assert "prumo update" not in issues[0]


def test_issues_filtro_ativo_e_indice_limpo_passa(tmp_path: Path) -> None:
    _write_bib(tmp_path)
    (tmp_path / ".gitattributes").write_text(bib_filter.ATTRIBUTES_LINE + "\n", encoding="utf-8")
    with patch.object(bib_filter, "_git", side_effect=_fake_git(config=bib_filter.CLEAN_COMMAND)):
        assert bib_filter.bib_filter_issues(tmp_path) == []


@pytest.mark.skipif(
    shutil.which("git") is None or shutil.which("sed") is None, reason="precisa de git e sed"
)
def test_filtro_de_verdade_limpa_o_commit_e_poupa_o_disco(tmp_path: Path) -> None:
    """O comando do filtro é shell: só o git de verdade prova que ele faz o que o Python diz."""

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=tmp_path, check=True, capture_output=True, text=True
        ).stdout

    git("init", "--quiet")
    _write_bib(tmp_path)
    assert bib_filter.install_bib_filter(tmp_path) == ["gitattributes", "config"]
    git("add", "-A")

    no_indice = git("show", ":docs/references/_references.bib")
    assert no_indice == bib_filter.strip_file_fields(BIB)
    assert (tmp_path / "docs/references/_references.bib").read_text(encoding="utf-8") == BIB
    assert bib_filter.bib_filter_issues(tmp_path) == []


# Formas que o BBT não escreve, mas outro exportador ou formatador de .bib pode.
CASOS_DE_BORDA = {
    "multilinha": "@a{x,\n  file = {/a/um.pdf;\n    /a/dois.pdf},\n  title = {T}\n}\n",
    "caixa_e_aspas": '@a{x,\n  File = {/a/um.pdf},\n  FILE = "/a/dois.pdf",\n  title = {T}\n}\n',
    "sem_quebra_final": "@a{x,\n  title = {T},\n  file = {/a/um.pdf}\n}",
    "crlf": "@a{x,\r\n  file = {/a/um.pdf},\r\n  title = {T}\r\n}\r\n",
}


@pytest.mark.parametrize("texto", CASOS_DE_BORDA.values(), ids=CASOS_DE_BORDA.keys())
def test_strip_casos_de_borda(texto: str) -> None:
    limpo = bib_filter.strip_file_fields(texto)
    assert "/a/" not in limpo
    assert "title = {T}" in limpo
    assert bib_filter.strip_file_fields(limpo) == limpo


def test_strip_valor_sem_fim_ate_o_eof_nao_apaga_nada() -> None:
    # Sem o fim do valor, o filtro não sabe onde parar: melhor não cortar o resto do arquivo.
    texto = "@a{x,\n  file = {/a/um.pdf;\n  title = {T\n"
    assert bib_filter.strip_file_fields(texto) == texto


#: ``file`` divide a linha com outro campo: tirar um levaria o outro.
LINHA_DIVIDIDA = {
    "valor_numa_linha": "@a{x,\n  file = {/a/1.pdf}, year = 2020,\n  title = {T},\n}\n",
    "vizinho_entre_chaves": "@a{x,\n  file = {/a/1.pdf}, title = {T},\n}\n",
    "valor_quebrado": "@a{x,\n  file = {/a/1.pdf;\n  /a/2.pdf}, year = 2020,\n  title = {T},\n}\n",
}


@pytest.mark.parametrize("texto", LINHA_DIVIDIDA.values(), ids=LINHA_DIVIDIDA.keys())
def test_file_na_linha_de_outro_campo_nao_apaga_nada(texto: str) -> None:
    assert bib_filter.strip_file_fields(texto) == texto


def test_issues_bib_em_latin1_nao_quebra_o_doctor(tmp_path: Path) -> None:
    refs = tmp_path / "docs" / "references"
    refs.mkdir(parents=True)
    (refs / "_references.bib").write_bytes(b"@a{x,\n  title = {Caf\xe9},\n  file = {/a.pdf}\n}\n")
    with patch.object(bib_filter, "_git", side_effect=_fake_git()):
        issues = bib_filter.bib_filter_issues(tmp_path)
    assert [i.split("]")[0] for i in issues] == ["[filtro_bib_inativo"]


_SEM_SHELL = shutil.which("git") is None or shutil.which("sed") is None


@pytest.mark.skipif(_SEM_SHELL, reason="precisa de sed")
@pytest.mark.parametrize(
    "texto",
    [BIB, *CASOS_DE_BORDA.values(), *LINHA_DIVIDIDA.values()],
    ids=["bbt", *CASOS_DE_BORDA.keys(), *LINHA_DIVIDIDA.keys()],
)
def test_comando_sed_coincide_com_o_python(texto: str) -> None:
    saida = subprocess.run(
        ["sh", "-c", bib_filter.CLEAN_COMMAND],
        input=texto.encode(),
        capture_output=True,
        check=True,
    ).stdout.decode()
    assert saida == bib_filter.strip_file_fields(texto)


def _repo(tmp_path: Path) -> Callable[..., str]:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=tmp_path, check=True, capture_output=True, text=True
        ).stdout

    git("init", "--quiet")
    return git


@pytest.mark.skipif(_SEM_SHELL, reason="precisa de git e sed")
def test_doctor_de_verdade_ve_gitattributes_que_anula_o_filtro(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write_bib(tmp_path)
    bib_filter.install_bib_filter(tmp_path)
    assert bib_filter.bib_filter_issues(tmp_path) == []
    with (tmp_path / ".gitattributes").open("a", encoding="utf-8") as fh:
        fh.write("*.bib -filter\n")
    issues = bib_filter.bib_filter_issues(tmp_path)
    assert [i.split("]")[0] for i in issues] == ["[filtro_bib_inativo"]


@pytest.mark.skipif(_SEM_SHELL, reason="precisa de git e sed")
def test_doctor_de_verdade_acha_campo_file_em_outra_caixa_no_indice(tmp_path: Path) -> None:
    git = _repo(tmp_path)
    _write_bib(tmp_path, '@a{x,\n  File = "/Users/pessoa/a.pdf"\n}\n')
    git("add", "-A")
    bib_filter.install_bib_filter(tmp_path)
    issues = bib_filter.bib_filter_issues(tmp_path)
    assert [i.split("]")[0] for i in issues] == ["[caminho_no_bib"]
    git("add", "--renormalize", ".")
    assert bib_filter.bib_filter_issues(tmp_path) == []
