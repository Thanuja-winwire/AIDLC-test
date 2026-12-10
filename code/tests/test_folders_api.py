from tests.conftest import make_bookmark


def test_folder_crud_and_counts(client):
    r = client.post("/api/folders", json={"name": "  Work "})
    assert r.status_code == 201 and r.json()["name"] == "Work"
    fid = r.json()["id"]
    make_bookmark(client, folder_id=fid)
    folders = client.get("/api/folders").json()
    assert folders[0]["bookmark_count"] == 1
    r = client.put(f"/api/folders/{fid}", json={"name": "Office"})
    assert r.json()["name"] == "Office"


def test_folder_validation_and_uniqueness(client):
    assert client.post("/api/folders", json={"name": "  "}).status_code == 422
    assert client.post("/api/folders", json={"name": "x" * 51}).status_code == 422
    client.post("/api/folders", json={"name": "Work"})
    assert client.post("/api/folders", json={"name": "work"}).status_code == 409


def test_rename_conflict_and_missing(client):
    client.post("/api/folders", json={"name": "A"})
    b = client.post("/api/folders", json={"name": "B"}).json()
    assert client.put(f"/api/folders/{b['id']}", json={"name": "a"}).status_code == 409
    assert client.put("/api/folders/999", json={"name": "Z"}).status_code == 404


def test_delete_folder_unfiles_bookmarks(client):
    fid = client.post("/api/folders", json={"name": "Temp"}).json()["id"]
    b = make_bookmark(client, folder_id=fid)
    assert client.delete(f"/api/folders/{fid}").status_code == 204
    again = client.get(f"/api/bookmarks/{b['id']}").json()
    assert again["folder_id"] is None
    assert client.delete(f"/api/folders/{fid}").status_code == 404


def test_filter_by_folder_and_unfiled(client):
    fid = client.post("/api/folders", json={"name": "F"}).json()["id"]
    filed = make_bookmark(client, "https://f.com", folder_id=fid)
    loose = make_bookmark(client, "https://l.com")
    assert [x["id"] for x in client.get(f"/api/bookmarks?folder_id={fid}").json()] == [filed["id"]]
    assert [x["id"] for x in client.get("/api/bookmarks?unfiled=true").json()] == [loose["id"]]
