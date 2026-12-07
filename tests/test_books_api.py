import pytest
from fastapi.testclient import TestClient

from app.main import create_app

VALID = {
    "title": "Dune",
    "author": "Frank Herbert",
    "genre": "Sci-Fi",
    "publication_date": "1965-08-01",
}


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    return TestClient(app)


def test_us1_ac1_create_book_appears_in_list(client):
    r = client.post("/api/books", json=VALID)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Dune"
    assert body["availability"] == "Available"
    listed = client.get("/api/books").json()
    assert [b["id"] for b in listed] == [body["id"]]


def test_us1_ac2_missing_title_rejected_naming_field(client):
    payload = {k: v for k, v in VALID.items() if k != "title"}
    r = client.post("/api/books", json=payload)
    assert r.status_code == 422
    assert "title" in r.json()["detail"]
    blank = client.post("/api/books", json={**VALID, "title": "   "})
    assert blank.status_code == 422
    assert "title" in blank.json()["detail"]
    bad_date = client.post("/api/books", json={**VALID, "publication_date": "not-a-date"})
    assert bad_date.status_code == 422
    assert "publication_date" in bad_date.json()["detail"]


def test_us1_ac3_edit_genre_shown_in_list_and_detail(client):
    book = client.post("/api/books", json=VALID).json()
    r = client.put(f"/api/books/{book['id']}", json={**VALID, "genre": "Classic"})
    assert r.status_code == 200
    assert client.get(f"/api/books/{book['id']}").json()["genre"] == "Classic"
    assert client.get("/api/books").json()[0]["genre"] == "Classic"


def test_us1_ac4_delete_removes_from_list(client):
    book = client.post("/api/books", json=VALID).json()
    assert client.delete(f"/api/books/{book['id']}").status_code == 204
    assert client.get("/api/books").json() == []


def test_us1_ac5_unknown_id_returns_404(client):
    assert client.get("/api/books/999").status_code == 404
    assert client.put("/api/books/999", json=VALID).status_code == 404
    assert client.delete("/api/books/999").status_code == 404
