from tests.conftest import register


def mk(client, auth, title="Pick a laptop"):
    r = client.post("/api/decisions", json={"title": title, "description": "d"}, headers=auth)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def opt(client, auth, did, name):
    r = client.post(f"/api/decisions/{did}/options", json={"name": name, "notes": ""}, headers=auth)
    assert r.status_code in (200, 201), r.text
    return r.json()


def versions(client, auth, did):
    r = client.get(f"/api/decisions/{did}/versions", headers=auth)
    assert r.status_code == 200, r.text
    return r.json()


def test_create_makes_version_one(client, auth):
    did = mk(client, auth)
    vs = versions(client, auth, did)
    assert [v["version_number"] for v in vs] == [1]
    assert vs[0]["author_email"] == "dana@example.com"
    assert vs[0]["is_current"] is True


def test_title_edit_and_unchanged_save(client, auth):
    did = mk(client, auth)
    client.patch(f"/api/decisions/{did}", json={"title": "Pick a laptop"}, headers=auth)
    assert len(versions(client, auth, did)) == 1
    client.patch(f"/api/decisions/{did}", json={"title": "New title"}, headers=auth)
    vs = versions(client, auth, did)
    assert [v["version_number"] for v in vs] == [2, 1]
    assert "Title changed" in vs[0]["change_summary"]


def test_procon_edits_do_not_version(client, auth):
    did = mk(client, auth)
    d = opt(client, auth, did, "A")
    oid = d["options"][0]["id"]
    n = len(versions(client, auth, did))
    r = client.post(f"/api/options/{oid}/items", json={"type": "pro", "text": "fast", "weight": 3}, headers=auth)
    assert r.status_code in (200, 201), r.text
    assert len(versions(client, auth, did)) == n


def test_finalize_outcome_and_restore(client, auth):
    did = mk(client, auth)
    opt(client, auth, did, "A")
    d = opt(client, auth, did, "B")
    a, b = [o["id"] for o in d["options"]]
    assert client.post(f"/api/decisions/{did}/finalize", json={"option_id": a, "rationale": "x"}, headers=auth).status_code == 200
    assert client.put(f"/api/decisions/{did}/outcome", json={"note": "ok", "rating": "good"}, headers=auth).status_code == 200
    vs = versions(client, auth, did)
    assert [v["version_number"] for v in vs] == [5, 4, 3, 2, 1]

    # cannot restore current
    assert client.post(f"/api/decisions/{did}/versions/5/restore", headers=auth).status_code == 409

    # restore version 2 (one option, draft, no outcome)
    r = client.post(f"/api/decisions/{did}/versions/2/restore", headers=auth)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "Draft" and body["outcome"] is None and len(body["options"]) == 1
    vs = versions(client, auth, did)
    assert vs[0]["version_number"] == 6 and vs[0]["restored_from"] == 2
    assert len(vs) == 6  # history preserved

    old = client.get(f"/api/decisions/{did}/versions/5", headers=auth).json()
    assert old["snapshot"]["outcome"]["rating"] == "good"


def test_migration_baseline_for_legacy_decision(client, auth):
    from app import database
    from app.models import Decision, User

    db = database.SessionLocal()
    uid = db.query(User).first().id
    d = Decision(owner_id=uid, title="Legacy", description="", status="Draft")
    db.add(d)
    db.commit()
    did = d.id
    db.close()
    vs = versions(client, auth, did)
    assert len(vs) == 1 and vs[0]["change_summary"] == "Initial version (migrated)"


def test_ownership_and_delete_cascade(client, auth):
    did = mk(client, auth)
    other = register(client, "eve@example.com")
    assert client.get(f"/api/decisions/{did}/versions", headers=other).status_code == 404
    assert client.get(f"/api/decisions/{did}/versions/1", headers=other).status_code == 404
    assert client.post(f"/api/decisions/{did}/versions/1/restore", headers=other).status_code == 404
    assert client.get(f"/api/decisions/{did}/versions/99", headers=auth).status_code == 404
    assert client.delete(f"/api/decisions/{did}", headers=auth).status_code == 204
    assert client.get(f"/api/decisions/{did}/versions", headers=auth).status_code == 404
