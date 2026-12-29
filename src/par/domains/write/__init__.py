"""Domínio ``write`` — escrita acadêmica.

Cobre o pilar de **escrita**:

- ``export``   — single-page Markdown → DOCX ou HTML via Pandoc + CSL
- ``returned`` — o que mudou no ``.docx`` que voltou do coautor

O modo agêntico ``review critique`` é instalado no agent-host pelo ``prumo init``
e executada lá. Aqui no Python ficamos com o que dá pra fazer determinístico.
"""

from __future__ import annotations
