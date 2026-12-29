"""Tests do bloco ``prumo:project-rules`` do AGENTS.md (ADR-0046). Fixtures sintéticas."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

from par import ConfigError
from par.core import project_rules as pr
from par.core.config import DEFAULTS
from par.core.paths import resolve_resource


def _cfg(**over: Any) -> dict[str, Any]:
    cfg = copy.deepcopy(DEFAULTS)
    for dotted, value in over.items():
        section, key = dotted.split("__")
        cfg[section][key] = value
    return cfg


def _pj(tmp_path: Path, agents: str, toml: str = "") -> Path:
    pj = tmp_path / "pj_exemplo"
    (pj / ".claude").mkdir(parents=True)
    (pj / ".claude" / "pj_config.toml").write_text(toml, encoding="utf-8")
    (pj / "AGENTS.md").write_text(agents, encoding="utf-8")
    return pj


def test_bloco_default_e_de_dado_anonimizado() -> None:
    out = pr.render_project_rules(_cfg())
    assert out.startswith(pr.BLOCK_BEGIN) and out.endswith(pr.BLOCK_END)
    assert "Idioma de **interação**: pt-BR" in out
    assert "en-US (`[writing].language`)" in out
    assert "**anonimizado**" in out and "ponto individual podem aparecer" in out
    assert "Identificador nunca" in out and "Dado fora do git" in out
    assert "élula mínima" not in out and "élula pequena" not in out
    assert "Mínimo necessário" not in out


def test_bloco_de_dado_identificavel_traz_as_restricoes() -> None:
    out = pr.render_project_rules(_cfg(safe_outputs__identifiable=True, safe_outputs__min_cell=5))
    assert "**identificável**" in out and "Five Safes" in out
    assert "Mínimo necessário" in out and "ponto por paciente" in out
    assert "Célula mínima = 5" in out and "entre 1 e 4" in out and "figura" in out
    assert "Dado fora do git" in out and "anonimizado" not in out


def test_bloco_anonimizado_com_limiar_exigido_por_contrato() -> None:
    out = pr.render_project_rules(_cfg(safe_outputs__min_cell=5))
    assert "**anonimizado**" in out and "Célula mínima = 5" in out


def test_bloco_com_limiar_do_projeto_e_idioma_ingles() -> None:
    out = pr.render_project_rules(_cfg(safe_outputs__min_cell=11, interaction__language="en-US"))
    assert "Célula mínima = 11" in out and "entre 1 e 10" in out
    assert "Idioma de **interação**: en-US" in out and "em inglês" in out


def test_bloco_com_supressao_desligada() -> None:
    out = pr.render_project_rules(_cfg(safe_outputs__identifiable=True, safe_outputs__min_cell=0))
    assert "Célula mínima" not in out
    assert "supressão de célula pequena está desligada" in out
    assert "Mínimo necessário" in out and "Dado fora do git" in out


def test_bloco_sem_dado_de_paciente_so_mantem_dado_fora_do_git() -> None:
    out = pr.render_project_rules(_cfg(safe_outputs__patient_data=False))
    assert "não trabalha com dado de paciente" in out
    assert "Célula mínima" not in out and "Mínimo necessário" not in out
    assert "Dado fora do git" in out


def test_template_do_pj_base_traz_o_bloco_dos_defaults() -> None:
    """O AGENTS.md empacotado não pode divergir do renderizador."""
    agents = (resolve_resource("templates") / "pj_base" / "AGENTS.md").read_text(encoding="utf-8")
    assert pr.render_project_rules(_cfg()) in agents
    assert "Idioma de **interação**: pt-BR. Idioma" not in agents.split(pr.BLOCK_BEGIN)[0]


def test_sync_atualiza_bloco_e_preserva_texto_humano(tmp_path: Path) -> None:
    antigo = pr.render_project_rules(_cfg(safe_outputs__min_cell=5))
    pj = _pj(
        tmp_path,
        f"# Persona\n\nminha nota\n\n{antigo}\n\n## Como operar\n\ntexto meu\n",
        "[safe_outputs]\nmin_cell = 10\n",
    )

    assert pr.sync_project_rules(pj, write=False) == "updated"
    assert "Célula mínima = 5" in (pj / "AGENTS.md").read_text(encoding="utf-8")
    assert pr.sync_project_rules(pj) == "updated"

    texto = (pj / "AGENTS.md").read_text(encoding="utf-8")
    assert "Célula mínima = 10" in texto and "Célula mínima = 5" not in texto
    assert "minha nota" in texto and "texto meu" in texto
    assert pr.sync_project_rules(pj) is None  # idempotente


def test_sync_insere_depois_do_titulo(tmp_path: Path) -> None:
    pj = _pj(tmp_path, "# Meu AGENTS\n\ntexto meu\n")
    assert pr.sync_project_rules(pj) == "inserted"
    texto = (pj / "AGENTS.md").read_text(encoding="utf-8")
    assert texto.startswith("# Meu AGENTS\n\n" + pr.BLOCK_BEGIN)
    assert texto.rstrip().endswith("texto meu")


def test_sync_sem_agents_nao_faz_nada(tmp_path: Path) -> None:
    assert pr.sync_project_rules(tmp_path) is None


def test_delimitador_corrompido_e_erro_com_a_correcao(tmp_path: Path) -> None:
    pj = _pj(tmp_path, f"# A\n\n{pr.BLOCK_BEGIN}\nsem fim\n")
    with pytest.raises(ConfigError, match="prumo update"):
        pr.sync_project_rules(pj)


def test_aviso_de_celula_minima_baixa() -> None:
    assert pr.low_min_cell_warning(_cfg()) is None
    assert pr.low_min_cell_warning(_cfg(safe_outputs__min_cell=3)) is None  # anonimizado

    def aviso_com(min_cell: int) -> str | None:
        return pr.low_min_cell_warning(
            _cfg(safe_outputs__identifiable=True, safe_outputs__min_cell=min_cell)
        )

    assert aviso_com(10) is None
    aviso = aviso_com(3)
    assert aviso is not None and "[celula_minima_baixa]" in aviso and "min_cell = 5" in aviso
    assert "[celula_minima_baixa]" in (aviso_com(0) or "")


@pytest.mark.parametrize(
    ("toml", "esperado"),
    [
        ("", True),
        ("[safe_outputs]\nidentifiable = true\n", False),
        ("[safe_outputs]\nmin_cell = 5\n", False),
        ("[safe_outputs]\npatient_data = false\n", False),
    ],
)
def test_drops_min_cell_so_quando_o_default_novo_tira_a_regra(
    tmp_path: Path, toml: str, esperado: bool
) -> None:
    antigo = pr.render_project_rules(_cfg(safe_outputs__min_cell=5))
    pj = _pj(tmp_path, f"# Guia\n\n{antigo}\n", toml)
    assert pr.drops_min_cell(pj) is esperado
    pr.sync_project_rules(pj)
    assert pr.drops_min_cell(pj) is False  # avisa uma vez só


def test_claude_do_template_importa_o_agents() -> None:
    template = resolve_resource("templates/pj_base") / "CLAUDE.md"
    assert pr.AGENTS_IMPORT in template.read_text(encoding="utf-8").splitlines()


def test_claude_editado_ganha_o_import_e_mantem_o_texto(tmp_path: Path) -> None:
    pj = _pj(tmp_path, "# Guia\n")
    # Citar o arquivo em prosa não é importar.
    editado = "# Meu guia\r\n\r\nVeja também o `@AGENTS.md`.\r\n"
    (pj / "CLAUDE.md").write_bytes(editado.encode())
    assert pr.sync_claude_import(pj) == "inserted"
    assert (pj / "CLAUDE.md").read_bytes() == b"@AGENTS.md\n\n" + editado.encode()
    assert pr.sync_claude_import(pj) is None


def test_claude_ausente_ou_symlink_do_agents_nao_muda(tmp_path: Path) -> None:
    pj = _pj(tmp_path, "# Guia\n")
    assert pr.sync_claude_import(pj) is None
    (pj / "CLAUDE.md").symlink_to("AGENTS.md")
    assert pr.sync_claude_import(pj) is None
    assert (pj / "AGENTS.md").read_text(encoding="utf-8") == "# Guia\n"
