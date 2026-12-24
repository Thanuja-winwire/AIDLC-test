from tests.conftest import register


def make_decision(client, auth, title="Pick a laptop"):
    r = client.post("/api/decisions", json={"title": title}, headers=auth)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def add_option(client, auth, did, name):
    r = client.post(f"/api/decisions/{did}/options", json={"name": name}, headers=auth)
    assert r.status_code == 201, r.text
    return r.json()["options"][-1]["id"]


def add_item(client, auth, oid, type_, text, weight):
    r = client.post(f"/api/options/{oid}/items", json={"type": type_, "text": text, "weight": weight}, headers=auth)
    assert r.status_code == 201, r.text
    return r.json()


def test_auth_flow(client):
    assert client.post("/api/auth/register", json={"email": "a@b.co", "password": "short"}).status_code == 422
    register(client, "a@b.co")
    assert client.post("/api/auth/register", json={"email": "A@B.co", "password": "password1"}).status_code == 409
    ok = client.post("/api/auth/login", json={"email": "a@b.co", "password": "password1"})
    assert ok.status_code == 200 and ok.json()["token"]
    bad = client.post("/api/auth/login", json={"email": "a@b.co", "password": "wrongpass"})
    assert bad.status_code == 401
    assert client.get("/api/decisions").status_code == 401


def test_validation(client, auth):
    r = client.post("/api/decisions", json={"title": "   "}, headers=auth)
    assert r.status_code == 422 and "title" in r.json()["fields"]
    did = make_decision(client, auth)
    oid = add_option(client, auth, did, "A")
    r = client.post(f"/api/options/{oid}/items", json={"type": "pro", "text": "x", "weight": 6}, headers=auth)
    assert r.status_code == 422


def test_scoring_ties_and_lifecycle(client, auth):
    did = make_decision(client, auth)
    a = add_option(client, auth, did, "Option A")
    b = add_option(client, auth, did, "Option B")
    c = add_option(client, auth, did, "Option C")
    add_item(client, auth, a, "pro", "fast", 5)
    add_item(client, auth, b, "pro", "cheap", 5)
    d = add_item(client, auth, c, "con", "heavy", 2)
    opts = {o["name"]: o for o in d["options"]}
    assert opts["Option A"]["score"] == 5 and opts["Option A"]["rank"] == 1
    assert opts["Option B"]["rank"] == 1
    assert opts["Option C"]["score"] == -2 and opts["Option C"]["rank"] == 3

    # choose a non-top option: allowed (BR-20)
    r = client.post(f"/api/decisions/{did}/finalize", json={"option_id": c, "rationale": "gut"}, headers=auth)
    assert r.status_code == 200 and r.json()["status"] == "Decided" and r.json()["locked"]

    # locked (BR-12), double finalize rejected (BR-22)
    assert client.post(f"/api/decisions/{did}/options", json={"name": "D"}, headers=auth).status_code == 409
    assert client.post(f"/api/options/{a}/items", json={"type": "pro", "text": "x", "weight": 1}, headers=auth).status_code == 409
    assert client.delete(f"/api/options/{c}", headers=auth).status_code == 409
    assert client.post(f"/api/decisions/{did}/finalize", json={"option_id": a}, headers=auth).status_code == 409

    # title still editable (BR-14)
    r = client.patch(f"/api/decisions/{did}", json={"title": "Renamed"}, headers=auth)
    assert r.status_code == 200 and r.json()["title"] == "Renamed"


def test_finalize_needs_two_options(client, auth):
    did = make_decision(client, auth)
    a = add_option(client, auth, did, "Only")
    r = client.post(f"/api/decisions/{did}/finalize", json={"option_id": a}, headers=auth)
    assert r.status_code == 409


def test_outcome_and_reviewed_status_and_filters(client, auth):
    did = make_decision(client, auth, "Move cities")
    a = add_option(client, auth, did, "Stay")
    add_option(client, auth, did, "Go")
    other = make_decision(client, auth, "Draft thing")

    assert client.put(f"/api/decisions/{did}/outcome", json={"note": "n", "rating": "good"}, headers=auth).status_code == 409
    client.post(f"/api/decisions/{did}/finalize", json={"option_id": a}, headers=auth)
    r = client.put(f"/api/decisions/{did}/outcome", json={"note": "Went well", "rating": "good"}, headers=auth)
    assert r.status_code == 200 and r.json()["status"] == "Reviewed"
    r = client.put(f"/api/decisions/{did}/outcome", json={"note": "Mixed", "rating": "neutral"}, headers=auth)
    assert r.json()["outcome"]["rating"] == "neutral"
    assert client.put(f"/api/decisions/{did}/outcome", json={"note": " ", "rating": "good"}, headers=auth).status_code == 422

    assert [d["id"] for d in client.get("/api/decisions?status=Reviewed", headers=auth).json()] == [did]
    assert [d["id"] for d in client.get("/api/decisions?status=Draft", headers=auth).json()] == [other]
    assert [d["id"] for d in client.get("/api/decisions?q=MOVE", headers=auth).json()] == [did]
    assert client.get("/api/decisions", headers=auth).json()[0]["id"] == other  # newest first


def test_owner_isolation_and_delete(client, auth):
    did = make_decision(client, auth)
    oid = add_option(client, auth, did, "A")
    other = register(client, "eve@example.com")
    assert client.get(f"/api/decisions/{did}", headers=other).status_code == 404
    assert client.delete(f"/api/options/{oid}", headers=other).status_code == 404
    assert client.get("/api/decisions", headers=other).json() == []
    assert client.delete(f"/api/decisions/{did}", headers=auth).status_code == 204
    assert client.get(f"/api/decisions/{did}", headers=auth).status_code == 404
