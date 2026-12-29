"""Integration tests: `prumo update` reflui o `pj_base` num projeto vivo."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from par.cli import app

runner = CliRunner()


def _init(target: Path) -> None:
    res = runner.invoke(app, ["init", str(target), "--json"])
    assert res.exit_code == 0, res.output


def test_update_restaura_arquivo_do_nucleo_apagado(tmp_path: Path) -> None:
    pj = tmp_path / "pj_demo"
    _init(pj)
    (pj / "docs" / "project_guide.md").unlink()

    res = runner.invoke(app, ["update", str(pj), "--json"])

    assert res.exit_code == 0, res.output
    assert (pj / "docs" / "project_guide.md").is_file()
    payload = json.loads(res.output)
    assert "docs/project_guide.md" in payload["copied"]


def test_update_aplica_o_nome_do_projeto_no_que_copia(tmp_path: Path) -> None:
    """Mesmo tratamento do `init`: o README recriado leva o nome real, não `pj_<NOME>`."""
    pj = tmp_path / "pj_xyz"
    _init(pj)
    (pj / "README.md").unlink()

    res = runner.invoke(app, ["update", str(pj), "--json"])

    assert res.exit_code == 0, res.output
    readme = (pj / "README.md").read_text(encoding="utf-8")
    assert "pj_xyz" in readme
    assert "pj_<NOME>" not in readme


def test_update_nao_injeta_escopo_do_template(tmp_path: Path) -> None:
    """A armadilha do desenho: o `pj_base` traz `docs/studies/principal/`, e
    recopiá-lo num projeto que renomeou o escopo criaria um segundo escopo
    órfão — fazendo todo comando por-escopo passar a exigir `--scope`."""
    pj = tmp_path / "pj_demo"
    _init(pj)
    (pj / "docs" / "studies" / "principal").rename(pj / "docs" / "studies" / "01_estudo")

    res = runner.invoke(app, ["update", str(pj), "--json"])

    assert res.exit_code == 0, res.output
    assert not (pj / "docs" / "studies" / "principal").exists()
    assert [p.name for p in (pj / "docs" / "studies").iterdir()] == ["01_estudo"]


def test_update_dry_run_nao_escreve(tmp_path: Path) -> None:
    pj = tmp_path / "pj_demo"
    _init(pj)
    (pj / "docs" / "project_guide.md").unlink()

    res = runner.invoke(app, ["update", str(pj), "--dry-run", "--json"])

    assert res.exit_code == 0, res.output
    assert not (pj / "docs" / "project_guide.md").exists()
    payload = json.loads(res.output)
    assert payload["dry_run"] is True
    assert "docs/project_guide.md" in payload["missing"]


def test_update_em_projeto_no_padrao_nao_faz_nada(tmp_path: Path) -> None:
    pj = tmp_path / "pj_demo"
    _init(pj)

    res = runner.invoke(app, ["update", str(pj), "--json"])

    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["copied"] == []
    assert payload["updated"] == []


def test_update_fora_de_projeto_falha_com_instrucao(tmp_path: Path) -> None:
    res = runner.invoke(app, ["update", str(tmp_path), "--json"])
    assert res.exit_code == 1
    assert "prumo init" in res.output or "pj_config.toml" in res.output


def test_update_poe_o_import_e_o_bloco_em_projeto_sem_agents(tmp_path: Path) -> None:
    pj = tmp_path / "pj_exemplo"
    _init(pj)
    (pj / "AGENTS.md").unlink()
    (pj / "CLAUDE.md").write_text("# Guia do projeto\n", encoding="utf-8")
    doctor = runner.invoke(app, ["doctor", str(pj)]).output
    assert "não importa o" in " ".join(doctor.split())

    out = json.loads(runner.invoke(app, ["update", str(pj), "--json"]).output)

    assert out["claude_import"] == "inserted"
    assert (pj / "CLAUDE.md").read_text(encoding="utf-8") == "@AGENTS.md\n\n# Guia do projeto\n"
    assert "Saídas seguras" in (pj / "AGENTS.md").read_text(encoding="utf-8")


def test_update_leva_a_config_editada_para_o_bloco(tmp_path: Path) -> None:
    from par.core.config import set_config_values

    pj = tmp_path / "pj_exemplo"
    _init(pj)
    set_config_values(pj, {("safe_outputs", "min_cell"): 10})

    out = json.loads(runner.invoke(app, ["update", str(pj), "--json"]).output)

    assert out["project_rules"] == "updated"
    assert "Célula mínima = 10" in (pj / "AGENTS.md").read_text(encoding="utf-8")


# --- D4/A13: `.claude/settings.json` do template --------------------------------


def test_update_acrescenta_settings_ausente(tmp_path: Path) -> None:
    """pj sem `.claude/settings.json` o recebe como arquivo ausente."""
    pj = tmp_path / "pj_demo"
    _init(pj)
    settings = pj / ".claude" / "settings.json"
    settings.unlink()

    res = runner.invoke(app, ["update", str(pj), "--json"])

    assert res.exit_code == 0, res.output
    assert settings.is_file()
    payload = json.loads(res.output)
    assert ".claude/settings.json" in payload["copied"]


def test_update_nao_toca_settings_existente(tmp_path: Path) -> None:
    """Um `.claude/settings.json` próprio do pj nunca é tocado, nem com `--yes`."""
    pj = tmp_path / "pj_demo"
    _init(pj)
    settings = pj / ".claude" / "settings.json"
    proprio = b'{"permissions": {"allow": ["Bash(ls:*)"]}}\n'
    settings.write_bytes(proprio)

    res = runner.invoke(app, ["update", str(pj), "--yes", "--json"])

    assert res.exit_code == 0, res.output
    assert settings.read_bytes() == proprio


def test_update_regrava_o_indice_de_notebooks(tmp_path: Path) -> None:
    """ADR-0047: notebook acrescentado à mão entra no índice no próximo `update`."""
    pj = tmp_path / "pj_demo"
    _init(pj)
    assert runner.invoke(app, ["add", "notebook", "exploracao", "-t", str(pj)]).exit_code == 0
    extra = pj / "notebooks" / "principal" / "10_preparo.py"
    extra.write_text('"""\nPergunta: q\nEntrada: i\nSaída: o\n"""\n', encoding="utf-8")

    seco = runner.invoke(app, ["update", str(pj), "--dry-run", "--json"])
    assert seco.exit_code == 0, seco.output
    assert json.loads(seco.output)["notebook_indexes"] == ["notebooks/principal/README.md"]
    readme = pj / "notebooks" / "principal" / "README.md"
    assert "10_preparo.py" not in readme.read_text(encoding="utf-8")

    res = runner.invoke(app, ["update", str(pj), "--json"])
    assert res.exit_code == 0, res.output
    assert "10_preparo.py" in readme.read_text(encoding="utf-8")


def test_update_avisa_quando_a_celula_minima_sai_pelo_default_novo(tmp_path: Path) -> None:
    """Projeto que tinha a regra por default não a perde calado (ADR-0055)."""
    from par.core.config import set_config_values
    from par.core.project_rules import sync_project_rules

    pj = tmp_path / "pj_antigo"
    _init(pj)
    config = (pj / ".claude" / "pj_config.toml").read_text(encoding="utf-8")
    set_config_values(pj, {("safe_outputs", "min_cell"): 5})
    sync_project_rules(pj)  # o bloco de antes: célula mínima 5
    (pj / ".claude" / "pj_config.toml").write_text(config, encoding="utf-8")

    res = runner.invoke(app, ["update", str(pj)])

    assert res.exit_code == 0, res.output
    saida = " ".join(res.output.split())
    assert "ATENÇÃO" in saida and "identifiable = true" in saida
    assert "ATENÇÃO" not in runner.invoke(app, ["update", str(pj)]).output
