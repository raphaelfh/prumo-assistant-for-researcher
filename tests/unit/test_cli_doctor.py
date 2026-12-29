"""Integration tests do prumo doctor com seção de dependências externas."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from par.cli import _resolve_template_dir, app
from par.core import scaffold
from par.core.deps import DepStatus


@pytest.fixture(autouse=True)
def _checklists_em_dia() -> Iterator[None]:
    """Tira o relógio destes testes: nenhum deles é sobre a validade das checklists.

    O `doctor` lê `guidelines_reviewed` das skills reais do plugin e compara com a
    data de hoje. Sem isto, a suíte inteira reprova no dia em que uma checklist
    passa de 180 dias. A regra em si é coberta em `tests/unit/core/test_skills.py`.
    """
    with patch("par.core.skills.stale_guideline_warnings", return_value=[]):
        yield


runner = CliRunner()


def _project(tmp_path: Path) -> Path:
    """Projeto no padrão ATUAL: layout por escopo + núcleo mínimo presente.

    O núcleo (`scaffold.REQUIRED_BASE_FILES`) entra copiado do `pj_base` real,
    não escrito à mão: as rules são comparadas por CONTEÚDO pelo
    `[fora_do_padrao]`, então um corpo inventado aqui reportaria drift em
    todo teste e esconderia o que o check deveria pegar.
    """
    pj = tmp_path / "pj_x"
    (pj / ".claude" / "rules").mkdir(parents=True)
    (pj / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
    (pj / ".claude" / "skills").mkdir()
    (pj / "docs" / "references").mkdir(parents=True)
    base = _resolve_template_dir()
    for rel in scaffold.REQUIRED_BASE_FILES:
        dst = pj / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes((base / rel).read_bytes())
    return pj


def test_doctor_json_includes_external_deps(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    fake = [
        DepStatus(name="qmd", present=True, required_by=["wiki-query"], detail="ok", hint=""),
        DepStatus(
            name="zotero",
            present=False,
            required_by=["paper connect"],
            detail="down",
            hint="abra o Zotero",
        ),
    ]
    with patch("par.cli.check_external_deps", return_value=fake):
        result = runner.invoke(app, ["doctor", str(pj), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    names = {d["name"] for d in payload["external_deps"]}
    assert names == {"qmd", "zotero"}


def test_doctor_missing_dep_does_not_fail_exit_code(tmp_path: Path) -> None:
    """Dep externa ausente é informativa: não derruba o exit code (só estrutura derruba)."""
    pj = _project(tmp_path)
    fake = [
        DepStatus(
            name="qmd", present=False, required_by=["wiki-query"], detail="missing", hint="instale"
        ),
    ]
    with patch("par.cli.check_external_deps", return_value=fake):
        result = runner.invoke(app, ["doctor", str(pj), "--json"])
    # estrutura do projeto está OK → exit 0 mesmo com qmd ausente
    assert result.exit_code == 0, result.output


def test_doctor_human_output_shows_missing_dep_hint(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    fake = [
        DepStatus(
            name="qmd",
            present=False,
            required_by=["wiki-query"],
            detail="qmd não está no PATH",
            hint="bun install -g @tobilu/qmd",
        ),
    ]
    with patch("par.cli.check_external_deps", return_value=fake):
        result = runner.invoke(app, ["doctor", str(pj)])
    assert "qmd" in result.output
    assert "bun install -g @tobilu/qmd" in result.output


def test_doctor_flags_broken_zettlr_profile(tmp_path: Path) -> None:
    import yaml

    pj = _project(tmp_path)
    profile = pj / "docs" / "templates" / "prumo-docx.yaml"
    profile.parent.mkdir(parents=True, exist_ok=True)
    profile.write_text(
        yaml.safe_dump({"reader": "markdown", "writer": "docx", "filters": ["/nao/existe.lua"]}),
        encoding="utf-8",
    )
    with patch("par.cli.check_external_deps", return_value=[]):
        result = runner.invoke(app, ["doctor", str(pj)])
    assert result.exit_code == 1
    assert "prumo write zettlr-profile" in result.output


def test_doctor_silent_when_no_zettlr_profile(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    with patch("par.cli.check_external_deps", return_value=[]):
        result = runner.invoke(app, ["doctor", str(pj)])
    assert result.exit_code == 0, result.output


def test_doctor_avisa_bib_placeholder(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    (pj / "docs" / "references" / "_references.bib").write_text(
        "% Bibliografia do projeto — formato Better BibTeX (BBT).\n%\n% Fluxo...\n",
        encoding="utf-8",
    )
    with patch("par.cli.check_external_deps", return_value=[]):
        result = runner.invoke(app, ["doctor", str(pj), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert any("prumo paper connect" in w for w in payload["warnings"])


def test_doctor_sem_aviso_com_bib_real(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    (pj / "docs" / "references" / "_references.bib").write_text(
        "@article{x2020,\n  title = {T},\n}\n", encoding="utf-8"
    )
    with patch("par.cli.check_external_deps", return_value=[]):
        result = runner.invoke(app, ["doctor", str(pj), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    # Só o aviso de bib importa aqui; o `project_context.md` do template
    # nasce em branco e tem aviso próprio, coberto em teste separado.
    assert not any("_references.bib" in w for w in payload["warnings"])


def test_doctor_acusa_project_guide_ausente(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    (pj / "docs" / "project_guide.md").unlink()
    result = runner.invoke(app, ["doctor", str(pj), "--json"])
    payload = json.loads(result.stdout)
    assert any("docs/project_guide.md" in i for i in payload["issues"])


def test_doctor_acusa_references_ressuscitado_pelo_zotero(tmp_path: Path) -> None:
    root = _project(tmp_path)
    (root / "references").mkdir()
    result = runner.invoke(app, ["doctor", str(root), "--json"])
    assert "references_ressuscitado" in result.stdout


# ---------------------------------------------------------------------------
# Empacotamento (ADR-0027)
# ---------------------------------------------------------------------------


def test_doctor_acusa_projeto_com_codigo_e_sem_build_system(tmp_path: Path) -> None:
    """O caso que motivou a ADR-0027: `src/` com código, pyproject sem
    `[build-system]`, e notebooks recorrendo a `sys.path.insert`."""
    pj = _project(tmp_path)
    (pj / "pyproject.toml").write_text(
        '[project]\nname = "pj_x"\nversion = "0.1.0"\n', encoding="utf-8"
    )
    (pj / "src" / "x").mkdir(parents=True)
    (pj / "src" / "x" / "prep.py").write_text("x = 1\n", encoding="utf-8")

    result = runner.invoke(app, ["doctor", str(pj), "--json"])

    assert result.exit_code == 1
    payload = json.loads(result.stdout)
    assert payload["ok"] is False
    assert any("projeto_nao_instalavel" in i for i in payload["issues"])


def test_doctor_nao_opina_sobre_projeto_sem_o_modulo_code(tmp_path: Path) -> None:
    """`pj_*` de revisão sistemática não tem código — o doctor fica quieto."""
    pj = _project(tmp_path)

    result = runner.invoke(app, ["doctor", str(pj), "--json"])

    payload = json.loads(result.stdout)
    assert not any("projeto_nao_instalavel" in i for i in payload["issues"])
    assert not any("sys_path_hack" in i for i in payload["issues"])


def test_doctor_reprova_dado_versionavel(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    issue = "[dado_versionavel] fake"
    with (
        patch("par.cli.check_external_deps", return_value=[]),
        patch("par.cli.safe_outputs_issues", return_value=[issue]),
    ):
        result = runner.invoke(app, ["doctor", str(pj), "--json"])
    assert result.exit_code == 1, result.output
    assert issue in json.loads(result.stdout)["issues"]


def _doctor(pj: Path) -> dict[str, list[str]]:
    with patch("par.cli.check_external_deps", return_value=[]):
        res = runner.invoke(app, ["doctor", str(pj), "--json"])
    out: dict[str, list[str]] = json.loads(res.stdout)
    return out


def test_doctor_acusa_bloco_de_regras_desatualizado(tmp_path: Path) -> None:
    """Config editada sem `prumo update`: o agente ainda lê o valor antigo (ADR-0046)."""
    pj = _project(tmp_path)
    (pj / "AGENTS.md").write_bytes((_resolve_template_dir() / "AGENTS.md").read_bytes())
    assert not [i for i in _doctor(pj)["issues"] if "[fora_do_padrao]" in i]

    (pj / ".claude" / "pj_config.toml").write_text(
        "[safe_outputs]\nmin_cell = 10\n", encoding="utf-8"
    )

    fora = [i for i in _doctor(pj)["issues"] if "[fora_do_padrao]" in i]
    assert len(fora) == 1 and "AGENTS.md" in fora[0] and "prumo update" in fora[0]


def test_doctor_avisa_celula_minima_baixa_sem_reprovar(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    (pj / ".claude" / "pj_config.toml").write_text(
        "[safe_outputs]\nmin_cell = 3\n", encoding="utf-8"
    )
    out = _doctor(pj)
    assert [w for w in out["warnings"] if "[celula_minima_baixa]" in w]
    assert not [i for i in out["issues"] if "celula_minima" in i]

    (pj / ".claude" / "pj_config.toml").write_text(
        "[safe_outputs]\nmin_cell = 3\npatient_data = false\n", encoding="utf-8"
    )
    assert not [w for w in _doctor(pj)["warnings"] if "[celula_minima_baixa]" in w]


def test_doctor_reprova_config_invalida_com_a_correcao(tmp_path: Path) -> None:
    pj = _project(tmp_path)
    (pj / ".claude" / "pj_config.toml").write_text(
        '[interaction]\nlanguage = "fr"\n', encoding="utf-8"
    )
    invalida = [i for i in _doctor(pj)["issues"] if "[config_invalida]" in i]
    assert len(invalida) == 1 and "interaction.language" in invalida[0]


def _doctor_with_link_check(tmp_path: Path, state: str) -> dict[str, object]:
    from par.domains.paper.linkcheck import LinkCheck

    pj = _project(tmp_path)
    (pj / "docs" / "references" / "_references.bib").write_text(
        "@article{x2020,\n  title = {T},\n}\n", encoding="utf-8"
    )
    check = LinkCheck(state, f"frase {state}")  # type: ignore[arg-type]
    with (
        patch("par.cli.check_external_deps", return_value=[]),
        patch("par.cli.check_link", return_value=check),
    ):
        result = runner.invoke(app, ["doctor", str(pj), "--json"])
    assert result.exit_code == 0, result.output
    payload: dict[str, object] = json.loads(result.stdout)
    return payload


def test_doctor_avisa_vinculo_divergente(tmp_path: Path) -> None:
    payload = _doctor_with_link_check(tmp_path, "drift")
    assert "frase drift" in payload["warnings"]  # type: ignore[operator]
    assert payload["zotero_link"] == {
        "state": "drift",
        "detail": "frase drift",
        "only_zotero": 0,
        "only_bib": 0,
    }


def test_doctor_cala_vinculo_ok_e_zotero_fechado(tmp_path: Path) -> None:
    for state in ("ok", "unreachable"):
        payload = _doctor_with_link_check(tmp_path / state, state)
        assert f"frase {state}" not in payload["warnings"]  # type: ignore[operator]


def test_doctor_acusa_notebook_fora_do_lugar_e_avisa_cabecalho(tmp_path: Path) -> None:
    """ADR-0047: issue estrutural com o `git mv`; cabeçalho incompleto só avisa."""
    pj = tmp_path / "pj_demo"
    assert runner.invoke(app, ["init", str(pj), "--json"]).exit_code == 0
    (pj / "solto.ipynb").write_text("{}", encoding="utf-8")
    nb = pj / "notebooks" / "principal"
    nb.mkdir(parents=True)
    (nb / "00_a.py").write_text("import marimo\napp = marimo.App()\n", encoding="utf-8")

    res = runner.invoke(app, ["doctor", str(pj), "--json"])
    payload = json.loads(res.stdout)
    assert res.exit_code == 1
    assert any("`git mv solto.ipynb notebooks/principal/`" in i for i in payload["issues"])
    assert any("[notebook_indice_desatualizado]" in i for i in payload["issues"])
    assert any("[notebook_sem_cabecalho]" in w for w in payload["warnings"])


def test_doctor_diz_como_atualizar_no_antigravity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pj = _project(tmp_path)
    root = tmp_path / ".gemini" / "config" / "plugins" / "par"
    root.mkdir(parents=True)
    monkeypatch.setattr("par.core.paths._PLUGIN_ROOT", root)
    with patch("par.cli.check_external_deps", return_value=[]):
        result = runner.invoke(app, ["doctor", str(pj)])
    assert result.exit_code == 0, result.output
    assert "Antigravity: plugin em" in result.output


def test_doctor_com_config_toml_invalido_e_vinculo_gravado(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Base inválida (ADR-0051) sai na linha `zotero`, não derruba o doctor no `check_link`."""
    from par.domains.paper import link
    from par.domains.paper.schemas.v1 import ZoteroLink

    pj = _project(tmp_path)
    link.write_link(
        pj,
        ZoteroLink(
            library="My Library",
            library_id=1,
            collection="Item A",
            collection_key="AAA",
            linked_at="2026-01-01",
            source="connect",
        ),
    )
    xdg = tmp_path / "xdg"
    (xdg / "prumo").mkdir(parents=True)
    (xdg / "prumo" / "config.toml").write_text('[zotero]\nbase = "127.0.0.1:23119"\n', "utf-8")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(xdg))
    result = runner.invoke(app, ["doctor", str(pj), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    (zot,) = [d for d in payload["external_deps"] if d["name"] == "zotero"]
    assert "config.toml" in zot["detail"]
