"""Regenera os blocos delimitados de índice a partir das fontes únicas.

Fontes (constitution, princípio VII):
- skills/<nome>/SKILL.md + skills/<nome>/modes/*.md → tabela do README, catálogo do
  router `start`, tabela frase→modo e frontmatter derivado de cada skill com modos
- docs/superpowers/{specs,plans,plans/archive}/*.md (frontmatter) → docs/_index.md
- docs/adr/adr-*.md → docs/adr/_index.md
- .github/scripts/prose_conventions.md → bloco `prumo:prose` das skills de prosa (ADR-0021)
- src/par/_version.py → bloco prumo:runtime das 5 portas com modos, do `start` e de
  `agents/reader.md` (este gerador é o único escritor do bloco; ADR-0038) e bloco
  prumo:antigravity-rules de `rules/AGENTS.md` (ADR-0050)

Uso:
    uv run python .github/scripts/gen_indexes.py          # reescreve os blocos
    uv run python .github/scripts/gen_indexes.py --check  # exit 1 se algo está stale (CI)
"""

from __future__ import annotations

import re
import sys
from functools import cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from par._version import __version__  # noqa: E402
from par.core.skills import SkillManifest, SkillRegistry, load_skill_registry  # noqa: E402

_FRONT_RE = re.compile(r"\A---\n(.*?)\n---", re.DOTALL)


def replace_block(text: str, tag: str, body: str, *, where: str = "") -> str:
    """Substitui o miolo entre os marcadores `prumo:<tag>` preservando o resto.

    O corpo é inserido via lambda pra não ser interpretado como template de
    replacement do ``re.sub`` (um ``\\d`` ou ``\\g<0>`` em texto livre quebraria).
    """
    begin = f"<!-- prumo:{tag}:begin -->"
    end = f"<!-- prumo:{tag}:end -->"
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.DOTALL)
    suffix = f" em {where}" if where else ""
    if not pattern.search(text):
        raise SystemExit(f"gen_indexes: marcadores 'prumo:{tag}' não encontrados{suffix}.")
    return pattern.sub(lambda _: begin + "\n" + body.strip() + "\n" + end, text)


def _front_field(path: Path, field: str) -> str:
    match = _FRONT_RE.match(path.read_text(encoding="utf-8"))
    if not match:
        return "—"
    found = re.search(rf"^{field}:\s*(.+)$", match.group(1), re.MULTILINE)
    return found.group(1).strip().strip('"') if found else "—"


def _one_line(text: str) -> str:
    return " ".join(text.split())


def render_skills_table(registry: SkillRegistry) -> str:
    """Uma linha por modo (frase típica → invocação); skill sem modos ocupa uma linha."""
    lines = ["| Você diz | Invocação | O que faz |", "|---|---|---|"]
    for name in registry.names():
        skill = registry.get(name)
        if not skill.modes:
            lines.append(f"| — | `/par:{name}` | {_one_line(skill.description)} |")
            continue
        for mode in skill.modes:
            lines.append(
                f'| "{mode.phrases[0]}" | `/par:{name} {mode.name}` | '
                f"{_one_line(mode.description)} |"
            )
    return "\n".join(lines)


def render_skills_catalog(registry: SkillRegistry) -> str:
    lines = []
    for name in registry.names():
        skill = registry.get(name)
        if not skill.modes:
            lines.append(f"- `/par:{name}` — {_one_line(skill.description)}")
            continue
        for mode in skill.modes:
            lines.append(
                f'- `/par:{name} {mode.name}` — "{mode.phrases[0]}" — {_one_line(mode.description)}'
            )
    return "\n".join(lines)


def render_modes_table(skill: SkillManifest) -> str:
    """Tabela frase → modo do ``SKILL.md`` (todas as frases de todos os modos)."""
    lines = ["| Você diz | Modo |", "|---|---|"]
    for mode in skill.modes:
        for phrase in mode.phrases:
            lines.append(f'| "{phrase}" | `{mode.name}` |')
    return "\n".join(lines)


# Regra exata (não curinga): pré-aprova só o item 1 do preflight `cli`.
_PF_VERSION_RULE = "Bash(prumo --version)"


def derived_frontmatter(skill: SkillManifest) -> dict[str, str]:
    """Chaves do frontmatter de uma skill com modos, derivadas dos modos (Princípio VII).

    ``when_to_use`` sai das frases; ``allowed-tools`` é a união ordenada dos modos,
    mais ``Bash(prumo --version)`` quando algum modo exige ``cli`` (o preflight manda
    rodar esse comando primeiro); ``argument-hint`` lista os modos. Cada valor já vem
    serializado como YAML.
    """
    tools: list[str] = []
    for mode in skill.modes:
        tools.extend(tool for tool in mode.allowed_tools if tool not in tools)
    if any("cli" in m.requires for m in skill.modes) and _PF_VERSION_RULE not in tools:
        tools.append(_PF_VERSION_RULE)
    names = [m.name for m in skill.modes]
    when = ["when_to_use: |", f"  Modos: {', '.join(names)}. Frases típicas:"]
    for mode in skill.modes:
        quoted = "; ".join(f'"{p}"' for p in mode.phrases)
        when.append(f"  - {mode.name}: {quoted}")
    return {
        "when_to_use": "\n".join(when),
        "allowed-tools": "allowed-tools: " + " ".join(tools),
        "argument-hint": f'argument-hint: "[{"|".join(names)}] [argumentos do modo]"',
    }


def replace_frontmatter_key(text: str, key: str, rendered: str, *, where: str) -> str:
    """Substitui ``key`` (escalar ou bloco ``|``) no frontmatter; insere antes de ``prumo:``."""
    match = _FRONT_RE.match(text)
    if not match:
        raise SystemExit(f"gen_indexes: {where} sem frontmatter.")
    lines = match.group(1).split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.startswith(f"{key}:")), None)
    new_lines = rendered.split("\n")
    if start is None:
        anchor = next((i for i, ln in enumerate(lines) if ln.startswith("prumo:")), len(lines))
        lines[anchor:anchor] = new_lines
    else:
        end = start + 1
        while end < len(lines) and lines[end].startswith(" "):
            end += 1
        lines[start:end] = new_lines
    return "---\n" + "\n".join(lines) + "\n---" + text[match.end() :]


def _h1_index(lines: list[str]) -> int | None:
    """Índice da primeira linha ``# `` (H1) em ``lines``, ou ``None``."""
    return next((i for i, ln in enumerate(lines) if ln.startswith("# ")), None)


def _h1(text: str) -> str | None:
    """Texto do primeiro H1 de ``text``, ou ``None`` se não houver."""
    lines = text.splitlines()
    i = _h1_index(lines)
    return None if i is None else lines[i][2:].strip()


def _guide_title(path: Path) -> str:
    """Título do guia: ``title`` do frontmatter; sem ele, o primeiro H1 da página."""
    title = _front_field(path, "title")
    if title != "—":
        return title
    return _h1(path.read_text(encoding="utf-8")) or "—"


def render_kb_index() -> str:
    sp = REPO / "docs" / "superpowers"
    lines = ["**Guias:**", ""]
    for p in sorted((REPO / "docs").glob("*.md")):
        if p.name != "_index.md":
            lines.append(f"- [[{p.stem}]] · {_guide_title(p)}")
    lines += ["", "**Specs** (não-perecíveis):", ""]
    for p in sorted((sp / "specs").glob("*.md")):
        lines.append(f"- [[superpowers/specs/{p.stem}]] · {_front_field(p, 'status')}")
    lines += ["", "**Plans ativos:**", ""]
    active = sorted((sp / "plans").glob("*.md"))
    if active:
        lines += [f"- [[superpowers/plans/{p.stem}]] · {_front_field(p, 'status')}" for p in active]
    else:
        lines.append("- (nenhum)")
    archived = sorted((sp / "plans" / "archive").glob("*.md"))
    lines += ["", f"**Plans arquivados:** {len(archived)} em `superpowers/plans/archive/`", ""]
    lines += ["**ADRs:** ver [[adr/_index|índice de ADRs]]"]
    return "\n".join(lines)


def render_adr_index() -> str:
    lines = []
    for p in sorted((REPO / "docs" / "adr").glob("adr-*.md")):
        text = p.read_text(encoding="utf-8")
        h1 = _h1(text)
        if h1 is None:
            h1 = p.stem
        status_m = re.search(r"^- Status:\s*(.+)$", text, re.MULTILINE)
        status = status_m.group(1).strip() if status_m else "—"
        title = h1.split("—", 1)[1].strip() if "—" in h1 else h1
        lines.append(f"- [[adr/{p.stem}]] — {title} · {status}")
    return "\n".join(lines)


_PREFLIGHT_HEADER = "> **Preflight — antes de qualquer operação deste modo:**\n>"

# Superfície e versão (A7), versão curta: a árvore completa (CLI antigo, outra
# raiz do plugin, instalar o uv) mora só no passo 2 do `/par:start`. Reconhece as
# falhas pela linha `PAR:`, nunca pelo exit 127 (ambíguo entre shells).
_PF_CLI = """\
**Superfície e CLI:** fora de um agente com terminal no seu Mac, Linux ou WSL2 (Claude Code
no app ou no terminal, Antigravity, Codex no app ChatGPT ou no terminal), isto é, numa
tarefa do Cowork, num chat web, numa sessão SSH ou no Windows fora do WSL2, diga em uma frase
que este modo não roda aqui e pare. Senão, rode `prumo --version`
(sem `prumo`, a forma `sh … --version` do bloco PAR; cada comando pedirá permissão). O
esperado é `prumo <versão do bloco PAR da porta>`.
- Linha `PAR:` do sandbox (saída 77): ofereça repetir o comando fora do sandbox, pedindo
  permissão.
- Qualquer outra saída (outra versão, `PAR: falta o uv`, outra linha `PAR:`, nada): roteie
  para `/par:start`, que resolve, e pare.
Nunca simule a operação."""

_PF_INIT = (
    "**Estrutura:** se o diretório não tiver `docs/references/` de um `pj_*`,\n"
    "oriente `prumo init pj_<nome>`; nunca crie o scaffold à mão."
)

_PF_QMD = (
    "**Busca semântica (qmd):** rode `qmd --version`; só\n"
    '`command not found` significa ausente. Se ausente, diga isso explicitamente ("busca semântica\n'
    'indisponível — resultados via leitura direta, mais lentos/parciais") e\n'
    "prossiga só no fallback documentado por esta skill; sem fallback, recuse a\n"
    "operação com o hint do `prumo doctor`."
)

# Skills só-qmd (sem `cli`) não ganham o item 1 — que roteia pro /start quando o
# CLI falta — então o item de qmd absorve essa frase de roteamento.
_PF_QMD_SEM_CLI = _PF_QMD + " Se precisar do stack completo, roteie para `/par:start`."

_PF_ZOTERO = (
    "**Zotero:** confira `prumo doctor --json` → `external_deps[name=zotero].present`;\n"
    "ausente/fechado → recuse operações que dependem dele citando o hint do doctor\n"
    "(abrir o Zotero; instalar Better BibTeX)."
)

_PREFLIGHT_PURE = (
    "> **Preflight:** esta skill é de julgamento puro — NÃO depende\n"
    "> de CLI, Zotero ou qmd e roda em qualquer host, até num chat. Não invente dados de\n"
    "> acervo/projeto: use apenas o que o usuário fornecer na conversa. Se a tarefa\n"
    "> pedir operação exata (citekey, contagem, export), roteie para a skill dedicada."
)


def _pf_item(n: int, text: str) -> str:
    """Prefixa a 1ª linha de ``text`` com ``> {n}. `` e o resto com ``>    `` (continuação)."""
    lines = text.split("\n")
    out = [f"> {n}. {lines[0]}"]
    out += [f">    {ln}" for ln in lines[1:]]
    return "\n".join(out)


def render_preflight(manifest: SkillManifest) -> str:
    """Compõe o bloco de preflight (ADR-0019) a partir de ``manifest.requires``.

    ``requires: []`` (julgamento puro) devolve a variante fixa ``_PREFLIGHT_PURE``.
    Caso contrário, concatena sub-blocos condicionados à classe de dependência
    presente em ``requires`` — ``cli`` (itens 1-2), ``qmd`` (item seguinte) e
    ``zotero`` (item seguinte) — renumerando 1..N conforme o que se aplica.
    Skills com ``qmd`` mas sem ``cli`` não têm o item 1 (que já cobre "CLI
    ausente → roteie pro /start"), então o item de qmd assume essa frase.
    """
    reqs = set(manifest.requires)
    if not reqs:
        return _PREFLIGHT_PURE
    parts = [_PREFLIGHT_HEADER]
    n = 1
    if "cli" in reqs:
        parts += [_pf_item(n, _PF_CLI), _pf_item(n + 1, _PF_INIT)]
        n += 2
    if "qmd" in reqs:
        qmd_text = _PF_QMD if "cli" in reqs else _PF_QMD_SEM_CLI
        parts.append(_pf_item(n, qmd_text))
        n += 1
    if "zotero" in reqs:
        parts.append(_pf_item(n, _PF_ZOTERO))
        n += 1
    return "\n".join(parts)


CONVENTIONS = REPO / ".github" / "scripts" / "prose_conventions.md"

# A fonte é `.github/scripts/prose_conventions.md`; o bloco é regerado.
_PROSE_HEADER = "> **Contrato de prosa.**"


@cache
def _fragment(name: str) -> str:
    """Extrai o fragmento ``<!-- prose:<name>:begin/end -->`` de ``prose_conventions.md``."""
    text = CONVENTIONS.read_text(encoding="utf-8")
    pattern = re.compile(
        re.escape(f"<!-- prose:{name}:begin -->")
        + r"\n(.*?)\n"
        + re.escape(f"<!-- prose:{name}:end -->"),
        re.DOTALL,
    )
    match = pattern.search(text)
    if not match:
        raise SystemExit(
            f"gen_indexes: fragmento 'prose:{name}' ausente em {CONVENTIONS.relative_to(REPO)}."
        )
    return match.group(1).strip()


def render_prose(manifest: SkillManifest) -> str:
    """Compõe o bloco de prosa (ADR-0021) a partir de ``prose_conventions.md``.

    Corpo = cabeçalho + item de idioma + ``core``. O item de idioma tem três
    variantes, em ordem de precedência: ``lang-locked`` (skill com
    ``prumo.locale_lock``, com ``{locale}`` interpolado), ``lang-cli`` (skill que
    declara ``cli`` em ``requires`` — o idioma vem resolvido do ``prumo write
    prep``, não recomposto em prosa) e ``lang-free`` (julgamento puro, sem CLI
    para consultar).
    """
    if manifest.locale_lock:
        lang = _fragment("lang-locked").replace("{locale}", manifest.locale_lock)
    elif "cli" in manifest.requires:
        lang = _fragment("lang-cli")
    else:
        lang = _fragment("lang-free")
    return "\n".join([_PROSE_HEADER, lang, _fragment("core")])


def stamp_block(text: str, tag: str, body: str, *, where: str, after: str = "") -> str:
    """Insere/atualiza o bloco ``prumo:<tag>`` no corpo (após frontmatter) de um SKILL.md.

    Idempotente: se os marcadores já existem, delega a ``replace_block``. Na
    primeira estampagem, ancora logo após ``after`` (quando presente no texto) e,
    na falta dele, após a primeira linha ``# `` (H1). Sem âncora, aborta.

    ``after`` é como a ordem entre blocos machine-owned é declarada: o de prosa
    passa o fim do preflight pra nascer embaixo dele.
    """
    begin = f"<!-- prumo:{tag}:begin -->"
    if begin in text:
        return replace_block(text, tag, body, where=where)
    block = f"\n{begin}\n{body.strip()}\n<!-- prumo:{tag}:end -->\n"
    if after:
        idx = text.find(after)
        if idx != -1:
            cut = idx + len(after)
            return text[:cut] + block + text[cut:]
    lines = text.splitlines(keepends=True)
    i = _h1_index(lines)
    if i is not None:
        return "".join(lines[: i + 1]) + block + "".join(lines[i + 1 :])
    raise SystemExit(f"gen_indexes: {where} sem âncora — não sei onde inserir o bloco '{tag}'")


def strip_block(text: str, tag: str) -> str:
    """Remove o bloco ``prumo:<tag>`` (e a linha em branco que o precede), se existir.

    Contrapartida de ``stamp_block``: uma skill que deixa de declarar ``prose:``
    não pode ficar com o bloco órfão — sem isto o ``--check`` diria "em dia" pra
    um contrato que a skill não declara mais.
    """
    pattern = re.compile(
        r"\n?" + re.escape(f"<!-- prumo:{tag}:begin -->") + r".*?"
        f"{re.escape(f'<!-- prumo:{tag}:end -->')}" + r"\n",
        re.DOTALL,
    )
    return pattern.sub("", text)


def render_skill_blocks(manifest: SkillManifest) -> list[tuple[str, str, str]]:
    """Blocos machine-owned de um ``SKILL.md``, em ordem: ``(tag, body, after)``.

    ``body`` vazio significa "este bloco NÃO deve existir nesta skill" — é assim
    que a remoção fica simétrica à estampagem.
    """
    if manifest.modes:
        # A porta da skill não opera: preflight e prosa moram em cada modo.
        return [
            ("preflight", "", ""),
            ("prose", "", ""),
            ("modes-table", render_modes_table(manifest), ""),
        ]
    preflight_end = "<!-- prumo:preflight:end -->\n"
    return [
        ("preflight", render_preflight(manifest), ""),
        ("prose", render_prose(manifest) if manifest.prose else "", preflight_end),
    ]


def render_runtime() -> str:
    """Bloco ``prumo:runtime``: versão, raiz do plugin, forma `sh`, tools MCP, agents por host e a
    base de conhecimento pessoal (ADR-0045).

    Lê o ``__version__`` global do módulo na hora da chamada. O Claude troca o
    ``${CLAUDE_PLUGIN_ROOT}`` (com chaves) ao carregar o SKILL.md e o corpo do agent; o
    Antigravity e o Codex não trocam, e o bloco diz como achar a raiz (ADR-0040).
    """
    return (
        f"**PAR {__version__}** · raiz do plugin: `${{CLAUDE_PLUGIN_ROOT}}` (se ali "
        "aparecer a variável `CLAUDE_PLUGIN_ROOT` em vez de um caminho, você está no "
        "Antigravity ou no Codex: a raiz é a pasta que contém o `skills/` ou o `agents/` "
        "deste arquivo)\n"
        "- CLI: `prumo`. Se `prumo` não existir nesta sessão (fora do Claude, ou hooks "
        'bloqueados pela organização), use `sh "${CLAUDE_PLUGIN_ROOT}/shims/prumo"` com a raiz '
        "acima: funciona igual, mas cada comando pode pedir permissão. No Antigravity e no "
        "Codex esse é o caminho normal: cada comando abre um shell novo, então escreva sempre "
        "a raiz por extenso, sem avisar nada sobre hooks. Onde o texto disser `prumo <args>`, "
        'rode `sh "<raiz>/shims/prumo" <args>`.\n'
        "- Tools MCP do PAR (servidor `prumo`): `mcp__plugin_par_prumo__*` no Claude, "
        "`mcp__prumo__*` no Codex; no Antigravity o prefixo é o nome da pasta do plugin, "
        "`<pasta>_prumo` (`par_prumo` na pasta `par`; o `prumo doctor` diz qual).\n"
        "- Invocação: o texto escreve `/par:<skill>` (Claude); no Codex e no app ChatGPT é "
        "`$par:<skill>`, no Antigravity `/<skill>`.\n"
        "- Agents: `${CLAUDE_PLUGIN_ROOT}/agents/`. No Antigravity, se houver as tools "
        "`define_subagent` e `invoke_subagent`, defina um subagent com o corpo do agent como "
        "instrução e invoque-o com a tarefa: o PDF longo fica fora desta conversa. Sem tool "
        "de subagent no host, leia o agent e siga-o você mesmo.\n"
        "- Base de conhecimento do pesquisador: `~/.config/prumo/` (ou "
        "`$XDG_CONFIG_HOME/prumo/`), se existir. Em pergunta ou tarefa de redação, método, "
        "análise de dados ou machine learning, ANTES de responder liste a base (`ls -R`), leia "
        "os arquivos pertinentes e diga ao usuário qual usou, ou que nenhum era pertinente. Nos "
        "modos que rodam `prumo write prep`, o índice já vem em `knowledge` (caminho e título)."
    )


def render_antigravity_rules() -> str:
    """Bloco ``prumo:antigravity-rules`` de ``rules/AGENTS.md`` (ADR-0050).

    O Antigravity carrega ``rules/`` da raiz do plugin em TODA conversa, inclusive as que
    não são de pesquisa: o texto é curto e só aponta para as skills, que trazem o bloco
    ``prumo:runtime`` completo. A raiz sai do caminho medido na ADR-0040.
    """
    return (
        f"**PAR {__version__}**: plugin de pesquisa em saúde (Zotero, wiki, protocolo, "
        "escrita e revisão).\n"
        "- Pedido de bibliografia, paper, wiki, pergunta do estudo, protocolo, draft ou "
        "revisão: use a skill do PAR antes de agir (`/start` quando não souber qual); ela traz "
        "o passo a passo.\n"
        "- Raiz do plugin: a pasta em `~/.gemini/config/plugins/` que contém este `rules/`. "
        'CLI: `sh "<raiz>/shims/prumo" <args>`, com a raiz por extenso, porque cada comando '
        "abre um shell novo.\n"
        "- Tools MCP do PAR: servidor `<pasta>_prumo` (`par_prumo` na pasta `par`).\n"
        "- O PAR não instala hooks no Antigravity: não avise nada sobre hooks."
    )


# Alvos do bloco runtime: as portas com modos, o `start` e o único agent com Bash.
_RUNTIME_TARGETS = (
    "skills/paper/SKILL.md",
    "skills/protocol/SKILL.md",
    "skills/review/SKILL.md",
    "skills/wiki/SKILL.md",
    "skills/write/SKILL.md",
    "skills/start/SKILL.md",
    "agents/reader.md",
)


def _targets(registry: SkillRegistry) -> list[tuple[Path, str, str]]:
    runtime = render_runtime()
    return [
        (REPO / "README.md", "skills-table", render_skills_table(registry)),
        (REPO / "skills" / "start" / "SKILL.md", "skills-catalog", render_skills_catalog(registry)),
        (REPO / "docs" / "_index.md", "kb-index", render_kb_index()),
        (REPO / "docs" / "adr" / "_index.md", "adr-index", render_adr_index()),
        *((REPO / rel, "runtime", runtime) for rel in _RUNTIME_TARGETS),
        (REPO / "rules" / "AGENTS.md", "antigravity-rules", render_antigravity_rules()),
    ]


def main() -> int:
    check = "--check" in sys.argv
    stale: list[str] = []
    # Registry carregado UMA vez — tabela do README, catálogo do start e
    # estampagem dos blocos machine-owned consomem a mesma leitura.
    registry, _ = load_skill_registry(REPO / "skills", strict=True)

    def _sync(path: Path, rel: str, old: str, new: str) -> None:
        """Semântica única de --check/write — compartilhada pelos dois loops."""
        if new == old:
            return
        if check:
            stale.append(rel)
        else:
            path.write_text(new, encoding="utf-8")
            print(f"gen_indexes: atualizado {rel}")

    for path, tag, body in _targets(registry):
        rel = str(path.relative_to(REPO))
        if not path.exists():
            raise SystemExit(f"gen_indexes: alvo ausente: {rel}")
        old = path.read_text(encoding="utf-8")
        _sync(path, rel, old, replace_block(old, tag, body, where=rel))

    def _stamp(manifest: SkillManifest) -> None:
        rel = str(manifest.path.relative_to(REPO))
        old = manifest.path.read_text(encoding="utf-8")
        # Os blocos compõem sobre o mesmo texto — um único _sync por arquivo.
        new = old
        if manifest.modes:
            for key, rendered in derived_frontmatter(manifest).items():
                new = replace_frontmatter_key(new, key, rendered, where=rel)
        for tag, body, after in render_skill_blocks(manifest):
            new = (
                stamp_block(new, tag, body, where=rel, after=after)
                if body
                else strip_block(new, tag)
            )
        _sync(manifest.path, rel, old, new)

    for name in registry.names():
        skill = registry.get(name)
        _stamp(skill)
        for mode in skill.modes:
            _stamp(mode)

    if check and stale:
        print("gen_indexes --check: índices dessincronizados:", ", ".join(stale))
        print("Rode: uv run python .github/scripts/gen_indexes.py")
        return 1
    if check:
        print("gen_indexes --check: tudo em dia.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
