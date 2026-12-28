"""Normalizador do Markdown do wiki (wikilink, embed, callout, block ID) → Pandoc Markdown.

Citação é gramática Pandoc pura (``core/citations``); aqui não há regra de citação.

- ``[[file]]`` → ``file`` (texto plano)
- ``[[file|alias]]`` → ``alias``
- ``![[img.png]]`` → ``![](caminho_resolvido)`` (busca relativa)
- ``![[paper.pdf#page=N]]`` → ``""`` + warning (Pandoc não suporta)
- ``> [!tipo] [titulo]`` / ``> corpo`` → ``> **titulo**`` / ``> corpo``
- ``^anchor`` (block ID, no fim da linha) → removido; superscript Pandoc
  (``^1^``, ``R^2^``) passa intacto
- Code blocks, footnotes, tags: passthrough.

``normalize_markdown_with_map`` devolve, junto do texto, um span-map lossless
norm↔source (``SpanFragment``); ``normalize_markdown`` é o wrapper textual.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from par.core import pj_layout

logger = logging.getLogger(__name__)

_FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?\n?", re.DOTALL)
_CODE_FENCE_RE = re.compile(r"(```.*?\n.*?\n```)", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"(`[^`\n]+`)")

# O charset do alvo NÃO exclui `@` — de propósito, e sem reintroduzir
# suporte ao legado. Enquanto excluía (resíduo do reconhecedor legado), um
# `[[@smith2020]]` remanescente passava INTACTO pelo normalizador e o pandoc
# entregava `[(Smith 2020)]` no docx; com alias, `[[@jones2021|Jones et al.]]`
# virava `[(Jones 2021, |Jones et al.)]` — texto corrompido DENTRO da
# citação, sem erro nenhum. Caindo na regra normal de wikilink, `[[@key]]`
# degrada para `@key`, que é citação narrativa Pandoc VÁLIDA: o pior caso
# passa a ser uma citação correta em vez de docx corrompido.
_WIKILINK_RE = re.compile(r"\[\[([^\]\|]+)(?:\|([^\]]+))?\]\]")
_IMAGE_EMBED_RE = re.compile(r"!\[\[([^\]]+)\]\]")
# Block ID só vale no FIM da linha (`texto ^id` ou `^id` sozinho numa linha,
# a forma das listas e tabelas). Sem essa âncora, o superscript Pandoc depois
# de espaço (`^1^Afiliação`, `... desfecho. ^a^Nota`) também casava, e o export
# apagava o `\n^1` ou o ` ^a`: a afiliação colava no parágrafo anterior.
_BLOCK_ID_RE = re.compile(r"(?:^|[ \t])\^[A-Za-z0-9-]+(?=[ \t]*$)", re.MULTILINE)
_CALLOUT_HEADER_RE = re.compile(r"^>\s*\[!(\w+)\](?:\s+(.+))?\s*$")


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Separa YAML frontmatter do corpo. Retorna ``({}, body)`` se ausente."""
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    meta = yaml.safe_load(match.group(1)) or {}
    return meta, text[match.end() :]


def split_frontmatter_raw(text: str) -> tuple[str, str]:
    """Separa o frontmatter VERBATIM (delimitadores ``---`` inclusos) do corpo.

    Para quem reescreve o arquivo: parsear e serializar o YAML apagaria comentários e
    formatação. Retorna ``(raw_block, body)``, com ``raw_block + body == text`` sempre.
    """
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return "", text
    return match.group(0), text[match.end() :]


def set_frontmatter_key(text: str, key: str, value: Any) -> str:
    """Grava ou substitui UMA chave de topo no frontmatter, sem re-dump do bloco.

    Só as linhas da chave ``key`` (e suas continuações indentadas ou de lista)
    são reescritas, com o valor renderizado por ``yaml.safe_dump``; toda outra
    linha — comentários e ordem de chaves inclusos — fica byte a byte igual
    (ADR-0009). Chave ausente vai ao fim do bloco; sem frontmatter, o bloco é
    criado no topo do texto.
    """
    rendered = yaml.safe_dump({key: value}, sort_keys=False, allow_unicode=True).rstrip("\n")
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return f"---\n{rendered}\n---\n\n{text}"
    inner = match.group(1)
    lines = inner.split("\n") if inner.strip() else []
    start = next((i for i, ln in enumerate(lines) if ln.startswith(f"{key}:")), None)
    if start is None:
        lines.append(rendered)
    else:
        end = start + 1
        last = end
        while end < len(lines):
            ln = lines[end]
            if ln.startswith((" ", "\t", "-")):
                last = end = end + 1
            elif not ln.strip():
                end += 1  # linha vazia só conta se uma continuação vier depois
            else:
                break
        lines[start:last] = [rendered]
    return text[: match.start(1)] + "\n".join(lines) + text[match.end(1) :]


@dataclass(frozen=True)
class _Edit:
    """Substituição pontual coletada sobre o texto-fonte original (não aplicada ainda)."""

    start: int
    end: int
    replacement: str


def _code_spans(text: str) -> list[tuple[int, int]]:
    """Spans intocáveis: fences primeiro; código inline só se não estiver dentro de um fence."""
    spans = [m.span() for m in _CODE_FENCE_RE.finditer(text)]
    for m in _INLINE_CODE_RE.finditer(text):
        if not any(s <= m.start() < e for s, e in spans):
            spans.append(m.span())
    return sorted(spans)


def _in_spans(pos: int, spans: list[tuple[int, int]]) -> bool:
    return any(s <= pos < e for s, e in spans)


def _resolve_image(name: str, page_dir: Path | None) -> Path | None:
    if page_dir is None:
        return None
    direct = page_dir / name
    if direct.is_file():
        return direct
    parent = page_dir.parent
    for candidate in (
        pj_layout.pdfs_dir(parent) / name,
        pj_layout.pdfs_dir(parent.parent) / name,
    ):
        if candidate.is_file():
            return candidate
    return None


def _collect_edits(text: str, page_dir: Path | None, code: list[tuple[int, int]]) -> list[_Edit]:
    """Roda cada regra via ``finditer`` sobre o texto-fonte original e coleta os edits.

    Edits cujo início cai dentro de um span de código são descartados aqui
    mesmo (o código é intocável). Sobreposições entre regras são resolvidas
    depois, em ``_dedupe``.
    """
    edits: list[_Edit] = []

    def add(start: int, end: int, replacement: str) -> None:
        if _in_spans(start, code):
            return
        edits.append(_Edit(start, end, replacement))

    for m in _IMAGE_EMBED_RE.finditer(text):
        ref = m.group(1)
        if "#page=" in ref:
            logger.warning("Embed PDF com page âncora não suportado em export: %s", ref)
            add(m.start(), m.end(), "")
            continue
        path = _resolve_image(ref, page_dir)
        if path is None:
            logger.warning("Imagem não encontrada: %s", ref)
            add(m.start(), m.end(), f"![]({ref})")
        else:
            add(m.start(), m.end(), f"![]({path})")

    for m in _WIKILINK_RE.finditer(text):
        if m.start() > 0 and text[m.start() - 1] == "!":
            continue  # embed de imagem — já coberto pela regra de imagem, que tem precedência
        target, alias = m.group(1), m.group(2)
        add(m.start(), m.end(), alias if alias else target)

    offset = 0
    for line in text.split("\n"):
        callout_match = _CALLOUT_HEADER_RE.match(line)
        if callout_match:
            title = callout_match.group(2)
            if title:
                # Título vira um PAR de edits (prefixo/sufixo), não uma edit única:
                # o interior do título fica de fora, para que padrões aninhados
                # (citação, wikilink, block-id) sobrevivam ao _dedupe e componham.
                add(offset, offset + callout_match.start(2), "> **")
                title_end = offset + callout_match.start(2) + len(title.rstrip())
                add(title_end, offset + len(line), "**")
            else:
                end = offset + len(line)
                if end < len(text) and text[end] == "\n":
                    end += 1  # sem título: remove a linha inteira, incluindo o \n
                add(offset, end, "")
        offset += len(line) + 1

    for m in _BLOCK_ID_RE.finditer(text):
        add(m.start(), m.end(), "")

    return edits


def _dedupe(edits: list[_Edit]) -> list[_Edit]:
    """Ordena por início; em sobreposição, mantém quem começa antes (maior, em empate)."""
    picked: list[_Edit] = []
    for edit in sorted(edits, key=lambda e: (e.start, -(e.end - e.start))):
        if picked and edit.start < picked[-1].end:
            logger.debug("edit sobreposto descartado: %s", edit)
            continue
        picked.append(edit)
    return picked


def normalize_markdown(text: str, page_dir: Path | None = None) -> str:
    """Aplica todas as regras de normalização do Markdown do wiki → Pandoc.

    Args:
        text: markdown do wiki (sem frontmatter; chame ``split_frontmatter`` antes).
        page_dir: diretório da página-fonte para resolver embeds de imagem.
    """
    code = _code_spans(text)
    out: list[str] = []
    cursor = 0
    for edit in _dedupe(_collect_edits(text, page_dir, code)):
        out += [text[cursor : edit.start], edit.replacement]
        cursor = edit.end
    return "".join(out) + text[cursor:]
