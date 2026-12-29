"""Subcomandos ``prumo write *``."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Annotated, cast

import typer

from par import PrumoError
from par.core import feedback, pj_layout
from par.core.cli_io import parse_json_list, read_stdin_text
from par.core.cli_op import cli_run
from par.domains.write import compose, export, returned
from par.domains.write.schemas.v1 import WriteKind, WriteMode

write_app = typer.Typer(
    name="write",
    help="Escrita: rascunho, docx, volta do Word e declaração de IA.",
    no_args_is_help=True,
)

_WRITE_KINDS = ("paper", "projeto-cep", "statistics", "scientific")
_WRITE_MODES = ("drafts", "into", "out")

DOCX_NOTE = (
    "O docx serve para o coautor e para a submissão: citações e bibliografia já saem "
    "formatadas, e o Zotero no Word funciona (Refresh, trocar estilo, editar citação). "
    "Quando ele voltar: `prumo write returned <docx> --page <página.md>`."
)


@write_app.command("export")
def export_command(
    page: Annotated[Path, typer.Argument(help="Página .md a exportar.")],
    to: Annotated[str, typer.Option("--to", help="docx | html")] = "docx",
    style: Annotated[str, typer.Option("--style", help="Estilo CSL (default: apa).")] = "apa",
    bib: Annotated[Path | None, typer.Option("--bib")] = None,
    out_dir: Annotated[Path | None, typer.Option("--out-dir")] = None,
    reference_doc: Annotated[
        Path | None,
        typer.Option(
            "--reference-doc",
            help="Template .docx (estilos/cabeçalho/rodapé) — somente formato docx.",
        ),
    ] = None,
    force: Annotated[
        bool,
        typer.Option("--force", help="Sobrescreve a saída se já existir."),
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Exporta uma página Markdown via Pandoc + CSL → DOCX ou HTML."""
    with cli_run(json_mode=json_mode, catches=(FileNotFoundError, ValueError)) as console:
        page_resolved = page.resolve()

        avisos: list[str] = []
        result = export.export(
            page=page_resolved,
            style=style,
            to=to,
            out_dir=out_dir.resolve() if out_dir else None,
            bib=bib.resolve() if bib else None,
            reference_doc=reference_doc.resolve() if reference_doc else None,
            force=force,
            on_warning=avisos.append,
        )
        console.success(f"exportado: {result}")
        for aviso in avisos:
            console.warn(aviso)
        if to == "docx":
            console.info(DOCX_NOTE)
        payload: dict[str, object] = {
            "page": str(page_resolved),
            "output": str(result),
            "format": to,
        }
        if json_mode:
            # Só no JSON: em modo texto o `console.warn` acima já mostrou cada aviso.
            payload["warnings"] = avisos
        console.emit(payload)


@write_app.command("zettlr-profile")
def zettlr_profile_command(
    path: Annotated[Path, typer.Option("--path", help="Raiz do pj_*.")] = Path("."),
    style: Annotated[str, typer.Option("--style", help="Estilo CSL (default: apa).")] = "apa",
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """(Re)gera o perfil de export docx do Zettlr (defaults file) do projeto."""
    with cli_run(json_mode=json_mode, catches=(OSError,)) as console:
        from par.domains.write.zettlr import generate_profile

        out = generate_profile(path.resolve(), style=style)
        console.success(
            f"Perfil Zettlr gerado: {out} (o filtro fica em docs/templates/zotero_live_docx.lua). "
            "Importe uma vez no Zettlr (Assets Manager → defaults files). Depois de atualizar o "
            "PAR, se o `prumo doctor` avisar do perfil, rode `prumo write zettlr-profile` de "
            "novo — o caminho não muda, então não precisa reimportar."
        )
        console.emit({"profile": str(out)})


@write_app.command("returned")
def returned_command(
    docx: Annotated[Path, typer.Argument(help="O .docx que o coautor devolveu.")],
    page: Annotated[Path, typer.Option("--page", help="A página .md que gerou o docx.")],
    check: Annotated[
        bool,
        typer.Option(
            "--check",
            help="Depois de aplicar: lista o que ainda separa a página do docx com tudo aceito.",
        ),
    ] = False,
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """O que o coautor mudou no Word, em Markdown marcado; com ``--check``, o que falta aplicar."""
    with cli_run(json_mode=json_mode, catches=(FileNotFoundError, ValueError)) as console:
        docx, page = docx.resolve(), page.resolve()
        for f in (docx, page):
            if not f.is_file():
                raise FileNotFoundError(f"{f} não existe.")
        if check:
            pending = returned.pending(docx, page)
            if json_mode:
                console.emit({"pending": pending})
            elif pending:
                console.info(f"{len(pending)} diferença(s), [-página-] {{+docx+}}:")
                for item in pending:
                    console.info(f"- {item}")
            else:
                console.success("A página tem tudo o que mudou no docx, e nada além disso.")
            return
        result = returned.read(docx, page)
        out = export.detect_project_root(page) / "build" / "exports" / f"{docx.stem}.marcado.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(result.text, encoding="utf-8")
        if json_mode:
            console.emit(
                {
                    "marked": str(out),
                    "insertions": result.insertions,
                    "deletions": result.deletions,
                    "comments": result.comments,
                    "untracked": list(result.untracked),
                }
            )
            return
        console.success(f"texto marcado: {out}")
        console.info(
            f"{result.insertions} inserção(ões), {result.deletions} exclusão(ões), "
            f"{result.comments} comentário(s)."
        )
        if result.untracked:
            console.warn(f"{len(result.untracked)} mudança(s) SEM controle de alterações:")
            for item in result.untracked:
                console.info(f"- {item}")


@write_app.command("import")
def import_command(
    docx: Annotated[Path, typer.Argument(help="Manuscrito que só existe em Word (.docx).")],
    to: Annotated[Path, typer.Option("--to", help="Página .md a criar, em writing/ do escopo.")],
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Cria a página Markdown de um manuscrito em Word. Não altera o docx nem sobrescreve."""
    with cli_run(json_mode=json_mode, catches=(FileNotFoundError, ValueError)) as console:
        docx, to = docx.resolve(), to.resolve()
        if not docx.is_file():
            raise FileNotFoundError(f"{docx} não existe.")
        if to.suffix != ".md":
            raise PrumoError(f"--to precisa terminar em .md, e veio {to.name}.")
        pj_layout.find_pj_root(to.parent)
        result = returned.import_docx(docx, to)
        if json_mode:
            console.emit({**asdict(result), "page": str(result.page)})
            return
        console.success(f"página criada: {result.page}")
        console.info(f"{result.citations} referência(s) já ligada(s) ao .bib.")
        if result.unmatched:
            console.warn("Citadas no Word e fora do .bib: " + "; ".join(result.unmatched))
        if result.tracked or result.comments:
            console.warn(
                f"{result.tracked} marca(s) de revisão entraram como aceitas e "
                f"{result.comments} comentário(s) ficaram só no docx."
            )


@write_app.command("open-points")
def open_points_command(
    path: Annotated[Path, typer.Argument(help="Raiz do pj_* ou caminho dentro dela.")] = Path("."),
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Lista os pontos em aberto de ``submissions/`` e ``feedback/`` do projeto."""
    with cli_run(json_mode=json_mode) as console:
        items = feedback.open_items(pj_layout.find_pj_root(path.resolve()))
        total = sum(len(i.points) for i in items)
        if json_mode:
            console.emit({"open": total, "items": [asdict(i) for i in items]})
            return
        if not items:
            console.success("Nenhum ponto em aberto.")
            return
        console.info(f"{total} ponto(s) em aberto em {len(items)} arquivo(s).")
        for item in items:
            console.info(f"\n{item.path} ({item.origin})")
            for p in item.points:
                console.info(f"  {p.id or '?'}  {p.comment}")
            if not item.points:
                console.info("  sem ponto em aberto na tabela: responda ou marque status: closed")


@write_app.command("disclosure")
def disclosure_command(
    path: Annotated[Path, typer.Argument(help="Raiz do pj_* a escanear.")] = Path("."),
    lang: Annotated[str, typer.Option("--lang", help="Idioma da declaração: en | pt.")] = "en",
    venue: Annotated[
        str | None,
        typer.Option("--venue", help="Perfil do periódico (icmje, jama, bmj); omitido = genérico."),
    ] = None,
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Gera a declaração de uso de IA a partir da proveniência dos artefatos."""
    with cli_run(json_mode=json_mode) as console:
        from par.domains.write.disclosure import generate_disclosure

        disc = generate_disclosure(root=path.resolve(), venue=venue)
        if json_mode:
            console.emit(disc.model_dump())
        else:
            console.emit(disc.statement_pt if lang == "pt" else disc.statement_en)


@write_app.command("prep")
def prep_command(
    kind: Annotated[
        str, typer.Option("--kind", help="paper|projeto-cep|statistics|scientific.")
    ] = "paper",
    path: Annotated[
        Path,
        typer.Option(
            "--path", help="Escopo de escrita (docs/studies/<slug>/) ou caminho dentro dele."
        ),
    ] = Path("."),
    lang: Annotated[
        str | None, typer.Option("--lang", help="pt-BR|en-US. Omitido resolve pela cascata.")
    ] = None,
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Lê inputs do projeto + resolve template e idioma (contexto pra escrita) num só passo."""
    with cli_run(json_mode=json_mode, catches=(FileNotFoundError,)) as console:
        if kind not in _WRITE_KINDS:
            raise PrumoError(f"--kind deve ser um de {list(_WRITE_KINDS)}.")
        scope = pj_layout.find_scope_root(path.resolve())
        result = compose.prep(scope, kind=cast(WriteKind, kind), lang=lang)
        guides = f", {len(result.guides)} guia(s) pessoal(is)" if result.guides else ""
        console.success(
            f"Contexto pronto (template {result.template_path.name}, "
            f"idioma {result.language}{guides})."
        )
        console.emit(
            {
                "inputs": result.inputs.model_dump(mode="json"),
                "template_path": str(result.template_path),
                "template_source": result.template_source,
                "guides": [str(g) for g in result.guides],
                "study_card": str(result.study_card) if result.study_card else None,
                "knowledge": [{"path": str(e.path), "title": e.title} for e in result.knowledge],
                "language": result.language,
                "language_source": result.language_source,
            }
        )


@write_app.command("draft")
def draft_command(
    kind: Annotated[str, typer.Option("--kind", help="paper|projeto-cep|statistics|scientific.")],
    date: Annotated[str, typer.Option("--date", help="Data ISO YYYY-MM-DD.")],
    slug: Annotated[str, typer.Option("--slug", help="Slug do output.")],
    mode: Annotated[str, typer.Option("--mode", help="drafts|into|out.")] = "drafts",
    section: Annotated[
        str, typer.Option("--section", help="Nome da seção alvo (obrigatório no modo into).")
    ] = "",
    sections: Annotated[
        str, typer.Option("--sections", help="Array JSON de seções preenchidas.")
    ] = "[]",
    into: Annotated[str, typer.Option("--into", help="Caminho destino (modo into).")] = "",
    out: Annotated[str, typer.Option("--out", help="Caminho destino (modo out).")] = "",
    force: Annotated[bool, typer.Option("--force", help="Sobrescreve no modo out.")] = False,
    path: Annotated[
        Path,
        typer.Option(
            "--path", help="Escopo de escrita (docs/studies/<slug>/) ou caminho dentro dele."
        ),
    ] = Path("."),
    json_mode: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Grava o draft (markdown via stdin) conforme o modo; reporta o WriteOutput."""
    with cli_run(
        json_mode=json_mode, catches=(ValueError, FileNotFoundError, FileExistsError)
    ) as console:
        if kind not in _WRITE_KINDS:
            raise PrumoError(f"--kind deve ser um de {list(_WRITE_KINDS)}.")
        if mode not in _WRITE_MODES:
            raise PrumoError(f"--mode deve ser um de {list(_WRITE_MODES)}.")
        scope = pj_layout.find_scope_root(path.resolve())
        content = read_stdin_text()
        sections_list = parse_json_list(sections, "--sections")
        result = compose.write_output(
            content=content,
            scope=scope,
            kind=cast(WriteKind, kind),
            mode=cast(WriteMode, mode),
            section=section or None,
            date=date,
            slug=slug,
            into=Path(into) if into else None,
            out=Path(out) if out else None,
            force=force,
            sections_filled=sections_list,
        )
        console.success(
            f"Draft gravado em {result.output_path} ({result.words_generated} palavras)."
        )
        console.emit(result.model_dump(mode="json"))
