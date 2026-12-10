from tests.conftest import make_bookmark


def test_tags_normalized_and_deduped(client):
    b = make_bookmark(client, tags=[" Python ", "python", "Web-Dev"])
    assert b["tags"] == ["python", "web-dev"]


def test_tag_limits(client):
    too_many = [f"t{i}" for i in range(11)]
    assert client.post("/api/bookmarks", json={"url": "https://a.com", "tags": too_many}).status_code == 422
    assert client.post("/api/bookmarks", json={"url": "https://a.com", "tags": ["x" * 31]}).status_code == 422
    assert client.post("/api/bookmarks", json={"url": "https://a.com", "tags": ["bad!"]}).status_code == 422


def test_tag_counts_and_kept_when_unused(client):
    b = make_bookmark(client, tags=["a", "b"])
    make_bookmark(client, "https://b.com", tags=["a"])
    counts = {t["name"]: t["usage_count"] for t in client.get("/api/tags").json()}
    assert counts == {"a": 2, "b": 1}
    client.delete(f"/api/bookmarks/{b['id']}")
    counts = {t["name"]: t["usage_count"] for t in client.get("/api/tags").json()}
    assert counts == {"a": 1, "b": 0}


def test_filter_by_tag(client):
    a = make_bookmark(client, "https://a.com", tags=["x"])
    make_bookmark(client, "https://b.com", tags=["y"])
    assert [i["id"] for i in client.get("/api/bookmarks?tag=X").json()] == [a["id"]]


def test_search_fields_case_insensitive(client):
    t = make_bookmark(client, "https://one.com", title="Python Guide")
    u = make_bookmark(client, "https://zebra.org")
    d = make_bookmark(client, "https://three.com", description="about kittens")
    g = make_bookmark(client, "https://four.com", tags=["recipes"])
    find = lambda q: [i["id"] for i in client.get("/api/bookmarks", params={"q": q}).json()]
    assert find("python") == [t["id"]]
    assert find("ZEBRA") == [u["id"]]
    assert find("kitten") == [d["id"]]
    assert find("recip") == [g["id"]]
    assert len(find("   ")) == 4


def test_search_literal_wildcards(client):
    a = make_bookmark(client, "https://a.com", title="100% sure")
    make_bookmark(client, "https://b.com", title="1000 sure")
    ids = [i["id"] for i in client.get("/api/bookmarks", params={"q": "100%"}).json()]
    assert ids == [a["id"]]
    assert client.get("/api/bookmarks", params={"q": "_"}).json() == []


def test_filters_combine_with_and(client):
    fid = client.post("/api/folders", json={"name": "F"}).json()["id"]
    hit = make_bookmark(client, "https://hit.com", title="rust book", folder_id=fid,
                        tags=["lang"], is_favorite=True)
    make_bookmark(client, "https://m1.com", title="rust book", tags=["lang"], is_favorite=True)
    make_bookmark(client, "https://m2.com", title="rust book", folder_id=fid, tags=["lang"])
    r = client.get("/api/bookmarks", params={"q": "rust", "folder_id": fid, "tag": "lang", "favorite": "true"})
    assert [i["id"] for i in r.json()] == [hit["id"]]
    assert len(client.get("/api/bookmarks?favorite=true").json()) == 2
