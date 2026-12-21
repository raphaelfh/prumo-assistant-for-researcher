"""Layout do plugin: o que o `.mcp.json` distribui aos consumidores."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def test_mcp_json_eh_so_o_prumo_pelo_lancador() -> None:
    """Só o servidor `prumo`, via `/bin/sh` no lançador do plugin; sem qmd (A5, A9)."""
    data = json.loads((REPO / ".mcp.json").read_text(encoding="utf-8"))
    assert data == {
        "mcpServers": {
            "prumo": {
                "command": "/bin/sh",
                "args": ["${CLAUDE_PLUGIN_ROOT}/shims/prumo", "mcp", "serve"],
            }
        }
    }


def test_shims_so_tem_prumo() -> None:
    """`shims/` só leva o lançador: tudo ali entra no PATH do Bash da sessão (A5)."""
    names = sorted(p.name for p in (REPO / "shims").iterdir() if p.name != ".DS_Store")
    assert names == ["prumo"]


def test_modo_100755_no_git() -> None:
    """Lançador e hook são executáveis no git (o cache do plugin preserva o modo)."""
    if not (REPO / ".git").exists() or shutil.which("git") is None:
        pytest.skip("fora de um checkout git")
    out = subprocess.run(
        ["git", "ls-files", "-s", "shims/prumo", "hooks/session-start.sh"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    assert len(out) == 2
    assert all(line.startswith("100755") for line in out)


def test_sem_bin_na_raiz() -> None:
    """`bin/` na raiz entraria no PATH do Bash por conta do Claude Code (A1)."""
    assert not (REPO / "bin").exists()


def test_hooks_json_so_sessionstart_em_forma_exec() -> None:
    """Só o `SessionStart`, sem matcher, em forma exec via `/bin/sh` (A5)."""
    hooks = json.loads((REPO / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
    assert set(hooks) == {"SessionStart"}
    entries = hooks["SessionStart"]
    assert len(entries) == 1
    assert "matcher" not in entries[0]
    (hook,) = entries[0]["hooks"]
    assert hook["command"] == "/bin/sh"
    assert hook["args"] == ["${CLAUDE_PLUGIN_ROOT}/hooks/session-start.sh"]


def test_settings_do_template_liga_o_auto_update() -> None:
    """O template liga a atualização automática do PAR no pj e o oferece ao coautor (D4, A13)."""
    path = REPO / "templates" / "pj_base" / ".claude" / "settings.json"
    assert json.loads(path.read_text(encoding="utf-8")) == {
        "extraKnownMarketplaces": {
            "prumo-assistant-for-researcher": {
                "source": {"source": "github", "repo": "raphaelfh/prumo-assistant-for-researcher"},
                "autoUpdate": True,
            }
        },
        "enabledPlugins": {"par@prumo-assistant-for-researcher": True},
    }


def test_ci_tem_job_launcher_smoke() -> None:
    """O CI roda o lançador de verdade (uv real, rede) nas três plataformas (spec §CI)."""
    import yaml

    ci = yaml.safe_load((REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    job = ci["jobs"]["launcher-smoke"]
    assert job["strategy"]["fail-fast"] is False
    assert job["strategy"]["matrix"]["os"] == ["ubuntu-latest", "macos-latest", "macos-15-intel"]
    runs = "\n".join(str(s.get("run", "")) for s in job["steps"])
    for needle in (
        "PRUMO_CACHE_DIR=$RUNNER_TEMP/pc",
        "shellcheck -s sh shims/prumo hooks/session-start.sh",
        "git archive --format=tar HEAD",
        'chmod -R a-w "$ROOT"',
        'sh "$ROOT/shims/prumo" --version',
        "bash --posix",
        "/bin/dash",
        "UV_OFFLINE=1",
        '"mcp", "serve"',
        "serverInfo",
        "init pj_smoke --yes",
        "test ! -e pj_smoke/.claude/skills",
        "CLAUDE_ENV_FILE=",
        "command -v prumo",
    ):
        assert needle in runs, needle


# --- Antigravity (ADR-0040, ADR-0050) ------------------------------------------


def test_mcp_config_do_antigravity_eh_so_o_prumo_pelo_lancador() -> None:
    """O Antigravity expande `${PLUGIN_ROOT}` e abre o servidor na raiz do plugin (ADR-0040)."""
    data = json.loads((REPO / "mcp_config.json").read_text(encoding="utf-8"))
    assert data == {
        "mcpServers": {
            "prumo": {
                "command": "/bin/sh",
                "args": ["${PLUGIN_ROOT}/shims/prumo", "mcp", "serve"],
            }
        }
    }


def test_manifesto_do_antigravity_sem_chave_de_outro_host() -> None:
    """O Antigravity recusa chave desconhecida: nada de `hooks`, `mcpServers` ou `skills`."""
    data = json.loads((REPO / ".antigravity-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert not {"hooks", "mcpServers", "skills", "agents", "modules"} & set(data)
    assert data["name"] == "par"


def test_rules_do_antigravity_e_gerado() -> None:
    """`rules/` só leva o `AGENTS.md`, com o bloco que o `gen_indexes.py` escreve (ADR-0050)."""
    assert sorted(p.name for p in (REPO / "rules").iterdir()) == ["AGENTS.md"]
    text = (REPO / "rules" / "AGENTS.md").read_text(encoding="utf-8")
    assert "<!-- prumo:antigravity-rules:begin -->" in text
    assert "<!-- prumo:antigravity-rules:end -->" in text
    assert "shims/prumo" in text
    assert "_prumo" in text


def test_sem_hooks_json_na_raiz() -> None:
    """O Antigravity leria um `hooks.json` na raiz; o PAR não tem hook lá (ADR-0050).

    Os hooks do Claude ficam em `hooks/hooks.json`, que o Antigravity ignora.
    """
    assert not (REPO / "hooks.json").exists()
    assert (REPO / "hooks" / "hooks.json").is_file()


def test_bloco_runtime_ensina_o_antigravity() -> None:
    """Forma `sh` com a raiz por extenso, prefixo pela pasta e subagent opcional."""
    text = (REPO / "skills" / "start" / "SKILL.md").read_text(encoding="utf-8")
    block = text.split("<!-- prumo:runtime:begin -->")[1].split("<!-- prumo:runtime:end -->")[0]
    assert "cada comando abre um shell novo" in block
    assert "`<pasta>_prumo`" in block
    assert "invoke_subagent" in block
