"""Subcomandos ``prumo wiki *`` — Typer fachada."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from par.core import pj_layout
from par.core.cli_io import parse_json_list, read_stdin_text
from par.core.cli_op import cli_run
from par.domains.wiki import findings, index, lint

wiki_app = typer.Typer(
    name="wiki",
    help="Conhecimento: lint, index. Skills agênticas (ingest/query) vivem no host.",
    no_args_is_help=True,
)

# `finding` grava em `<escopo>/notes/`: `find_scope_root` aceita a raiz do pj_* com
# escopo único ou o escopo explícito.
_SCOPE_PATH_HELP = (
    "Escopo de escrita (docs/studies/<slug>/), a raiz do pj_* ou caminho dentro dela."
)


@wiki_app.command("lint")
def lint_command(
    path: Annotated[Path, typer.Argument(help="Diretório do pj_*.")] = Path("."),
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Auditoria do wiki (citekeys quebradas, páginas órfãs, frontmatter)."""
    with cli_run(json_mode=json_mode) as console:
        report = lint.lint(path.resolve())
        if report["ok"]:
            console.success(f"OK ({report['summary']['warnings']} warnings).")
        else:
            console.error(f"{report['summary']['errors']} erro(s) crítico(s).")
        console.emit(report)
        if not report["ok"]:
            raise typer.Exit(code=1)


@wiki_app.command("index")
def index_command(
    path: Annotated[Path, typer.Argument(help="Diretório do pj_*.")] = Path("."),
    name: Annotated[str | None, typer.Option("--name")] = None,
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Reindexa o wiki via ``qmd`` (BM25 + vector + rerank)."""
    with cli_run(json_mode=json_mode, catches=(index.QmdNotFoundError,)) as console:
        report = index.reindex(path.resolve(), name=name)
        if report["ok"]:
            console.success(f"Wiki '{report['name']}' indexado.")
        else:
            console.error(f"Falha ao indexar: {report.get('stderr', 'erro desconhecido')}")
        console.emit(report)
        if not report["ok"]:
            raise typer.Exit(code=1)


@wiki_app.command("finding")
def finding_command(
    slug: Annotated[str, typer.Option("--slug", help="Slug do finding.")],
    title: Annotated[str, typer.Option("--title", help="Título.")],
    date: Annotated[str, typer.Option("--date", help="Data ISO YYYY-MM-DD.")],
    tags: Annotated[str, typer.Option("--tags", help="Array JSON de tags.")] = "[]",
    sources: Annotated[str, typer.Option("--sources", help="Array JSON de wikilinks.")] = "[]",
    generator: Annotated[
        str, typer.Option("--generator", help="Modo gerador (skill/modo).")
    ] = "wiki/query",
    path: Annotated[Path, typer.Option("--path", help=_SCOPE_PATH_HELP)] = Path("."),
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Arquiva um finding (corpo markdown via stdin) em <escopo>/notes/, com type: finding."""
    with cli_run(json_mode=json_mode, catches=(ValueError, FileNotFoundError)) as console:
        body = read_stdin_text()
        tags_list = parse_json_list(tags, "--tags")
        sources_list = parse_json_list(sources, "--sources")
        scope = pj_layout.find_scope_root(path.resolve())
        out = findings.archive_as_finding(
            scope=scope,
            slug=slug,
            title=title,
            body=body,
            sources=sources_list,
            date=date,
            tags=tags_list,
            generator=generator,
        )
        console.result(f"Finding arquivado: {out}", {"finding_path": str(out)})
