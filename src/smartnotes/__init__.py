"""SmartNotes — a lightweight CLI tool for capturing and tagging notes."""

from smartnotes.models import Note, Tag
from smartnotes.store import NoteStore

__all__ = ["Note", "Tag", "NoteStore"]
__version__ = "0.1.0"
