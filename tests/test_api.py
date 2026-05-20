"""Tests for the SmartNotes FastAPI routes."""

import pytest
from fastapi.testclient import TestClient

from smartnotes.api import create_app


@pytest.fixture()
def client(tmp_path):
    """Return a TestClient backed by a temporary data directory."""
    app = create_app(data_dir=tmp_path / "notes")
    return TestClient(app)


class TestHealth:
    def test_health_returns_ok(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    def test_health_reflects_note_count(self, client):
        client.post("/api/v1/notes", json={"title": "A", "body": "b"})
        resp = client.get("/health")
        assert resp.json()["note_count"] == 1


class TestCreateNote:
    def test_create_note_returns_201(self, client):
        resp = client.post("/api/v1/notes", json={"title": "Hello", "body": "World"})
        assert resp.status_code == 201

    def test_create_note_response_shape(self, client):
        resp = client.post(
            "/api/v1/notes",
            json={"title": "Shaped", "body": "body", "tags": ["python"]},
        )
        data = resp.json()
        assert "id" in data
        assert data["title"] == "Shaped"
        assert data["tags"][0]["name"] == "python"

    def test_create_note_empty_title_returns_422(self, client):
        resp = client.post("/api/v1/notes", json={"title": "", "body": "b"})
        assert resp.status_code == 422


class TestGetNote:
    def test_get_existing_note(self, client):
        created = client.post("/api/v1/notes", json={"title": "Get me", "body": "b"}).json()
        resp = client.get(f"/api/v1/notes/{created['id']}")
        assert resp.status_code == 200
        assert resp.json()["title"] == "Get me"

    def test_get_nonexistent_note_returns_404(self, client):
        resp = client.get("/api/v1/notes/ghost-id")
        assert resp.status_code == 404


class TestUpdateNote:
    def test_update_title(self, client):
        created = client.post("/api/v1/notes", json={"title": "Old", "body": "b"}).json()
        resp = client.patch(f"/api/v1/notes/{created['id']}", json={"title": "New"})
        assert resp.status_code == 200
        assert resp.json()["title"] == "New"

    def test_update_nonexistent_note_returns_404(self, client):
        resp = client.patch("/api/v1/notes/ghost", json={"title": "x"})
        assert resp.status_code == 404


class TestDeleteNote:
    def test_delete_existing_note_returns_204(self, client):
        created = client.post("/api/v1/notes", json={"title": "Del", "body": "b"}).json()
        resp = client.delete(f"/api/v1/notes/{created['id']}")
        assert resp.status_code == 204

    def test_delete_nonexistent_note_returns_404(self, client):
        resp = client.delete("/api/v1/notes/ghost")
        assert resp.status_code == 404


class TestSearch:
    def test_search_returns_matching_notes(self, client):
        client.post("/api/v1/notes", json={"title": "Python tips", "body": "Use dataclasses"})
        resp = client.get("/api/v1/notes/search/python")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_search_no_results(self, client):
        resp = client.get("/api/v1/notes/search/xyzzy")
        assert resp.json() == []


class TestTags:
    def test_tag_frequency(self, client):
        client.post("/api/v1/notes", json={"title": "A", "body": "b", "tags": ["work"]})
        client.post("/api/v1/notes", json={"title": "B", "body": "b", "tags": ["work", "ideas"]})
        resp = client.get("/api/v1/tags")
        assert resp.status_code == 200
        assert resp.json()["frequencies"]["work"] == 2

    def test_notes_by_tag(self, client):
        client.post("/api/v1/notes", json={"title": "T", "body": "b", "tags": ["filtered"]})
        resp = client.get("/api/v1/tags/filtered/notes")
        assert len(resp.json()) == 1
