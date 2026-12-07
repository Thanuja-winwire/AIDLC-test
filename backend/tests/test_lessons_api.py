import pytest

from app import models


@pytest.fixture()
def env(client, db_session, make_user, auth_headers):
    users = {
        "owner": make_user("owner", "owner@x.com", "instructor"),
        "other": make_user("other", "other@x.com", "instructor"),
        "student": make_user("student", "student@x.com", "student"),
    }
    course = models.Course(title="Course", instructor_id=users["owner"].id)
    db_session.add(course)
    db_session.commit()
    db_session.add(models.Enrollment(student_id=users["student"].id, course_id=course.id))
    db_session.commit()
    headers = {k: auth_headers(v) for k, v in users.items()}
    return client, course.id, headers


def _lesson(client, course_id, headers, title="L1", **extra):
    return client.post(
        f"/api/courses/{course_id}/lessons",
        json={"title": title, "content": "text", **extra},
        headers=headers["owner"],
    )


def test_us4_ac1_instructor_manages_ordered_lessons(env):
    client, cid, h = env
    ids = [_lesson(client, cid, h, t).json()["id"] for t in ("A", "B", "C")]
    r = client.get(f"/api/courses/{cid}/lessons", headers=h["student"])
    assert [item["title"] for item in r.json()] == ["A", "B", "C"]
    assert [item["position"] for item in r.json()] == [1, 2, 3]

    r = client.put(
        f"/api/lessons/{ids[2]}",
        json={"title": "C", "content": "text", "position": 1},
        headers=h["owner"],
    )
    assert r.status_code == 200
    current = client.get(f"/api/courses/{cid}/lessons", headers=h["owner"]).json()
    assert [item["title"] for item in current] == ["C", "A", "B"]

    assert client.delete(f"/api/lessons/{ids[0]}", headers=h["owner"]).status_code == 204
    left = client.get(f"/api/courses/{cid}/lessons", headers=h["owner"]).json()
    assert [item["position"] for item in left] == [1, 2]


def test_us4_ac1_only_course_instructor_can_create(env):
    client, cid, h = env
    for who in ("other", "student"):
        r = client.post(
            f"/api/courses/{cid}/lessons", json={"title": "x", "content": ""}, headers=h[who]
        )
        assert r.status_code == 403


def test_us4_ac2_upload_and_download_attachment(env):
    client, cid, h = env
    lid = _lesson(client, cid, h).json()["id"]
    r = client.post(
        f"/api/lessons/{lid}/attachments",
        files={"file": ("notes.pdf", b"%PDF-1.4 hello", "application/pdf")},
        headers=h["owner"],
    )
    assert r.status_code == 201
    att = r.json()
    assert att["filename"] == "notes.pdf"
    d = client.get(f"/api/attachments/{att['id']}/download", headers=h["student"])
    assert d.status_code == 200
    assert d.content == b"%PDF-1.4 hello"
    lesson = client.get(f"/api/lessons/{lid}", headers=h["student"]).json()
    assert len(lesson["attachments"]) == 1
    assert client.delete(f"/api/attachments/{att['id']}", headers=h["owner"]).status_code == 204


def test_us4_ac3_rejects_disallowed_type(env):
    client, cid, h = env
    lid = _lesson(client, cid, h).json()["id"]
    r = client.post(
        f"/api/lessons/{lid}/attachments",
        files={"file": ("virus.exe", b"MZ", "application/octet-stream")},
        headers=h["owner"],
    )
    assert r.status_code == 400
    assert "not allowed" in r.json()["detail"]


def test_us4_ac3_rejects_file_over_10mb(env):
    client, cid, h = env
    lid = _lesson(client, cid, h).json()["id"]
    big = b"0" * (10 * 1024 * 1024 + 1)
    r = client.post(
        f"/api/lessons/{lid}/attachments",
        files={"file": ("big.pdf", big, "application/pdf")},
        headers=h["owner"],
    )
    assert r.status_code == 413


def test_us4_ac4_video_link_saved_and_validated(env):
    client, cid, h = env
    r = _lesson(client, cid, h, video_url="https://example.com/v")
    assert r.status_code == 201
    assert r.json()["video_url"] == "https://example.com/v"
    bad = _lesson(client, cid, h, title="bad", video_url="javascript:alert(1)")
    assert bad.status_code == 422
