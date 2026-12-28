"""Servidor MCP local (stdio) do PAR, `prumo`: bibliografia.

Cada tool delega ao
domínio e devolve dado plano, nunca objeto de domínio; nenhuma lógica mora aqui.

Contrato de erro: o FastMCP transforma qualquer exceção em erro de protocolo, mas só um
`ValueError` com mensagem pt-BR e comando de correção é acionável pelo agente. Por isso
`_paper_call` traduz os erros do domínio para `ValueError`.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, TypeVar

from mcp.server.fastmcp import FastMCP

from par import PrumoError
from par._version import __version__
from par.domains.paper import api as paper_api

server = FastMCP("prumo")

# `serverInfo.version` do handshake identifica o PRUMO, não o SDK.
# O FastMCP não aceita versão no construtor — a ADR-0017 registrou isso como
# dívida — mas o `Server` de baixo nível lê `self.version` em
# `create_initialization_options()` (`server_version=self.version if
# self.version else pkg_version("mcp")`), e `version` é atributo público dele.
# O acoplamento restante é ao NOME `_mcp_server`; se o SDK mudar,
# `test_server_reports_the_prumo_version_not_the_sdk_version` falha alto.
server._mcp_server.version = __version__

_ReadT = TypeVar("_ReadT")


# ---------------------------------------------------------------------------
# Domínio `paper` — fachadas finas
# ---------------------------------------------------------------------------

#: Tools que mudam estado FORA do processo. `paper_connect` chama
#: `autoexport.add` no Zotero do usuário (ADR-0020: "a primeira e única
#: chamada MUTANTE").
#: Guarda de desenho coberta por teste — tool nova que mute algo tem de
#: entrar aqui conscientemente.
MUTATING_TOOLS = {"paper_connect"}


def _paper_call(op: Callable[..., _ReadT], *args: Any, **kwargs: Any) -> _ReadT:
    """Chama uma operação de ``domains.paper`` unificando o contrato de erro.

    O agente só recebe
    ``ValueError`` com a mensagem pt-BR do domínio (que já embute o comando
    de correção), nunca traceback. ``PaperError`` e demais ``PrumoError`` já
    saem prontos do domínio; ``FileNotFoundError`` (bib ou pj ausente) também.
    """
    try:
        return op(*args, **kwargs)
    except (FileNotFoundError, PrumoError) as exc:
        raise ValueError(str(exc)) from exc


@server.tool()
def paper_sync(pj_path: str) -> dict[str, Any]:
    """``.bib`` → ``docs/references/papers/<citekey>/_meta.md``.

    Fachada fina sobre ``domains.paper.sync``. Idempotente: relê o ``.bib``
    exportado pelo Better BibTeX e reconcilia as notas."""
    return _paper_call(paper_api.sync, Path(pj_path).resolve())


@server.tool()
def paper_find(pj_path: str, query: str, top_k: int = 5) -> dict[str, Any]:
    """Busca fuzzy sobre ``.bib`` + notas (autor, título, ano, tldr).

    Mesmo shape do ``--json`` do CLI (``query`` + ``results``)."""
    results = _paper_call(paper_api.find, Path(pj_path).resolve(), query, top_k=top_k)
    return {"query": query, "results": results}


@server.tool()
def paper_lint(pj_path: str) -> dict[str, Any]:
    """Auditoria do acervo: bib↔notas↔pdfs, citekeys quebradas, symlink de PDF
    pendurado, mais de um ``role: primary``."""
    return _paper_call(paper_api.lint, Path(pj_path).resolve())


@server.tool()
def paper_graph(pj_path: str) -> dict[str, Any]:
    """Grafo passivo de citação: lê ``[@key]``/``@key`` no corpo das notas e
    popula ``cites:`` no YAML."""
    return _paper_call(paper_api.update_graph, Path(pj_path).resolve())


@server.tool()
def paper_verify_refs(pj_path: str, page: str | None = None) -> dict[str, Any]:
    """Verifica as referências do bib: existência (Crossref), retração
    (Crossref/PubMed) e título.

    ``page`` restringe às citekeys de uma página ``.md`` — recomendado, porque
    o acervo inteiro é lento."""
    return _paper_call(
        paper_api.verify_refs,
        Path(pj_path).resolve(),
        page=Path(page).resolve() if page is not None else None,
    )


@server.tool()
def paper_connect(
    pj_path: str,
    collection: str | None = None,
    library: str | None = None,
    selected: bool = False,
) -> dict[str, Any]:
    """Liga ``docs/references/_references.bib`` a uma coleção do Zotero via
    ``autoexport.add`` do Better BibTeX.

    MUTA O ZOTERO DO USUÁRIO — ver :data:`MUTATING_TOOLS`. A guarda contra
    coleção-fantasma mora no domínio (ADR-0020): ``autoexport.add`` CRIA a
    coleção se o caminho não existir, então ``find_collection`` confirma a
    existência antes, e a mensagem de erro afirma "NADA foi criado". Nome
    ambíguo entre bibliotecas exige ``library``. ``selected=True`` (sem
    ``collection``) usa a coleção selecionada agora no Zotero aberto."""
    pj = Path(pj_path).resolve()
    if selected:
        if collection is not None or library is not None:
            raise ValueError(
                "selected usa a coleção selecionada no Zotero: não passe collection nem library."
            )
        result = _paper_call(paper_api.connect_resolved, pj, paper_api.resolve_selected)
    elif collection is None:
        raise ValueError(
            "diga a coleção (collection) ou use selected=true com a coleção do projeto "
            "selecionada no Zotero."
        )
    else:
        result = _paper_call(paper_api.connect_collection, pj, collection, library=library)
    return {
        "collection": result.collection.path,
        "library": result.collection.library,
        "bib_path": str(result.bib_path),
        "exported": result.exported,
    }


def run_stdio() -> None:
    """Inicia o transporte stdio do servidor MCP `prumo` — bloqueia
    até o cliente encerrar a conexão. Chamado por `prumo mcp serve`
    (`cli.py`, fachada fina)."""
    server.run()
