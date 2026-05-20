"""Shared pytest fixtures for SmartNotes test suite."""

import pytest

from smartnotes.models import Note, Tag
from smartnotes.store import NoteStore


@pytest.fixture()
def data_dir(tmp_path):
    """Return a fresh temporary directory for note JSON files."""
    return tmp_path / "notes"


@pytest.fixture()
def store(data_dir) -> NoteStore:
    """Return a NoteStore backed by a temporary directory."""
    return NoteStore(data_dir=data_dir)


@pytest.fixture()
def sample_note(store) -> Note:
    """Create and return a single sample note in the store."""
    return store.create(
        title="Test note",
        body="This is the body of the test note.",
        tags=["testing", "sample"],
    )


@pytest.fixture()
def populated_store(store) -> NoteStore:
    """Return a store pre-populated with several notes."""
    store.create("Meeting notes", "Discussed roadmap.", tags=["meeting", "work"])
    store.create("Shopping list", "Milk, eggs, bread.", tags=["personal"])
    store.create("Project ideas", "Build a CLI tool.", tags=["work", "ideas"])
    store.create("Untagged thought", "Just a passing idea.", tags=[])
    return store
