"""Validação estrutural do docx gerado (Fase 1 do zero-friction onboarding).

Fixtures construídas com zipfile em tmp_path — nenhum pandoc/Zotero real.
``subprocess.run`` é sempre mockado (seam ``_patch_export_seams`` +
``_fake_run_writing_output_flag``/``fake_run`` locais), inclusive na seção
"Task 8": nenhum teste deste arquivo depende do binário real (o pipeline
real fica em ``test_export_crossref.py`` e ``test_export_zotero_link.py``)
(regra de ``.claude/rules/code.md`` — dependências externas são sempre
mockadas nos seams).
"""

from __future__ import annotations

import html
import subprocess
import zipfile
from pathlib import Path

import pytest

import par.domains.write.export as export_mod
from par.core.pj_layout import PjRootNotFoundError
from par.domains.write.errors import WriteError
from par.domains.write.export import (
    BbtLookup,
    CorruptDocxError,
    MissingZoteroPrefsError,
    _assert_zotero_prefs_present,
    _docx_texts,
    _run_and_validate_docx,
    _validate_docx_structure,
)

_CONTENT_TYPES_OK = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="xml" ContentType="application/xml"/>'
    "</Types>"
)


def _write_minimal_docx(
    path: Path,
    *,
    items: int = 0,
    prefs: bool = True,
    include_types: bool = True,
    include_document: bool = True,
    types_xml: str | None = None,
) -> Path:
    """Zip com o esqueleto mínimo que a validação inspeciona."""
    body = "<w:document>" + ("ZOTERO_ITEM CSL_CITATION " * items) + "</w:document>"
    with zipfile.ZipFile(path, "w") as z:
        if include_types:
            z.writestr("[Content_Types].xml", types_xml or _CONTENT_TYPES_OK)
        if include_document:
            z.writestr("word/document.xml", body)
        if prefs:
            z.writestr(
                "docProps/custom.xml",
                '<Properties><property name="ZOTERO_PREF_1"/></Properties>',
            )
    return path


def test_valid_docx_has_no_problems(tmp_path: Path) -> None:
    docx = _write_minimal_docx(tmp_path / "ok.docx")
    assert _validate_docx_structure(docx) == []


def test_missing_file_is_reported(tmp_path: Path) -> None:
    problems = _validate_docx_structure(tmp_path / "nao_existe.docx")
    assert problems and "não foi criado" in problems[0]


def test_non_zip_file_is_reported(tmp_path: Path) -> None:
    bogus = tmp_path / "bogus.docx"
    bogus.write_text("isto não é um zip")
    problems = _validate_docx_structure(bogus)
    assert problems and "zip" in problems[0]


def test_missing_document_xml_is_reported(tmp_path: Path) -> None:
    docx = _write_minimal_docx(tmp_path / "semdoc.docx", include_document=False)
    assert any("word/document.xml" in p for p in _validate_docx_structure(docx))


def test_missing_content_types_is_reported(tmp_path: Path) -> None:
    docx = _write_minimal_docx(tmp_path / "semtypes.docx", include_types=False)
    assert any("[Content_Types].xml" in p for p in _validate_docx_structure(docx))


def test_malformed_content_types_is_reported(tmp_path: Path) -> None:
    docx = _write_minimal_docx(tmp_path / "mal.docx", types_xml="<Types><Default</Types>")
    problems = _validate_docx_structure(docx)
    assert any("[Content_Types].xml" in p and "inválido" in p for p in problems)


def _fake_run_writing(out: Path, payloads: list[bytes], calls: list[list[str]]) -> object:
    """Fabrica um substituto de subprocess.run que escreve payloads[i] em out."""

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(list(cmd))
        out.parent.mkdir(parents=True, exist_ok=True)
        idx = min(len(calls) - 1, len(payloads) - 1)
        out.write_bytes(payloads[idx])
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    return fake_run


def _good_docx_bytes(tmp_path: Path) -> bytes:
    good = _write_minimal_docx(tmp_path / "_good_fixture.docx")
    return good.read_bytes()


def test_run_and_validate_passes_first_try(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out = tmp_path / "saida.docx"
    calls: list[list[str]] = []
    fake = _fake_run_writing(out, [_good_docx_bytes(tmp_path)], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)
    _run_and_validate_docx(["pandoc", f"--output={out}"], out)
    assert len(calls) == 1


def test_run_and_validate_retries_once_on_corrupt_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "saida.docx"
    calls: list[list[str]] = []
    fake = _fake_run_writing(out, [b"lixo nao-zip", _good_docx_bytes(tmp_path)], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)
    _run_and_validate_docx(["pandoc", f"--output={out}"], out)
    assert len(calls) == 2


def test_run_and_validate_raises_after_second_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "saida.docx"
    calls: list[list[str]] = []
    fake = _fake_run_writing(out, [b"lixo 1", b"lixo 2"], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)
    with pytest.raises(CorruptDocxError) as exc:
        _run_and_validate_docx(["pandoc", f"--output={out}"], out)
    assert len(calls) == 2
    assert "re-executar" in str(exc.value)
    assert str(out) in str(exc.value)


def test_prefs_present_with_citations_ok(tmp_path: Path) -> None:
    docx = _write_minimal_docx(tmp_path / "com_prefs.docx", items=2, prefs=True)
    _assert_zotero_prefs_present(*_docx_texts(docx))  # não levanta


def test_prefs_missing_custom_xml_raises(tmp_path: Path) -> None:
    docx = _write_minimal_docx(tmp_path / "sem_custom.docx", items=2, prefs=False)
    with pytest.raises(MissingZoteroPrefsError) as exc:
        _assert_zotero_prefs_present(*_docx_texts(docx))
    assert "ZOTERO_PREF_1" in str(exc.value)
    assert "Document Preferences" in str(exc.value)


def test_prefs_custom_xml_without_pref_raises(tmp_path: Path) -> None:
    docx = tmp_path / "custom_vazio.docx"
    with zipfile.ZipFile(docx, "w") as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES_OK)
        z.writestr("word/document.xml", "<w:document>ZOTERO_ITEM CSL_CITATION</w:document>")
        z.writestr("docProps/custom.xml", "<Properties/>")
    with pytest.raises(MissingZoteroPrefsError):
        _assert_zotero_prefs_present(*_docx_texts(docx))


def test_prefs_not_required_without_citations(tmp_path: Path) -> None:
    docx = _write_minimal_docx(tmp_path / "sem_citacao.docx", items=0, prefs=False)
    _assert_zotero_prefs_present(*_docx_texts(docx))  # não levanta


def _fake_project(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "pj_demo"
    (root / "docs" / "references").mkdir(parents=True)
    (root / "docs" / "references" / "_references.bib").write_text(
        "@article{smith2020, title={X}}\n"
    )
    page = root / "docs" / "page.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("Texto sem citação.\n")
    return root, page


def _patch_export_seams(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    csl = tmp_path / "apa.csl"
    csl.write_text("<style/>")
    monkeypatch.setattr(export_mod, "_check_pandoc", lambda: "pandoc")
    monkeypatch.setattr(export_mod, "resolve_csl", lambda style: csl)
    monkeypatch.setattr(
        export_mod, "fetch_bbt_zotero_metadata", lambda keys, lib, **kw: BbtLookup({})
    )


def _fake_run_writing_output_flag(payloads: list[bytes], calls: list[list[str]]) -> object:
    """Substituto de subprocess.run que resolve o alvo pelo --output= do cmd.

    Comandos sem ``--output=`` (ex. ``git rev-parse --short HEAD`` chamado
    por ``_export_git_sha`` dentro de ``_emit_review_sidecars``) são
    simulados como sucesso sem tocar em ``calls``/``payloads`` — só a
    invocação do pandoc participa do protocolo retry/hard-fail.
    """

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        output_flags = [a for a in cmd if a.startswith("--output=")]
        if not output_flags:
            return subprocess.CompletedProcess(cmd, 0, stdout="deadbee\n", stderr="")
        calls.append(list(cmd))
        target = Path(output_flags[0].split("=", 1)[1])
        target.parent.mkdir(parents=True, exist_ok=True)
        idx = min(len(calls) - 1, len(payloads) - 1)
        target.write_bytes(payloads[idx])
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    return fake_run


def test_export_docx_fails_loud_after_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, page = _fake_project(tmp_path)
    _patch_export_seams(monkeypatch, tmp_path)
    calls: list[list[str]] = []
    fake = _fake_run_writing_output_flag([b"lixo 1", b"lixo 2"], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)
    with pytest.raises(CorruptDocxError):
        export_mod.export(page=page, to="docx", project_root=root)
    assert len(calls) == 2


def test_export_docx_happy_path_single_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root, page = _fake_project(tmp_path)
    _patch_export_seams(monkeypatch, tmp_path)
    calls: list[list[str]] = []
    fake = _fake_run_writing_output_flag([_good_docx_bytes(tmp_path)], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)
    result = export_mod.export(page=page, to="docx", project_root=root)
    assert result.suffix == ".docx"
    assert result.is_file()
    assert len(calls) == 1


def test_export_html_does_not_validate_docx(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, page = _fake_project(tmp_path)
    _patch_export_seams(monkeypatch, tmp_path)
    calls: list[list[str]] = []
    fake = _fake_run_writing_output_flag([b"<html>ok</html>"], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)
    result = export_mod.export(page=page, to="html", project_root=root)
    assert result.suffix == ".html"
    assert len(calls) == 1  # sem retry, sem validação de zip


def _instr_text_run(payload: str) -> str:
    """``<w:r>`` cru do campo Zotero para um payload CSL_CITATION."""
    return (
        '<w:r><w:instrText xml:space="preserve"> ADDIN ZOTERO_ITEM CSL_CITATION '
        + html.escape(payload)
        + "   </w:instrText></w:r>"
    )


def _write_minimal_docx_with_payloads(path: Path, payloads: list[str]) -> Path:
    """Zip OOXML mínimo com um campo ``ADDIN ZOTERO_ITEM CSL_CITATION`` por payload.

    Espelha o formato real produzido por ``zotero_live_docx.lua``
    (``wrap_cite_in_field``): JSON escapado com ``html.escape`` dentro de um
    ``<w:instrText>``.
    """
    fields = "".join(_instr_text_run(payload) for payload in payloads)
    body = "<w:document><w:body>" + fields + "</w:body></w:document>"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES_OK)
        z.writestr("word/document.xml", body)
    return path


def _docx_bytes_for_export_wiring(tmp_path: Path, payloads: list[str]) -> bytes:
    """Fixture completa (payloads + placeholder de bibliografia + prefs).

    Passa pelas validações pós-build de ``export()``: estrutura, bibliografia e prefs.
    """
    path = tmp_path / "_wiring_fixture.docx"
    fields = "".join(_instr_text_run(payload) for payload in payloads)
    body = (
        "<w:document><w:body>"
        + fields
        + "<w:p>ZOTERO_BIBL CSL_BIBLIOGRAPHY</w:p>"
        + "</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES_OK)
        z.writestr("word/document.xml", body)
        z.writestr(
            "docProps/custom.xml",
            '<Properties><property name="ZOTERO_PREF_1"/></Properties>',
        )
    return path.read_bytes()


# --- raiz via pj_layout, --resource-path (figuras), guarda de
# sobrescrita ------------------------------------------------------------


def test_detect_project_root_delegates_to_pj_layout(tmp_path: Path) -> None:
    root = tmp_path / "pj_demo"
    (root / ".claude").mkdir(parents=True)
    (root / ".claude" / "pj_config.toml").write_text("")
    page = root / "docs" / "studies" / "estudo1" / "writing" / "pagina.md"
    page.parent.mkdir(parents=True)
    page.write_text("Texto.\n")

    assert export_mod.detect_project_root(page).resolve() == root.resolve()


def test_detect_project_root_raises_pj_root_not_found(tmp_path: Path) -> None:
    page = tmp_path / "solto.md"
    page.write_text("Texto.\n")

    with pytest.raises(PjRootNotFoundError):
        export_mod.detect_project_root(page)


def test_assert_no_missing_resource_raises_with_target() -> None:
    stderr = "[WARNING] Could not fetch resource figures/ausente.png\n"
    with pytest.raises(export_mod.MissingResourceError) as exc:
        export_mod._assert_no_missing_resource(stderr)
    assert "figures/ausente.png" in str(exc.value)


def test_assert_no_missing_resource_silent_when_absent() -> None:
    export_mod._assert_no_missing_resource("[WARNING] Duplicate link reference `foo`.\n")


def test_build_pandoc_cmd_includes_resource_path(tmp_path: Path) -> None:
    page_dir = tmp_path / "docs"
    cmd = export_mod._build_pandoc_cmd(
        pandoc_bin="pandoc",
        input_md=tmp_path / "input.md",
        output=tmp_path / "out.html",
        bib=tmp_path / "refs.bib",
        csl=tmp_path / "apa.csl",
        style="apa",
        metadata_file=None,
        template=None,
        reference_doc=None,
        to_format="html",
        resource_path=page_dir,
    )
    assert "--resource-path" in cmd
    assert cmd[cmd.index("--resource-path") + 1] == str(page_dir)


def test_build_pandoc_cmd_omits_resource_path_by_default(tmp_path: Path) -> None:
    cmd = export_mod._build_pandoc_cmd(
        pandoc_bin="pandoc",
        input_md=tmp_path / "input.md",
        output=tmp_path / "out.html",
        bib=tmp_path / "refs.bib",
        csl=tmp_path / "apa.csl",
        style="apa",
        metadata_file=None,
        template=None,
        reference_doc=None,
        to_format="html",
    )
    assert "--resource-path" not in cmd


def test_export_falha_alto_quando_figura_falta(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Prova a FIAÇÃO (não repete a prova pura de ``_assert_no_missing_resource``,
    já coberta acima por ``test_assert_no_missing_resource_raises_with_target``):
    quando o pandoc — mockado via ``subprocess.run``, sem depender do binário
    instalado — sai 0 com ``[WARNING] Could not fetch resource`` no stderr,
    ``export()`` propaga ``MissingResourceError`` até o chamador em vez de
    completar em silêncio com a figura ausente."""
    root, page = _fake_project(tmp_path)
    page.write_text("Texto\n\n![Fig](figures/ausente.png)\n")
    _patch_export_seams(monkeypatch, tmp_path)

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            cmd,
            0,
            stdout="",
            stderr="[WARNING] Could not fetch resource figures/ausente.png\n",
        )

    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake_run)

    with pytest.raises(export_mod.MissingResourceError) as exc:
        export_mod.export(page, to="html", project_root=root)
    assert "figures/ausente.png" in str(exc.value)


def test_export_html_usa_resource_path_do_diretorio_da_pagina(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Prova a FIAÇÃO (complementa, sem repetir, ``test_build_pandoc_cmd_includes_resource_path``
    acima, que testa ``_build_pandoc_cmd`` isolada): o comando que ``export()``
    de fato monta e executa (capturado do ``subprocess.run`` mockado) carrega
    ``--resource-path`` com o VALOR do diretório da página FONTE
    (``page.parent``) — não o tempdir onde o markdown normalizado é gravado.
    Checar só a presença da flag não provaria nada (um valor errado, ex.
    apontando pro tempdir, passaria) — por isso asserta o valor exato."""
    root, page = _fake_project(tmp_path)
    page.write_text("Texto\n\n![Fig](figures/x.png)\n")
    _patch_export_seams(monkeypatch, tmp_path)
    calls: list[list[str]] = []
    fake = _fake_run_writing_output_flag([b"<html>ok</html>"], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)

    result = export_mod.export(page, to="html", project_root=root)

    assert result.is_file()
    assert len(calls) == 1
    cmd = calls[0]
    assert "--resource-path" in cmd
    idx = cmd.index("--resource-path")
    assert cmd[idx + 1] == str(page.parent)
    assert cmd[idx + 1] != str(page.parent.parent)  # não aponta pro projeto inteiro


def test_export_recusa_sobrescrever_sem_force(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A guarda tem que descender de ``WriteError``/``PrumoError`` — não do
    ``FileExistsError`` builtin — senão ``core/cli_op.cli_run`` não a captura
    e o usuário toma traceback cru (regressão de CLI achada na revisão da
    Task 8, corrigida aqui)."""
    root, page = _fake_project(tmp_path)
    _patch_export_seams(monkeypatch, tmp_path)
    out = root / "build" / "exports" / "pagina.docx"
    out.parent.mkdir(parents=True)
    out.write_bytes(b"conteudo do coautor")

    with pytest.raises(export_mod.OutputExistsError) as exc:
        export_mod.export(page, to="docx", out=out, project_root=root)
    assert isinstance(exc.value, WriteError)
    assert "--force" in str(exc.value)
    assert out.read_bytes() == b"conteudo do coautor"  # nao mexeu no arquivo


def test_export_sobrescreve_com_force(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root, page = _fake_project(tmp_path)
    _patch_export_seams(monkeypatch, tmp_path)
    out = root / "build" / "exports" / "pagina.docx"
    out.parent.mkdir(parents=True)
    out.write_bytes(b"conteudo antigo")
    calls: list[list[str]] = []
    fake = _fake_run_writing_output_flag([_docx_bytes_for_export_wiring(tmp_path, [])], calls)
    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake)

    result = export_mod.export(page, to="docx", out=out, project_root=root, force=True)

    assert result == out
    assert len(calls) == 1
