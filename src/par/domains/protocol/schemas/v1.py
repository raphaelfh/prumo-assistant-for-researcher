"""Schemas canônicos da pergunta do estudo.

- ``QuestionSpec/v1`` (ADR-0041) — vive em ``.claude/question.toml`` e é a fonte
  única de verdade. A pergunta em uma frase é o centro; PICOT, PECO, PCC e os
  demais frameworks são decomposição opcional (``framework`` + ``elements``).

Os destinos (``protocol.md``, ``project_guide.md``, ADRs) são renders.

Versionamento forward-only: nunca remover ou renomear campos; novos campos
sempre opcionais com default. ``v2`` lê ``v1``.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Hypothesis(BaseModel):
    """Hipótese formal única do projeto."""

    statement: str = Field(..., min_length=1, description="Frase declarativa formal.")
    rationale: str = Field(..., min_length=1, description="Por que esperar — ok citar literatura.")
    metrics: list[str] = Field(..., min_length=1, description="Como testar — ex.: AUROC, ECE.")


QuestionType = Literal[
    "clinical",
    "experimental",
    "observational",
    "prediction",
    "review",
    "qualitative",
    "mixed_methods",
    "economic",
    "computational",
    "theoretical",
    "methodological",
    "case_report",
    "other",
]
Framework = Literal[
    "PICOT",
    "PICO",
    "PICOS",
    "PECO",
    "PECOT",
    "PEO",
    "PCC",
    "PICo",
    "SPIDER",
    "PIRD",
    "CoCoPop",
]

#: Elementos de cada framework: (obrigatórios, opcionais).
FRAMEWORK_ELEMENTS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "PICOT": (("population", "intervention", "outcome", "time"), ("comparison",)),
    "PICO": (("population", "intervention", "outcome"), ("comparison",)),
    "PICOS": (("population", "intervention", "outcome", "study_design"), ("comparison",)),
    "PECO": (("population", "exposure", "outcome"), ("comparison",)),
    "PECOT": (("population", "exposure", "outcome", "time"), ("comparison",)),
    "PEO": (("population", "exposure", "outcome"), ()),
    "PCC": (("population", "concept", "context"), ()),
    "PICo": (("population", "phenomenon", "context"), ()),
    "SPIDER": (("sample", "phenomenon", "design", "evaluation", "research_type"), ()),
    "PIRD": (("population", "index_test", "reference_standard", "diagnosis"), ()),
    "CoCoPop": (("condition", "context", "population"), ()),
}

#: Rótulo pt-BR de cada elemento, usado nos renders.
ELEMENT_LABELS: dict[str, str] = {
    "population": "População",
    "intervention": "Intervenção ou index",
    "exposure": "Exposição",
    "comparison": "Comparador",
    "outcome": "Desfecho",
    "time": "Tempo ou horizonte",
    "study_design": "Desenho dos estudos",
    "concept": "Conceito",
    "context": "Contexto",
    "phenomenon": "Fenômeno de interesse",
    "sample": "Amostra",
    "design": "Desenho",
    "evaluation": "Avaliação",
    "research_type": "Tipo de pesquisa",
    "index_test": "Teste index",
    "reference_standard": "Padrão de referência",
    "diagnosis": "Diagnóstico-alvo",
    "condition": "Condição",
}

#: Tipos confirmatórios: hipótese formal obrigatória.
_NEEDS_HYPOTHESIS = frozenset({"clinical", "experimental", "prediction", "methodological"})
#: Tipos sem teste de hipótese por natureza: objetivo obrigatório.
_NEEDS_OBJECTIVE = frozenset({"qualitative", "case_report", "theoretical"})
#: Frameworks em que ``clinical`` exige comparador (regra herdada da PICOT).
_COMPARATIVE = frozenset({"PICOT", "PICO", "PICOS"})


class QuestionSpec(BaseModel):
    """Pergunta do estudo (ADR-0041).

    ``question`` é sempre obrigatória. ``framework``/``elements`` são opcionais;
    quando há framework, ``elements`` precisa das chaves obrigatórias dele e só
    aceita as conhecidas. Hipótese e objetivo seguem o ``type``: confirmatórios
    (``clinical``, ``experimental``, ``prediction``, ``methodological``) exigem
    hipótese; ``qualitative``, ``case_report`` e ``theoretical`` exigem objetivo;
    os demais aceitam um dos dois.
    """

    schema_version: Literal["QuestionSpec/v1"] = "QuestionSpec/v1"
    type: QuestionType
    question: str = Field(..., min_length=1, description="A pergunta do estudo em uma frase.")
    design: str | None = Field(
        default=None, description="Subdesenho livre: 'coorte retrospectiva', 'revisão de escopo'."
    )
    objective: str | None = Field(default=None, description="Objetivo geral do estudo.")
    registration: str | None = Field(
        default=None,
        description="Registro público: 'PROSPERO CRD...', 'ReBEC RBR-...' ou 'não se aplica: ...'.",
    )
    created_at: str = Field(..., description="ISO date YYYY-MM-DD da primeira escrita.")
    last_updated: str = Field(..., description="ISO date YYYY-MM-DD da última escrita.")
    version: int = Field(..., ge=1, description="Bump em mudança estrutural.")

    framework: Framework | None = None
    elements: dict[str, str] | None = None

    contribution: str | None = None
    hypothesis_validity_condition: str | None = None

    hypothesis: Hypothesis | None = None

    @model_validator(mode="after")
    def _validate(self) -> QuestionSpec:
        self._validate_framework()
        t = self.type
        if t in _NEEDS_HYPOTHESIS and self.hypothesis is None:
            raise ValueError(
                f"type='{t}': campo 'hypothesis' é obrigatório "
                '(ex.: {"statement": "...", "rationale": "...", "metrics": ["..."]}).'
            )
        if t in _NEEDS_OBJECTIVE and not self.objective:
            raise ValueError(f"type='{t}': campo 'objective' é obrigatório (não-vazio).")
        if not self.objective and self.hypothesis is None:
            raise ValueError(
                f"type='{t}': informe 'objective' ou 'hypothesis' (ao menos um dos dois)."
            )
        if t in ("theoretical", "methodological") and not self.contribution:
            raise ValueError(f"type='{t}': campo 'contribution' é obrigatório (não-vazio).")
        if t == "methodological" and not self.hypothesis_validity_condition:
            raise ValueError(
                "type='methodological': campo 'hypothesis_validity_condition' é obrigatório."
            )
        return self

    def _validate_framework(self) -> None:
        if self.framework is None:
            if self.elements:
                raise ValueError(
                    "'elements' exige 'framework' (ex.: \"framework\": \"PECO\"); "
                    f"opções: {', '.join(FRAMEWORK_ELEMENTS)}."
                )
            return
        required, optional = FRAMEWORK_ELEMENTS[self.framework]
        elements = self.elements or {}
        missing = [k for k in required if not elements.get(k)]
        needs_comparison = self.type == "clinical" and self.framework in _COMPARATIVE
        if needs_comparison and not elements.get("comparison"):
            missing.append("comparison")
        if missing:
            raise ValueError(
                f"framework='{self.framework}': faltam os elementos {', '.join(missing)} "
                f"(obrigatórios: {', '.join(required)})."
            )
        unknown = sorted(set(elements) - set(required) - set(optional))
        if unknown:
            raise ValueError(
                f"framework='{self.framework}': elementos desconhecidos {', '.join(unknown)}; "
                f"aceitos: {', '.join(required + optional)}."
            )
