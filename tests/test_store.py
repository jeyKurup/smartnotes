"""Tests for smartnotes.store."""

import json

import pytest

from smartnotes.models import Note
from smartnotes.store import NoteStore


class TestNoteStoreCreate:
    def test_create_returns_note_with_id(self, store):
        note = store.create("My note", "Body text")
        assert note.id
        assert note.title == "My note"

    def test_create_persists_json_file(self, store, data_dir):
        note = store.create("Persisted", "body")
        assert (data_dir / f"{note.id}.json").exists()

    def test_create_stores_tags(self, store):
        note = store.create("Tagged", "body", tags=["python", "testing"])
        assert {t.name for t in note.tags} == {"python", "testing"}

    def test_create_no_tags_defaults_to_empty_list(self, store):
        note = store.create("No tags", "body")
        assert note.tags == []


class TestNoteStoreGet:
    def test_get_existing_note(self, store, sample_note):
        fetched = store.get(sample_note.id)
        assert fetched is not None
        assert fetched.id == sample_note.id
        assert fetched.title == sample_note.title

    def test_get_nonexistent_note_returns_none(self, store):
        assert store.get("does-not-exist") is None


class TestNoteStoreUpdate:
    def test_update_title(self, store, sample_note):
        updated = store.update(sample_note.id, title="New title")
        assert updated.title == "New title"

    def test_update_body(self, store, sample_note):
        updated = store.update(sample_note.id, body="New body")
        assert updated.body == "New body"

    def test_update_persists_change(self, store, sample_note):
        store.update(sample_note.id, title="Saved title")
        reloaded = store.get(sample_note.id)
        assert reloaded.title == "Saved title"

    def test_update_nonexistent_note_raises_value_error(self, store):
        with pytest.raises(ValueError, match="does not exist"):
            store.update("ghost-id", title="x")


class TestNoteStoreDelete:
    def test_delete_existing_note_returns_true(self, store, sample_note):
        assert store.delete(sample_note.id) is True
        assert store.get(sample_note.id) is None

    def test_delete_nonexistent_note_returns_false(self, store):
        assert store.delete("ghost") is False


class TestNoteStoreQuery:
    def test_list_all_returns_all_notes(self, populated_store):
        notes = populated_store.list_all()
        assert len(notes) == 4

    def test_list_all_sorted_newest_first(self, populated_store):
        notes = populated_store.list_all()
        for a, b in zip(notes, notes[1:]):
            assert a.created_at >= b.created_at

    def test_find_by_tag_returns_matching(self, populated_store):
        work_notes = populated_store.find_by_tag("work")
        assert len(work_notes) == 2

    def test_find_by_tag_case_insensitive(self, populated_store):
        assert len(populated_store.find_by_tag("WORK")) == 2

    def test_find_by_tag_no_match_returns_empty(self, populated_store):
        assert populated_store.find_by_tag("nonexistent") == []

    def test_search_matches_title(self, populated_store):
        results = populated_store.search("meeting")
        assert any(n.title == "Meeting notes" for n in results)

    def test_search_matches_body(self, populated_store):
        results = populated_store.search("roadmap")
        assert len(results) == 1

    def test_search_case_insensitive(self, populated_store):
        assert len(populated_store.search("MILK")) == 1

    def test_search_no_match_returns_empty(self, populated_store):
        assert populated_store.search("xyzzy") == []

    def test_tag_frequency_counts_tags(self, populated_store):
        freq = populated_store.tag_frequency()
        assert freq["work"] == 2
        assert freq["meeting"] == 1

    def test_tag_frequency_sorted_descending(self, populated_store):
        freq = populated_store.tag_frequency()
        counts = list(freq.values())
        assert counts == sorted(counts, reverse=True)


class TestNoteStoreErrorHandling:
    def test_load_malformed_json_raises_runtime_error(self, data_dir, store):
        bad = data_dir / "bad.json"
        bad.write_text("not json at all")
        with pytest.raises(RuntimeError, match="Malformed JSON"):
            store._load(bad)
