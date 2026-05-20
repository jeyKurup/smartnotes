"""Tests for smartnotes.models."""

import pytest

from smartnotes.models import Note, Tag
from datetime import datetime, timezone


class TestTag:
    def test_tag_normalises_case(self):
        tag = Tag(name="  PYTHON  ")
        assert tag.name == "python"

    def test_tag_empty_name_raises_value_error(self):
        with pytest.raises(ValueError, match="empty"):
            Tag(name="   ")

    def test_tag_name_too_long_raises_value_error(self):
        with pytest.raises(ValueError, match="too long"):
            Tag(name="a" * 51)

    def test_tag_equality(self):
        assert Tag(name="python") == Tag(name="PYTHON")

    def test_tag_hashable(self):
        tags = {Tag(name="python"), Tag(name="Python")}
        assert len(tags) == 1

    def test_tag_to_dict_returns_name_string(self):
        assert Tag(name="python").to_dict() == "python"


class TestNote:
    def test_note_creation_sets_defaults(self):
        note = Note(id="abc", title="Hello", body="World")
        assert note.tags == []
        assert isinstance(note.created_at, datetime)
        assert note.created_at.tzinfo is not None

    def test_note_empty_title_raises_value_error(self):
        with pytest.raises(ValueError, match="title"):
            Note(id="abc", title="  ", body="body")

    def test_note_title_too_long_raises_value_error(self):
        with pytest.raises(ValueError, match="too long"):
            Note(id="abc", title="x" * 201, body="body")

    def test_duplicate_tags_are_deduplicated(self):
        note = Note(id="abc", title="T", body="B",
                    tags=[Tag("python"), Tag("python"), Tag("testing")])
        assert len(note.tags) == 2
        assert {t.name for t in note.tags} == {"python", "testing"}

    def test_add_tag_appends_new_tag(self):
        note = Note(id="abc", title="T", body="B")
        note.add_tag(Tag("python"))
        assert len(note.tags) == 1

    def test_add_tag_does_not_duplicate(self):
        note = Note(id="abc", title="T", body="B", tags=[Tag("python")])
        note.add_tag(Tag("Python"))
        assert len(note.tags) == 1

    def test_remove_tag_removes_existing(self):
        note = Note(id="abc", title="T", body="B", tags=[Tag("python")])
        note.remove_tag(Tag("python"))
        assert note.tags == []

    def test_remove_tag_silently_ignores_absent(self):
        note = Note(id="abc", title="T", body="B")
        note.remove_tag(Tag("absent"))  # should not raise

    def test_to_dict_roundtrip(self):
        note = Note(id="abc-123", title="Round trip", body="body text",
                    tags=[Tag("a"), Tag("b")])
        restored = Note.from_dict(note.to_dict())
        assert restored.id == note.id
        assert restored.title == note.title
        assert [t.name for t in restored.tags] == ["a", "b"]
