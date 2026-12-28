"""Ponte docx↔CriticMarkup (``prumo write review ingest``/``apply``).

O código garante, o agente propõe, o humano decide. Invariantes citados abaixo:

- **I1**: citação é átomo opaco. Edição que a toque é decisão humana, e a prosa
  extraída pelo adeu nunca decide nada sobre citação.
- **I2/I2b**: a identidade da citação vem do OOXML cru, com o estado do campo
  (``live``/``deleted``/``touched``). **I2c**: mover citação não é suportado, só
  diagnosticado.
- **I3-lite**: o fingerprint por citekey não muda entre export e ingest.
  **I3b**: agente nunca cunha citação.
- **I4**: o campo sai travado no export.
- **I5**: a bibliografia é função da fonte; nada dela é transplantado.
- **I6**: retirar citação exige confirmação humana explícita.
- **I8**: o docx revisado precisa ser do mesmo export e diferente dele.
- **Guarda A**: mudança em tabela, nota ou equação para o ingest. **Guarda B**:
  nenhuma marca some sem virar aplicação ou evento.

A leitura usa ElementTree, não o regex de ``export._read_docx_citations``, porque o
estado de cada campo depende dos ancestrais ``w:ins``/``w:del`` dos seus runs.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import logging
import re
import shlex
import subprocess
import sys
import zipfile
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, NoReturn, TypeVar, cast
from xml.etree import ElementTree as ET

import yaml
from pydantic import BaseModel, ValidationError

from par.core import criticmarkup
from par.core.citations import CITEKEY_RE, iter_citation_spans
from par.core.markdown import (
    SpanFragment,
    normalize_markdown,
    normalize_markdown_with_map,
    split_frontmatter_raw,
)
from par.domains.write.comments import extract_from_docx
from par.domains.write.errors import WriteError
from par.domains.write.export import (
    _ZOTERO_ITEM_CSL_MARKER,
    _norm_citation_spans,
    _parse_csl_payload,
    _validate_docx_structure,
    detect_project_root,
    slugify,
)
from par.domains.write.schemas.v1 import (
    CiteMapFile,
    CiteOccurrence,
    ReviewComment,
    ReviewCommentsFile,
    ReviewEvent,
    ReviewEventsFile,
    ReviewStatus,
    SpanMapFile,
)

logger = logging.getLogger(__name__)

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Namespace math (ECMA-376 parte 1, §22).
M_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"

# O texto do ElementTree já vem com as entidades XML resolvidas: um `html.unescape` a
# mais corromperia trechos como `&para=`.

# Vocabulário FECHADO dos kinds de evento gravados em `events.yaml`. As fachadas
# consomem estas constantes, nunca as strings.
EVENT_KIND_APPLIED = "applied"
EVENT_KIND_CITATION_DROP = "citation-drop"
EVENT_KIND_CITATION_TOUCHED_PROSE = "citation-touched-prose"
EVENT_KIND_UNANCHORED_MARK = "unanchored-mark"
EVENT_KIND_AMBIGUOUS_ANCHOR = "ambiguous-anchor"
EVENT_KIND_NON_IDENTITY_SPAN = "non-identity-span"


@dataclass(frozen=True)
class DocxCitation:
    """Uma ocorrência de citação lida do OOXML, com o estado do campo (I2b)."""

    occ_id: str
    citation_id: str
    citekeys: tuple[str, ...]
    fingerprints: dict[str, str]
    formatted: str
    state: Literal["live", "deleted", "touched"]


class SourceChangedError(WriteError):
    """Fonte mudou desde o export: sha256 do corpo diverge do span-map."""


class StructuralChangeError(WriteError):
    """Guarda A: mudança rastreada/comentário dentro de tabela, nota ou equação."""


class MarkLostError(WriteError):
    """Guarda B: uma marca extraída não pousou no destino (a contagem não fecha)."""


class CitationConservationError(WriteError):
    """Conservação de citação violada (I2/I2b/I3-lite/I8)."""


class AdeuUnavailableError(WriteError):
    """Backend de prosa (adeu, versão pinada no pyproject) ausente, estourou o
    tempo ou terminou com exit != 0.
    """


@dataclass
class _FieldRun:
    """Um `<w:r>` do documento + se está sob ancestral `w:ins`/`w:del`.

    ElementTree não tem ponteiro de pai: :func:`_collect_runs` carrega esse estado.
    """

    element: ET.Element
    in_ins: bool
    in_del: bool


def _local_tag(tag: str) -> str:
    """``{namespace}nome`` (Clark notation) → só ``nome``."""
    _, _, local = tag.rpartition("}")
    return local or tag


def _parse_document_xml(xml_bytes: bytes, docx_path: Path) -> ET.Element:
    """``ET.fromstring`` de ``word/document.xml``; XML malformado vira ``ValueError`` pt-BR.

    O docx revisado chega por e-mail, é a entrada mais hostil do módulo: nenhum
    ``ParseError`` cru pode vazar para o CLI.
    """
    try:
        return ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise ValueError(
            f"word/document.xml malformado em {docx_path}: {exc}. O docx "
            "revisado parece corrompido — confirme que o coautor enviou o "
            "arquivo .docx correto (não .doc renomeado/truncado) e rode "
            "novamente `prumo write review ingest ...`."
        ) from exc


def _collect_runs(root: ET.Element) -> list[_FieldRun]:
    """Coleta cada `<w:r>`, em ordem de documento, com o estado `w:ins`/`w:del` dos ancestrais."""
    runs: list[_FieldRun] = []

    def _walk(elem: ET.Element, in_ins: bool, in_del: bool) -> None:
        tag = _local_tag(elem.tag)
        if tag == "ins":
            in_ins = True
        elif tag == "del":
            in_del = True
        if tag == "r":
            runs.append(_FieldRun(elem, in_ins, in_del))
        for child in elem:
            _walk(child, in_ins, in_del)

    _walk(root, False, False)
    return runs


def _run_instr_text(run: _FieldRun) -> str | None:
    """Texto de `<w:instrText>` do run, ou ``None``.

    O Word renomeia o elemento para `<w:delInstrText>` dentro de deleção rastreada
    (ECMA-376 §17.16.14).
    """
    node = run.element.find(f"{W_NS}instrText")
    if node is None:
        node = run.element.find(f"{W_NS}delInstrText")
    if node is None:
        return None
    return node.text or ""


def _run_fld_char_type(run: _FieldRun) -> str | None:
    """Valor de `w:fldCharType` do `<w:fldChar>` dentro do run, se houver."""
    node = run.element.find(f"{W_NS}fldChar")
    if node is None:
        return None
    return node.get(f"{W_NS}fldCharType")


def _frame_instr_text(frame: list[_FieldRun]) -> str | None:
    """Concatena o texto de todos os `<w:instrText>` do campo (o Word às vezes o fragmenta)."""
    parts: list[str] = []
    found = False
    for run in frame:
        text = _run_instr_text(run)
        if text is not None:
            found = True
            parts.append(text)
    return "".join(parts) if found else None


def _frame_state(frame: list[_FieldRun]) -> Literal["live", "deleted", "touched"]:
    """``deleted`` se TODOS os runs do campo estão sob `w:del`; ``touched`` se só
    alguns estão sob `w:ins`/`w:del`; senão ``live``.
    """
    if frame and all(run.in_del for run in frame):
        return "deleted"
    if any(run.in_ins or run.in_del for run in frame):
        return "touched"
    return "live"


def _citation_from_frame(frame: list[_FieldRun], instr: str, occ_index: int) -> DocxCitation:
    """Monta o :class:`DocxCitation` de um campo Zotero já fechado (begin..end)."""
    payload = cast(
        dict[str, Any],
        _parse_csl_payload(instr, occ_index, error_cls=CitationConservationError),
    )
    citation_items = payload.get("citationItems") or []
    citekeys = tuple(item["id"] for item in citation_items)
    fingerprints = {item["id"]: item.get("prumoFingerprint", "") for item in citation_items}
    formatted = (payload.get("properties") or {}).get("formattedCitation", "")
    return DocxCitation(
        occ_id=str(payload.get("prumoOcc", "")),
        citation_id=str(payload.get("citationID", "")),
        citekeys=citekeys,
        fingerprints=fingerprints,
        formatted=str(formatted),
        state=_frame_state(frame),
    )


def read_docx_citations_with_state(docx_path: Path) -> list[DocxCitation]:
    """Lê as citações do docx revisado com o estado de cada campo (I2b), em ordem de documento.

    O estado vem dos ancestrais `w:ins`/`w:del` de todos os runs do campo, nunca do
    texto. Só lê e classifica: a conservação é de :func:`check_conservation`.

    Raises:
        CitationConservationError: `fldChar` desbalanceado (invalida a leitura dos
            campos seguintes) ou JSON inválido num campo Zotero.
        ValueError: `word/document.xml` malformado.
    """
    with zipfile.ZipFile(docx_path) as z:
        xml_bytes = z.read("word/document.xml")
    root = _parse_document_xml(xml_bytes, docx_path)
    runs = _collect_runs(root)

    citations: list[DocxCitation] = []
    stack: list[list[_FieldRun]] = []
    fld_char_index = 0
    occ_index = 0

    for run in runs:
        fld_type = _run_fld_char_type(run)
        if fld_type is not None:
            fld_char_index += 1

        if fld_type == "begin":
            stack.append([run])
            continue

        if fld_type == "end":
            if not stack:
                raise CitationConservationError(
                    "Campo OOXML colapsado em word/document.xml "
                    f'({docx_path}): `fldChar type="end"` (#{fld_char_index}) '
                    "sem `begin` correspondente. Provável corrupção do XML "
                    "(ex.: colar texto sobre um limite de campo) — I2b. "
                    "Re-exporte com `prumo write export --to docx` e peça "
                    "nova revisão sobre um docx novo."
                )
            frame = stack.pop()
            frame.append(run)
            instr = _frame_instr_text(frame)
            if instr is not None and _ZOTERO_ITEM_CSL_MARKER in instr:
                occ_index += 1
                citations.append(_citation_from_frame(frame, instr, occ_index))
            continue

        if stack:
            stack[-1].append(run)

    if stack:
        raise CitationConservationError(
            "Campo OOXML colapsado em word/document.xml "
            f'({docx_path}): {len(stack)} campo(s) com `fldChar type="begin"` '
            "sem `end` correspondente. Provável corrupção do XML — I2b. "
            "Re-exporte com `prumo write export --to docx` e peça nova "
            "revisão sobre um docx novo."
        )

    return citations


_ZOTERO_REWROTE_MSG = (
    "{n} campo(s) de citação deste docx foram reescritos pelo plugin do Zotero no Word "
    "(Refresh ou Add/Edit Citation) e perderam as marcas do PAR: o ingest não consegue "
    "parear as citações. Peça ao coautor a versão de antes de usar esses botões e rode o "
    "ingest nela. Ou guarde a cópia do coautor fora de build/exports/, re-exporte com "
    "`prumo write export {page} --to docx --force` (acrescente as mesmas opções do export "
    "original, como `--style` ou `--reference-doc`) e peça uma revisão nova sem os botões "
    "do Zotero."
)


def check_conservation(observed: list[DocxCitation], citemap: CiteMapFile) -> list[DocxCitation]:
    """Confere a conservação de citações do docx revisado contra o citemap do export.

    Para na primeira divergência, nesta ordem:

    0. `occ_id` vazio: o Zotero reescreveu o campo (Refresh ou Add/Edit Citation),
       porque o PAR sempre grava `prumoOcc`. Vem antes das duplicatas: vários vazios
       seriam diagnosticados como cópia colada (ADR-0037).
    1. `occ_id` duplicado. Um par exato `deleted` + `touched` é provável MOVE (I2c) e
       ganha mensagem própria; continua hard-fail.
    2. Multiconjunto `{occ_id: citekeys}` de todos os estados difere do citemap. Deleção
       RASTREADA preserva o campo no XML; ocorrência ausente foi achatada.
    3. Fingerprint por citekey difere (re-key no Zotero desde o export).
    4. Campo `touched`: exige decisão humana.

    Retorna as citações `deleted`, que viram drops a confirmar no `apply`.
    """
    rewritten = [citation for citation in observed if not citation.occ_id]
    if rewritten:
        raise CitationConservationError(
            _ZOTERO_REWROTE_MSG.format(n=len(rewritten), page=shlex.quote(citemap.page))
        )

    by_occ: dict[str, list[DocxCitation]] = {}
    for citation in observed:
        by_occ.setdefault(citation.occ_id, []).append(citation)

    for occ_id, group in by_occ.items():
        if len(group) < 2:
            continue
        states = {citation.state for citation in group}
        if len(group) == 2 and states == {"deleted", "touched"}:
            raise CitationConservationError(
                f"possível MOVE de citação (occ {occ_id}) — mover citação "
                "não é suportado; rejeite a mudança no Word e mova via "
                "edição da fonte (I2c)."
            )
        duplicated_citekeys = sorted({key for c in group for key in c.citekeys})
        raise CitationConservationError(
            f"occ_id duplicado no docx revisado: occ {occ_id} (citekeys "
            f"{', '.join(duplicated_citekeys)}) aparece {len(group)}x em "
            "word/document.xml (paste-clone, I2b). Rejeite a mudança no "
            "Word e mantenha uma única ocorrência do campo por citação; "
            "re-exporte com `prumo write export --to docx` se precisar "
            "recomeçar a revisão."
        )

    observed_citekeys: dict[str, list[str]] = {
        citation.occ_id: list(citation.citekeys) for citation in observed
    }
    citemap_citekeys: dict[str, list[str]] = {
        occ.occ_id: occ.citekeys for occ in citemap.occurrences
    }

    missing = sorted(set(citemap_citekeys) - set(observed_citekeys))
    if missing:
        missing_desc = "; ".join(
            f"occ {occ_id} (citekeys {', '.join(citemap_citekeys[occ_id])})" for occ_id in missing
        )
        raise CitationConservationError(
            f"Citação(ões) ausente(s) no docx revisado: {missing_desc} não "
            "aparece(m) mais em word/document.xml (achatada(s)/hard "
            "delete, I2) — deleção RASTREADA preserva o campo no XML, "
            "então o(s) campo(s) sumiu(ram) sem rastro. Rejeite a mudança "
            "no Word (delete a citação com Track Changes ativo) ou "
            "restaure o campo, e re-ingira."
        )

    extra = sorted(set(observed_citekeys) - set(citemap_citekeys))
    if extra:
        extra_desc = "; ".join(
            f"occ {occ_id} (citekeys {', '.join(observed_citekeys[occ_id])})" for occ_id in extra
        )
        raise CitationConservationError(
            f"Citação(ões) extra(s) no docx revisado: {extra_desc} não "
            "consta(m) no citemap (I2). Citação nova não é suportada "
            "neste MVP; re-exporte com `prumo write export --to docx` e "
            "reaplique a revisão sobre o docx novo."
        )

    for occ_id, expected_keys in citemap_citekeys.items():
        if observed_citekeys[occ_id] != expected_keys:
            raise CitationConservationError(
                f"Citekeys divergentes para occ {occ_id}: docx revisado tem "
                f"{observed_citekeys[occ_id]!r}, citemap tem "
                f"{expected_keys!r} (campo re-chaveado, I2). Re-exporte com "
                "`prumo write export --to docx` e reaplique a revisão sobre "
                "o docx novo."
            )

    citemap_fingerprints: dict[str, dict[str, str]] = {
        occ.occ_id: occ.fingerprints for occ in citemap.occurrences
    }
    for citation in observed:
        expected_fingerprints = citemap_fingerprints[citation.occ_id]
        if citation.fingerprints != expected_fingerprints:
            mismatched = sorted(
                key
                for key in set(citation.fingerprints) | set(expected_fingerprints)
                if citation.fingerprints.get(key) != expected_fingerprints.get(key)
            )
            raise CitationConservationError(
                f"Fingerprint divergente na citação occ {citation.occ_id} "
                f"(citekey(s) {', '.join(mismatched)}) — possível "
                "re-chaveamento no Zotero/BBT desde o export (I3-lite). "
                "Re-exporte com `prumo write export --to docx` e reaplique "
                "a revisão sobre o docx novo."
            )

    touched = [citation for citation in observed if citation.state == "touched"]
    if touched:
        occ_ids = ", ".join(citation.occ_id for citation in touched)
        raise CitationConservationError(
            f"citação editada dentro do campo (occ {occ_ids}) — decisão "
            "humana necessária; MVP não transplanta CITATION-TOUCHED; "
            "rejeite a mudança no Word ou trate manualmente."
        )

    return [citation for citation in observed if citation.state == "deleted"]


# --- Guarda A: mudanças estruturais -----------------------------------------
#
# Tabela, nota e equação não têm contrapartida confiável na prosa linear que o adeu
# extrai, e a âncora de texto não sabe onde pôr a mudança. Por isso o ingest para
# antes de chamar o adeu.

_STRUCTURAL_FIX_INSTRUCTION = (
    "peça ao coautor para mover a mudança para o corpo do texto ou aplique "
    "manualmente; re-exporte e re-ingira"
)

_STRUCTURAL_KIND_LABELS = {
    "ins": "inserção rastreada",
    "del": "deleção rastreada",
    "commentRangeStart": "comentário",
}


def _region_text(elem: ET.Element) -> str:
    """Texto de `w:t`/`m:t`/`w:delText` do elemento, pelo nome local da tag.

    Serve só para o trecho da mensagem da Guarda A.
    """
    parts = [node.text or "" for node in elem.iter() if _local_tag(node.tag) in ("t", "delText")]
    return "".join(parts).strip()


def _first_table_hit(document_xml: ET.Element) -> tuple[str, str] | None:
    """`(kind, trecho)` do primeiro `w:ins`/`w:del`/`w:commentRangeStart` sob `w:tbl`, ou `None`.

    O ancestral é `w:tbl`, não `w:tc`: o marcador de linha inteira inserida/deletada
    (`w:tr > w:trPr > w:ins`) fica fora de qualquer célula. O trecho é o texto da
    tabela, porque `w:commentRangeStart` e o marcador de linha não têm texto próprio.
    """
    for tbl in document_xml.iter(f"{W_NS}tbl"):
        for kind in ("ins", "del", "commentRangeStart"):
            if next(tbl.iter(f"{W_NS}{kind}"), None) is not None:
                return kind, _region_text(tbl)[:60]
    return None


def _first_note_hit(note_root: ET.Element, note_tag: str) -> tuple[str, str] | None:
    """Primeiro `w:ins`/`w:del` dentro de uma nota da parte já parseada, ou `None`.
    ``note_tag`` é `"footnote"` ou `"endnote"`.
    """
    for note in note_root.iter(f"{W_NS}{note_tag}"):
        for kind in ("ins", "del"):
            if next(note.iter(f"{W_NS}{kind}"), None) is not None:
                return kind, _region_text(note)[:60]
    return None


def _first_omath_hit(document_xml: ET.Element) -> tuple[str, str] | None:
    """Primeiro `w:ins`/`w:del` achado dentro de uma equação (`m:oMath`), ou `None`."""
    for omath in document_xml.iter(f"{M_NS}oMath"):
        for kind in ("ins", "del"):
            if next(omath.iter(f"{W_NS}{kind}"), None) is not None:
                return kind, _region_text(omath)[:60]
    return None


def _structural_change_message(region: str, kind: str, excerpt: str) -> str:
    """Mensagem pt-BR única da Guarda A: região, tipo da mudança, trecho e como corrigir."""
    label = _STRUCTURAL_KIND_LABELS.get(kind, kind)
    return (
        f"Mudança estrutural não suportada em região de {region}: {label} "
        f'(trecho: "{excerpt}"). O ingest de review não transplanta mudanças '
        "dentro de tabelas, notas de rodapé/fim ou equações — "
        f"{_STRUCTURAL_FIX_INSTRUCTION}."
    )


def assert_no_structural_changes(docx_path: Path) -> None:
    """Guarda A: recusa mudança rastreada ou comentário em tabela, nota ou equação.

    Para no primeiro achado. As notas ficam em partes próprias do zip
    (`word/footnotes.xml`, `word/endnotes.xml`), não em `word/document.xml`.

    Raises:
        StructuralChangeError: nomeia a região, o tipo e o trecho.
        ValueError: `word/document.xml` malformado.
    """
    with zipfile.ZipFile(docx_path) as z:
        document_xml = _parse_document_xml(z.read("word/document.xml"), docx_path)
        note_parts: list[tuple[str, ET.Element]] = []
        for part_name, note_tag in (
            ("word/footnotes.xml", "footnote"),
            ("word/endnotes.xml", "endnote"),
        ):
            try:
                note_parts.append((note_tag, ET.fromstring(z.read(part_name))))
            except KeyError:
                continue

    table_hit = _first_table_hit(document_xml)
    if table_hit is not None:
        kind, excerpt = table_hit
        raise StructuralChangeError(_structural_change_message("tabela", kind, excerpt))

    for note_tag, note_root in note_parts:
        note_hit = _first_note_hit(note_root, note_tag)
        if note_hit is not None:
            kind, excerpt = note_hit
            raise StructuralChangeError(_structural_change_message("nota", kind, excerpt))

    omath_hit = _first_omath_hit(document_xml)
    if omath_hit is not None:
        kind, excerpt = omath_hit
        raise StructuralChangeError(_structural_change_message("equação", kind, excerpt))


# --- Prosa: adeu pinado + parser de marcas com autoria ----------------------
#
# O formato de saída do adeu (a anotação `[Chg:<id> insert|delete] <Autor>` colada
# depois de cada marca) é contrato implícito com o parser abaixo. Por isso a versão é
# pinada, nunca flutuante: uma versão nova quebraria o pareamento em silêncio.

_ADEU_FOOTER_MARKER = "\n---\n## Footnotes"

_UNKNOWN_AUTHOR = "(desconhecido)"

_ADEU_TIMEOUT = 120


def _check_adeu_available() -> None:
    """Falha cedo se o adeu não está instalado neste Python.

    Em Python 3.11 o marker ``python_version >= '3.12'`` o deixa de fora, então o lock
    não basta: a checagem é por ``find_spec``.
    """
    if importlib.util.find_spec("adeu") is None:
        raise AdeuUnavailableError(
            "o backend de prosa (adeu) não está instalado neste ambiente Python. "
            "Pelo plugin: abra uma sessão nova; se persistir, apague a pasta e "
            "prepare de novo: rm -rf ~/.cache/prumo && prumo --version. "
            "Em desenvolvimento: uv sync --extra dev --python 3.12 "
            "(o adeu exige Python ≥ 3.12)."
        )


# Corpo de anotação: `[Chg:<id> insert|delete] <Autor>`. `search`, não `match`: no
# formato alternativo do adeu (`{>>Diff: ...<<}`) o padrão pode vir no meio do corpo.
_CHG_ANNOTATION_RE = re.compile(r"\[Chg:(?P<chg_id>\d+) (?:insert|delete)\]\s+(?P<author>.+)$")


def _run_adeu_extract(docx_path: Path) -> str:
    """Roda ``adeu extract`` e devolve o campo ``markdown`` do JSON, sem interpretar as marcas.

    ``--page all`` é obrigatório: sem ele o adeu devolve só a página 1 (páginas dele
    são blocos por tamanho, não as do Word) e as marcas seguintes somem sem aviso.
    ``-I`` isola o boot: um diretório ``adeu/`` no cwd ou um ``PYTHONPATH`` exportado
    não sequestram o pacote.

    Raises:
        AdeuUnavailableError: timeout, exit != 0 ou stdout fora do JSON esperado.
    """
    try:
        proc = subprocess.run(
            [
                sys.executable,
                "-I",
                "-m",
                "adeu.cli",
                "extract",
                "--page",
                "all",
                "--json",
                str(docx_path),
                "-o",
                "-",
            ],
            capture_output=True,
            text=True,
            timeout=_ADEU_TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:
        raise AdeuUnavailableError(
            f"o adeu passou de {_ADEU_TIMEOUT} s lendo {docx_path}; repita: "
            f"prumo write review ingest {docx_path} --page <página.md>"
        ) from exc
    if proc.returncode != 0:
        raise AdeuUnavailableError(
            f"o adeu terminou com exit {proc.returncode} lendo {docx_path}. "
            f"stderr:\n{proc.stderr.strip()[-2000:]}\n"
            "confira se o arquivo abre no Word e repita o ingest: "
            f"prumo write review ingest {docx_path} --page <página.md>"
        )

    try:
        payload = cast(dict[str, Any], json.loads(proc.stdout))
        return str(payload["markdown"])
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise AdeuUnavailableError(
            "saída do adeu não é o JSON esperado (campo 'markdown') — o formato "
            "do adeu 1.29.0 mudou? rode: prumo --version e reporte; detalhe: "
            f"{exc!r}"
        ) from exc


@dataclass(frozen=True)
class ReviewMark:
    """Marca CriticMarkup do adeu pareada com a anotação de autoria `[Chg:...]`.

    ``kind``/``a``/``b`` têm a semântica de :class:`par.core.criticmarkup.Mark`. Sem
    anotação reconhecível, ``chg_id=None`` e ``author="(desconhecido)"``.

    ``start``/``end`` são offsets no texto LIMPO que :func:`parse_adeu_markdown`
    retorna (sem anotações pareadas nem rodapé), nunca no markdown cru do adeu.
    """

    kind: criticmarkup.MarkKind
    a: str
    b: str
    author: str
    chg_id: str | None
    start: int
    end: int


def _extract_annotation(body: str) -> tuple[str | None, str]:
    """``(chg_id, author)`` do corpo de uma anotação, ou ``(None, "(desconhecido)")``."""
    match = _CHG_ANNOTATION_RE.search(body)
    if match is None:
        return None, _UNKNOWN_AUTHOR
    return match.group("chg_id"), match.group("author").strip()


def parse_adeu_markdown(markdown: str) -> tuple[str, list[ReviewMark]]:
    """Extrai as marcas de prosa do markdown do adeu, pareadas com autoria.

    O rodapé `## Footnotes` sai antes do parse, para não influenciar nenhum offset.

    Uma marca ``comment`` anota a marca anterior quando esta não é ``comment`` e não há
    nenhum caractere entre as duas. Anotação pareada sai do texto limpo; ``comment``
    órfão continua no texto e vira o seu próprio :class:`ReviewMark`.

    Returns:
        ``(clean_text, review_marks)``.
    """
    footer_idx = markdown.find(_ADEU_FOOTER_MARKER)
    raw = markdown if footer_idx == -1 else markdown[:footer_idx]
    marks = criticmarkup.parse(raw)

    # índice da marca de CONTEÚDO -> índice da marca comment que a anota.
    paired_annotation_at: dict[int, int] = {}
    for i in range(1, len(marks)):
        previous = marks[i - 1]
        current = marks[i]
        if (
            current.kind == "comment"
            and previous.kind != "comment"
            and current.start == previous.end
        ):
            paired_annotation_at[i - 1] = i

    removed_indices = set(paired_annotation_at.values())

    clean_parts: list[str] = []
    clean_len = 0
    cursor = 0
    review_marks: list[ReviewMark] = []

    for i, mark in enumerate(marks):
        if i in removed_indices:
            # Anotação PAREADA: some do clean_text.
            clean_parts.append(raw[cursor : mark.start])
            clean_len += mark.start - cursor
            cursor = mark.end
            continue

        segment = raw[cursor : mark.end]
        clean_parts.append(segment)
        new_end = clean_len + len(segment)
        new_start = new_end - (mark.end - mark.start)
        clean_len = new_end
        cursor = mark.end

        if i in paired_annotation_at:
            chg_id, author = _extract_annotation(marks[paired_annotation_at[i]].b)
        elif mark.kind == "comment":
            chg_id, author = _extract_annotation(mark.b)
        else:
            chg_id, author = None, _UNKNOWN_AUTHOR

        review_marks.append(
            ReviewMark(
                kind=mark.kind,
                a=mark.a,
                b=mark.b,
                author=author,
                chg_id=chg_id,
                start=new_start,
                end=new_end,
            )
        )

    clean_parts.append(raw[cursor:])
    return "".join(clean_parts), review_marks


# --- Comentários do docx ----------------------------------------------------


def collect_review_comments(docx_path: Path, page: str) -> ReviewCommentsFile:
    """Comentários do docx revisado como :class:`ReviewCommentsFile` (``reply_of`` fica ``None``)."""
    result = extract_from_docx(docx_path)

    review_comments: list[ReviewComment] = []
    for comment in result.comments:
        review_comments.append(
            ReviewComment(
                id=comment.id,
                author=comment.author,
                date=comment.date,
                text=comment.text,
                anchor_text=comment.anchor_text,
                reply_of=None,
            )
        )

    return ReviewCommentsFile(page=page, comments=review_comments)


# --- Localizador de âncora única (`locate_marks_in_norm`) -------------------
#
# O contexto de uma marca não pode conter a sintaxe das vizinhas: cada marca vira a sua
# PRÉ-IMAGEM (o texto antes da edição, como em `criticmarkup.reject`), que é o que deve
# bater com `norm_text`.
#
# SENTINELA. O adeu mostra `(Smith, 2020)`, o norm traz `[@smith2020]`. Os dois viram o
# mesmo token opaco, com o índice da ocorrência em `citemap.occurrences`. No lado adeu a
# ocorrência é achada por busca sequencial na ORDEM FÍSICA (por `norm_start`), nunca na
# ordem de lista do citemap: com displays repetidos, a ordem errada trocaria a identidade
# das citações.
#
# OFFSETS. Trocar um span por um token desloca o resto; `_OffsetSegment` + `_map_offset`
# mantêm a correspondência. O colapso de espaços usa a mesma máquina e vale nos DOIS
# lados (um espaço duplo genuíno na fonte quebraria o match). Os mapas se compõem:
# colapsado -> sentinela -> original.
#
# ORDEM: sentinela, depois colapso, depois truncagem em 48 chars. Colapsar antes
# corromperia o match do display; truncar antes subcontaria o contexto. A truncagem
# nunca corta um token ao meio.
#
# ALVO x CITAÇÃO. Sem interseção, busca normal. Alvo igual a uma citação inteira, com
# `kind == "del"`, ocorrência em `deleted` e identidade confirmada no lado norm: já é um
# drop da conservação e é consumido sem evento próprio. Qualquer outra interseção vira
# `citation-touched-prose` (I1).
#
# A confirmação de identidade (`_confirm_citation_identity_in_norm`) é independente da
# ordenação acima. Sem ela, uma troca de identidade faria a deleção de uma citação viva
# sumir sem rastro.

_CONTEXT_CHARS = 48

_SENTINEL_TOKEN_RE = re.compile(r"\x00CIT\d+\x00")


def _sentinel_token(occ_index: int) -> str:
    """Token opaco da ocorrência `i`, igual nos lados adeu e norm."""
    return f"\x00CIT{occ_index}\x00"


@dataclass(frozen=True)
class LocatedMark:
    """Uma `ReviewMark` localizada no texto normalizado.

    ``norm_start``/``norm_end`` são offsets ORIGINAIS do ``norm_text``: o span do alvo
    (``del``/``sub``/``highlight``) ou um ponto (``ins``/``comment``).
    """

    mark: ReviewMark
    norm_start: int
    norm_end: int


@dataclass(frozen=True)
class _SentinelSpan:
    """Span, no texto original, que vira o token da ocorrência ``occ_index``."""

    start: int
    end: int
    occ_index: int


@dataclass(frozen=True)
class _OffsetSegment:
    """Segmento que liga `[orig_start, orig_end)` do original a `[sent_start, sent_end)`
    do texto transformado. A lista cobre o texto inteiro, em ordem, sem lacunas.
    """

    orig_start: int
    orig_end: int
    sent_start: int
    sent_end: int


def _plain_reject_rendering(
    clean_text: str, marks: list[ReviewMark]
) -> tuple[str, list[tuple[int, int]]]:
    """Troca cada marca de `clean_text` pela sua pré-imagem.

    Retorna `(plain_text, spans)`; `spans[i]` é o alvo de `marks[i]` em `plain_text`
    (vazio para ins/comment).
    """
    parts: list[str] = []
    spans: list[tuple[int, int]] = []
    cursor = 0
    plain_len = 0
    for mark in marks:
        gap = clean_text[cursor : mark.start]
        parts.append(gap)
        plain_len += len(gap)

        pre_image = mark.a if mark.kind in ("del", "sub", "highlight") else ""
        start = plain_len
        parts.append(pre_image)
        plain_len += len(pre_image)
        spans.append((start, plain_len))

        cursor = mark.end
    parts.append(clean_text[cursor:])
    return "".join(parts), spans


def _find_citation_spans_by_search(
    text: str, occurrences: list[CiteOccurrence]
) -> list[_SentinelSpan]:
    """Acha cada `occurrence.formatted` em `text`, com cursor avançando na ordem FÍSICA.

    A ordem do citemap pode divergir da física, e displays repetidos trocariam de
    identidade; por isso a busca ordena por `norm_start`. `occ_index` continua sendo a
    posição original em `citemap.occurrences`. A ordem física do adeu ainda pode
    divergir da do norm: quem decide sobre citação confirma antes com
    :func:`_confirm_citation_identity_in_norm`.

    Display vazio ou não encontrado é pulado, sem avançar o cursor.
    """
    ordered = sorted(enumerate(occurrences), key=lambda pair: pair[1].norm_start)
    spans: list[_SentinelSpan] = []
    cursor = 0
    for occ_index, occ in ordered:
        if not occ.formatted:
            continue
        idx = text.find(occ.formatted, cursor)
        if idx == -1:
            continue
        end = idx + len(occ.formatted)
        spans.append(_SentinelSpan(start=idx, end=end, occ_index=occ_index))
        cursor = end
    return spans


def _substitute_spans(text: str, spans: list[_SentinelSpan]) -> tuple[str, list[_OffsetSegment]]:
    """Substitui cada `span` (ordenado, sem sobreposição) pelo token sentinela.

    Retorna o texto e os segmentos que :func:`_map_offset` usa.
    """
    parts: list[str] = []
    segments: list[_OffsetSegment] = []
    cursor = 0
    sent_len = 0
    for span in spans:
        if span.start > cursor:
            gap = text[cursor : span.start]
            parts.append(gap)
            segments.append(_OffsetSegment(cursor, span.start, sent_len, sent_len + len(gap)))
            sent_len += len(gap)
        token = _sentinel_token(span.occ_index)
        parts.append(token)
        segments.append(_OffsetSegment(span.start, span.end, sent_len, sent_len + len(token)))
        sent_len += len(token)
        cursor = span.end
    tail = text[cursor:]
    parts.append(tail)
    segments.append(_OffsetSegment(cursor, len(text), sent_len, sent_len + len(tail)))
    return "".join(parts), segments


def _map_offset(offset: int, segments: list[_OffsetSegment], *, to_sentinel: bool) -> int:
    """Converte `offset` entre o texto original e o transformado, no sentido de `to_sentinel`.

    Só é seguro numa fronteira de segmento ou dentro de um passthrough, nunca no meio de
    um token. Os chamadores garantem isso: alvo dentro de token já foi desviado por
    `_classify_target_citation`, e o contexto nunca traz token parcial.
    """
    for seg in segments:
        lo, hi = (seg.orig_start, seg.orig_end) if to_sentinel else (seg.sent_start, seg.sent_end)
        if lo <= offset <= hi:
            to_lo, to_hi = (
                (seg.sent_start, seg.sent_end) if to_sentinel else (seg.orig_start, seg.orig_end)
            )
            if offset == lo:
                return to_lo
            if offset == hi:
                return to_hi
            return to_lo + (offset - lo)
    # Inalcançável em contrato: os segmentos cobrem [0, len(text)].
    raise AssertionError(
        f"offset {offset} fora dos segmentos — violação de contrato do chamador de _map_offset"
    )


def _collapse_whitespace(text: str) -> str:
    """Colapsa qualquer sequência de espaço em branco, inclusive quebra de linha, num espaço.

    O adeu pode quebrar linhas de outro jeito ao extrair do OOXML. O NUL do token
    sentinela não casa com a classe de espaço.
    """
    return re.sub(r"\s+", " ", text)


_WHITESPACE_RUN_RE = re.compile(r"\s+")


def _collapse_whitespace_with_segments(text: str) -> tuple[str, list[_OffsetSegment]]:
    """Como :func:`_collapse_whitespace`, mas devolve também os segmentos de offset.

    Cada segmento de colapso tem largura 1 no lado colapsado: nenhum offset cai no meio
    dele, então qualquer posição colapsada é segura para :func:`_map_offset`.
    """
    parts: list[str] = []
    segments: list[_OffsetSegment] = []
    cursor = 0
    collapsed_len = 0
    for m in _WHITESPACE_RUN_RE.finditer(text):
        ws_start, ws_end = m.start(), m.end()
        if ws_start > cursor:
            gap = text[cursor:ws_start]
            parts.append(gap)
            segments.append(
                _OffsetSegment(cursor, ws_start, collapsed_len, collapsed_len + len(gap))
            )
            collapsed_len += len(gap)
        parts.append(" ")
        segments.append(_OffsetSegment(ws_start, ws_end, collapsed_len, collapsed_len + 1))
        collapsed_len += 1
        cursor = ws_end
    tail = text[cursor:]
    parts.append(tail)
    segments.append(_OffsetSegment(cursor, len(text), collapsed_len, collapsed_len + len(tail)))
    return "".join(parts), segments


def _truncate_tail(text: str, limit: int) -> str:
    """Últimos `limit` chars de `text`, sem cortar um token sentinela ao meio.

    O corte recua até o início do token, e o resultado pode passar de `limit`.
    """
    if len(text) <= limit:
        return text
    cut = len(text) - limit
    for m in _SENTINEL_TOKEN_RE.finditer(text):
        if m.start() < cut < m.end():
            cut = m.start()
            break
    return text[cut:]


def _truncate_head(text: str, limit: int) -> str:
    """Primeiros `limit` chars de `text`; o corte avança até o fim do token, se cair num."""
    if len(text) <= limit:
        return text
    cut = limit
    for m in _SENTINEL_TOKEN_RE.finditer(text):
        if m.start() < cut < m.end():
            cut = m.end()
            break
    return text[:cut]


def _find_all(haystack: str, needle: str) -> list[int]:
    """Posições de `needle` em `haystack`, inclusive sobrepostas: melhor superestimar a
    ambiguidade do que aceitar uma âncora espúria.
    """
    positions: list[int] = []
    start = 0
    while True:
        idx = haystack.find(needle, start)
        if idx == -1:
            break
        positions.append(idx)
        start = idx + 1
    return positions


def _ranges_overlap(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    """Interseção ESTRITA de `[start, end)`: encostar na fronteira não conta."""
    return a_start < b_end and a_end > b_start


def _classify_target_citation(
    target_start: int,
    target_end: int,
    citation_spans: list[_SentinelSpan],
    plain_text: str,
) -> tuple[str, int | None]:
    """Classifica o alvo `[target_start, target_end)` contra os spans de citação.

    - `("none", None)`: sem interseção.
    - `("exact_del_candidate", i)`: contém exatamente a ocorrência `i`, e o que sobra é
      só espaço em branco.
    - `("touched", None)`: qualquer outra interseção.
    """
    overlapping = [
        cs for cs in citation_spans if _ranges_overlap(target_start, target_end, cs.start, cs.end)
    ]
    if not overlapping:
        return "none", None
    if len(overlapping) == 1:
        cs = overlapping[0]
        if cs.start >= target_start and cs.end <= target_end:
            prefix = plain_text[target_start : cs.start]
            suffix = plain_text[cs.end : target_end]
            if prefix.strip() == "" and suffix.strip() == "":
                return "exact_del_candidate", cs.occ_index
    return "touched", None


def _anchor_context(
    plain_text_sentinel: str,
    plain_segments: list[_OffsetSegment],
    target_start: int,
    target_end: int,
) -> tuple[str, str, int, int]:
    """Contextos before/after do alvo, com sentinela, colapso e truncagem.

    Receita única, usada pela busca geral e por
    :func:`_confirm_citation_identity_in_norm`: a confirmação só vale se as duas forem
    equivalentes. Retorna `(before_ctx, after_ctx, sent_target_start, sent_target_end)`.
    """
    sent_target_start = _map_offset(target_start, plain_segments, to_sentinel=True)
    sent_target_end = _map_offset(target_end, plain_segments, to_sentinel=True)
    before_ctx = _truncate_tail(
        _collapse_whitespace(plain_text_sentinel[:sent_target_start]), _CONTEXT_CHARS
    )
    after_ctx = _truncate_head(
        _collapse_whitespace(plain_text_sentinel[sent_target_end:]), _CONTEXT_CHARS
    )
    return before_ctx, after_ctx, sent_target_start, sent_target_end


def _confirm_citation_identity_in_norm(
    target_start: int,
    target_end: int,
    plain_text_sentinel: str,
    plain_segments: list[_OffsetSegment],
    norm_text_collapsed: str,
) -> bool:
    """Confirma que `occ_index` é a mesma citação, na mesma posição, no lado norm (I1).

    Refaz a busca de âncora com o próprio token da ocorrência como alvo. Só exatamente
    um match confirma; zero (identidade trocada) ou vários (ambíguo) não, e o chamador
    emite `citation-touched-prose` em vez de consumir a marca em silêncio.
    """
    before_ctx, after_ctx, sent_target_start, sent_target_end = _anchor_context(
        plain_text_sentinel, plain_segments, target_start, target_end
    )
    target_sentinel_str = plain_text_sentinel[sent_target_start:sent_target_end]
    search_str = before_ctx + target_sentinel_str + after_ctx
    positions = _find_all(norm_text_collapsed, search_str)
    return len(positions) == 1


def _mark_excerpt(mark: ReviewMark, limit: int = 80) -> str:
    """Trecho da marca para mensagens de evento: `a` (del/sub/highlight) ou `b` (ins/comment)."""
    text = (mark.a if mark.kind in ("del", "sub", "highlight") else mark.b).strip()
    if len(text) > limit:
        text = text[: limit - 1] + "…"
    return text


def _unanchored_event(mark: ReviewMark) -> ReviewEvent:
    excerpt = _mark_excerpt(mark)
    return ReviewEvent(
        kind=EVENT_KIND_UNANCHORED_MARK,
        detail=(
            f"Marca {mark.kind} de {mark.author} não foi localizada no texto "
            f'normalizado (0 ocorrências do contexto de âncora): trecho "{excerpt}". '
            "Resolva manualmente em review.md, ou peça revisão sobre um docx "
            "re-exportado se a fonte mudou muito desde o export."
        ),
        author=mark.author,
        mark_excerpt=excerpt,
    )


def _ambiguous_event(mark: ReviewMark, count: int | None = None) -> ReviewEvent:
    excerpt = _mark_excerpt(mark)
    if count is None:
        contagem = "contexto vazio (nada antes/depois da marca no texto do adeu)"
    else:
        contagem = f"{count} ocorrências do mesmo contexto"
    return ReviewEvent(
        kind=EVENT_KIND_AMBIGUOUS_ANCHOR,
        detail=(
            f"Marca {mark.kind} de {mark.author} tem âncora ambígua no texto "
            f'normalizado ({contagem}): trecho "{excerpt}". Amplie o contexto '
            "manualmente ou aplique a mudança direto em review.md."
        ),
        author=mark.author,
        mark_excerpt=excerpt,
    )


def _citation_touched_event(
    mark: ReviewMark,
    occurrences: list[CiteOccurrence],
    *,
    confirmed_by_ooxml: bool,
) -> ReviewEvent:
    """Evento `citation-touched-prose`: decisão humana (I1).

    `confirmed_by_ooxml=False`: o alvo é uma citação inteira que o adeu mostra deletada,
    mas o OOXML não confirma a deleção.
    """
    excerpt = _mark_excerpt(mark)
    occ_ids = ", ".join(occ.occ_id for occ in occurrences)
    citekeys = [key for occ in occurrences for key in occ.citekeys]
    if not confirmed_by_ooxml:
        detail = (
            f"Marca {mark.kind} de {mark.author} parece deletar a citação "
            f"(occ {occ_ids}), mas a conservação não confirma essa deleção no "
            f'OOXML: trecho "{excerpt}". Nunca confie no adeu para decisão de '
            "citação (I1) — confira o docx revisado e trate manualmente, ou "
            "re-exporte e re-ingira."
        )
    else:
        detail = (
            f"Marca {mark.kind} de {mark.author} toca uma citação (occ {occ_ids}) "
            f"na prosa — decisão humana necessária (I1), nunca auto-aplicada: "
            f'trecho "{excerpt}".'
        )
    return ReviewEvent(
        kind=EVENT_KIND_CITATION_TOUCHED_PROSE,
        detail=detail,
        occ_id=occurrences[0].occ_id if occurrences else None,
        citekeys=citekeys,
        author=mark.author,
        mark_excerpt=excerpt,
    )


def _citation_identity_unconfirmed_event(mark: ReviewMark, occ: CiteOccurrence) -> ReviewEvent:
    """Evento `citation-touched-prose` para identidade de citação não confirmada no lado norm.

    Vale mesmo que `occ` esteja em `deleted`: ele é só o melhor palpite do lado adeu, e a
    mensagem diz isso.
    """
    excerpt = _mark_excerpt(mark)
    detail = (
        f"Marca {mark.kind} de {mark.author} parece deletar a citação "
        f"(occ {occ.occ_id}, melhor palpite — NÃO confirmado) — a identidade "
        "da citação deletada não pôde ser confirmada (displays idênticos e/ou "
        f'ordem divergente entre citemap e texto normalizado): trecho "{excerpt}". '
        "Decisão humana necessária — nunca confie no adeu para decisão de "
        "citação (I1). Confira o docx revisado manualmente, ou re-exporte e "
        "re-ingira."
    )
    return ReviewEvent(
        kind=EVENT_KIND_CITATION_TOUCHED_PROSE,
        detail=detail,
        occ_id=occ.occ_id,
        citekeys=list(occ.citekeys),
        author=mark.author,
        mark_excerpt=excerpt,
    )


def locate_marks_in_norm(
    clean_text: str,
    marks: list[ReviewMark],
    norm_text: str,
    citemap: CiteMapFile,
    deleted: list[DocxCitation],
) -> tuple[list[LocatedMark], list[ReviewEvent]]:
    """Localiza cada `ReviewMark` no `norm_text` por âncora única de contexto.

    Alvo que toca citação vira `citation-touched-prose`, salvo a deleção já registrada
    pela conservação e com identidade confirmada. Para os demais, busca
    `before + alvo + after`: um match vira `LocatedMark`; zero, `unanchored-mark`; vários,
    `ambiguous-anchor`. O desenho está no comentário desta seção.

    Retorna `(located, events)`, na ordem de `marks`.
    """
    plain_text, plain_spans = _plain_reject_rendering(clean_text, marks)

    citation_spans_plain = _find_citation_spans_by_search(plain_text, citemap.occurrences)
    plain_text_sentinel, plain_segments = _substitute_spans(plain_text, citation_spans_plain)

    norm_spans = sorted(
        (
            _SentinelSpan(occ.norm_start, occ.norm_end, i)
            for i, occ in enumerate(citemap.occurrences)
        ),
        key=lambda s: s.start,
    )
    norm_text_sentinel, norm_segments = _substitute_spans(norm_text, norm_spans)
    norm_text_collapsed, norm_collapse_segments = _collapse_whitespace_with_segments(
        norm_text_sentinel
    )

    deleted_occ_ids = {c.occ_id for c in deleted}

    located: list[LocatedMark] = []
    events: list[ReviewEvent] = []

    for mark, (target_start, target_end) in zip(marks, plain_spans, strict=True):
        classification, occ_index = _classify_target_citation(
            target_start, target_end, citation_spans_plain, plain_text
        )

        if classification == "exact_del_candidate" and mark.kind == "del":
            assert occ_index is not None  # invariante de _classify_target_citation
            occ = citemap.occurrences[occ_index]
            if not _confirm_citation_identity_in_norm(
                target_start,
                target_end,
                plain_text_sentinel,
                plain_segments,
                norm_text_collapsed,
            ):
                # Identidade não confirmada: nunca consumir em silêncio, mesmo
                # com `occ.occ_id` em `deleted_occ_ids`.
                events.append(_citation_identity_unconfirmed_event(mark, occ))
                continue
            if occ.occ_id not in deleted_occ_ids:
                events.append(_citation_touched_event(mark, [occ], confirmed_by_ooxml=False))
            continue  # confirmado: consumida silenciosamente (evento é da conservação)

        if classification in ("exact_del_candidate", "touched"):
            overlapping_occs = [
                citemap.occurrences[cs.occ_index]
                for cs in citation_spans_plain
                if _ranges_overlap(target_start, target_end, cs.start, cs.end)
            ]
            events.append(_citation_touched_event(mark, overlapping_occs, confirmed_by_ooxml=True))
            continue

        target_str = mark.a if mark.kind in ("del", "sub", "highlight") else ""
        before_ctx, after_ctx, _sent_start, _sent_end = _anchor_context(
            plain_text_sentinel, plain_segments, target_start, target_end
        )
        search_str = before_ctx + target_str + after_ctx

        if search_str == "":
            if norm_text == "":
                located.append(LocatedMark(mark=mark, norm_start=0, norm_end=0))
            else:
                events.append(_ambiguous_event(mark, count=None))
            continue

        positions = _find_all(norm_text_collapsed, search_str)
        if not positions:
            events.append(_unanchored_event(mark))
        elif len(positions) > 1:
            events.append(_ambiguous_event(mark, count=len(positions)))
        else:
            # Colapsado -> sentinela -> original: nenhum offset sai em
            # espaço transformado.
            collapsed_start = positions[0] + len(before_ctx)
            collapsed_end = collapsed_start + len(target_str)
            sent_norm_start = _map_offset(
                collapsed_start, norm_collapse_segments, to_sentinel=False
            )
            sent_norm_end = _map_offset(collapsed_end, norm_collapse_segments, to_sentinel=False)
            norm_start = _map_offset(sent_norm_start, norm_segments, to_sentinel=False)
            norm_end = _map_offset(sent_norm_end, norm_segments, to_sentinel=False)
            located.append(LocatedMark(mark=mark, norm_start=norm_start, norm_end=norm_end))

    return located, events


# --- Transplante para o source + Guarda B (`transplant_to_source`) ----------
#
# Uma marca só transplanta quando o seu intervalo INTEIRO cai em um fragment
# `kind="identity"` do span-map, que é cópia verbatim: a mesma conta linear leva os dois
# extremos ao source. Cruzar fronteira ou pousar num átomo (citação, wikilink, callout,
# embed, block-id, code) vira evento `non-identity-span`.
#
# PONTO na fronteira exata entre dois fragments: pertence ao que TERMINA ali, se for
# identity (inserção logo antes de uma citação); senão, ao que COMEÇA ali (logo depois
# de um átomo). Fragment de largura zero em norm (block-id) nunca é dono do ponto.
#
# A aplicação vai de trás para a frente, para não deslocar os offsets já calculados.


def _owning_fragment_for_point(point: int, span_frags: list[SpanFragment]) -> SpanFragment | None:
    """Fragment que possui um PONTO, pela regra de fronteira do comentário acima.

    `starting` guarda o ÚLTIMO match e `ending` o PRIMEIRO: um fragment de largura zero
    aparece entre os dois fragments reais, e assim nenhum dos lados para nele. `None` só
    se o span-map não cobrir o ponto.
    """
    ending: SpanFragment | None = None
    starting: SpanFragment | None = None
    for frag in span_frags:
        if frag.norm_start < point < frag.norm_end:
            return frag
        if ending is None and frag.norm_end == point:
            ending = frag
        if frag.norm_start == point:
            starting = frag
    if ending is not None and ending.kind == "identity":
        return ending
    return starting


def _covering_identity_fragment(
    start: int, end: int, span_frags: list[SpanFragment]
) -> SpanFragment | None:
    """Fragment `kind="identity"` que cobre `[start, end)` inteiro, ou `None`."""
    for frag in span_frags:
        if frag.norm_start <= start and end <= frag.norm_end:
            return frag if frag.kind == "identity" else None
    return None


def _classify_located_mark(
    loc: LocatedMark, span_frags: list[SpanFragment]
) -> tuple[int, int] | None:
    """Offsets SOURCE `(start, end)` de `loc`, ou `None` se não dá para transplantar."""
    if loc.norm_start == loc.norm_end:
        frag = _owning_fragment_for_point(loc.norm_start, span_frags)
        if frag is None or frag.kind != "identity":
            return None
        offset = frag.source_start + (loc.norm_start - frag.norm_start)
        return offset, offset

    frag = _covering_identity_fragment(loc.norm_start, loc.norm_end, span_frags)
    if frag is None:
        return None
    src_start = frag.source_start + (loc.norm_start - frag.norm_start)
    src_end = frag.source_start + (loc.norm_end - frag.norm_start)
    return src_start, src_end


def _non_identity_span_event(mark: ReviewMark) -> ReviewEvent:
    """Evento `non-identity-span`: o alvo não cai inteiro num trecho verbatim da fonte."""
    excerpt = _mark_excerpt(mark)
    return ReviewEvent(
        kind=EVENT_KIND_NON_IDENTITY_SPAN,
        detail=(
            f"Marca {mark.kind} de {mark.author} não cai inteiramente numa "
            f'região de prosa pura da fonte (trecho: "{excerpt}"). O '
            "transplante determinístico só localiza mudanças que caem "
            "inteiras em texto puro (fora de citação/wikilink/callout/embed/"
            "bloco de código, e sem cruzar fronteira de fragment). Resolva "
            "manualmente comparando o docx revisado com a página fonte, ou "
            "aplique a mudança direto na página."
        ),
        author=mark.author,
        mark_excerpt=excerpt,
    )


def _emit_marker(mark: ReviewMark) -> str:
    """Serializa `mark`. Existe à parte para o teste da Guarda B simular uma marca perdida."""
    return criticmarkup.emit(mark.kind, mark.a, mark.b)


def _mark_lost_message(lost: list[ReviewMark], total: int, applied: int, event_count: int) -> str:
    """Mensagem pt-BR da Guarda B: a contagem que não fechou e o trecho de cada marca perdida."""
    excerpts = "; ".join(f'"{_mark_excerpt(m)}" ({m.author})' for m in lost)
    return (
        f"Guarda B: contagem não fecha no transplante para o source — "
        f"{total} ReviewMark(s) localizada(s), mas só {applied} aplicada(s) + "
        f"{event_count} evento(s) = {applied + event_count}. Marca(s) "
        f"perdida(s): {excerpts}. Isso é um BUG interno do transplante (nunca "
        "deveria acontecer em uso normal) — não prossiga; reporte o problema "
        "com o docx revisado e a página em questão."
    )


def transplant_to_source(
    source_body: str,
    span_frags: list[SpanFragment],
    located: list[LocatedMark],
    *,
    author_anchors: bool = False,
) -> tuple[str, list[ReviewEvent]]:
    """Transplanta cada `LocatedMark` para o `source_body` (página sem frontmatter).

    Com ``author_anchors``, cada marca ganha colada a âncora ``{>>prumo-autor: X<<}``, que
    :func:`apply_review` usa para decidir por autor. O prefixo ``prumo-`` evita confundi-la
    com um comentário humano ``{>>autor: ...<<}``.

    A ordem de aplicação é `(source_start, source_end, idx)` descendente, e cada chave
    importa: um ponto no início de um span tem de entrar depois dele, senão invalida o
    `source_end` do span; e dois pontos no mesmo offset, sem o `idx`, sairiam invertidos
    em relação a `located`.

    Retorna `(source_with_marks, events)`.

    Raises:
        MarkLostError: alguma marca não virou aplicação nem evento (Guarda B).
    """
    events: list[ReviewEvent] = []
    placements: list[tuple[int, int, int, str]] = []
    lost: list[ReviewMark] = []

    for idx, loc in enumerate(located):
        offsets = _classify_located_mark(loc, span_frags)
        if offsets is None:
            events.append(_non_identity_span_event(loc.mark))
            continue
        marker = _emit_marker(loc.mark)
        if not marker:
            lost.append(loc.mark)
            continue
        if author_anchors:
            marker += criticmarkup.emit("comment", "", f"prumo-autor: {loc.mark.author}")
        placements.append((offsets[0], offsets[1], idx, marker))

    source_with_marks = source_body
    for src_start, src_end, _idx, marker in sorted(
        placements, key=lambda p: (p[0], p[1], p[2]), reverse=True
    ):
        source_with_marks = source_with_marks[:src_start] + marker + source_with_marks[src_end:]

    # Guarda B: cada `loc` cai em exatamente um de events/lost/placements.
    if lost:
        raise MarkLostError(_mark_lost_message(lost, len(located), len(placements), len(events)))

    return source_with_marks, events


# --- ingest() ----------------------------------------------------------------
#
# Só a sequência das guardas e a escrita dos sidecars; cada passo falha antes do
# próximo. A página original é só LIDA: toda saída vai para `reviews/<slug>/`, e quem
# escreve na página é `apply_review`, com decisão humana.
#
# O span-map é recalculado, não lido do sidecar: o sha256 já provou que o corpo é o
# mesmo que o export normalizou.

_SIDECAR_MISSING_HINT = "rode `prumo write export --to docx` antes"


@dataclass(frozen=True)
class IngestResult:
    """Resultado de `ingest()`. A página original não foi tocada.

    ``marks_applied`` conta só as marcas que viraram CriticMarkup em ``review_md``; as
    outras estão em ``events``. ``deleted`` são as citações por trás dos `citation-drop`.
    """

    review_md: Path
    marks_applied: int
    events: ReviewEventsFile
    comments: ReviewCommentsFile
    deleted: list[DocxCitation]


def _corrupt_sidecar_message(path: Path, exc: ValidationError) -> str:
    """Mensagem pt-BR para citemap/span-map corrompido, com uma linha por erro do schema."""
    detail = "; ".join(err["msg"] for err in exc.errors()) or str(exc)
    return (
        f"sidecar corrompido ({path}): re-exporte com `prumo write export "
        f"--to docx` para regenerá-lo. Detalhe: {detail}"
    )


def _read_sidecars(review_dir: Path) -> tuple[CiteMapFile, SpanMapFile]:
    """Carrega `citemap.json` e `span-map.json` de `review_dir`.

    Raises:
        FileNotFoundError: falta um dos dois (a página nunca foi exportada).
        ValueError: JSON inválido ou fora do schema.
    """
    citemap_path = review_dir / "citemap.json"
    span_map_path = review_dir / "span-map.json"
    missing = [p.name for p in (citemap_path, span_map_path) if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            f"Sidecar(s) de review ausente(s) em {review_dir}: {', '.join(missing)}. "
            f"A página nunca foi exportada para docx (ou o diretório "
            f"`reviews/` foi apagado) — {_SIDECAR_MISSING_HINT}."
        )
    try:
        citemap = CiteMapFile.model_validate_json(citemap_path.read_text())
    except ValidationError as exc:
        raise ValueError(_corrupt_sidecar_message(citemap_path, exc)) from exc
    try:
        span_map = SpanMapFile.model_validate_json(span_map_path.read_text())
    except ValidationError as exc:
        raise ValueError(_corrupt_sidecar_message(span_map_path, exc)) from exc
    return citemap, span_map


def _citation_drop_event(citation: DocxCitation) -> ReviewEvent:
    """Evento `citation-drop` para uma citação `deleted`.

    ``author`` é sempre ``None``: o leitor OOXML não coleta o `w:author` do `w:del`.
    """
    citekeys = ", ".join(citation.citekeys)
    return ReviewEvent(
        kind=EVENT_KIND_CITATION_DROP,
        detail=(
            f"citação (occ {citation.occ_id}, citekeys {citekeys}) deletada "
            "no Word — confirme no apply."
        ),
        occ_id=citation.occ_id,
        citekeys=list(citation.citekeys),
        author=None,
        mark_excerpt=citation.formatted or None,
    )


def _compose_page(raw_fm: str, body: str) -> str:
    """Junta o frontmatter VERBATIM (`split_frontmatter_raw`) ao corpo.

    Nunca passa por `yaml.safe_dump`, que apagaria comentários e reformataria um arquivo
    que o humano edita.
    """
    return raw_fm + body


def ingest(
    reviewed_docx: Path, page: Path, project_root: Path | None = None, *, force: bool = False
) -> IngestResult:
    """Ingere um docx revisado em ``reviews/<slug>/``, sem tocar em ``page``.

    Grava ``review.md`` (o que o humano revisa), ``review-comments.yaml`` e
    ``events.yaml``.

    Raises (na ordem das checagens):
        AdeuUnavailableError: adeu ausente (ou falhou, mais adiante).
        ValueError: docx inválido, sidecar corrompido, ou ``review.md`` com marca
            pendente e ``force=False``.
        FileNotFoundError: sidecars do export ausentes.
        SourceChangedError: a página mudou desde o export.
        CitationConservationError: docx idêntico ao exportado (I8) ou citação não
            conservada.
        StructuralChangeError: Guarda A.
        MarkLostError: Guarda B.
    """
    _check_adeu_available()

    # Zip truncado, parte ausente ou membro corrompido viram mensagem limpa, antes
    # de qualquer outra leitura.
    problems = _validate_docx_structure(reviewed_docx)
    if problems:
        raise ValueError(
            f"o docx revisado não é um .docx válido: {'; '.join(problems)}. "
            "Confirme que o coautor enviou o arquivo .docx correto (não .doc "
            "renomeado/truncado) e rode novamente `prumo write review ingest ...`."
        )

    project_root = project_root or detect_project_root(page)
    slug = slugify(page, project_root)
    review_dir = project_root / "reviews" / slug

    # O re-ingest SOBRESCREVE o worklist: destruir marcas pendentes (inclusive
    # propostas do agente) exige opt-in explícito.
    existing_review_md = review_dir / "review.md"
    if existing_review_md.exists() and not force:
        _fm, existing_body = split_frontmatter_raw(existing_review_md.read_text(encoding="utf-8"))
        pending = len(criticmarkup.parse(existing_body))
        if pending:
            raise ValueError(
                f"{existing_review_md} já existe com {pending} marca(s) pendente(s) — "
                "re-ingerir SOBRESCREVE o worklist (inclusive propostas do agente). "
                f"Decida primeiro com `prumo write review apply --page {page}` "
                "(--accept-all/--reject-all/--by-author/--mark) ou re-rode o ingest "
                "com --force para descartar as pendências."
            )

    citemap, span_map = _read_sidecars(review_dir)

    page_text = page.read_text()
    raw_fm, body = split_frontmatter_raw(page_text)

    body_sha256 = hashlib.sha256(body.encode("utf-8")).hexdigest()
    if body_sha256 != span_map.source_sha256:
        raise SourceChangedError(
            "A fonte mudou desde o export: sha256 do corpo atual de "
            f"{page} ({body_sha256}) diverge de `source_sha256` em "
            f"{review_dir / 'span-map.json'} ({span_map.source_sha256}) — "
            "página mudou desde o export — re-exporte e peça nova revisão "
            "sobre o docx novo."
        )

    docx_sha256 = hashlib.sha256(reviewed_docx.read_bytes()).hexdigest()
    if docx_sha256 == citemap.docx_sha256:
        raise CitationConservationError(
            f"O docx revisado ({reviewed_docx}) tem o MESMO sha256 do docx "
            f"exportado registrado em {review_dir / 'citemap.json'} (I8): "
            "docx não contém revisão (é o exportado) — confirme que o "
            "coautor devolveu o arquivo certo, com as mudanças salvas."
        )

    assert_no_structural_changes(reviewed_docx)

    observed = read_docx_citations_with_state(reviewed_docx)
    deleted = check_conservation(observed, citemap)

    markdown = _run_adeu_extract(reviewed_docx)
    clean_text, marks = parse_adeu_markdown(markdown)

    norm_text, span_frags = normalize_markdown_with_map(body, page_dir=page.parent)

    located, locate_events = locate_marks_in_norm(clean_text, marks, norm_text, citemap, deleted)
    source_with_marks, transplant_events = transplant_to_source(
        body, span_frags, located, author_anchors=True
    )

    drop_events = [_citation_drop_event(citation) for citation in deleted]
    all_events = [*locate_events, *transplant_events, *drop_events]
    marks_applied = len(located) - len(transplant_events)

    rel_page = page.relative_to(project_root) if page.is_absolute() else page
    comments = collect_review_comments(reviewed_docx, str(rel_page))
    events_file = ReviewEventsFile(page=str(rel_page), events=all_events)

    review_dir.mkdir(parents=True, exist_ok=True)
    review_md_path = review_dir / "review.md"
    review_md_path.write_text(_compose_page(raw_fm, source_with_marks), encoding="utf-8")
    (review_dir / "review-comments.yaml").write_text(
        yaml.safe_dump(comments.model_dump(mode="json"), allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    (review_dir / "events.yaml").write_text(
        yaml.safe_dump(events_file.model_dump(mode="json"), allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    return IngestResult(
        review_md=review_md_path,
        marks_applied=marks_applied,
        events=events_file,
        comments=comments,
        deleted=deleted,
    )


# --- apply_review() ----------------------------------------------------------
#
# `review.md` é uma WORKLIST VIVA. Toda chamada a reescreve com as marcas decididas já
# resolvidas em texto puro e as pendentes com a âncora de autor; sem isso, um segundo
# apply parcial reverteria o primeiro. Na PÁGINA as pendentes ficam visíveis, sem âncora.
#
# `events.yaml`: `citation-drop` confirmado sai, e um evento `applied` guarda os seus
# citekeys. Os `applied` nunca saem: a conservação das chamadas seguintes soma os drops
# de todos eles, senão uma citação já retirada pareceria perdida.
#
# Confirmar um drop NÃO remove a citação do texto. Quem a remove é o humano, em
# `review.md`; o apply só verifica que o multiconjunto de citekeys do corpo final é o do
# citemap menos os drops confirmados.
#
# O frontmatter sai de `review.md`, verbatim, e vai igual para os dois arquivos: ele é a
# fonte de verdade durante o ciclo de revisão.
#
# Só `accept_all`/`reject_all` têm Guarda B; nos modos parciais, marca sem decisão
# permanece intacta.

_NON_BLOCKING_EVENT_KINDS = frozenset({EVENT_KIND_CITATION_DROP, EVENT_KIND_APPLIED})

_AUTHOR_ANCHOR_RE = re.compile(r"^prumo-autor: (?P<author>.*)$")


@dataclass(frozen=True)
class ApplyResult:
    """Resultado de `apply_review()`: página, `review.md` e `events.yaml` já reescritos."""

    page: Path
    applied: int
    rejected: int
    drops_confirmed: list[str]


def _validate_apply_mode(
    *,
    accept_all: bool,
    reject_all: bool,
    by_author: str | None,
    author_decision: bool | None,
    marks: dict[int, bool] | None,
) -> None:
    """Exige EXATAMENTE um modo de decisão; `by_author` e `author_decision` vêm juntos."""
    selected = (accept_all, reject_all, by_author is not None, marks is not None)
    if sum(1 for s in selected if s) != 1:
        raise ValueError(
            "escolha exatamente um modo de decisão por chamada: `accept_all`, "
            "`reject_all`, `by_author` (junto de `author_decision`), ou "
            "`marks` (dict índice->decisão) — nunca zero, nunca mais de um."
        )
    if (by_author is not None) != (author_decision is not None):
        raise ValueError(
            "`by_author` exige `author_decision` (True aceitar/False "
            "rejeitar) explícito junto, e vice-versa — os dois formam UM "
            "único modo de decisão, nunca isolados."
        )


def _pair_author_anchors(
    marks: list[criticmarkup.Mark],
) -> tuple[dict[int, int], dict[int, str], set[int]]:
    """Pareia cada marca de conteúdo com a âncora `{>>prumo-autor: X<<}` colada nela.

    A adjacência é a de :func:`parse_adeu_markdown`. Retorna
    `(anchor_of_content, anchor_author, anchor_indices)`; o último inclui as âncoras
    ÓRFÃS, que geram só um aviso: um `review.md` com uma delas ainda precisa ser aplicável.
    """
    anchor_of_content: dict[int, int] = {}
    anchor_author: dict[int, str] = {}
    anchor_indices: set[int] = set()

    for i in range(1, len(marks)):
        previous, current = marks[i - 1], marks[i]
        if current.kind != "comment" or previous.kind == "comment" or current.start != previous.end:
            continue
        match = _AUTHOR_ANCHOR_RE.match(current.b)
        if match is None:
            continue
        anchor_of_content[i - 1] = i
        anchor_author[i] = match.group("author")
        anchor_indices.add(i)

    for i, mark in enumerate(marks):
        if mark.kind != "comment" or i in anchor_indices:
            continue
        match = _AUTHOR_ANCHOR_RE.match(mark.b)
        if match is None:
            continue
        anchor_indices.add(i)
        anchor_author[i] = match.group("author")
        logger.warning(
            "âncora de autor órfã em review.md (marca #%d, corpo %r) — "
            "ignorada (âncoras nunca vão para a página final).",
            i,
            mark.b,
        )

    return anchor_of_content, anchor_author, anchor_indices


def _citekey_multiset(text: str) -> Counter[str]:
    """Citekeys de `text`, com repetição: a mesma citação usada duas vezes conta 2.

    Usa a detecção do export (:func:`_norm_citation_spans`), então a citação narrativa
    `@key`, fora de colchetes, não é contada.
    """
    norm = normalize_markdown(text)
    counter: Counter[str] = Counter()
    for start, end in _norm_citation_spans(norm):
        counter.update(CITEKEY_RE.findall(norm[start:end]))
    return counter


def _corrupt_ingest_sidecar_message(path: Path) -> str:
    """Mensagem pt-BR para sidecar de INGEST corrompido; o conserto é re-ingerir."""
    return (
        f"sidecar corrompido ({path}): re-rode `prumo write review ingest "
        "<reviewed.docx> --page <page>` para regenerá-lo."
    )


def _review_dir_for(page: Path, project_root: Path | None) -> Path:
    """`reviews/<slug>/` de `page`."""
    project_root = project_root or detect_project_root(page)
    return project_root / "reviews" / slugify(page, project_root)


def _missing_ingest_sidecar_error(review_dir: Path, name: str) -> FileNotFoundError:
    """`FileNotFoundError` pt-BR, com o comando de ingest, para artefato ausente."""
    return FileNotFoundError(
        f"Sidecar de review ausente em {review_dir}: {name}. Rode "
        "`prumo write review ingest <reviewed.docx> --page <page.md>` antes."
    )


_SidecarT = TypeVar("_SidecarT", bound=BaseModel)


def _read_ingest_sidecar_yaml(path: Path, model: type[_SidecarT]) -> _SidecarT:
    """Carrega e valida um sidecar YAML de ingest; malformado ou fora do schema vira `ValueError`."""
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError(_corrupt_ingest_sidecar_message(path)) from exc

    try:
        return model.model_validate(raw or {})
    except ValidationError as exc:
        raise ValueError(_corrupt_ingest_sidecar_message(path)) from exc


def read_events_file(page: Path, project_root: Path | None = None) -> ReviewEventsFile:
    """Lê e valida o `events.yaml` de `page`.

    Raises:
        FileNotFoundError: a página não foi ingerida.
        ValueError: sidecar corrompido.
    """
    events_path = _review_dir_for(page, project_root) / "events.yaml"
    if not events_path.is_file():
        raise _missing_ingest_sidecar_error(events_path.parent, "events.yaml")
    return _read_ingest_sidecar_yaml(events_path, ReviewEventsFile)


def read_comments_file(page: Path, project_root: Path | None = None) -> ReviewCommentsFile:
    """Lê e valida o `review-comments.yaml` de `page`; erros como em :func:`read_events_file`."""
    comments_path = _review_dir_for(page, project_root) / "review-comments.yaml"
    if not comments_path.is_file():
        raise _missing_ingest_sidecar_error(comments_path.parent, "review-comments.yaml")
    return _read_ingest_sidecar_yaml(comments_path, ReviewCommentsFile)


def read_worklist(page: Path, project_root: Path | None = None) -> str:
    """Conteúdo cru do `review.md` de `page`; ausente, `FileNotFoundError`."""
    worklist_path = _review_dir_for(page, project_root) / "review.md"
    if not worklist_path.is_file():
        raise _missing_ingest_sidecar_error(worklist_path.parent, "review.md")
    return worklist_path.read_text(encoding="utf-8")


def count_pending_drops(events: Iterable[ReviewEvent]) -> int:
    """Drops de citação ainda sem confirmação explícita."""
    return sum(1 for event in events if event.kind == EVENT_KIND_CITATION_DROP)


def status(page: Path, project_root: Path | None = None) -> dict[str, Any]:
    """Contagens do ciclo de revisão de `page`: marcas, eventos por kind, comentários e drops.

    A ordem das leituras define qual erro aparece quando falta mais de um artefato.
    """
    review_md_text = read_worklist(page, project_root)
    events_file = read_events_file(page, project_root)
    comments_file = read_comments_file(page, project_root)

    return ReviewStatus(
        page=events_file.page,
        pending_marks=len(criticmarkup.parse(review_md_text)),
        events_by_kind=dict(Counter(event.kind for event in events_file.events)),
        comments=len(comments_file.comments),
        pending_drops=count_pending_drops(events_file.events),
    ).model_dump(mode="json")


def _read_review_md_and_events(review_dir: Path) -> tuple[str, str, ReviewEventsFile]:
    """`(raw_fm, review_body, events_file)` de `review_dir`; o frontmatter vem verbatim."""
    review_md_path = review_dir / "review.md"
    events_path = review_dir / "events.yaml"
    missing = [p.name for p in (review_md_path, events_path) if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            f"Sidecar(s) de review ausente(s) em {review_dir}: {', '.join(missing)}. "
            "Rode `prumo write review ingest <reviewed.docx> --page <page.md>` antes."
        )
    raw_fm, review_body = split_frontmatter_raw(review_md_path.read_text())
    events_file = ReviewEventsFile.model_validate(yaml.safe_load(events_path.read_text()) or {})
    return raw_fm, review_body, events_file


def _missing_drop_confirmation_message(missing: list[str]) -> str:
    occ_list = ", ".join(missing)
    return (
        f"Evento(s) `citation-drop` pendente(s) sem confirmação explícita "
        f"(I6 — decisão humana explícita em Git): occ {occ_list}. Rode de "
        f"novo com `--confirm-citation-drops {','.join(missing)}` (cobrindo "
        "TODOS os drops listados) para confirmar a remoção dessa(s) "
        "citação(ões) — lembre de também remover a referência à citação do "
        "corpo de `review.md` antes do apply — ou reverta a deleção no Word "
        "e re-ingira."
    )


def _apply_mark_lost_message(residual: list[criticmarkup.Mark]) -> str:
    excerpts = "; ".join(f'"{(m.a or m.b).strip()[:80]}"' for m in residual)
    return (
        f"Guarda B (apply-side): {len(residual)} marca(s) residual(is) em "
        "review.md após aplicar TODAS as decisões pedidas "
        f"(--accept-all/--reject-all): {excerpts}. Isso é um BUG interno do "
        "apply (nunca deveria acontecer em uso normal) — não prossiga; "
        "reporte o problema com o review.md em questão."
    )


def apply_review(
    page: Path,
    *,
    accept_all: bool = False,
    reject_all: bool = False,
    by_author: str | None = None,
    author_decision: bool | None = None,
    marks: dict[int, bool] | None = None,
    confirm_citation_drops: list[str] | None = None,
    today: str,
    project_root: Path | None = None,
) -> ApplyResult:
    """Aplica as decisões de `reviews/<slug>/review.md` na página original.

    Exatamente um modo por chamada: ``accept_all``, ``reject_all``, ``by_author`` +
    ``author_decision``, ou ``marks`` (por índice entre as marcas de CONTEÚDO; âncoras
    não contam).

    Nada é escrito até tudo passar, nesta ordem: todo `citation-drop` pendente coberto
    por ``confirm_citation_drops`` (e nenhum occ_id sobrando); nenhum outro evento
    pendente; Guarda B (só ``accept_all``/``reject_all``); conservação de citekeys, em
    todos os modos.

    A página recebe o corpo sem nenhuma âncora de autor; `review.md`, o mesmo corpo com a
    âncora das marcas ainda pendentes. ``today`` entra no evento `applied`. O porquê está
    no comentário desta seção.
    """
    _validate_apply_mode(
        accept_all=accept_all,
        reject_all=reject_all,
        by_author=by_author,
        author_decision=author_decision,
        marks=marks,
    )

    project_root = project_root or detect_project_root(page)
    slug = slugify(page, project_root)
    review_dir = project_root / "reviews" / slug

    raw_fm, review_body, events_file = _read_review_md_and_events(review_dir)
    citemap, _span_map = _read_sidecars(review_dir)

    drop_events = [event for event in events_file.events if event.kind == EVENT_KIND_CITATION_DROP]
    drop_occ_ids = {event.occ_id for event in drop_events if event.occ_id}
    confirm_set = set(confirm_citation_drops or [])

    missing_confirmation = sorted(drop_occ_ids - confirm_set)
    if missing_confirmation:
        raise ValueError(_missing_drop_confirmation_message(missing_confirmation))

    extraneous = sorted(confirm_set - drop_occ_ids)
    if extraneous:
        raise ValueError(
            "`confirm_citation_drops` cita occ_id(s) sem evento `citation-drop` "
            f"pendente correspondente: {', '.join(extraneous)}. Confira "
            f"{review_dir / 'events.yaml'}."
        )

    other_pending = [
        event for event in events_file.events if event.kind not in _NON_BLOCKING_EVENT_KINDS
    ]
    if other_pending:
        kinds = ", ".join(sorted({event.kind for event in other_pending}))
        raise ValueError(
            f"Evento(s) pendente(s) em events.yaml além de citation-drop "
            f"(kind(s): {kinds}) impedem o apply. "
            "Resolva cada evento — editando review.md manualmente ou aceitando "
            "uma proposta do modo /par:review reconcile — e depois "
            "REMOVA a entrada correspondente de events.yaml (o bloco YAML "
            "inteiro do evento, não só um campo): nem a edição manual nem a "
            "proposta da skill removem o evento sozinhas. AVISO: NÃO rode "
            "`prumo write review ingest` de novo para tentar limpar isso — o "
            "ingest reescreve review.md do zero e destrói qualquer proposta "
            "pendente no worklist atual."
        )

    flat_marks = criticmarkup.parse(review_body)
    anchor_of_content, anchor_author, anchor_indices = _pair_author_anchors(flat_marks)
    content_flat_indices = [i for i in range(len(flat_marks)) if i not in anchor_indices]

    if marks is not None:
        invalid = sorted(k for k in marks if k < 0 or k >= len(content_flat_indices))
        if invalid:
            valid_range = (
                f"0..{len(content_flat_indices) - 1}"
                if content_flat_indices
                else "nenhum (review.md sem marca de conteúdo)"
            )
            raise ValueError(
                f"índice(s) de marca fora do intervalo: {invalid} — review.md "
                f"tem {len(content_flat_indices)} marca(s) de conteúdo "
                f"(índices válidos: {valid_range})."
            )

    flat_decisions: dict[int, bool] = {}

    if accept_all:
        for i in content_flat_indices:
            flat_decisions[i] = True
    elif reject_all:
        for i in content_flat_indices:
            flat_decisions[i] = False
    elif by_author is not None:
        assert author_decision is not None  # _validate_apply_mode já garantiu
        for content_idx in content_flat_indices:
            anchor_idx = anchor_of_content.get(content_idx)
            author = anchor_author.get(anchor_idx) if anchor_idx is not None else None
            if author != by_author:
                continue
            flat_decisions[content_idx] = author_decision
    else:
        assert marks is not None  # _validate_apply_mode já garantiu
        for content_position, content_idx in enumerate(content_flat_indices):
            if content_position in marks:
                flat_decisions[content_idx] = marks[content_position]

    # `flat_decisions` ainda só tem marcas de conteúdo; âncoras entram depois.
    applied_count = sum(1 for accepted in flat_decisions.values() if accepted)
    rejected_count = len(flat_decisions) - applied_count

    # A âncora de marca pendente sobrevive em `review.md`, para um `by_author`
    # futuro. As outras saem dos dois corpos.
    pending_content_indices = [i for i in content_flat_indices if i not in flat_decisions]
    keep_anchor_indices = {
        anchor_of_content[i] for i in pending_content_indices if i in anchor_of_content
    }

    # PÁGINA: nenhuma âncora sobrevive. O bool é indiferente: `comment` resolve
    # para "" no aceite e na rejeição.
    page_decisions = dict(flat_decisions)
    for anchor_idx in anchor_indices:
        page_decisions.setdefault(anchor_idx, False)
    final_body = criticmarkup.apply(review_body, page_decisions)

    if accept_all or reject_all:
        residual = criticmarkup.parse(final_body)
        if residual:
            raise MarkLostError(_apply_mark_lost_message(residual))

    citemap_multiset: Counter[str] = Counter(
        key for occ in citemap.occurrences for key in occ.citekeys
    )
    # Drops já confirmados: o histórico dos eventos `applied` mais os desta chamada.
    # Sem o histórico, a segunda chamada acusaria perda de uma citação já retirada.
    historical_drop_multiset: Counter[str] = Counter()
    for event in events_file.events:
        if event.kind == EVENT_KIND_APPLIED:
            historical_drop_multiset.update(event.citekeys)
    newly_confirmed_multiset: Counter[str] = Counter(
        key for event in drop_events for key in event.citekeys
    )
    confirmed_drop_multiset = historical_drop_multiset + newly_confirmed_multiset
    expected_multiset = citemap_multiset - confirmed_drop_multiset
    final_multiset = _citekey_multiset(final_body)
    if final_multiset != expected_multiset:
        raise CitationConservationError(
            "Conservação de citações violada pós-apply (I5): multiconjunto "
            f"de citekeys no corpo final ({dict(final_multiset)}) diverge do "
            f"esperado — citemap menos drops confirmados ({dict(expected_multiset)}). "
            "Se confirmou um drop, remova a citação correspondente também do "
            "corpo de `review.md` antes do apply; senão, confira se "
            "`review.md` foi editado incorretamente."
        )

    # `review.md` parte do mesmo `review_body` de entrada, não do `final_body`,
    # que já perdeu as âncoras.
    worklist_decisions = dict(flat_decisions)
    for anchor_idx in anchor_indices:
        if anchor_idx not in keep_anchor_indices:
            worklist_decisions.setdefault(anchor_idx, False)
    review_worklist_body = criticmarkup.apply(review_body, worklist_decisions)

    page.write_text(_compose_page(raw_fm, final_body), encoding="utf-8")
    (review_dir / "review.md").write_text(
        _compose_page(raw_fm, review_worklist_body), encoding="utf-8"
    )

    drops_confirmed = sorted(drop_occ_ids)
    applied_event = ReviewEvent(
        kind=EVENT_KIND_APPLIED,
        detail=(
            f"apply em {today}: {applied_count} marca(s) aceita(s), "
            f"{rejected_count} marca(s) rejeitada(s), {len(drops_confirmed)} "
            "drop(s) de citação confirmado(s)."
        ),
        citekeys=sorted(key for event in drop_events for key in event.citekeys),
    )
    # Os drops confirmados deixam de ser pendência; o registro fica no `applied`.
    remaining_events = [
        event for event in events_file.events if event.kind != EVENT_KIND_CITATION_DROP
    ]
    updated_events = ReviewEventsFile(
        page=events_file.page, events=[*remaining_events, applied_event]
    )
    (review_dir / "events.yaml").write_text(
        yaml.safe_dump(updated_events.model_dump(mode="json"), allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    return ApplyResult(
        page=page,
        applied=applied_count,
        rejected=rejected_count,
        drops_confirmed=drops_confirmed,
    )


# --- propose_prose_edit(): a única escrita permitida a um agente -------------
#
# A proposta é uma marca CriticMarkup normal no worklist, com a âncora de autor, que o
# humano decide pelo mesmo `apply_review`.
#
# As guardas de entrada (âncora única, payload sem citação, âncora longe de citação,
# forma do `replace`) olham cada parte ISOLADA e não bastam: um payload inofensivo como
# `[[` pode completar uma citação com o texto vizinho depois de aceito. Por isso, depois
# de montar o corpo e antes de escrever, o resultado é re-parseado e comparado, no aceite
# E na rejeição.

# `author` entra na âncora sem escape: um `<<}` nele fecharia o comentário e soltaria
# texto livre no corpo. Allowlist, sem nenhum delimitador de CriticMarkup ou citação.
_AUTHOR_ALLOWED_RE = re.compile(r"^[A-Za-z0-9À-ÿ _.\-]+$")


def _reject_invalid_author(author: str) -> None:
    """Recusa `author` fora da allowlist de `_AUTHOR_ALLOWED_RE`."""
    if not _AUTHOR_ALLOWED_RE.fullmatch(author):
        raise ValueError(
            "author inválido — use apenas letras/números/espaços "
            f"(recebido: {author!r}). `author` é colado direto na âncora "
            "`{>>prumo-autor: X<<}` sem escape — caracteres de delimitador "
            "de CriticMarkup/citação (`{`, `}`, `<`, `>`, `[`, `]`) "
            "poderiam fechar a âncora prematuramente e injetar texto fora "
            "de qualquer marca. Use um nome simples (letras, dígitos, "
            "espaço, ponto, hífen ou underscore)."
        )


_COMPOSED_RESULT_REFUSAL_PREFIX = (
    "propose_prose_edit recusado: a proposta alteraria/fabricaria citação ou "
    "quebraria a sintaxe de marcas — recusada (I1/I3b); detalhe: "
)


def _reject_composed_result(detail: str) -> NoReturn:
    """Recusa única do resultado composto; `detail` diz qual checagem falhou."""
    raise ValueError(
        f"{_COMPOSED_RESULT_REFUSAL_PREFIX}{detail}. Escolha outro "
        "anchor_excerpt/payload que não componha com o texto adjacente do "
        "worklist, ou deixe o evento para decisão humana."
    )


def _reject_citation_divergence(
    before_text: str, after_text: str, *, moment: str = "aceite"
) -> None:
    """Recusa se as citações de `after_text` não são exatamente as de `before_text`.

    Recebe textos JÁ RESOLVIDOS (`accept` ou `reject`): com a marca pendente, o payload
    fica preso nos delimitadores e a citação formada não aparece. O chamador roda os dois
    desfechos: `{--@--}` antes de `Smith2020` some no aceite e cunha `@Smith2020` na
    rejeição. ``moment`` nomeia o desfecho na mensagem.

    São duas checagens: citekeys crus, no corpo inteiro, e GRUPOS de citação, porque
    embrulhar ``@key`` em ``[@key]`` não muda as chaves.
    """
    before_keys = Counter(CITEKEY_RE.findall(before_text))
    after_keys = Counter(CITEKEY_RE.findall(after_text))
    if before_keys != after_keys:
        _reject_composed_result(
            "o multiconjunto de citekeys (`CITEKEY_RE`, corpo inteiro, "
            f"simulando {moment} da proposta) mudou entre antes e depois da "
            f"composição — antes: {dict(before_keys)}, depois: {dict(after_keys)}"
        )

    before_spans = Counter(before_text[s:e] for s, e in _citation_atom_spans(before_text))
    after_spans = Counter(after_text[s:e] for s, e in _citation_atom_spans(after_text))
    if before_spans != after_spans:
        _reject_composed_result(
            "o multiconjunto de GRUPOS de citação (gramática única de "
            "`core.citations`, as duas sintaxes) mudou entre antes e depois "
            f"da composição, simulando {moment} da proposta — antes: "
            f"{dict(before_spans)}, depois: {dict(after_spans)}"
        )


@dataclass(frozen=True)
class ProposalResult:
    """Resultado de `propose_prose_edit()`: a marca já está em `review.md`, não na página.

    ``inserted_mark_index`` é achado pelo OFFSET de inserção, não pelo conteúdo: duas
    marcas de texto idêntico colidiriam.
    """

    review_md: Path
    inserted_mark_index: int


def _reject_citation_payload_in_proposal(a: str, b: str) -> None:
    """I3b: recusa payload com citekey ou com o colchete cru ``[@``, que pega também a
    citação malformada.
    """
    if CITEKEY_RE.search(a or "") or CITEKEY_RE.search(b or "") or "[@" in (a + b):
        raise ValueError(
            "propose_prose_edit recusado (I3b — vínculo semântico atestado): "
            f"payload contém citekey/sintaxe de citação (a={a!r}, b={b!r}). "
            "Citekey só entra por seleção humana explícita, com metadados "
            "completos, registrada em Git — nunca via proposta de agente. Se "
            "a intenção é citar algo, deixe o evento para decisão humana em "
            "vez de chamar propose_prose_edit com esse payload."
        )


def _citation_atom_spans(body: str) -> Iterator[tuple[int, int]]:
    """Spans de citação (marcada e narrativa) protegidos pela I1.

    Roda sobre o corpo CRU, sem pular bloco de código: um ``@key`` em código também
    bloqueia o agente. O falso positivo custa uma decisão humana; o falso negativo
    editaria uma citação em silêncio.
    """
    yield from iter_citation_spans(body)


def _reject_anchor_tangent_to_citation(body: str, start: int, end: int) -> None:
    """I1: recusa âncora que intersecta ou ENCOSTA (distância zero) numa citação."""
    for cs, ce in _citation_atom_spans(body):
        if not (end < cs or ce < start):
            raise ValueError(
                "propose_prose_edit recusado (I1 — citação é átomo): a âncora "
                f"encosta em ou intersecta a citação {body[cs:ce]!r} — citação "
                "nunca é editável/aproximada por agente; qualquer edição que a "
                "toque é decisão humana. Escolha uma âncora que não encoste na "
                "citação, ou deixe o evento para o humano decidir."
            )


def propose_prose_edit(
    page: Path,
    *,
    anchor_excerpt: str,
    position: Literal["before", "after", "replace"],
    kind: Literal["ins", "del", "sub"],
    a: str = "",
    b: str = "",
    author: str = "agente",
    project_root: Path | None = None,
) -> ProposalResult:
    """Insere no worklist de `page` uma marca PENDENTE proposta por um agente.

    ``anchor_excerpt`` precisa ocorrer exatamente uma vez no corpo. ``before``/``after``
    colam a marca ao lado dele; ``replace`` o substitui, e por isso exige ``kind`` del ou
    sub com ``a == anchor_excerpt``. ``comment`` é recusado: não pareia com a âncora de
    autor e perderia a autoria.

    Nunca escreve na página nem em `events.yaml`. Toda recusa é ``ValueError`` pt-BR,
    antes de qualquer escrita.
    """
    _reject_invalid_author(author)
    if cast(str, kind) == "comment":
        raise ValueError(
            "kind comment não é proponível — comentários do agente vão no "
            "resumo entregue ao pesquisador: uma "
            "marca `comment` sem marca de CONTEÚDO associada não é pareável "
            "com o autor: vira âncora órfã e perde "
            "a autoria. Registre a observação em prosa no resumo entregue "
            "ao humano, nunca como proposta CriticMarkup."
        )

    project_root = project_root or detect_project_root(page)
    slug = slugify(page, project_root)
    review_dir = project_root / "reviews" / slug

    raw_fm, body, _events_file = _read_review_md_and_events(review_dir)

    occurrences = _find_all(body, anchor_excerpt)
    if not occurrences:
        raise ValueError(
            f"âncora não encontrada: {anchor_excerpt!r} não ocorre no corpo de "
            f"{review_dir / 'review.md'}. Amplie ou corrija o excerto para um "
            "trecho que exista literalmente no worklist."
        )
    if len(occurrences) > 1:
        raise ValueError(
            f"âncora ambígua — amplie o excerto: {anchor_excerpt!r} ocorre "
            f"{len(occurrences)}x no corpo de {review_dir / 'review.md'}. "
            "Inclua mais contexto ao redor até que o excerto identifique um "
            "único ponto no worklist."
        )

    start = occurrences[0]
    end = start + len(anchor_excerpt)

    _reject_citation_payload_in_proposal(a, b)
    _reject_anchor_tangent_to_citation(body, start, end)

    if position == "replace" and (kind not in ("del", "sub") or a != anchor_excerpt):
        raise ValueError(
            "`position='replace'` exige `kind` 'del' ou 'sub' e `a` idêntico "
            "a `anchor_excerpt` (o alvo da substituição é o próprio excerto "
            f"localizado) — recebido kind={kind!r}, a={a!r}, "
            f"anchor_excerpt={anchor_excerpt!r}."
        )

    mark_text = criticmarkup.emit(kind, a, b) + "{>>prumo-autor: " + author + "<<}"

    if position == "before":
        insertion_offset = start
        new_body = body[:start] + mark_text + body[start:]
    elif position == "after":
        insertion_offset = end
        new_body = body[:end] + mark_text + body[end:]
    else:  # replace
        insertion_offset = start
        new_body = body[:start] + mark_text + body[end:]

    # Valida o RESULTADO da composição antes de escrever. O parse também recusa um
    # corpo que já estava malformado (humano no meio de uma edição).
    marks_before = criticmarkup.parse(body)
    marks_after = criticmarkup.parse(new_body)

    if len(marks_after) != len(marks_before) + 2:
        _reject_composed_result(
            "a contagem de marcas após a composição diverge do esperado "
            f"(esperado {len(marks_before) + 2} = {len(marks_before)} "
            f"pré-existente(s) + 2 novas, obtido {len(marks_after)}) — a "
            "inserção pode ter se fundido com uma marca vizinha ou quebrado "
            "a sintaxe de marcas já presente no worklist"
        )

    inserted_mark_index = next(
        (i for i, mark in enumerate(marks_after) if mark.start == insertion_offset), None
    )
    if inserted_mark_index is None:
        _reject_composed_result(
            "nenhuma marca do corpo pós-composição começa no offset de "
            f"inserção esperado ({insertion_offset}) — a marca proposta não "
            "foi localizada por posição após o re-parse"
        )

    content_mark = marks_after[inserted_mark_index]
    if content_mark.kind != kind or content_mark.a != a or content_mark.b != b:
        _reject_composed_result(
            "a marca inserida, após re-parse, não corresponde exatamente ao "
            f"pedido — esperado kind={kind!r}/a={a!r}/b={b!r}, obtido "
            f"kind={content_mark.kind!r}/a={content_mark.a!r}/"
            f"b={content_mark.b!r}"
        )

    anchor_mark_index = inserted_mark_index + 1
    anchor_mark = marks_after[anchor_mark_index] if anchor_mark_index < len(marks_after) else None
    expected_anchor_body = f"prumo-autor: {author}"
    if (
        anchor_mark is None
        or anchor_mark.kind != "comment"
        or anchor_mark.b != expected_anchor_body
    ):
        _reject_composed_result(
            "a âncora de autor esperada logo após a marca inserida está "
            f"ausente ou seu corpo, após re-parse, diverge de "
            f"{expected_anchor_body!r}"
        )

    # Os DOIS desfechos: a rejeição também pode fabricar citação.
    _reject_citation_divergence(
        criticmarkup.accept(body), criticmarkup.accept(new_body), moment="aceite"
    )
    _reject_citation_divergence(
        criticmarkup.reject(body), criticmarkup.reject(new_body), moment="rejeição"
    )

    review_md_path = review_dir / "review.md"
    review_md_path.write_text(_compose_page(raw_fm, new_body), encoding="utf-8")

    return ProposalResult(review_md=review_md_path, inserted_mark_index=inserted_mark_index)
