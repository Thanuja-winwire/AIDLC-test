from app import database, versioning
from app.models import Decision, DecisionVersion, User


def mk(client, auth, title="Pick a laptop"):
    r = client.post("/api/decisions", json={"title": title, "description": "d"}, headers=auth)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def opt(client, auth, did, name):
    r = client.post(f"/api/decisions/{did}/options", json={"name": name, "notes": ""}, headers=auth)
    assert r.status_code in (200, 201), r.text
    return r.json()


def vlist(client, auth, did, **params):
    return client.get(f"/api/decisions/{did}/versions", params=params, headers=auth)


def legacy_decision(title="Legacy"):
    db = database.SessionLocal()
    uid = db.query(User).first().id
    d = Decision(owner_id=uid, title=title, description="", status="Draft")
    db.add(d)
    db.commit()
    did = d.id
    db.close()
    return did


def count_versions(did):
    db = database.SessionLocal()
    try:
        return db.query(DecisionVersion).filter_by(decision_id=did).count()
    finally:
        db.close()


# ---- read-only GETs ----
def test_gets_do_not_write_for_legacy_decision(client, auth):
    did = legacy_decision()
    r = vlist(client, auth, did)
    assert r.status_code == 200
    assert [v["change_summary"] for v in r.json()] == ["Initial version (migrated)"]
    assert r.headers["X-Total-Count"] == "1"
    one = client.get(f"/api/decisions/{did}/versions/1", headers=auth)
    assert one.status_code == 200 and one.json()["snapshot"]["title"] == "Legacy"
    assert client.get(f"/api/decisions/{did}/versions/2", headers=auth).status_code == 404
    assert count_versions(did) == 0


def test_first_write_stores_baseline(client, auth):
    did = legacy_decision()
    client.patch(f"/api/decisions/{did}", json={"title": "Changed"}, headers=auth)
    assert count_versions(did) == 2


# ---- pagination ----
def test_pagination_and_total_header(client, auth):
    did = mk(client, auth)
    for i in range(4):
        client.patch(f"/api/decisions/{did}", json={"title": f"T{i}"}, headers=auth)
    r = vlist(client, auth, did, limit=2, offset=1)
    assert r.status_code == 200
    assert [v["version_number"] for v in r.json()] == [4, 3]
    assert r.headers["X-Total-Count"] == "5"
    assert all(v["is_current"] is False for v in r.json())
    first = vlist(client, auth, did, limit=1).json()
    assert first[0]["version_number"] == 5 and first[0]["is_current"] is True
    assert len(vlist(client, auth, did).json()) == 5  # no params: everything, as in v2
    assert vlist(client, auth, did, limit=0).status_code == 422
    assert vlist(client, auth, did, limit=101).status_code == 422
    assert vlist(client, auth, did, offset=-1).status_code == 422


# ---- stable identity ----
def test_snapshots_carry_stable_ids(client, auth):
    did = mk(client, auth)
    opt(client, auth, did, "A")
    snap = client.get(f"/api/decisions/{did}/versions/2", headers=auth).json()["snapshot"]
    assert snap["options"][0]["stable_id"]


def test_restore_keeps_option_identity(client, auth):
    did = mk(client, auth)
    opt(client, auth, did, "A")
    d = opt(client, auth, did, "B")
    sids3 = {o["stable_id"] for o in client.get(f"/api/decisions/{did}/versions/3", headers=auth).json()["snapshot"]["options"]}
    a_id = d["options"][0]["id"]
    assert client.delete(f"/api/options/{a_id}", headers=auth).status_code == 200
    r = client.post(f"/api/decisions/{did}/versions/3/restore", headers=auth)
    assert r.status_code == 200, r.text
    assert len(r.json()["options"]) == 2
    sids5 = {o["stable_id"] for o in client.get(f"/api/decisions/{did}/versions/5", headers=auth).json()["snapshot"]["options"]}
    assert sids5 == sids3


# ---- legacy snapshots ----
def test_legacy_snapshot_is_normalized_and_restorable(client, auth):
    did = mk(client, auth)
    client.patch(f"/api/decisions/{did}", json={"title": "New"}, headers=auth)
    db = database.SessionLocal()
    v1 = db.query(DecisionVersion).filter_by(decision_id=did, version_number=1).one()
    v1.snapshot = {
        "title": "Old title",
        "options": [{"key": 7, "name": "X", "pros_cons": [{"type": "pro", "text": "t", "weight": 2}]}],
        "final_option_key": 7,
        "status": "Decided",
    }
    db.commit()
    db.close()
    snap = client.get(f"/api/decisions/{did}/versions/1", headers=auth).json()["snapshot"]
    assert snap["options"][0]["stable_id"] == "legacy-7"
    assert snap["description"] == "" and snap["outcome"] is None
    r = client.post(f"/api/decisions/{did}/versions/1/restore", headers=auth)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["title"] == "Old title" and len(body["options"]) == 1
    assert body["final_option_id"] == body["options"][0]["id"]


# ---- safe restore ----
def test_malformed_snapshot_is_rejected_without_changes(client, auth):
    did = mk(client, auth)
    client.patch(f"/api/decisions/{did}", json={"title": "New"}, headers=auth)
    db = database.SessionLocal()
    v1 = db.query(DecisionVersion).filter_by(decision_id=did, version_number=1).one()
    v1.snapshot = {"title": "", "options": "nope"}
    db.commit()
    db.close()
    r = client.post(f"/api/decisions/{did}/versions/1/restore", headers=auth)
    assert r.status_code == 409
    assert client.get(f"/api/decisions/{did}", headers=auth).json()["title"] == "New"
    assert count_versions(did) == 2


def test_restore_never_claims_foreign_option_ids(client, auth):
    did = mk(client, auth)
    opt(client, auth, did, "A")
    other = mk(client, auth, "Other")
    opt(client, auth, other, "Z")
    db = database.SessionLocal()
    foreign_id = db.query(Decision).filter_by(id=other).one().options[0].id
    v2 = db.query(DecisionVersion).filter_by(decision_id=did, version_number=2).one()
    snap = dict(v2.snapshot)
    snap["options"] = [dict(snap["options"][0], key=foreign_id, stable_id="brand-new-option")]
    snap["final_option_key"] = None
    snap["final_option_stable_id"] = None
    v2.snapshot = snap
    db.commit()
    db.close()
    client.patch(f"/api/decisions/{did}", json={"title": "Moved on"}, headers=auth)
    r = client.post(f"/api/decisions/{did}/versions/2/restore", headers=auth)
    assert r.status_code == 200, r.text
    assert [o["name"] for o in client.get(f"/api/decisions/{other}", headers=auth).json()["options"]] == ["Z"]
    assert foreign_id not in {o["id"] for o in r.json()["options"]}


# ---- concurrency ----
def test_expected_version_mismatch_is_409(client, auth):
    did = mk(client, auth)
    client.patch(f"/api/decisions/{did}", json={"title": "B"}, headers=auth)
    client.patch(f"/api/decisions/{did}", json={"title": "C"}, headers=auth)
    r = client.post(f"/api/decisions/{did}/versions/1/restore", json={"expected_version": 2}, headers=auth)
    assert r.status_code == 409
    assert client.get(f"/api/decisions/{did}", headers=auth).json()["title"] == "C"
    assert count_versions(did) == 3
    ok = client.post(f"/api/decisions/{did}/versions/1/restore", json={"expected_version": 3}, headers=auth)
    assert ok.status_code == 200 and ok.json()["title"] == "Pick a laptop"


def test_version_number_race_is_409_and_rolls_back(client, auth, monkeypatch):
    did = mk(client, auth)
    with monkeypatch.context() as m:
        m.setattr(versioning.repo, "max_version_number", lambda db, decision_id: 0)  # stale read
        r = client.patch(f"/api/decisions/{did}", json={"title": "Racy"}, headers=auth)
    assert r.status_code == 409
    assert "another request" in r.json()["detail"]
    assert client.get(f"/api/decisions/{did}", headers=auth).json()["title"] == "Pick a laptop"
    assert count_versions(did) == 1
