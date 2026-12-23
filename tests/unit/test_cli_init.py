"""Integration test: ``prumo init`` cria estrutura completa do pj_*."""

from __future__ import annotations

import json
import re
from pathlib import Path

from typer.testing import CliRunner

from par.cli import app
from par.core.paths import resolve_resource

runner = CliRunner()


def _project(tmp_path: Path) -> Path:
    """Raiz do projeto no layout ATUAL: só o marcador `.claude/pj_config.toml`."""
    root = tmp_path / "pj_x"
    (root / ".claude").mkdir(parents=True)
    (root / ".claude" / "pj_config.toml").write_text("", encoding="utf-8")
    (root / "docs").mkdir(parents=True, exist_ok=True)
    return root


def _scope(root: Path, slug: str) -> Path:
    """Escopo `docs/studies/<slug>/{notes,writing,decisions}`."""
    scope = root / "docs" / "studies" / slug
    for sub in ("notes", "writing", "decisions"):
        (scope / sub).mkdir(parents=True)
    return scope


def test_init_creates_project_structure(tmp_path: Path) -> None:
    target = tmp_path / "pj_demo"
    result = runner.invoke(
        app,
        ["init", str(target), "--json"],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["project"] == str(target.resolve())
    assert payload["version"]
    assert "integrations" not in payload
    # Skills e agents vêm do plugin; o init não copia nada para o pj (A11).
    assert not (target / ".claude" / "skills").exists()
    assert not (target / ".claude" / "agents").exists()

    # Estrutura essencial existe
    assert (target / "CLAUDE.md").is_file()
    assert (target / "docs" / "_index.md").is_file()
    assert (target / "docs" / "references" / "_references.bib").is_file()
    assert (target / ".claude" / "pj_config.toml").is_file()


def test_init_rejeita_flag_integration(tmp_path: Path) -> None:
    """A11/A12: `--integration` saiu junto com o pacote `integrations/`."""
    target = tmp_path / "pj_demo"
    result = runner.invoke(app, ["init", str(target), "--integration", "claude_code"])
    assert result.exit_code == 2


def test_init_proximos_passos_pedem_sessao_nova(tmp_path: Path) -> None:
    target = tmp_path / "pj_demo"
    result = runner.invoke(app, ["init", str(target), "--yes"])
    assert result.exit_code == 0, result.output
    out = " ".join(result.output.split())
    assert "Abra uma sessão nova do Claude Code dentro de" in out
    assert "/par:start" in out
    assert "No Claude Code, comece por" not in out


def test_par_nao_exporta_integration_error() -> None:
    import par

    assert not hasattr(par, "IntegrationError")
    assert "IntegrationError" not in par.__all__


def test_init_substitutes_name_placeholders(tmp_path: Path) -> None:
    """Projeto novo carrega o nome real — nada de ``pj-NOME`` residual.

    Bug histórico: o pyproject ficava ``name = "pj-NOME"`` e o PyCharm/uv
    exibia o placeholder em vez do nome do projeto (o pyproject.toml migrou
    pro módulo `code` — ver ``test_add_code_substitutes_project_name``)."""
    target = tmp_path / "pj_demo"
    result = runner.invoke(app, ["init", str(target), "--json"])
    assert result.exit_code == 0, result.output

    assert (target / "README.md").read_text(encoding="utf-8").startswith("# pj_demo")
    leftovers = [
        str(p.relative_to(target))
        for p in target.rglob("*")
        if p.is_file()
        and ".git" not in p.parts
        and "NOME" in p.read_text(encoding="utf-8", errors="ignore")
    ]
    assert leftovers == []


def test_init_refuses_existing_dir_with_content_without_flag(tmp_path: Path) -> None:
    target = tmp_path / "pj_existing"
    target.mkdir()
    (target / "preexisting.txt").write_text("keep me")
    result = runner.invoke(app, ["init", str(target), "--yes"])
    assert result.exit_code != 0
    # Rich pode quebrar linha se o terminal for estreito (CI roda em ~80 cols).
    # Normalizar whitespace antes de buscar o trecho canônico.
    out = " ".join(result.output.split())
    assert "já existe" in out


def test_init_merge_preserves_existing_files(tmp_path: Path) -> None:
    """`--merge` adiciona scaffold sem destruir arquivos do usuário."""
    target = tmp_path / "pj_demo"
    target.mkdir()
    custom = target / "my_notebook.ipynb"
    custom.write_text("custom user content")

    result = runner.invoke(app, ["init", str(target), "--merge", "--json"])
    assert result.exit_code == 0, result.output

    # Arquivo customizado preservado.
    assert custom.read_text() == "custom user content"
    # Scaffold adicionado.
    assert (target / "CLAUDE.md").is_file()
    assert (target / "docs" / "_index.md").is_file()
    assert (target / "docs" / "project_guide.md").is_file()

    payload = json.loads(result.stdout)
    assert payload["mode"] == "merge"
    assert payload["files_copied"] > 0


def test_init_merge_does_not_clobber_existing_scaffold_file(tmp_path: Path) -> None:
    """Se o usuário já tem um CLAUDE.md customizado, `--merge` NÃO sobrescreve."""
    target = tmp_path / "pj_demo"
    target.mkdir()
    claude_md = target / "CLAUDE.md"
    claude_md.write_text("MY OWN CLAUDE.md — DO NOT TOUCH")

    result = runner.invoke(app, ["init", str(target), "--merge", "--json"])
    assert result.exit_code == 0, result.output
    assert claude_md.read_text() == "MY OWN CLAUDE.md — DO NOT TOUCH"

    payload = json.loads(result.stdout)
    assert payload["files_skipped"] >= 1  # ao menos o CLAUDE.md foi pulado


def test_init_merge_and_force_are_mutually_exclusive(tmp_path: Path) -> None:
    target = tmp_path / "pj_x"
    target.mkdir()
    result = runner.invoke(app, ["init", str(target), "--merge", "--force", "--json"])
    assert result.exit_code != 0
    out = " ".join(result.output.split())
    assert "mutuamente exclusivos" in out


def test_init_rejects_invalid_prefix(tmp_path: Path) -> None:
    target = tmp_path / "my_project"  # falta o prefixo srpj_/pj_
    result = runner.invoke(app, ["init", str(target), "--yes"])
    assert result.exit_code != 0


def test_init_force_overwrites_existing_content(tmp_path: Path) -> None:
    target = tmp_path / "pj_force"
    target.mkdir()
    (target / "old.txt").write_text("delete me")
    result = runner.invoke(app, ["init", str(target), "--force", "--json"])
    assert result.exit_code == 0, result.output
    assert not (target / "old.txt").exists()
    assert (target / "CLAUDE.md").is_file()
    payload = json.loads(result.stdout)
    assert payload["mode"] == "force"


def test_doctor_on_fresh_project_passes(tmp_path: Path) -> None:
    target = tmp_path / "pj_demo"
    runner.invoke(app, ["init", str(target), "--json"])
    result = runner.invoke(app, ["doctor", str(target), "--json"])
    assert result.stdout
    # Doctor pode emitir várias linhas (warnings + JSON final).
    # Pegamos a última linha JSON-parseable como o payload primário.
    last_json: dict[str, object] | None = None
    for line in result.stdout.splitlines():
        try:
            last_json = json.loads(line)
        except json.JSONDecodeError:
            continue
    assert last_json is not None
    assert "ok" in last_json
    assert "issues" in last_json


def test_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "prumo" in result.stdout


def test_doctor_runs_with_guideline_check(tmp_path) -> None:  # type: ignore[no-untyped-def]
    from typer.testing import CliRunner

    from par.cli import app

    for d in (".claude", "docs", "references"):
        (tmp_path / d).mkdir()
    result = CliRunner().invoke(app, ["doctor", str(tmp_path), "--json"])
    # Real plugin skills are fresh today, so the guideline path adds no issue;
    # the assertion is that the new code path runs without crashing.
    assert result.exit_code in (0, 1)
    assert '"project"' in result.stdout


def test_init_rejects_srpj_prefix(tmp_path: Path) -> None:
    """srpj_ deixou de ser aceito; só pj_."""
    target = tmp_path / "srpj_old"
    result = runner.invoke(app, ["init", str(target), "--yes"])
    assert result.exit_code != 0


def test_init_accepts_pj_prefix(tmp_path: Path) -> None:
    target = tmp_path / "pj_ok"
    result = runner.invoke(app, ["init", str(target), "--json"])
    assert result.exit_code == 0, result.output


def test_init_with_modules_applies_them(tmp_path: Path) -> None:
    target = tmp_path / "pj_full"
    result = runner.invoke(app, ["init", str(target), "--with", "clinical,ml", "--json"])
    assert result.exit_code == 0, result.output
    # clinical
    assert (target / "docs" / "studies" / "principal" / "writing" / "protocol.md").is_file()
    assert (target / ".claude" / "rules" / "ml_stack.md").is_file()  # ml
    payload = json.loads(result.stdout)
    # `clinical` é apelido de `protocol` (ADR-0042); `ml` exige `code`, aplicado antes
    # dele (ADR-0047).
    assert payload["modules_applied"] == ["protocol", "code", "ml"]
    assert (target / "src" / "full" / "runs.py").is_file()


def test_init_without_modules_is_minimal(tmp_path: Path) -> None:
    target = tmp_path / "pj_min"
    result = runner.invoke(app, ["init", str(target), "--json"])
    assert result.exit_code == 0, result.output
    assert not (target / "docs" / "protocol.md").exists()
    assert not (target / ".claude" / "rules" / "ml_stack.md").exists()
    assert json.loads(result.stdout)["modules_applied"] == []


def test_init_generates_zettlr_profile(tmp_path: Path) -> None:
    target = tmp_path / "pj_demo"
    result = runner.invoke(app, ["init", str(target), "--json"])
    assert result.exit_code == 0, result.output
    profile = target / "docs" / "templates" / "prumo-docx.yaml"
    assert profile.is_file()
    payload = json.loads(result.stdout)
    assert payload["zettlr_profile"] == str(profile)


def test_init_scaffold_is_pandoc_pure(tmp_path: Path) -> None:
    """pj_base v2: scaffold Pandoc puro, sem sintaxe de wiki legada nos .md."""
    target = tmp_path / "pj_demo"
    assert runner.invoke(app, ["init", str(target), "--json"]).exit_code == 0
    assert not (target / "docs" / "references" / "views").exists()
    assert not (target / "docs" / "canvas").exists()
    offenders: list[str] = []
    for md in target.rglob("*.md"):
        rel = md.relative_to(target)
        text = md.read_text(encoding="utf-8")
        if "[[@" in text or "![[" in text or "> [!" in text:
            offenders.append(str(rel))
    assert offenders == []


def test_add_study_cria_pasta_irma_sem_tocar_no_resto(tmp_path: Path) -> None:
    root = _project(tmp_path)
    _scope(root, "principal")
    antes = sorted(p.relative_to(root).as_posix() for p in root.rglob("*"))
    result = runner.invoke(app, ["add", "study", "sepse", "--target", str(root)])
    assert result.exit_code == 0, result.output
    for sub in ("notes", "writing", "decisions"):
        assert (root / "docs" / "studies" / "sepse" / sub).is_dir()
    depois = sorted(p.relative_to(root).as_posix() for p in root.rglob("*"))
    assert set(antes).issubset(set(depois))


def test_add_study_recusa_slug_existente(tmp_path: Path) -> None:
    root = _project(tmp_path)
    _scope(root, "principal")
    result = runner.invoke(app, ["add", "study", "principal", "--target", str(root)])
    assert result.exit_code != 0
    assert "já existe" in result.output


def test_templates_nao_usam_ancora_bibliografica_sem_arroba() -> None:
    """`[[citekey]]` (sem `@`) não é citação Pandoc válida: nenhum consumidor
    de citação a enxerga, e `PAGE_LINK_RE` a confunde com wikilink de página
    (vira `concept_candidate` no lint)."""
    ofensores: list[str] = []
    for path in resolve_resource("templates").rglob("*.md"):
        for m in re.finditer(r"\[\[([^\]|@#]+)\]\]", path.read_text(encoding="utf-8")):
            alvo = m.group(1)
            if "citekey" in alvo.lower():
                ofensores.append(f"{path}: [[{alvo}]]")
    assert not ofensores, "âncora bibliográfica sem `@`: " + "; ".join(ofensores)


def test_init_traz_regras_no_agents_e_nao_cria_rule(tmp_path: Path) -> None:
    """Saídas seguras e idioma vêm no bloco do AGENTS.md, lido por todo agente (ADR-0046)."""
    target = tmp_path / "pj_seguro"
    result = runner.invoke(app, ["init", str(target), "--json"])
    assert result.exit_code == 0, result.output
    assert not (target / ".claude" / "rules" / "safe_outputs.md").exists()
    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert "<!-- prumo:project-rules:begin -->" in agents
    assert "Idioma de **interação**: pt-BR" in agents
    assert "**anonimizado**" in agents and "Célula mínima" not in agents
    assert ".prumo/" in agents


def test_init_com_dado_identificavel(tmp_path: Path) -> None:
    from par.core.config import load_project_config

    target = tmp_path / "pj_exemplo"
    result = runner.invoke(app, ["init", str(target), "--identifiable", "--json"])
    assert result.exit_code == 0, result.output
    safe = load_project_config(target)["safe_outputs"]
    assert (safe["identifiable"], safe["min_cell"]) == (True, 5)
    assert "Célula mínima = 5" in (target / "AGENTS.md").read_text(encoding="utf-8")


def test_init_recusa_identificavel_sem_dado_de_paciente(tmp_path: Path) -> None:
    target = tmp_path / "pj_exemplo"
    result = runner.invoke(app, ["init", str(target), "--identifiable", "--no-patient-data"])
    assert result.exit_code == 2
    assert not target.exists()


def test_init_com_lang_e_sem_dado_de_paciente(tmp_path: Path) -> None:
    from par.core.config import load_project_config

    target = tmp_path / "pj_exemplo"
    result = runner.invoke(
        app, ["init", str(target), "--lang", "en-US", "--no-patient-data", "--json"]
    )
    assert result.exit_code == 0, result.output
    cfg = load_project_config(target)
    assert cfg["interaction"]["language"] == "en-US"
    assert cfg["paper_extract"]["language"] == "en"
    assert cfg["safe_outputs"]["patient_data"] is False
    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert "Idioma de **interação**: en-US" in agents
    assert "não trabalha com dado de paciente" in agents and "Célula mínima" not in agents
    # o comentário do template sobrevive à gravação
    assert "# Idioma em que o agente conversa" in (target / ".claude" / "pj_config.toml").read_text(
        encoding="utf-8"
    )


def test_init_recusa_lang_desconhecido(tmp_path: Path) -> None:
    result = runner.invoke(app, ["init", str(tmp_path / "pj_exemplo"), "--lang", "fr"])
    assert result.exit_code == 2
    assert not (tmp_path / "pj_exemplo").exists()


def test_init_traz_settings_do_template(tmp_path: Path) -> None:
    """O overlay leva o `.claude/settings.json` do template, byte a byte (D4, A13)."""
    target = tmp_path / "pj_demo"
    res = runner.invoke(app, ["init", str(target), "--json"])
    assert res.exit_code == 0, res.output
    template = resolve_resource("templates") / "pj_base" / ".claude" / "settings.json"
    assert (target / ".claude" / "settings.json").read_bytes() == template.read_bytes()


def test_opcoes_do_projeto_so_gravam_o_que_difere_do_default() -> None:
    """O wizard e as flags passam por aqui; o caminho feliz não toca a config (ADR-0046)."""
    from par.cli import _project_options

    assert _project_options("pt-BR", patient_data=True, min_cell=0) == {}
    assert _project_options(None, patient_data=True, identifiable=True, min_cell=5) == {
        ("safe_outputs", "identifiable"): True
    }
    assert _project_options(None, patient_data=True) == {}
    assert _project_options("en-US", patient_data=True, min_cell=10) == {
        ("interaction", "language"): "en-US",
        ("paper_extract", "language"): "en",
        ("safe_outputs", "min_cell"): 10,
    }
    assert _project_options("pt-BR", patient_data=False) == {
        ("safe_outputs", "patient_data"): False
    }
