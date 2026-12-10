import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOKMARKS_DB", str(tmp_path / "test.db"))
    from app.main import app

    with TestClient(app) as c:
        yield c


def make_bookmark(client, url="https://example.com", **kw):
    r = client.post("/api/bookmarks", json={"url": url, **kw})
    assert r.status_code == 201, r.text
    return r.json()
