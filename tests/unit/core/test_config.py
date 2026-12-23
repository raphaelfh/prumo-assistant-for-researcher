"""Tests pro carregador de pj_config.toml."""

from __future__ import annotations

from pathlib import Path

import pytest

from par import ConfigError
from par.core.config import DEFAULTS, load_project_config


def test_returns_defaults_when_no_config(tmp_path: Path) -> None:
    cfg = load_project_config(tmp_path)
    assert cfg == DEFAULTS
    # garantia de imutabilidade do default
    cfg["paper_extract"]["language"] = "en"
    fresh = load_project_config(tmp_path)
    assert fresh["paper_extract"]["language"] == "pt-BR"


def test_user_overrides_merge_into_defaults(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text(
        '[paper_extract]\nlanguage = "en"\n', encoding="utf-8"
    )
    cfg = load_project_config(tmp_path)
    assert cfg["paper_extract"]["language"] == "en"
    # merged: defaults preservados pra outros campos
    assert cfg["paper_extract"]["batch"]["default_limit"] == 20


def test_invalid_language_raises(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text(
        '[paper_extract]\nlanguage = "klingon"\n', encoding="utf-8"
    )
    with pytest.raises(ConfigError) as ei:
        load_project_config(tmp_path)
    assert "klingon" in str(ei.value)


def test_writing_language_default_is_en_us(tmp_path: Path) -> None:
    cfg = load_project_config(tmp_path)
    assert cfg["writing"]["language"] == "en-US"


def test_writing_language_override(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text(
        '[writing]\nlanguage = "pt-BR"\n', encoding="utf-8"
    )
    cfg = load_project_config(tmp_path)
    assert cfg["writing"]["language"] == "pt-BR"
    assert cfg["paper_extract"]["language"] == "pt-BR"


def test_legacy_config_without_writing_section_falls_back(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text(
        '[paper_extract]\nlanguage = "es"\n', encoding="utf-8"
    )
    cfg = load_project_config(tmp_path)
    assert cfg["writing"]["language"] == "en-US"


def test_invalid_writing_language_raises(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text(
        '[writing]\nlanguage = "en"\n', encoding="utf-8"
    )
    with pytest.raises(ConfigError) as ei:
        load_project_config(tmp_path)
    assert "writing.language" in str(ei.value)
    assert "en-US" in str(ei.value)


def test_defaults_de_interacao_e_saidas_seguras(tmp_path: Path) -> None:
    """Sem as chaves, o dado é de paciente e anonimizado (ADR-0055)."""
    cfg = load_project_config(tmp_path)
    assert cfg["interaction"]["language"] == "pt-BR"
    assert cfg["safe_outputs"] == {"patient_data": True, "identifiable": False, "min_cell": 0}


@pytest.mark.parametrize(
    ("toml", "min_cell"),
    [
        ("identifiable = true\n", 5),
        ("identifiable = true\nmin_cell = 0\n", 0),
        ("identifiable = false\n", 0),
        ("min_cell = 5\n", 5),
    ],
)
def test_celula_minima_segue_o_tipo_de_dado_salvo_escolha(
    tmp_path: Path, toml: str, min_cell: int
) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text(
        "[safe_outputs]\n" + toml, encoding="utf-8"
    )
    assert load_project_config(tmp_path)["safe_outputs"]["min_cell"] == min_cell


@pytest.mark.parametrize(
    ("toml", "trecho"),
    [
        ('[interaction]\nlanguage = "en"\n', "interaction.language"),
        ('[safe_outputs]\npatient_data = "sim"\n', "safe_outputs.patient_data"),
        ('[safe_outputs]\nidentifiable = "sim"\n', "safe_outputs.identifiable"),
        ("[safe_outputs]\npatient_data = false\nidentifiable = true\n", "contradizem"),
        ("[safe_outputs]\nmin_cell = -1\n", "safe_outputs.min_cell"),
        ("[safe_outputs]\nmin_cell = 2.5\n", "safe_outputs.min_cell"),
        ("[safe_outputs]\nmin_cell = true\n", "safe_outputs.min_cell"),
    ],
)
def test_chaves_novas_invalidas_dao_erro_com_a_correcao(
    tmp_path: Path, toml: str, trecho: str
) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "pj_config.toml").write_text(toml, encoding="utf-8")
    with pytest.raises(ConfigError, match=trecho) as exc:
        load_project_config(tmp_path)
    assert "use " in str(exc.value)


def test_set_config_values_troca_insere_e_cria_secao(tmp_path: Path) -> None:
    from par.core.config import set_config_values

    cfg = tmp_path / ".claude" / "pj_config.toml"
    cfg.parent.mkdir()
    cfg.write_text(
        '# comentário humano\n[interaction]\n# idioma\nlanguage = "pt-BR"\n\n[writing]\nlanguage = "en-US"\n',
        encoding="utf-8",
    )

    set_config_values(
        tmp_path,
        {
            ("interaction", "language"): "en-US",
            ("writing", "extra"): 3,
            ("safe_outputs", "patient_data"): False,
        },
    )

    texto = cfg.read_text(encoding="utf-8")
    assert "# comentário humano" in texto and "# idioma" in texto
    loaded = load_project_config(tmp_path)
    assert loaded["interaction"]["language"] == "en-US"
    assert loaded["writing"] == {"language": "en-US", "extra": 3}
    assert loaded["safe_outputs"]["patient_data"] is False


# --- config.toml da máquina (ADR-0051) ----------------------------------------


def _user_toml(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str) -> Path:
    from par.core.config import user_config_path

    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    path = user_config_path()
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_user_config_ausente_e_vazio() -> None:
    from par.core.config import load_user_config

    assert load_user_config() == {}


def test_user_config_le_zotero_base(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from par.core.config import load_user_config

    _user_toml(tmp_path, monkeypatch, '[zotero]\nbase = "http://127.0.0.1:23119"\n')
    assert load_user_config()["zotero"]["base"] == "http://127.0.0.1:23119"


def test_user_config_toml_quebrado(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from par.core.config import load_user_config

    path = _user_toml(tmp_path, monkeypatch, "[zotero\n")
    with pytest.raises(ConfigError, match="TOML inválido") as exc:
        load_user_config()
    assert str(path) in str(exc.value)


@pytest.mark.parametrize("value", ['"127.0.0.1:23119"', "23119"])
def test_user_config_base_sem_http(
    value: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from par.core.config import load_user_config

    _user_toml(tmp_path, monkeypatch, f"[zotero]\nbase = {value}\n")
    with pytest.raises(ConfigError, match=r"zotero\.base"):
        load_user_config()
