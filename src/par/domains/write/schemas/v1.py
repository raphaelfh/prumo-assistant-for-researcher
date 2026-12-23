"""``ComposeInputs/v1`` + ``WriteOutput/v1`` — schemas pra família ``write-*``.

Versionamento forward-only (vN+1 lê vN; nunca remove campo).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from par.domains.protocol.schemas.v1 import PicotSpec, QuestionSpec


class PaperSummary(BaseModel):
    """Resumo de 1 paper do acervo (metadata + extract callout)."""

    citekey: str = Field(..., min_length=1)
    title: str
    year: int | None = None
    authors: str = ""
    extract_content: str | None = None


class FindingSummary(BaseModel):
    """Achado canônico: nota ``type: finding`` de ``docs/studies/<escopo>/notes/`` (ADR-0023)."""

    path: Path
    title: str
    body: str


class ComposeInputs(BaseModel):
    """Tudo que skill ``write-*`` precisa pra gerar prose."""

    schema_version: Literal["ComposeInputs/v1"] = "ComposeInputs/v1"
    picot: PicotSpec | None = None
    #: Pergunta do estudo vigente (ADR-0041); ``picot`` só vem de projeto antigo.
    question: QuestionSpec | None = None
    citekeys: list[str] = []
    papers: dict[str, PaperSummary] = {}
    protocol: str | None = None
    project: str | None = None
    findings: list[FindingSummary] = []


WriteKind = Literal["paper", "projeto-cep", "statistics", "scientific"]
WriteMode = Literal["drafts", "into", "out"]


class WriteOutput(BaseModel):
    """Resultado da geração — reportado e usável programaticamente."""

    schema_version: Literal["WriteOutput/v1"] = "WriteOutput/v1"
    output_path: Path
    mode: WriteMode
    kind: WriteKind
    sections_filled: list[str]
    sections_skipped: list[str]
    citations_used: list[str]
    references_missing: list[str]
    words_generated: int


class SpanFragmentModel(BaseModel):
    """Um fragmento de mapeamento de intervalo (source → normalized)."""

    source_start: int
    source_end: int
    norm_start: int
    norm_end: int
    kind: str


class SpanMapFile(BaseModel):
    """Arquivo sidecar que mapeia spans de texto-fonte para texto normalizado."""

    schema_version: Literal["SpanMapFile/v1"] = "SpanMapFile/v1"
    page: str
    source_sha256: str
    fragments: list[SpanFragmentModel]


class CiteOccurrence(BaseModel):
    """Uma ocorrência de citação com identidade, citekeys e metadados de formatação."""

    occ_id: str
    citation_id: str
    citekeys: list[str]
    fingerprints: dict[str, str]
    formatted: str
    norm_start: int
    norm_end: int


class CiteMapFile(BaseModel):
    """Arquivo sidecar que mapeia ocorrências de citações com suas posições normalizadas."""

    schema_version: Literal["CiteMapFile/v1"] = "CiteMapFile/v1"
    page: str
    export_git_sha: str
    bib_sha256: str
    docx_sha256: str
    occurrences: list[CiteOccurrence]
    # Proveniência (Princípio V); gravado como ``_meta`` no JSON. Opcional: citemap
    # antigo sem o bloco continua válido.
    meta: dict[str, Any] | None = Field(default=None, alias="_meta")


class AIToolUse(BaseModel):
    """Um uso agregado de ferramenta de IA (uma skill + um modelo)."""

    tool: str
    model: str | None = None
    task: str
    count: int = 1
    human_reviewed: bool = False


class VenueProfile(BaseModel):
    """VenueDisclosure/v1 — política de uso de IA de um periódico, conferida na fonte."""

    key: str
    name: str
    source_url: str
    accessed: str
    required: list[str]
    placement: list[str]
    prohibited: list[str] = Field(default_factory=list)
    authorship: str


class AIDisclosure(BaseModel):
    """AIDisclosure/v1 — declaração de uso de IA derivada da proveniência."""

    schema_version: Literal["AIDisclosure/v1"] = "AIDisclosure/v1"
    generated_at: str
    date_from: str | None = None
    date_to: str | None = None
    tools: list[AIToolUse] = Field(default_factory=list)
    statement_pt: str
    statement_en: str
    venue: VenueProfile | None = None


class ReviewComment(BaseModel):
    """Comentário extraído de um docx revisado."""

    id: str
    author: str
    date: str | None = None
    text: str
    anchor_text: str | None = None
    reply_of: str | None = None


class ReviewCommentsFile(BaseModel):
    """Arquivo sidecar que mapeia comentários extraídos de um docx revisado."""

    schema_version: Literal["ReviewCommentsFile/v1"] = "ReviewCommentsFile/v1"
    page: str
    comments: list[ReviewComment] = []


class ReviewEvent(BaseModel):
    """Um evento de revisão capturado durante ingest/apply."""

    kind: str
    detail: str
    occ_id: str | None = None
    citekeys: list[str] = []
    author: str | None = None
    mark_excerpt: str | None = None


class ReviewEventsFile(BaseModel):
    """Arquivo sidecar que mapeia eventos de revisão durante processamento."""

    schema_version: Literal["ReviewEventsFile/v1"] = "ReviewEventsFile/v1"
    page: str
    events: list[ReviewEvent] = []


class ReviewStatus(BaseModel):
    """Contagens agregadas do ciclo de revisão de uma página.

    Diferente dos demais schemas deste módulo, NÃO é um arquivo sidecar: é o
    retorno de :func:`domains.write.review.status`, consumido pela tool MCP
    ``review_status``. Ganha ``schema_version`` porque atravessa a fronteira
    de protocolo — um agent-host precisa detectar mudança de contrato sem
    inferir pelo shape ([ADR-0017](../../adr/adr-0017-prumo-mcp-reconciliador.md),
    dívida quitada em 2026-08-23).
    """

    schema_version: Literal["ReviewStatus/v1"] = "ReviewStatus/v1"
    page: str
    pending_marks: int
    events_by_kind: dict[str, int] = {}
    comments: int
    pending_drops: int


# ---------------------------------------------------------------------------
# PeerReviewReport/v1 — contrato do modo `review critique` (spec 2026-09-12, D3)
# ---------------------------------------------------------------------------

DraftGenre = Literal[
    "prediction-model-paper",
    "imaging-ai",
    "rct",
    "systematic-review",
    "observational",
    "diagnostic-accuracy",
    "experimental",
    "qualitative",
    "mixed-methods",
    "economic",
    "case-report",
    "thesis-chapter",
    "grant",
    "other",
]
MentalModel = Literal[
    "TRIPOD+AI",
    "TRIPOD-LLM",
    "CHART",
    "DECIDE-AI",
    "CLAIM",
    "STARD",
    "STARD-AI",
    "CONSORT 2025",
    "CONSORT-AI",
    "PRISMA",
    "STROBE",
    "ARRIVE",
    "COREQ",
    "SRQR",
    "GRAMMS",
    "CHEERS",
    "CARE",
    "thesis-defense",
    "grant-impact",
    "none",
]


class ReviewStrength(BaseModel):
    section: str = Field(..., min_length=1)
    point: str = Field(..., min_length=1)


class ReviewWeakness(BaseModel):
    """Fraqueza com correção concreta — crítica sem ``fix`` não é acionável."""

    section: str = Field(..., min_length=1)
    point: str = Field(..., min_length=1)
    fix: str = Field(..., min_length=1)
    quote: str | None = Field(
        default=None, description="Trecho literal do draft (≤25 palavras); conferido no validate."
    )


class UnsupportedClaim(BaseModel):
    section: str = Field(..., min_length=1)
    claim: str = Field(..., min_length=1)
    where_to_find_evidence_or_remove: str = Field(..., min_length=1)
    quote: str | None = Field(
        default=None, description="Trecho literal do draft (≤25 palavras); conferido no validate."
    )


class SectionSuggestion(BaseModel):
    section: str = Field(..., min_length=1)
    suggestion: str = Field(..., min_length=1)


_ACCUSATIONS = frozenset({"partial", "contradicts", "not_found"})


class CitationCheck(BaseModel):
    """Triagem de uma fonte citada pelo draft (spec citation-grounding).

    O extract é resumo de LLM: libera (``supports``), nunca acusa. Acusação exige
    abstract ou texto completo e trecho literal da fonte.
    """

    citekey: str = Field(..., min_length=1)
    section: str = Field(..., min_length=1)
    quote: str | None = Field(
        default=None, description="Trecho literal do draft (≤25 palavras); conferido no validate."
    )
    verdict: Literal["supports", "partial", "contradicts", "not_found", "no_source"]
    evidence_level: Literal["extract", "abstract", "fulltext", "none"]
    source_quote: str | None = Field(default=None, description="Trecho literal da fonte lida.")
    justification: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def _evidencia_coerente(self) -> CitationCheck:
        if (self.verdict == "no_source") != (self.evidence_level == "none"):
            raise ValueError("verdict no_source exige evidence_level none, e vice-versa")
        if self.verdict in _ACCUSATIONS and self.evidence_level not in ("abstract", "fulltext"):
            raise ValueError(
                f"verdict {self.verdict} exige evidence_level abstract ou fulltext "
                "(o extract só libera; releia a fonte primária)"
            )
        if self.verdict in ("partial", "contradicts") and not self.source_quote:
            raise ValueError(f"verdict {self.verdict} exige source_quote literal da fonte")
        return self


class PeerReviewReport(BaseModel):
    """Relatório estruturado do ``reviewer`` (antes só descrito em prosa na skill)."""

    schema_version: Literal["PeerReviewReport/v1"] = "PeerReviewReport/v1"
    draft_path: str = Field(..., min_length=1)
    draft_genre: DraftGenre
    thesis_in_one_sentence: str = Field(..., min_length=1)
    recommendation: Literal["accept", "minor", "major", "reject"]
    executive_summary: str = Field(..., min_length=1)
    strengths: list[ReviewStrength] = Field(default_factory=list)
    critical_weaknesses: list[ReviewWeakness] = Field(default_factory=list)
    minor_weaknesses: list[ReviewWeakness] = Field(default_factory=list)
    claims_without_evidence: list[UnsupportedClaim] = Field(default_factory=list)
    suggestions_by_section: list[SectionSuggestion] = Field(default_factory=list)
    mental_model_applied: MentalModel
    citation_checks: list[CitationCheck] = Field(
        default_factory=list, description="Fontes citadas conferidas pela escada de evidência."
    )
    sources_read: list[str] = Field(
        default_factory=list, description="Arquivos lidos além do draft e do guideline."
    )
