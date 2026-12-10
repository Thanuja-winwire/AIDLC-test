from tests.conftest import make_bookmark


def test_create_defaults_title_and_flags(client):
    b = make_bookmark(client, "https://example.com/a")
    assert b["title"] == "https://example.com/a"
    assert b["is_favorite"] is False
    assert b["duplicate"] is False
    assert b["tags"] == []


def test_url_validation(client):
    for bad in ["", "   ", "ftp://x.com", "javascript:alert(1)", "https://", "notaurl"]:
        r = client.post("/api/bookmarks", json={"url": bad})
        assert r.status_code == 422, bad
        assert r.json()["field"] == "url"


def test_duplicate_warning_but_allowed(client):
    make_bookmark(client, "https://dup.com")
    second = make_bookmark(client, "https://dup.com")
    assert second["duplicate"] is True
    assert len(client.get("/api/bookmarks").json()) == 2


def test_list_newest_first(client):
    a = make_bookmark(client, "https://a.com")
    b = make_bookmark(client, "https://b.com")
    ids = [x["id"] for x in client.get("/api/bookmarks").json()]
    assert ids == [b["id"], a["id"]]


def test_get_update_delete(client):
    b = make_bookmark(client, "https://a.com", title="A")
    r = client.put(f"/api/bookmarks/{b['id']}", json={"url": "https://a2.com", "title": "A2",
                                                        "description": "d", "tags": ["x"]})
    assert r.status_code == 200
    assert r.json()["title"] == "A2" and r.json()["tags"] == ["x"]
    assert client.get(f"/api/bookmarks/{b['id']}").json()["url"] == "https://a2.com"
    assert client.delete(f"/api/bookmarks/{b['id']}").status_code == 204
    assert client.get(f"/api/bookmarks/{b['id']}").status_code == 404
    assert client.delete(f"/api/bookmarks/{b['id']}").status_code == 404


def test_toggle_favorite(client):
    b = make_bookmark(client)
    r = client.put(f"/api/bookmarks/{b['id']}/favorite", json={"favorite": True})
    assert r.status_code == 200 and r.json()["is_favorite"] is True
    r = client.put(f"/api/bookmarks/{b['id']}/favorite", json={"favorite": False})
    assert r.json()["is_favorite"] is False
    assert client.put("/api/bookmarks/999/favorite", json={"favorite": True}).status_code == 404


def test_missing_folder_rejected(client):
    r = client.post("/api/bookmarks", json={"url": "https://a.com", "folder_id": 999})
    assert r.status_code == 422 and r.json()["field"] == "folder_id"
