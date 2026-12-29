"""Gerador dos blocos `prumo:<tag>` (skills, README, rules do Antigravity)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

from par._version import __version__
from par.core.skills import SkillRegistry, load_skill_registry

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def gen() -> ModuleType:
    path = REPO / ".github" / "scripts" / "gen_indexes.py"
    spec = importlib.util.spec_from_file_location("gen_indexes", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["gen_indexes"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def registry() -> SkillRegistry:
    return load_skill_registry(REPO / "skills", strict=True)[0]


def _block(body: str) -> str:
    return f"antes\n<!-- prumo:x:begin -->\n{body}\n<!-- prumo:x:end -->\ndepois\n"


def test_replace_block_troca_so_o_miolo_e_eh_idempotente(gen: ModuleType) -> None:
    once = gen.replace_block(_block("velho"), "x", "novo")
    assert once == _block("novo")
    assert gen.replace_block(once, "x", "novo") == once


def test_replace_block_falha_sem_marcadores(gen: ModuleType) -> None:
    with pytest.raises(SystemExit, match="prumo:x"):
        gen.replace_block("sem marcadores", "x", "novo", where="a.md")


def test_replace_block_nao_interpreta_template_de_regex(gen: ModuleType) -> None:
    assert gen.replace_block(_block("velho"), "x", r"\\d \\g<0>") == _block(r"\\d \\g<0>")


def test_superficie_eh_start_mais_cinco_dominios(registry: SkillRegistry) -> None:
    assert registry.names() == ["paper", "protocol", "review", "start", "wiki", "write"]


def test_toda_frase_de_modo_eh_unica_no_plugin(registry: SkillRegistry) -> None:
    phrases = [p for _, mode in registry.iter_modes() for p in mode.phrases]
    assert len(phrases) == len(set(phrases))


def test_tabela_de_modos_traz_todas_as_frases(gen: ModuleType, registry: SkillRegistry) -> None:
    for name in registry.names():
        table = gen.render_modes_table(registry.get(name))
        assert all(p in table for mode in registry.get(name).modes for p in mode.phrases)


def test_allowed_tools_da_porta_eh_a_uniao_dos_modos(registry: SkillRegistry) -> None:
    for name in registry.names():
        skill = registry.get(name)
        if skill.modes:
            assert set(skill.allowed_tools) == {t for m in skill.modes for t in m.allowed_tools}


def test_blocos_gerados_estao_em_dia(gen: ModuleType, registry: SkillRegistry) -> None:
    for path, text in gen.render_all(registry).items():
        assert path.read_text(encoding="utf-8") == text, path
        if path.name != "README.md":
            assert f"**PAR {__version__}**" in text
