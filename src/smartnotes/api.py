"""FastAPI application for the SmartNotes HTTP API."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from smartnotes.store import NoteStore

logger = logging.getLogger(__name__)


# ── Pydantic schemas ────────────────────────────────────────────────────────

class NoteCreate(BaseModel):
    """Request body for creating a note."""

    title: str = Field(..., min_length=1, max_length=200, description="Note title")
    body: str = Field(..., description="Note body (Markdown supported)")
    tags: list[str] = Field(default_factory=list, description="Tag names")


class NoteUpdate(BaseModel):
    """Request body for updating a note."""

    title: str | None = Field(None, max_length=200)
    body: str | None = None


class TagOut(BaseModel):
    """Tag as returned by the API."""

    name: str


class NoteOut(BaseModel):
    """Note as returned by the API."""

    id: str
    title: str
    body: str
    tags: list[TagOut]
    created_at: str
    updated_at: str


class TagFrequency(BaseModel):
    """Tag frequency report."""

    frequencies: dict[str, int]


class HealthOut(BaseModel):
    """Health check response."""

    status: str
    note_count: int


# ── Dependency ───────────────────────────────────────────────────────────────

_store: NoteStore | None = None


def get_store() -> NoteStore:
    """FastAPI dependency that returns the shared NoteStore."""
    if _store is None:
        raise RuntimeError("NoteStore not initialised")
    return _store


StoreDep = Annotated[NoteStore, Depends(get_store)]


# ── App factory ──────────────────────────────────────────────────────────────

def create_app(data_dir: Path | None = None) -> FastAPI:
    """Create and return the FastAPI application."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):  # noqa: ANN001
        global _store
        _store = NoteStore(data_dir=data_dir)
        logger.info("SmartNotes API started")
        yield
        logger.info("SmartNotes API shutting down")

    app = FastAPI(
        title="SmartNotes API",
        version="0.1.0",
        description="A lightweight note-taking API backed by JSON files.",
        lifespan=lifespan,
    )

    # ── Routes ────────────────────────────────────────────────────────────

    @app.get("/health", response_model=HealthOut, tags=["meta"],
             summary="Health check")
    async def health(store: StoreDep) -> HealthOut:
        """Return service status and note count."""
        return HealthOut(status="ok", note_count=len(store.list_all()))

    @app.get("/api/v1/notes", response_model=list[NoteOut], tags=["notes"],
             summary="List all notes")
    async def list_notes(store: StoreDep) -> list[NoteOut]:
        """Return all notes, newest first."""
        return [_note_out(n) for n in store.list_all()]

    @app.post("/api/v1/notes", response_model=NoteOut, status_code=201,
              tags=["notes"], summary="Create a note")
    async def create_note(payload: NoteCreate, store: StoreDep) -> NoteOut:
        """Create and persist a new note."""
        note = store.create(title=payload.title, body=payload.body, tags=payload.tags)
        return _note_out(note)

    @app.get("/api/v1/notes/{note_id}", response_model=NoteOut, tags=["notes"],
             summary="Get a note by ID")
    async def get_note(note_id: str, store: StoreDep) -> NoteOut:
        """Fetch a single note by its UUID."""
        note = store.get(note_id)
        if note is None:
            raise HTTPException(status_code=404, detail=f"Note {note_id!r} not found")
        return _note_out(note)

    @app.patch("/api/v1/notes/{note_id}", response_model=NoteOut, tags=["notes"],
               summary="Update a note")
    async def update_note(note_id: str, payload: NoteUpdate, store: StoreDep) -> NoteOut:
        """Update the title and/or body of a note."""
        try:
            note = store.update(note_id, title=payload.title, body=payload.body)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return _note_out(note)

    @app.delete("/api/v1/notes/{note_id}", status_code=204, tags=["notes"],
                summary="Delete a note")
    async def delete_note(note_id: str, store: StoreDep) -> None:
        """Delete a note by ID."""
        deleted = store.delete(note_id)
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Note {note_id!r} not found")

    @app.get("/api/v1/notes/search/{query}", response_model=list[NoteOut],
             tags=["notes"], summary="Full-text search")
    async def search_notes(query: str, store: StoreDep) -> list[NoteOut]:
        """Search notes by title and body content."""
        return [_note_out(n) for n in store.search(query)]

    @app.get("/api/v1/tags", response_model=TagFrequency, tags=["tags"],
             summary="Tag frequency report")
    async def tag_frequency(store: StoreDep) -> TagFrequency:
        """Return tag names and their usage counts across all notes."""
        return TagFrequency(frequencies=store.tag_frequency())

    @app.get("/api/v1/tags/{tag_name}/notes", response_model=list[NoteOut],
             tags=["tags"], summary="Notes by tag")
    async def notes_by_tag(tag_name: str, store: StoreDep) -> list[NoteOut]:
        """Return all notes bearing the given tag."""
        return [_note_out(n) for n in store.find_by_tag(tag_name)]

    return app


# ── Helpers ──────────────────────────────────────────────────────────────────

def _note_out(note) -> NoteOut:  # noqa: ANN001
    """Convert a domain Note to the API response model."""
    d = note.to_dict()
    return NoteOut(
        id=d["id"],
        title=d["title"],
        body=d["body"],
        tags=[TagOut(name=t) for t in d["tags"]],
        created_at=d["created_at"],
        updated_at=d["updated_at"],
    )


# ── Entrypoint ───────────────────────────────────────────────────────────────

app = create_app()
