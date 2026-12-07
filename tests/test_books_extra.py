import pytest
from fastapi.testclient import TestClient

from app import models, services
from app.main import create_app
from app.schemas import BookIn

VALID = {
    "title": "Dune",
    "author": "Frank Herbert",
    "genre": "Sci-Fi",
    "publication_date": "1965-08-01",
}


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "extra.db")))


def test_list_sorted_by_title_case_insensitive(client):
    client.post("/api/books", json={**VALID, "title": "zebra"})
    client.post("/api/books", json={**VALID, "title": "Apple"})
    titles = [b["title"] for b in client.get("/api/books").json()]
    assert titles == ["Apple", "zebra"]


def test_resolve_db_path_prefers_explicit_then_env(monkeypatch):
    monkeypatch.setenv("BOOKS_DB", "/tmp/env.db")
    assert models.resolve_db_path("/tmp/x.db") == "/tmp/x.db"
    assert models.resolve_db_path() == "/tmp/env.db"
    monkeypatch.delenv("BOOKS_DB")
    assert models.resolve_db_path().endswith("books.db")


def test_service_layer_crud_and_not_found(tmp_path):
    models.init_db(str(tmp_path / "svc.db"))
    payload = BookIn(**VALID)
    created = services.add_book(payload)
    assert created.availability == "Available"
    assert services.get_book(created.id).title == "Dune"
    assert services.edit_book(created.id, payload).id == created.id
    services.remove_book(created.id)
    with pytest.raises(services.NotFound):
        services.get_book(created.id)
    with pytest.raises(services.NotFound):
        services.edit_book(created.id, payload)
    with pytest.raises(services.NotFound):
        services.remove_book(created.id)


def test_invalid_id_type_reports_field(client):
    r = client.get("/api/books/abc")
    assert r.status_code == 422
    assert "book_id" in r.json()["detail"]
