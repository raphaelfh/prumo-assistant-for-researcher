"""Integration tests para `prumo write *` (prep/draft)."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from par.cli import app
from par.domains.write import export

runner = CliRunner()


def _last_json(stdout: str) -> dict[str, object]:
    last: dict[str, object] | None = None
    for line in stdout.splitlines():
        try:
            last = json.loads(line)
        except json.JSONDecodeError:
            continue
    assert last is not None, f"nenhum JSON na saída: {stdout!r}"
    return last


def _pj_with_scope(tmp_path: Path, slug: str = "principal") -> tuple[Path, Path]:
    """Raiz do projeto (`.claude/pj_config.toml`) + escopo `docs/studies/<slug>/`.

    `prep`/`draft` resolvem escopo via `pj_layout.find_scope_root` a partir de
    `--path` — precisam de um caminho de verdade dentro de `docs/studies/`,
    não só de `pj/docs/` (ADR-0022)."""
    pj = tmp_path / "pj_demo"
    (pj / ".claude").mkdir(parents=True)
    (pj / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
    scope = pj / "docs" / "studies" / slug
    for sub in ("notes", "writing", "decisions"):
        (scope / sub).mkdir(parents=True)
    return pj, scope


def test_write_prep_emits_inputs_and_template(tmp_path: Path) -> None:
    _pj, scope = _pj_with_scope(tmp_path)
    result = runner.invoke(
        app, ["write", "prep", "--kind", "paper", "--path", str(scope), "--json"]
    )
    assert result.exit_code == 0, result.output
    out = _last_json(result.stdout)
    assert "inputs" in out
    assert "template_path" in out
    assert out["template_source"] == "plugin_default"
    assert out["guides"] == []
    assert out["knowledge"] == []


def test_write_prep_e_list_templates_com_pasta_do_usuario(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Pasta do usuário sintética (ADR-0045): template e guia chegam ao JSON."""
    pj, scope = _pj_with_scope(tmp_path)
    root = tmp_path / "xdg" / "prumo"
    (root / "templates").mkdir(parents=True)
    (root / "templates" / "paper.md").write_text(
        "# Template sintético de teste\n", encoding="utf-8"
    )
    (root / "guides" / "paper").mkdir(parents=True)
    (root / "guides" / "paper" / "estilo.md").write_text("Guia sintética\n", encoding="utf-8")
    (root / "analise").mkdir()
    (root / "analise" / "cox.md").write_text("# Cox (sintético)\n", encoding="utf-8")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))

    result = runner.invoke(
        app, ["write", "prep", "--kind", "paper", "--path", str(scope), "--json"]
    )
    assert result.exit_code == 0, result.output
    out = _last_json(result.stdout)
    assert out["template_source"] == "user_dir"
    assert out["guides"] == [str(root / "guides" / "paper" / "estilo.md")]
    assert out["knowledge"] == [
        {"path": str(root / "analise" / "cox.md"), "title": "Cox (sintético)"}
    ]

    listed = runner.invoke(app, ["write", "list-templates", str(pj), "--json"])
    assert listed.exit_code == 0, listed.output
    templates = _last_json(listed.stdout)
    assert templates["paper"]["user_dir"] == str(root / "templates" / "paper.md")  # type: ignore[index]
    assert templates["statistics"]["user_dir"] is None  # type: ignore[index]


def test_write_prep_sem_path_da_raiz_do_projeto(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Regressão (Crítico #2 da review final): as 5 skills que chamam `write prep`
    e `write draft` NÃO passam `--path` — rodam do cwd do agente, que é a raiz
    do pj_*. Num `prumo init` novo (escopo único `principal`) isso saía com
    exit 1 antes de `find_scope_root` ganhar o fallback de escopo único."""
    pj, scope = _pj_with_scope(tmp_path)
    monkeypatch.chdir(pj)
    result = runner.invoke(app, ["write", "prep", "--kind", "paper", "--json"])
    assert result.exit_code == 0, result.output
    out = _last_json(result.stdout)
    assert "inputs" in out
    assert "template_path" in out

    draft = runner.invoke(
        app,
        [
            "write",
            "draft",
            "--kind",
            "paper",
            "--mode",
            "drafts",
            "--date",
            "2026-06-14",
            "--slug",
            "rwe-paper",
            "--json",
        ],
        input="# Paper\n\n## Introduction\n\nTexto.",
    )
    assert draft.exit_code == 0, draft.output
    written = Path(str(_last_json(draft.stdout)["output_path"]))
    assert written.parent == scope / "writing"


def test_write_prep_com_varios_escopos_exige_escolha(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ambiguidade real não é resolvida em silêncio: a mensagem traz os slugs."""
    pj, _scope = _pj_with_scope(tmp_path, "artigo-a")
    for sub in ("notes", "writing", "decisions"):
        (pj / "docs" / "studies" / "artigo-b" / sub).mkdir(parents=True)
    monkeypatch.chdir(pj)
    result = runner.invoke(app, ["write", "prep", "--kind", "paper"])
    assert result.exit_code == 1
    assert "artigo-a" in result.output
    assert "artigo-b" in result.output


def test_write_prep_invalid_kind_fails(tmp_path: Path) -> None:
    pj = tmp_path / "pj_demo"
    (pj / "docs").mkdir(parents=True)
    result = runner.invoke(app, ["write", "prep", "--kind", "bogus", "--path", str(pj)])
    assert result.exit_code == 1
    assert "--kind" in result.output


def test_write_draft_drafts_mode_writes_file(tmp_path: Path) -> None:
    _pj, scope = _pj_with_scope(tmp_path)
    draft = "# Paper\n\n## Introduction\n\nReal-world evidence."
    result = runner.invoke(
        app,
        [
            "write",
            "draft",
            "--kind",
            "paper",
            "--mode",
            "drafts",
            "--date",
            "2026-06-14",
            "--slug",
            "rwe-paper",
            "--sections",
            '["Introduction"]',
            "--path",
            str(scope),
            "--json",
        ],
        input=draft,
    )
    assert result.exit_code == 0, result.output
    out = _last_json(result.stdout)
    written = Path(str(out["output_path"]))
    assert written.exists()
    assert "Real-world evidence." in written.read_text(encoding="utf-8")


def test_write_draft_invalid_mode_fails(tmp_path: Path) -> None:
    pj = tmp_path / "pj_demo"
    (pj / "docs").mkdir(parents=True)
    result = runner.invoke(
        app,
        [
            "write",
            "draft",
            "--kind",
            "paper",
            "--mode",
            "bogus",
            "--date",
            "2026-06-14",
            "--slug",
            "x",
            "--path",
            str(pj),
        ],
        input="conteúdo",
    )
    assert result.exit_code == 1
    assert "--mode" in result.output


def test_write_draft_into_mode_inserts_block(tmp_path: Path) -> None:
    pj, scope = _pj_with_scope(tmp_path)
    target = pj / "docs" / "existing.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("# Existing\n\nSome intro.\n", encoding="utf-8")
    result = runner.invoke(
        app,
        [
            "write",
            "draft",
            "--kind",
            "paper",
            "--mode",
            "into",
            "--into",
            str(target),
            "--section",
            "Methods",
            "--date",
            "2026-06-14",
            "--slug",
            "x",
            "--path",
            str(scope),
            "--json",
        ],
        input="Methods content here.",
    )
    assert result.exit_code == 0, result.output
    out = _last_json(result.stdout)
    assert Path(str(out["output_path"])) == target
    text = target.read_text(encoding="utf-8")
    assert "write:begin kind=paper section=Methods" in text
    assert "Methods content here." in text


def test_write_draft_invalid_kind_fails(tmp_path: Path) -> None:
    pj = tmp_path / "pj_demo"
    (pj / "docs").mkdir(parents=True)
    result = runner.invoke(
        app,
        [
            "write",
            "draft",
            "--kind",
            "bogus",
            "--mode",
            "drafts",
            "--date",
            "2026-06-14",
            "--slug",
            "x",
            "--path",
            str(pj),
        ],
        input="conteúdo",
    )
    assert result.exit_code == 1
    assert "--kind" in result.output


def _pj_with_bib(tmp_path: Path) -> tuple[Path, Path]:
    pj = tmp_path / "pj_demo"
    (pj / "docs" / "references").mkdir(parents=True)
    (pj / "docs" / "references" / "_references.bib").write_text("@article{k2020, title={T}}\n")
    page = pj / "docs" / "p.md"
    # `docs/references` acima já cria `docs` como efeito colateral — sem
    # `exist_ok=True` esta chamada batia em `FileExistsError` (mesmo bug
    # pré-existente já corrigido em `_fake_project`, de
    # test_export_docx_validation.py, na Task 8).
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("Texto.\n")
    return pj, page


def _pj_with_root(tmp_path: Path) -> tuple[Path, Path]:
    """`_pj_with_bib` + sentinela de projeto (`.claude/pj_config.toml`).

    Os testes de guarda de sobrescrita abaixo chamam `export.export`/
    `export.compose` DE VERDADE via CLI (sem mock da função inteira, senão
    não provariam a fiação `--force` → `force=`). Sem o sentinel,
    `pj_layout.find_pj_root` (chamado quando a fachada não passa
    `project_root`, o caso real do CLI) levanta `PjRootNotFoundError` antes
    de a guarda entrar em jogo."""
    pj, page = _pj_with_bib(tmp_path)
    (pj / ".claude").mkdir(parents=True, exist_ok=True)
    (pj / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
    return pj, page


def _stub_pandoc_seams(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Mocka só os seams externos (binário, CSL, subprocess) — a guarda de
    sobrescrita e o resto de `export()` rodam de verdade.
    `--to html` evita a validação estrutural do zip docx, mantendo o teste
    focado na guarda."""
    csl = tmp_path / "apa.csl"
    csl.write_text("<style/>")
    monkeypatch.setattr(export, "_check_pandoc", lambda: "pandoc")
    monkeypatch.setattr(export, "resolve_csl", lambda style: csl)

    def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        output_flags = [a for a in cmd if a.startswith("--output=")]
        if output_flags:
            target = Path(output_flags[0].split("=", 1)[1])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("<html>ok</html>")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr("par.domains.write.export.subprocess.run", fake_run)


def _flat(output: str) -> str:
    """Desfaz a quebra de linha do Rich (80 colunas no ``CliRunner``)."""
    return " ".join(output.split())


def test_write_export_docx_prints_first_use_note(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """O docx já sai formatado, então a nota não manda dar Refresh."""
    pj, page = _pj_with_bib(tmp_path)
    fake_out = pj / "build" / "exports" / "p.docx"
    monkeypatch.setattr("par.domains.write.cli.export.export", lambda **kw: fake_out)
    result = runner.invoke(app, ["write", "export", str(page), "--to", "docx"])
    assert result.exit_code == 0, result.output
    saida = _flat(result.output)
    assert "O docx serve" in saida
    assert "use Zotero → Refresh" not in saida


def test_write_export_warning_goes_to_console(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """O aviso de vínculo que o domínio manda por ``on_warning`` sai em
    ``console.warn`` (ADR-0037, B1)."""
    pj, page = _pj_with_bib(tmp_path)
    fake_out = pj / "build" / "exports" / "p.docx"

    def fake(**kw: Any) -> Path:
        kw["on_warning"]("aviso teste")
        return fake_out

    monkeypatch.setattr("par.domains.write.cli.export.export", fake)
    result = runner.invoke(app, ["write", "export", str(page), "--to", "docx"])
    assert result.exit_code == 0, result.output
    assert "⚠ aviso teste" in _flat(result.output)


def test_write_export_json_carries_warnings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj, page = _pj_with_bib(tmp_path)
    fake_out = pj / "build" / "exports" / "p.docx"

    def fake(**kw: Any) -> Path:
        kw["on_warning"]("aviso teste")
        return fake_out

    monkeypatch.setattr("par.domains.write.cli.export.export", fake)
    result = runner.invoke(app, ["write", "export", str(page), "--to", "docx", "--json"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["warnings"] == ["aviso teste"]


def test_write_export_json_warnings_empty_without_warning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj, page = _pj_with_bib(tmp_path)
    fake_out = pj / "build" / "exports" / "p.docx"
    monkeypatch.setattr("par.domains.write.cli.export.export", lambda **kw: fake_out)
    result = runner.invoke(app, ["write", "export", str(page), "--to", "docx", "--json"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["warnings"] == []


def test_write_export_html_omits_first_use_note(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj, page = _pj_with_bib(tmp_path)
    fake_out = pj / "build" / "exports" / "p.html"
    monkeypatch.setattr("par.domains.write.cli.export.export", lambda **kw: fake_out)
    result = runner.invoke(app, ["write", "export", str(page), "--to", "html"])
    assert result.exit_code == 0, result.output
    assert "O docx serve" not in result.output


@pytest.mark.parametrize(
    "exc", [export.CorruptDocxError, export.MissingBibliographyPlaceholderError]
)
def test_write_error_paths_show_clean_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    exc: type[RuntimeError],
) -> None:
    """Contrato de erro dos comandos docx: exceção de domínio em `_EXPORT_CATCHES`
    vira exit 1 + mensagem pt-BR limpa, nunca traceback."""
    _pj, page = _pj_with_bib(tmp_path)

    def _boom(**kw: object) -> Path:
        raise exc("mensagem teste")

    monkeypatch.setattr("par.domains.write.cli.export.export", _boom)
    result = runner.invoke(app, ["write", "export", str(page), "--to", "docx"])
    assert result.exit_code == 1
    assert "mensagem teste" in result.output
    assert "Traceback" not in result.output


def test_write_export_twice_without_force_fails_cleanly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Achado da revisão da Task 8: `export_command` não passava `force=`
    nem tinha flag `--force`, e a guarda levantava `FileExistsError` cru
    (não é `PrumoError`) — todo re-export de rotina quebrava com traceback.
    Roda `export.export` DE VERDADE (só os seams externos são mockados) pra
    provar a fiação ponta a ponta: exit code de erro, sem traceback, com o
    `--force` de saída, e sem mexer no arquivo existente."""
    pj, page = _pj_with_root(tmp_path)
    out = pj / "build" / "exports" / "p.html"
    out.parent.mkdir(parents=True)
    out.write_bytes(b"conteudo do coautor")
    _stub_pandoc_seams(monkeypatch, tmp_path)

    result = runner.invoke(app, ["write", "export", str(page), "--to", "html"])

    assert result.exit_code != 0
    assert "Traceback" not in result.output
    assert "--force" in result.output
    assert out.read_bytes() == b"conteudo do coautor"


def test_write_export_force_overwrites_existing_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj, page = _pj_with_root(tmp_path)
    out = pj / "build" / "exports" / "p.html"
    out.parent.mkdir(parents=True)
    out.write_bytes(b"conteudo antigo")
    _stub_pandoc_seams(monkeypatch, tmp_path)

    result = runner.invoke(app, ["write", "export", str(page), "--to", "html", "--force"])

    assert result.exit_code == 0, result.output
    assert out.read_bytes() == b"<html>ok</html>"


def test_zettlr_export_entry_nao_existe() -> None:
    """O console script `prumo-zettlr-export` saiu na 0.71.0 (Spec A, A10)."""
    from par.domains.write import cli as write_cli

    assert not hasattr(write_cli, "zettlr_export_entry")


def test_pyproject_sem_console_script_do_zettlr() -> None:
    import tomllib

    pyproject = Path(__file__).resolve().parents[3] / "pyproject.toml"
    scripts = tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]["scripts"]
    assert "prumo-zettlr-export" not in scripts


def test_zettlr_profile_mensagem_cita_o_filtro_no_projeto(tmp_path: Path) -> None:
    (tmp_path / "docs" / "references").mkdir(parents=True)
    (tmp_path / "docs" / "references" / "_references.bib").write_text("")

    result = runner.invoke(app, ["write", "zettlr-profile", "--path", str(tmp_path)])

    assert result.exit_code == 0, result.output
    out = " ".join(result.output.split())
    assert "docs/templates/zotero_live_docx.lua" in out
    assert "não precisa reimportar" in out


def test_export_command_reports_citekey_error_cleanly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from par.domains.write.export import ZoteroCitekeyNotFoundError

    page = tmp_path / "draft.md"
    page.write_text("x")

    def fake_export(**kwargs: object) -> Path:
        raise ZoteroCitekeyNotFoundError(
            "1 citekey(s) não existem no .bib: ghost2020. Confira a grafia."
        )

    monkeypatch.setattr("par.domains.write.cli.export.export", fake_export)
    monkeypatch.setattr("par.domains.write.cli.export.detect_project_root", lambda p: tmp_path)
    result = runner.invoke(app, ["write", "export", str(page), "--to", "docx"])
    assert result.exit_code == 1
    assert "ghost2020" in result.output
    assert "Traceback" not in result.output
