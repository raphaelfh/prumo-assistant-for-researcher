"""Servidor MCP `prumo` (stdio): as tools do domínio paper.

As tools são chamadas como funções Python: `@server.tool()` devolve a função original.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from typer.testing import CliRunner

from par import mcp_server
from par._version import __version__
from par.cli import app

runner = CliRunner()


def test_server_registers_exactly_the_paper_tools() -> None:
    tools = asyncio.run(mcp_server.server.list_tools())
    assert {tool.name for tool in tools} == {
        "paper_sync",
        "paper_find",
        "paper_lint",
        "paper_graph",
        "paper_verify_refs",
        "paper_connect",
    }
    assert len(tools) == 6


def test_paper_connect_is_the_only_mutating_paper_tool() -> None:
    """`connect` chama `autoexport.add` no Zotero do usuário (ADR-0020).

    Guarda de desenho: qualquer tool `paper_*` nova que mute estado externo
    tem de ser adicionada aqui conscientemente, não por descuido.
    """
    assert {"paper_connect"} == mcp_server.MUTATING_TOOLS


def test_paper_connect_mcp_nao_expoe_create() -> None:
    """ADR-0028: a criação de coleção é opt-in de HUMANO no CLI, nunca de agente.

    `paper_connect` já muta o Zotero real do pesquisador; um parâmetro
    `create` neste caminho deixaria um agente materializar coleções no
    acervo sem ninguém no meio. A fachada MCP fica com a assinatura de
    leitura-resolvida: `pj_path`, `collection`, `library` e `selected` (a coleção
    selecionada no Zotero, que já existe por definição).
    """
    import inspect

    params = set(inspect.signature(mcp_server.paper_connect).parameters)
    assert params == {"pj_path", "collection", "library", "selected"}
    assert "create" not in params


def test_mcp_serve_command_calls_run_stdio(monkeypatch: pytest.MonkeyPatch) -> None:
    called = False

    def _fake_run_stdio() -> None:
        nonlocal called
        called = True

    monkeypatch.setattr(mcp_server, "run_stdio", _fake_run_stdio)

    result = runner.invoke(app, ["mcp", "serve"])

    assert result.exit_code == 0, result.output
    assert called


def test_server_reports_the_prumo_version_not_the_sdk_version() -> None:
    """`serverInfo.version` do handshake tem de identificar o prumo.

    O FastMCP não aceita versão no construtor, então o SDK cai em
    `pkg_version("mcp")` e o agent-host via a versão do SDK — inútil pra
    detectar incompatibilidade de contrato. O `Server` de baixo nível expõe
    `version` como atributo público, que é exatamente o que ele lê.
    """
    options = mcp_server.server._mcp_server.create_initialization_options()

    assert options.server_version == __version__


def _bootstrap_pj(tmp_path: Path, bib_text: str) -> Path:
    pj = tmp_path / "pj_demo"
    refs = pj / "docs" / "references"
    refs.mkdir(parents=True)
    (refs / "_references.bib").write_text(bib_text, encoding="utf-8")
    return pj


def test_paper_sync_creates_meta_and_returns_report(tmp_path: Path) -> None:
    pj = _bootstrap_pj(tmp_path, "@article{smith2024,\n  title = {Fusion},\n  year = 2024\n}\n")

    report = mcp_server.paper_sync(str(pj))

    assert report["created"] == 1
    assert (pj / "docs" / "references" / "papers" / "smith2024" / "_meta.md").is_file()


def test_paper_find_returns_the_same_shape_as_the_cli(tmp_path: Path) -> None:
    pj = _bootstrap_pj(tmp_path, "@article{smith2024,\n  title = {Combinado Fusion}\n}\n")

    result = mcp_server.paper_find(str(pj), "combinado")

    assert result["query"] == "combinado"
    assert [r["citekey"] for r in result["results"]] == ["smith2024"]


def test_paper_tool_translates_domain_error_to_value_error(tmp_path: Path) -> None:
    """Mesmo contrato de erro do servidor: pt-BR acionável, nunca traceback."""
    vazio = tmp_path / "sem_bib"
    vazio.mkdir()

    with pytest.raises(ValueError, match=r"_references\.bib"):
        mcp_server.paper_sync(str(vazio))


def test_server_is_named_prumo_not_prumo_review() -> None:
    """O servidor deixou de ser só do ciclo de revisão quando ganhou o
    domínio `paper` — o nome tem de acompanhar, e ele é o prefixo das tools
    no agent-host (`mcp__prumo__paper_find`)."""
    assert mcp_server.server.name == "prumo"


def test_paper_connect_mcp_selected_usa_a_selecao(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from par.domains.paper import connect, selection

    ref = connect.CollectionRef(
        library="My Library",
        path="Pesquisa",
        bbt_path="/My Library/Pesquisa",
        segments=("My Library", "Pesquisa"),
        key="AAA",
        library_id=1,
    )
    seen: list[object] = []

    def fake(pj: Path, resolve: object, **_k: object) -> connect.ConnectResult:
        seen.append(resolve)
        return connect.ConnectResult(collection=ref, bib_path=pj / "x.bib", exported=True)

    monkeypatch.setattr("par.domains.paper.api.connect_resolved", fake)
    out = mcp_server.paper_connect(str(tmp_path), selected=True)
    assert seen == [selection.resolve_selected]
    assert out["collection"] == "Pesquisa"


def test_paper_connect_mcp_sem_nome_nem_selected_recusa(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="selected"):
        mcp_server.paper_connect(str(tmp_path))
