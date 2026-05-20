"""Command-line interface for SmartNotes."""

import json
import logging
import sys
from pathlib import Path

import click

from smartnotes.store import NoteStore

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s  %(name)s  %(message)s",
)


def _get_store(ctx: click.Context) -> NoteStore:
    """Return the NoteStore from the Click context object."""
    return ctx.obj["store"]


@click.group()
@click.option(
    "--data-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=None,
    help="Directory for note JSON files (default: ./data).",
)
@click.pass_context
def cli(ctx: click.Context, data_dir: Path | None) -> None:
    """SmartNotes — capture, tag, and search your notes from the terminal."""
    ctx.ensure_object(dict)
    ctx.obj["store"] = NoteStore(data_dir=data_dir)


@cli.command("add")
@click.argument("title")
@click.option("--body", "-b", default="", help="Note body text.")
@click.option("--tag", "-t", "tags", multiple=True, help="Tag (repeatable).")
@click.pass_context
def add_note(ctx: click.Context, title: str, body: str, tags: tuple[str, ...]) -> None:
    """Create a new note with TITLE."""
    store = _get_store(ctx)
    note = store.create(title=title, body=body, tags=list(tags))
    click.echo(f"✓ Created note {note.id[:8]}…  {note.title!r}")


@cli.command("list")
@click.option("--tag", "-t", default=None, help="Filter by tag name.")
@click.option("--json", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def list_notes(ctx: click.Context, tag: str | None, as_json: bool) -> None:
    """List all notes (optionally filtered by tag)."""
    store = _get_store(ctx)
    notes = store.find_by_tag(tag) if tag else store.list_all()

    if as_json:
        click.echo(json.dumps([n.to_dict() for n in notes], indent=2))
        return

    if not notes:
        click.echo("No notes found.")
        return

    for note in notes:
        tag_str = ", ".join(t.name for t in note.tags) or "—"
        click.echo(f"  {note.id[:8]}  {note.title:<40}  [{tag_str}]")


@cli.command("show")
@click.argument("note_id")
@click.pass_context
def show_note(ctx: click.Context, note_id: str) -> None:
    """Show the full content of a note by ID (or ID prefix)."""
    store = _get_store(ctx)

    # Allow prefix matching
    note = store.get(note_id)
    if note is None:
        matches = [n for n in store.list_all() if n.id.startswith(note_id)]
        if len(matches) == 1:
            note = matches[0]
        elif len(matches) > 1:
            click.echo(f"Ambiguous prefix {note_id!r} — matches multiple notes.", err=True)
            sys.exit(1)

    if note is None:
        click.echo(f"Note {note_id!r} not found.", err=True)
        sys.exit(1)

    click.echo(f"ID:      {note.id}")
    click.echo(f"Title:   {note.title}")
    click.echo(f"Tags:    {', '.join(t.name for t in note.tags) or '—'}")
    click.echo(f"Created: {note.created_at.strftime('%Y-%m-%d %H:%M UTC')}")
    click.echo()
    click.echo(note.body)


@cli.command("delete")
@click.argument("note_id")
@click.option("--yes", is_flag=True, help="Skip confirmation prompt.")
@click.pass_context
def delete_note(ctx: click.Context, note_id: str, yes: bool) -> None:
    """Delete a note by ID."""
    if not yes:
        click.confirm(f"Delete note {note_id!r}?", abort=True)
    store = _get_store(ctx)
    deleted = store.delete(note_id)
    if deleted:
        click.echo(f"✓ Deleted {note_id}")
    else:
        click.echo(f"Note {note_id!r} not found.", err=True)
        sys.exit(1)


@cli.command("search")
@click.argument("query")
@click.pass_context
def search_notes(ctx: click.Context, query: str) -> None:
    """Full-text search over note titles and bodies."""
    store = _get_store(ctx)
    results = store.search(query)
    if not results:
        click.echo(f"No notes match {query!r}.")
        return
    click.echo(f"{len(results)} result(s) for {query!r}:")
    for note in results:
        click.echo(f"  {note.id[:8]}  {note.title}")


@cli.command("tags")
@click.pass_context
def show_tags(ctx: click.Context) -> None:
    """Show all tags and their usage counts."""
    store = _get_store(ctx)
    freq = store.tag_frequency()
    if not freq:
        click.echo("No tags found.")
        return
    for tag_name, count in freq.items():
        click.echo(f"  {count:>4}  {tag_name}")


@cli.command("serve")
@click.option("--host", default="127.0.0.1", help="Bind host.")
@click.option("--port", default=8000, type=int, help="Bind port.")
@click.option("--reload", is_flag=True, help="Enable auto-reload (development).")
@click.pass_context
def serve(ctx: click.Context, host: str, port: int, reload: bool) -> None:
    """Start the SmartNotes HTTP API server."""
    try:
        import uvicorn  # type: ignore[import]
    except ImportError:
        click.echo("uvicorn is required to run the server. pip install uvicorn", err=True)
        sys.exit(1)

    click.echo(f"Starting SmartNotes API on http://{host}:{port}")
    uvicorn.run(
        "smartnotes.api:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info",
    )


if __name__ == "__main__":
    cli()
