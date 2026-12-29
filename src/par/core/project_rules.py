"""Regras do projeto num bloco gerado do ``AGENTS.md`` (ADR-0046, ADR-0055).

Persona, modo de operar, idioma e saídas seguras (dado de paciente, célula mínima) saem daqui, com
os valores de ``.claude/pj_config.toml``, num bloco machine-owned do ``AGENTS.md`` (ADR-0009): assim o
``prumo update`` leva texto novo aos projetos. Fora do bloco fica o que é só do projeto. O ``AGENTS.md`` é o arquivo que
Claude e Antigravity leem; ``.claude/rules/`` só o Claude lia.

A checagem determinística de dado fora do git continua em ``core/safe_outputs.py``.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Literal

from par import ConfigError
from par.core.config import USUAL_MIN_CELL, load_project_config

BLOCK_BEGIN = "<!-- prumo:project-rules:begin -->"
BLOCK_END = "<!-- prumo:project-rules:end -->"

_BLOCK_RE = re.compile(re.escape(BLOCK_BEGIN) + r".*?" + re.escape(BLOCK_END), re.DOTALL)


#: O Claude Code lê o ``CLAUDE.md``; sem este import, o bloco do ``AGENTS.md`` não chega a ele.
AGENTS_IMPORT = "@AGENTS.md"
_AGENTS_IMPORT_RE = re.compile(r"^\s*(?:[-*]\s+)?@(?:\./)?AGENTS\.md\s*$", re.M)


_PERSONA = """\
# Persona e filosofia

Você é um **assistente de pesquisa acadêmica**. Prioridades: rigor, reprodutibilidade,
citações sempre ancoradas em fontes do acervo, escrita formal."""

_OPERATING = """\
## Como operar

- **Contexto do estudo:** `docs/project_guide.md` — objetivo, hipótese, escopo do wiki.
  Leia antes de escrever ou de responder qualquer pergunta sobre o projeto.
- **Bibliografia:** Zotero é a fonte única; Better BibTeX auto-export regrava
  `docs/references/_references.bib`. Paper principal marcado `role: primary` (máx. 1).
  A forma da nota é `docs/references/_note_template.md` — não invente campo nem seção.
- **Retorno sobre o texto:** de coautor, orientador ou IA, em `feedback/` do escopo; pacote enviado
  a periódico, CEP ou banca, em `submissions/<destino>/`. `prumo write open-points` lista o que
  falta responder.
- **Editor:** o front humano é o Zettlr (workspace na raiz). Setup one-time e limitações
  em `docs/project_guide.md`, seção "Editor (Zettlr)".
- **Não sabe por onde começar:** a skill `start` do PAR (`/par:start` no Claude,
  `/start` no Antigravity).
- **Evoluir o projeto:** `prumo add` (sem argumento) lista e ativa módulos.
- **Antes de dizer que terminou:** `prumo doctor` sem issue nova; em projeto com código,
  também `uv run ruff check .` e `uv run pytest`. Mostre a saída."""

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
        "<!-- Gerado pelo `prumo update`. Idioma e dado de paciente vêm de `.claude/pj_config.toml`; "
        "regra só deste projeto vai abaixo do bloco. -->",
        _PERSONA,
        "",
        f"Idioma de **interação**: {interaction}{_INTERACTION_NOTE[interaction]}. Idioma de "
        f"**escrita científica**: {cfg['writing']['language']} (`[writing].language`); "
        "documento de CEP/CONEP é sempre pt-BR.",
        "",
        "## Saídas seguras (dado de paciente)",
        "",
        *_safe_outputs_lines(safe["patient_data"], safe["identifiable"], safe["min_cell"]),
        "",
        _OPERATING,
        BLOCK_END,
    ]
    return "\n".join(lines)


def drops_min_cell(pj_root: Path) -> bool:
    """O ``update`` vai tirar a célula mínima que este projeto tinha?

    É o projeto de antes da ADR-0055, que tinha a regra por default e não por escolha. O ``update`` avisa, para ninguém perder a proteção calado.
    """
    agents = pj_root / "AGENTS.md"
    block = _BLOCK_RE.search(agents.read_text(encoding="utf-8")) if agents.is_file() else None
    if block is None or "**Célula mínima = " not in block.group(0):
        return False
    safe = load_project_config(pj_root)["safe_outputs"]
    return bool(safe["patient_data"] and not safe["identifiable"] and safe["min_cell"] == 0)


def sync_project_rules(
    pj_root: Path, *, write: bool = True
) -> Literal["inserted", "updated"] | None:
    """Põe o bloco do ``AGENTS.md`` em dia com a config; diz o que mudou (ou ``None``).

    Só reescreve dentro do bloco. Sem bloco, ele entra logo abaixo do título.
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
        title = re.match(r"\A# .*\n+", text)
        cut = title.end() if title else 0
        new = text[:cut] + block + "\n\n" + text[cut:]
    if new == text:
        return None
    if write:
        agents.write_text(new, encoding="utf-8")
    return change


def sync_claude_import(pj_root: Path, *, write: bool = True) -> Literal["inserted"] | None:
    """Garante que o ``CLAUDE.md`` importe o ``AGENTS.md``; diz o que mudou (ou ``None``).

    O arquivo mantém todo o texto e ganha o import no topo. ``CLAUDE.md`` ausente é do
    template, e symlink entre os dois já entrega o mesmo conteúdo.
    """
    claude, agents = pj_root / "CLAUDE.md", pj_root / "AGENTS.md"
    if not claude.is_file() or (agents.is_file() and claude.samefile(agents)):
        return None
    text = claude.read_bytes().decode("utf-8")
    if _AGENTS_IMPORT_RE.search(text):
        return None
    if write:
        claude.write_bytes(f"{AGENTS_IMPORT}\n\n{text}".encode())
    return "inserted"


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
