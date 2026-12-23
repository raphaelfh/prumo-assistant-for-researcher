"""Regras do projeto num bloco gerado do ``AGENTS.md`` (ADR-0046, ADR-0055).

Idioma de interação e saídas seguras (dado de paciente, identificável ou não, célula
mínima) variam por projeto: o valor mora em ``.claude/pj_config.toml`` e a instrução, já com os valores,
num bloco machine-owned do ``AGENTS.md`` (ADR-0009). O ``AGENTS.md`` é o arquivo que
Claude, Codex e Antigravity leem; ``.claude/rules/`` só o Claude lia.

A checagem determinística de dado fora do git continua em ``core/safe_outputs.py``.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any, Literal

from par import ConfigError
from par.core.config import USUAL_MIN_CELL, load_project_config

BLOCK_BEGIN = "<!-- prumo:project-rules:begin -->"
BLOCK_END = "<!-- prumo:project-rules:end -->"

_BLOCK_RE = re.compile(re.escape(BLOCK_BEGIN) + r".*?" + re.escape(BLOCK_END), re.DOTALL)

#: Parágrafo fixo que o ``pj_base`` trazia antes do bloco; o ``update`` o troca pelo bloco.
_LEGACY_LANGUAGE_RE = re.compile(
    r"^Idioma de \*\*interação\*\*: pt-BR\..*?(?=\n\n|\Z)", re.M | re.S
)

#: Rule que o bloco substitui, e o sha256 de cada versão publicada dela: cópia
#: idêntica sai no ``update``; cópia editada é do pesquisador e fica.
LEGACY_RULE_RELPATH = ".claude/rules/safe_outputs.md"
_LEGACY_RULE_SHA256 = frozenset(
    {"11f8f07b1de89924bbe24a4fb50f88690727641f6d9d7e92bd25ad35f3d6b4df"}
)

#: O Claude Code lê o ``CLAUDE.md``; sem este import, o bloco do ``AGENTS.md`` não chega a ele.
AGENTS_IMPORT = "@AGENTS.md"
_AGENTS_IMPORT_RE = re.compile(r"^\s*(?:[-*]\s+)?@(?:\./)?AGENTS\.md\s*$", re.M)
_CLAUDE_STUB = (
    "<!-- As instruções do projeto moram no AGENTS.md, que o Codex e o Antigravity também leem. -->\n"
    f"{AGENTS_IMPORT}\n"
)

#: sha256 de cada ``CLAUDE.md`` do ``pj_base`` anterior ao import. Cópia idêntica dá lugar
#: ao import (o ``AGENTS.md`` traz o mesmo texto); editada só ganha o import no topo.
_LEGACY_CLAUDE_SHA256 = frozenset(
    {
        "edefddee9450912b9a1757436f3ec8df3aa4343afbd400d35256da981b453bcf",
        "226c5a4559309e80b87da4e1ff53223719baa7c9034375f5991f26d3ddb2e48d",
        "8321365cc0dae3d265a565e4f765872b9574619b273b893532eee18fc465b689",
        "dc0fe9efa86876849e303aa683763160be40c494ae16780c5f3e2d97af9385e1",
        "c0fe7aa450f3f2eff88de3f438598f12af7b390b3e9acdb0629811867dcb4a90",
        "63b5ae91588772cac37be777ef4908852b64cf77a1b456fec74ef453f4d0a415",
        "2a03b35766ad70a7306ca0dba58b1ea07c4fc87049a5176bc37d4b26693d9786",
        "97445e9da304529e35565837d4b4310bdabdb2cedf91384a454b9061526e6ac6",
        "e33357292db485bb9e84691355d9a4e91034804787a46d32ec9c34d669b51b4f",
        "7b19fb37b0c28db1d9879d3c06ba768abb0718ae8a1f69cad23ee57de48f5151",
    }
)

_INTERACTION_NOTE = {
    "pt-BR": "",
    "en-US": " (responda ao usuário em inglês, mesmo com estas instruções em português)",
}

_ANONYMIZED = (
    "Dado de paciente **anonimizado** (`[safe_outputs].identifiable = false`): linha e ponto "
    "individual podem aparecer na conversa, em tabela e em figura quando a análise pede."
)
_NO_IDENTIFIER = (
    "- **Identificador nunca.** Nome, prontuário, CPF, data de nascimento, endereço e texto "
    "livre de prontuário não vão para prosa, notas, findings, wiki, figura ou conversa. Se "
    "achar um deles no dado, pare e avise o usuário: o dado não está anonimizado, e o projeto "
    "precisa de `identifiable = true` na config."
)
_MINIMUM = (
    "- **Mínimo necessário.** Nunca copie dado linha-a-linha ou identificável (nome, "
    "prontuário, CPF, data de nascimento, endereço, texto livre de prontuário) para prosa, "
    "notas, findings, wiki ou contexto da conversa além do que a tarefa exige, nem desenhe um "
    "ponto por paciente em figura que sai do projeto. Para entender um dataset, leia esquema e "
    "agregados, não linhas."
)
_OUT_OF_GIT = (
    "- **Dado fora do git.** `content/` (dado bruto e processado) e `.prumo/` (trace local de "
    "LLM) ficam no `.gitignore` e nunca são rastreados. `prumo doctor` confere."
)


def _min_cell_line(min_cell: int) -> str:
    faixa = "igual a 1" if min_cell == 2 else f"entre 1 e {min_cell - 1}"
    return (
        f"- **Célula mínima = {min_cell}.** Tabela, texto ou figura com contagem de **pacientes** "
        f"{faixa} (e o percentual ou a diferença que a revela) é suprimido ou agregado "
        "com a categoria vizinha. Contagem de não-pacientes (clínicos respondentes, "
        '"1 de 33"; estudos incluídos) não entra na regra.'
    )


def _safe_outputs_lines(patient_data: bool, identifiable: bool, min_cell: int) -> list[str]:
    if not patient_data:
        return [
            "Este projeto declarou que não trabalha com dado de paciente "
            "(`[safe_outputs].patient_data = false`). Se isso mudar, avise o usuário e peça "
            "para atualizar a config.",
            "",
            _OUT_OF_GIT,
        ]
    if not identifiable:
        # Célula mínima aqui é exigência externa (CEP, fornecedor do dado): só com escolha.
        cell = [_min_cell_line(min_cell)] if min_cell > 1 else []
        return [_ANONYMIZED, "", _NO_IDENTIFIER, *cell, _OUT_OF_GIT]
    return [
        "Dado de paciente **identificável** (`[safe_outputs].identifiable = true`). Referência: "
        "Five Safes / controle estatístico de divulgação (UK Data Service).",
        "",
        _MINIMUM,
        _min_cell_line(min_cell)
        if min_cell > 1
        else (
            "- A supressão de célula pequena está desligada por decisão do projeto "
            f"(`[safe_outputs].min_cell = {min_cell}`)."
        ),
        _OUT_OF_GIT,
    ]


def render_project_rules(cfg: dict[str, Any]) -> str:
    """Bloco ``prumo:project-rules`` (com os delimitadores) para a config ``cfg``."""
    interaction = cfg["interaction"]["language"]
    safe = cfg["safe_outputs"]
    lines = [
        BLOCK_BEGIN,
        "<!-- Gerado de `.claude/pj_config.toml` pelo `prumo update`. "
        "Edite a config, não este bloco. -->",
        f"Idioma de **interação**: {interaction}{_INTERACTION_NOTE[interaction]}. Idioma de "
        f"**escrita científica**: {cfg['writing']['language']} (`[writing].language`); "
        "documento de CEP/CONEP é sempre pt-BR.",
        "",
        "## Saídas seguras (dado de paciente)",
        "",
        *_safe_outputs_lines(safe["patient_data"], safe["identifiable"], safe["min_cell"]),
        BLOCK_END,
    ]
    return "\n".join(lines)


def drops_min_cell(pj_root: Path) -> bool:
    """O ``update`` vai tirar a célula mínima que este projeto tinha?

    É o projeto de antes da ADR-0055, que tinha a regra por default e não por escolha,
    no bloco ou na rule antiga. O ``update`` avisa, para ninguém perder a proteção calado.
    """
    agents = pj_root / "AGENTS.md"
    block = _BLOCK_RE.search(agents.read_text(encoding="utf-8")) if agents.is_file() else None
    had_rule = block is not None and "**Célula mínima = " in block.group(0)
    if not had_rule and retire_legacy_rule(pj_root, write=False) != "removed":
        return False
    safe = load_project_config(pj_root)["safe_outputs"]
    return bool(safe["patient_data"] and not safe["identifiable"] and safe["min_cell"] == 0)


def sync_project_rules(
    pj_root: Path, *, write: bool = True
) -> Literal["inserted", "updated"] | None:
    """Põe o bloco do ``AGENTS.md`` em dia com a config; diz o que mudou (ou ``None``).

    Só reescreve dentro do bloco. Sem bloco, ele entra no lugar do parágrafo fixo de
    idioma que o template antigo trazia ou, na falta dele, logo abaixo do título.
    ``write=False`` só responde (é o que o ``doctor`` e o ``update --dry-run`` usam).

    Raises:
        ConfigError: delimitador sem par, ou ``pj_config.toml`` inválido.
    """
    agents = pj_root / "AGENTS.md"
    if not agents.is_file():
        return None
    text = agents.read_text(encoding="utf-8")
    block = render_project_rules(load_project_config(pj_root))

    change: Literal["inserted", "updated"]
    if _BLOCK_RE.search(text):
        new = _BLOCK_RE.sub(lambda _: block, text, count=1)
        change = "updated"
    elif BLOCK_BEGIN in text or BLOCK_END in text:
        raise ConfigError(
            f"{agents}: bloco `prumo:project-rules` com delimitador sem par. Apague o "
            "marcador que sobrou e rode `prumo update`, que reinsere o bloco."
        )
    else:
        change = "inserted"
        if _LEGACY_LANGUAGE_RE.search(text):
            new = _LEGACY_LANGUAGE_RE.sub(lambda _: block, text, count=1)
        else:
            title = re.match(r"\A# .*\n+", text)
            cut = title.end() if title else 0
            new = text[:cut] + block + "\n\n" + text[cut:]
    if new == text:
        return None
    if write:
        agents.write_text(new, encoding="utf-8")
    return change


def sync_claude_import(
    pj_root: Path, *, write: bool = True
) -> Literal["replaced", "inserted"] | None:
    """Garante que o ``CLAUDE.md`` importe o ``AGENTS.md``; diz o que mudou (ou ``None``).

    Cópia intacta do template antigo vira só o import; arquivo editado mantém todo o
    texto e ganha o import no topo. ``CLAUDE.md`` ausente é do template, e symlink entre
    os dois já entrega o mesmo conteúdo.
    """
    claude, agents = pj_root / "CLAUDE.md", pj_root / "AGENTS.md"
    if not claude.is_file() or (agents.is_file() and claude.samefile(agents)):
        return None
    raw = claude.read_bytes()
    text = raw.decode("utf-8")
    if _AGENTS_IMPORT_RE.search(text):
        return None
    change: Literal["replaced", "inserted"]
    if hashlib.sha256(raw).hexdigest() in _LEGACY_CLAUDE_SHA256:
        change, new = "replaced", _CLAUDE_STUB
    else:
        change, new = "inserted", f"{AGENTS_IMPORT}\n\n{text}"
    if write:
        claude.write_bytes(new.encode("utf-8"))
    return change


def retire_legacy_rule(pj_root: Path, *, write: bool = True) -> Literal["removed", "kept"] | None:
    """Aposenta ``.claude/rules/safe_outputs.md``: intacta sai, editada fica (``None`` se não há)."""
    rule = pj_root / LEGACY_RULE_RELPATH
    if not rule.is_file():
        return None
    if hashlib.sha256(rule.read_bytes()).hexdigest() not in _LEGACY_RULE_SHA256:
        return "kept"
    if write:
        rule.unlink()
    return "removed"


def low_min_cell_warning(cfg: dict[str, Any]) -> str | None:
    """Aviso ``[celula_minima_baixa]``: dado identificável com limiar abaixo do usual."""
    safe = cfg["safe_outputs"]
    if not safe["identifiable"] or safe["min_cell"] >= USUAL_MIN_CELL:
        return None
    return (
        f"[celula_minima_baixa] `[safe_outputs].min_cell = {safe['min_cell']}` com dado "
        f"identificável: {USUAL_MIN_CELL} é o limiar mais comum em publicação de dado de saúde. Se "
        f"não foi de propósito, ponha `min_cell = {USUAL_MIN_CELL}` em `.claude/pj_config.toml` "
        "e rode `prumo update`."
    )
