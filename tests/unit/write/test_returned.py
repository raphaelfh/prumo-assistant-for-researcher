"""Volta do Word (`write returned`), com docx sintético gerado pelo pandoc."""

from __future__ import annotations

import json
import subprocess
import zipfile
from pathlib import Path

import pytest
from typer.testing import CliRunner

from par.cli import app
from par.core.deps import pandoc_floor_hint, pandoc_path
from par.domains.write import export, returned
from par.domains.write.errors import WriteError

_PANDOC = pandoc_path()
requires_pandoc = pytest.mark.skipif(
    _PANDOC is None or pandoc_floor_hint(_PANDOC) is not None,
    reason="pandoc ausente ou anterior ao piso 3.8.2 (ADR-0037)",
)

_BODY = """Item A is common [@a2020]. The ratio was 1.40 after 12 months [@b2021].

| Group | Events |
|---|---|
| A | 46 |

: Events {#tbl:main}

See @tbl:main.
"""
_AUTHOR = 'author="Coauthor" date="2026-01-01T00:00:00Z"'


def _ins(text: str) -> str:
    return f"[{text}]{{.insertion {_AUTHOR}}}"


def _del(text: str) -> str:
    return f"[{text}]{{.deletion {_AUTHOR}}}"


@pytest.fixture
def page(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Projeto sintético; o export usa o CSL padrão do pandoc e não procura o Zotero."""
    assert _PANDOC is not None
    refs = tmp_path / "docs" / "references"
    refs.mkdir(parents=True)
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text("")
    (refs / "_references.bib").write_text(
        "@article{a2020, author={Alpha, Ana}, title={A}, journal={J}, year={2020}}\n"
        "@article{b2021, author={Beta, Bia}, title={B}, journal={J}, year={2021}}\n"
    )
    csl = tmp_path / "style.csl"
    csl.write_text(
        subprocess.run(
            [_PANDOC, "--print-default-data-file", "default.csl"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    monkeypatch.setattr("par.domains.write.export.resolve_csl", lambda style: csl)
    monkeypatch.setattr(
        "par.domains.write.export.fetch_bbt_zotero_metadata",
        lambda keys, library: export.BbtLookup({}),
    )
    out = tmp_path / "page.md"
    out.write_text(_BODY)
    return out


def _docx(page: Path, body: str) -> Path:
    """O docx que o coautor devolveria se a página tivesse ``body``."""
    source = page.with_name("coauthor.md")
    source.write_text(body)
    return export.export(source, out=page.with_name("returned.docx"), force=True)


_REVIEWED = (
    _BODY.replace("common", _del("common") + _ins("frequent"))
    .replace("1.40", "1.4" + _del("0") + _ins("6"))
    .replace("| 46 |", f"| {_del('46')}{_ins('48')} |")
    .replace(" [@b2021]", _del(" [@b2021]"))
    .replace("12 months", "6 months")  # sem controle de alterações
)
_APPLIED = (
    _BODY.replace("common", "frequent")
    .replace("1.40", "1.46")
    .replace("| 46 |", "| 48 |")
    .replace(" [@b2021]", "")
    .replace("12 months", "6 months")
)


@requires_pandoc
def test_read_traz_marcas_citekey_tabela_e_mudanca_sem_marca(page: Path) -> None:
    result = returned.read(_docx(page, _REVIEWED), page)
    assert "[@a2020]" in result.text
    assert "[46]{.deletion" in result.text
    assert (result.insertions, result.deletions) == (3, 4)
    (untracked,) = result.untracked
    # O pandoc 3.8.2 come um espaço ao recusar a citação apagada; por isso só o começo.
    assert "[-12" in untracked and "{+6" in untracked


@requires_pandoc
def test_pending_esvazia_so_quando_tudo_foi_aplicado(page: Path) -> None:
    docx = _docx(page, _REVIEWED)
    assert len(returned.pending(docx, page)) == 4  # vizinhas saem juntas
    page.write_text(_APPLIED)
    assert returned.pending(docx, page) == []


@requires_pandoc
@pytest.mark.parametrize(
    ("old", "new"), [("[@a2020]", "[@b2021]"), ("frequent", "frequent and severe")]
)
def test_pending_acusa_citacao_trocada_e_texto_a_mais(page: Path, old: str, new: str) -> None:
    docx = _docx(page, _REVIEWED)
    page.write_text(_APPLIED.replace(old, new))
    assert len(returned.pending(docx, page)) == 1


@requires_pandoc
def test_cli_grava_o_texto_marcado_e_confere(page: Path) -> None:
    docx = _docx(page, _REVIEWED)
    args = ["write", "returned", str(docx), "--page", str(page), "--json"]
    out = json.loads(CliRunner().invoke(app, args).output)
    marked = Path(out["marked"])
    assert marked.parent == page.parent / "build" / "exports"
    assert ".insertion" in marked.read_text()
    assert len(out["untracked"]) == 1
    assert page.read_text() == _BODY  # nunca escreve na página
    page.write_text(_APPLIED)
    assert json.loads(CliRunner().invoke(app, [*args, "--check"]).output) == {"pending": []}


@requires_pandoc
def test_arquivo_que_nao_e_docx_da_mensagem_clara(page: Path) -> None:
    broken = page.with_name("x.docx")
    broken.write_text("não é um zip")
    with pytest.raises(WriteError, match=r"\.docx"):
        returned.read(broken, page)


def _rewrite(docx: Path, *swaps: tuple[str, str]) -> Path:
    """Troca texto no ``document.xml``, como faria outro programa ao salvar."""
    out = docx.with_name("rewritten.docx")
    with zipfile.ZipFile(docx) as src, zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            data = src.read(info)
            if info.filename == "word/document.xml":
                xml = data.decode("utf-8")
                for old, new in swaps:
                    assert old in xml
                    xml = xml.replace(old, new)
                data = xml.encode("utf-8")
            dst.writestr(info, data)
    return out


@requires_pandoc
def test_citacao_apagada_por_dentro_do_campo_aparece(page: Path) -> None:
    """O código do campo segue vivo, e o pandoc sozinho devolveria ``[@b2021]`` intacta."""
    docx = _docx(page, _BODY)
    shown = '<w:r><w:rPr><w:noProof/></w:rPr><w:t xml:space="preserve">(Beta 2021)</w:t></w:r>'
    gone = shown.replace("w:t>", "w:delText>").replace("<w:t ", "<w:delText ")
    docx = _rewrite(docx, (shown, f'<w:del w:id="9" w:author="Coauthor">{gone}</w:del>'))
    assert '.edited-citation keys="@b2021"' in returned.read(docx, page).text
    assert len(returned.pending(docx, page)) == 1


@requires_pandoc
@pytest.mark.parametrize("with_key", [True, False])
def test_citekey_volta_depois_do_refresh_do_zotero(page: Path, with_key: bool) -> None:
    """O Refresh troca o id pelo número do item, e o Word parte o código do campo em dois."""
    key = "&quot;citation-key&quot;:&quot;a2020&quot;," if with_key else ""
    split = '</w:instrText></w:r><w:r><w:instrText xml:space="preserve">'
    docx = _rewrite(
        _docx(page, _BODY),
        ("&quot;id&quot;:&quot;a2020&quot;", f"{key}&quot;id&quot;:731"),
        ("&quot;itemData&quot;", f"&quot;item{split}Data&quot;"),
    )
    result = returned.read(docx, page)
    assert "[@a2020]" in result.text
    assert result.untracked == ()
    assert returned.pending(docx, page) == []


def test_cli_docx_inexistente(tmp_path: Path) -> None:
    page = tmp_path / "p.md"
    page.write_text("x")
    result = CliRunner().invoke(
        app, ["write", "returned", str(tmp_path / "n.docx"), "--page", str(page)]
    )
    assert result.exit_code == 1
    assert "não existe" in result.output


def test_word_changes_mostra_contexto_e_ignora_espaco_antes_de_ponto() -> None:
    assert returned.word_changes("a ratio of 1.40 here .", "a ratio of 1.46 here.") == [
        "a ratio of [-1.40-] {+1.46+} here."
    ]
    assert returned.word_changes("| --- | ----- |", "| ------- | --- |") == []


@requires_pandoc
def test_import_cria_a_pagina_e_nao_sobrescreve(page: Path) -> None:
    docx = _docx(page, _REVIEWED)
    before = docx.read_bytes()
    out = page.parent / "docs" / "studies" / "s" / "writing" / "manuscript.md"
    args = ["write", "import", str(docx), "--to", str(out), "--json"]
    run = CliRunner().invoke(app, args)
    assert run.exit_code == 0, run.output
    text = out.read_text(encoding="utf-8")
    assert "[@a2020]" in text and "frequent" in text and "common" not in text
    payload = json.loads(run.stdout)
    assert payload["unmatched"] == [] and payload["tracked"] > 0
    assert docx.read_bytes() == before

    out.write_text("texto do autor", encoding="utf-8")
    assert CliRunner().invoke(app, args).exit_code != 0
    assert out.read_text(encoding="utf-8") == "texto do autor"


@requires_pandoc
def test_import_lista_citacao_fora_do_bib(page: Path) -> None:
    docx = _docx(page, _BODY)
    bib = page.parent / "docs" / "references" / "_references.bib"
    bib.write_text(bib.read_text().splitlines()[0] + "\n")
    result = returned.import_docx(docx, page.with_name("nova.md"))
    assert result.citations == 1 and result.unmatched == ("B",)


@requires_pandoc
def test_import_reconhece_citekey_digitada_no_word(page: Path) -> None:
    docx = _docx(page, "Item A \\[\\@a2020; \\@b_2021\\].\n")
    out = page.with_name("nova.md")
    returned.import_docx(docx, out)
    assert "[@a2020; @b_2021]" in out.read_text(encoding="utf-8")
