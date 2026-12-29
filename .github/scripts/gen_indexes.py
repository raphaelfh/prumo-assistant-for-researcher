"""Regenera os blocos `prumo:<tag>` das skills, do README e das rules do Antigravity.

Fontes: `skills/*/SKILL.md`, `skills/*/modes/*.md` (frontmatter), `src/par/_version.py` e os
textos `GOAL`, `GUARDRAILS` e `RUNTIME` deste arquivo.

    uv run python .github/scripts/gen_indexes.py          # escreve
    uv run python .github/scripts/gen_indexes.py --check  # sai com 1 se algo está velho (CI)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from par._version import __version__  # noqa: E402
from par.core.skills import SkillManifest, SkillRegistry, load_skill_registry  # noqa: E402

GOAL = (
    "**Objetivo do PAR.** Levar um estudo em saúde da pergunta ao manuscrito, no fluxo próprio do "
    "tipo de estudo, com cada afirmação ligada a uma fonte e cada decisão nas mãos do pesquisador."
)

GUARDRAILS = """\
**Guardrails**
1. **Fonte ou lacuna.** Cite só o que está no acervo ou o que você abriu. Sem fonte, escreva `[REF FALTANTE: <o que falta>]`.
2. **Nada inventado.** Número, resultado, registro e saída de comando vêm de dado ou execução real.
3. **O tipo de estudo manda.** Siga o cartão do tipo. Sem pergunta fechada, diga isso antes de seguir.
4. **O pesquisador decide.** Proponha e sinalize. Mudar a pergunta, aceitar revisão, apagar e sobrescrever texto dele pedem um "sim".
5. **O exato é do CLI.** O que o `prumo` faz não se refaz à mão, nem se simula quando falha.
6. **Cada arquivo tem dono.** O `.bib` é do Better BibTeX e os blocos `<!-- ...:begin -->` são do `prumo`. Não edite nenhum dos dois.
7. **Dado de paciente não sai do computador.** Fora do git e da busca web. No texto, só agregados; linha individual, só se o `AGENTS.md` do projeto disser que o dado é anonimizado.
8. **Ética em pesquisa fica fora.** O PAR organiza o documento com o que o pesquisador informa e não opina."""

RUNTIME = """\
**PAR {version}** · raiz do plugin: `${{CLAUDE_PLUGIN_ROOT}}` (se aparecer a variável em vez de um caminho, você está no Antigravity: a raiz é a pasta que contém este arquivo e o `shims/`)
- **CLI:** `prumo <args>`. No Antigravity, ou se `prumo` não existir, `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso em cada comando.
- **Falhou?** Uma linha `PAR:` traz a correção: repasse-a e pare. Se faltar o CLI ou um projeto `pj_*`, use `/par:start`.
- **Tools MCP:** `mcp__plugin_par_prumo__*` no Claude, `<pasta do plugin>_prumo` no Antigravity.
- **Skills:** `/par:<skill>` no Claude, `/<skill>` no Antigravity.
- **Agents:** em `<raiz>/agents/`. Se o host não registrar o agent, despache um subagent com o corpo do arquivo; sem subagent, siga-o você mesmo.
- **Base pessoal:** `~/.config/prumo/`, se existir. Ao escrever, planejar análise ou revisar, leia o que for pertinente e diga o que usou."""

ANTIGRAVITY = """\
**PAR {version}**, plugin de pesquisa em saúde. Para bibliografia, wiki, pergunta do estudo, protocolo, escrita ou revisão, use a skill correspondente antes de agir; `/start` quando não souber qual.
- **Raiz:** a pasta em `~/.gemini/config/plugins/` que contém este `rules/`.
- **CLI:** `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso em cada comando."""

_FRONT_RE = re.compile(r"\A---\n(.*?)\n---", re.DOTALL)


def replace_block(text: str, tag: str, body: str, *, where: str = "") -> str:
    """Troca o miolo do bloco `prumo:<tag>` e preserva o resto."""
    begin, end = f"<!-- prumo:{tag}:begin -->", f"<!-- prumo:{tag}:end -->"
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        raise SystemExit(f"gen_indexes: marcadores 'prumo:{tag}' não encontrados em {where}.")
    # lambda: o corpo é texto livre, não template de re.sub
    return pattern.sub(lambda _: f"{begin}\n{body.strip()}\n{end}", text)


def render_skills_table(registry: SkillRegistry) -> str:
    """README: uma linha por modo."""
    lines = ["| Você diz | Invocação | Resultado |", "|---|---|---|"]
    for name in registry.names():
        skill = registry.get(name)
        if not skill.modes:
            lines.append(f'| "por onde eu começo?" | `/par:{name}` | {skill.description} |')
        for mode in skill.modes:
            lines.append(
                f'| "{mode.phrases[0]}" | `/par:{name} {mode.name}` | {mode.description} |'
            )
    return "\n".join(lines)


def render_modes_table(skill: SkillManifest) -> str:
    """Porta da skill: modo, resultado e frases típicas."""
    lines = ["| Modo | Resultado | Você diz |", "|---|---|---|"]
    for mode in skill.modes:
        said = "; ".join(f'"{p}"' for p in mode.phrases)
        lines.append(f"| [`{mode.name}`](modes/{mode.name}.md) | {mode.description} | {said} |")
    return "\n".join(lines)


def with_allowed_tools(text: str, skill: SkillManifest, *, where: str) -> str:
    """`allowed-tools` da porta = união ordenada dos modos."""
    tools = list(dict.fromkeys(t for m in skill.modes for t in m.allowed_tools))
    match = _FRONT_RE.match(text)
    if not match:
        raise SystemExit(f"gen_indexes: {where} sem frontmatter.")
    front = [ln for ln in match.group(1).split("\n") if not ln.startswith("allowed-tools:")]
    front.append("allowed-tools: " + " ".join(tools))
    return "---\n" + "\n".join(front) + "\n---" + text[match.end() :]


def render_all(registry: SkillRegistry) -> dict[Path, str]:
    """Conteúdo esperado de cada arquivo com bloco gerado."""
    runtime = RUNTIME.format(version=__version__)
    blocks: dict[Path, dict[str, str]] = {
        REPO / "README.md": {"skills-table": render_skills_table(registry)},
        REPO / "agents" / "reader.md": {"runtime": runtime},
        REPO / "rules" / "AGENTS.md": {
            "antigravity-rules": "\n\n".join(
                [ANTIGRAVITY.format(version=__version__), GOAL, GUARDRAILS]
            )
        },
    }
    for name in registry.names():
        skill = registry.get(name)
        blocks[skill.path] = {"guardrails": f"{GOAL}\n\n{GUARDRAILS}", "runtime": runtime}
        if skill.modes:
            blocks[skill.path]["modes-table"] = render_modes_table(skill)

    out: dict[Path, str] = {}
    for path, tags in blocks.items():
        text, where = path.read_text(encoding="utf-8"), str(path.relative_to(REPO))
        for tag, body in tags.items():
            text = replace_block(text, tag, body, where=where)
        out[path] = text
    for name in registry.names():
        skill = registry.get(name)
        if skill.modes:
            out[skill.path] = with_allowed_tools(out[skill.path], skill, where=name)
    return out


def main() -> int:
    registry, _ = load_skill_registry(REPO / "skills", strict=True)
    stale = {
        path: text
        for path, text in render_all(registry).items()
        if text != path.read_text(encoding="utf-8")
    }
    names = ", ".join(str(p.relative_to(REPO)) for p in stale)
    if "--check" in sys.argv:
        print(f"gen_indexes: desatualizado: {names}" if stale else "gen_indexes: em dia.")
        return 1 if stale else 0
    for path, text in stale.items():
        path.write_text(text, encoding="utf-8")
    print(f"gen_indexes: atualizado: {names}" if stale else "gen_indexes: em dia.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
