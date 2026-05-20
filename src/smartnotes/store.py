"""JSON-file-backed persistence layer for SmartNotes."""

import json
import logging
import uuid
from pathlib import Path

from smartnotes.models import Note, Tag

logger = logging.getLogger(__name__)

_DEFAULT_DATA_DIR = Path(__file__).parent.parent.parent / "data"


class NoteStore:
    """Manages a collection of notes persisted as individual JSON files.

    Each note is stored as ``<data_dir>/<note_id>.json``.
    """

    def __init__(self, data_dir: Path | None = None) -> None:
        """Initialise the store and ensure the data directory exists."""
        self.data_dir: Path = Path(data_dir) if data_dir else _DEFAULT_DATA_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)
        logger.info("NoteStore initialised at %s", self.data_dir)

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def create(self, title: str, body: str, tags: list[str] | None = None) -> Note:
        """Create and persist a new note, returning the saved Note object."""
        note = Note(
            id=str(uuid.uuid4()),
            title=title,
            body=body,
            tags=[Tag(name=t) for t in (tags or [])],
        )
        self._save(note)
        logger.info("Created note %r (%s)", note.title, note.id)
        return note

    def get(self, note_id: str) -> Note | None:
        """Return the note with the given ID, or None if not found."""
        path = self._path(note_id)
        if not path.exists():
            logger.debug("Note %s not found", note_id)
            return None
        return self._load(path)

    def update(self, note_id: str, title: str | None = None, body: str | None = None) -> Note:
        """Update title and/or body of an existing note.

        Raises ValueError if the note does not exist.
        """
        note = self.get(note_id)
        if note is None:
            raise ValueError(f"Note {note_id!r} does not exist.")
        if title is not None:
            note.title = title
        if body is not None:
            note.body = body
        self._save(note)
        logger.info("Updated note %s", note_id)
        return note

    def delete(self, note_id: str) -> bool:
        """Delete a note by ID. Returns True if deleted, False if not found."""
        path = self._path(note_id)
        if not path.exists():
            return False
        path.unlink()
        logger.info("Deleted note %s", note_id)
        return True

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def list_all(self) -> list[Note]:
        """Return all notes sorted by creation date (newest first)."""
        notes = [self._load(p) for p in sorted(self.data_dir.glob("*.json"))]
        return sorted(notes, key=lambda n: n.created_at, reverse=True)

    def find_by_tag(self, tag_name: str) -> list[Note]:
        """Return all notes bearing the given tag (case-insensitive)."""
        target = tag_name.strip().lower()
        return [n for n in self.list_all() if any(t.name == target for t in n.tags)]

    def search(self, query: str) -> list[Note]:
        """Full-text search over note titles and bodies (case-insensitive)."""
        q = query.lower()
        return [
            n for n in self.list_all()
            if q in n.title.lower() or q in n.body.lower()
        ]

    def tag_frequency(self) -> dict[str, int]:
        """Return a mapping of tag name → count across all notes."""
        freq: dict[str, int] = {}
        for note in self.list_all():
            for tag in note.tags:
                freq[tag.name] = freq.get(tag.name, 0) + 1
        return dict(sorted(freq.items(), key=lambda kv: kv[1], reverse=True))

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _path(self, note_id: str) -> Path:
        """Return the filesystem path for a given note ID."""
        return self.data_dir / f"{note_id}.json"

    def _save(self, note: Note) -> None:
        """Write a note to disk as JSON."""
        path = self._path(note.id)
        try:
            path.write_text(json.dumps(note.to_dict(), indent=2, ensure_ascii=False))
        except OSError as exc:
            raise RuntimeError(f"Failed to save note {note.id}: {path}") from exc

    def _load(self, path: Path) -> Note:
        """Read and deserialise a note from disk."""
        try:
            data = json.loads(path.read_text())
        except OSError as exc:
            raise RuntimeError(f"Cannot read notes file: {path}") from exc
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Malformed JSON in {path}: {exc}") from exc
        return Note.from_dict(data)
