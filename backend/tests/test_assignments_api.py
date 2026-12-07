from datetime import datetime, timedelta, timezone

import pytest

from app.config import settings
from app.models import Assignment, User
from app.security import create_access_token


@pytest.fixture(autouse=True)
def tmp_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "STORAGE_DIR", str(tmp_path))


@pytest.fixture()
def student(db_session):
    user = User(name="Sam Student", email="sam@example.com", password_hash="x", role="student")
    db_session.add(user)
    db_session.commit()
    return user


def auth(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture()
def make_assignment(db_session, make_course):
    def _make(days=1):
        course = make_course("Python")
        a = Assignment(
            course_id=course.id,
            title="HW1",
            description="d",
            due_date=(datetime.now(timezone.utc) + timedelta(days=days)).replace(tzinfo=None),
        )
        db_session.add(a)
        db_session.commit()
        return a

    return _make


def test_us8_ac1_student_submits_text_before_due_date(client, student, make_assignment):
    a = make_assignment()
    r = client.post(
        f"/api/assignments/{a.id}/submissions", data={"text_content": "my answer"}, headers=auth(student)
    )
    assert r.status_code == 201
    assert r.json()["text_content"] == "my answer"


def test_us8_ac1_student_submits_file(client, student, make_assignment, tmp_path):
    a = make_assignment()
    r = client.post(
        f"/api/assignments/{a.id}/submissions",
        files={"file": ("work.pdf", b"%PDF-1.4 data", "application/pdf")},
        headers=auth(student),
    )
    assert r.status_code == 201
    body = r.json()
    assert body["has_file"] is True and body["original_filename"] == "work.pdf"
    dl = client.get(f"/api/submissions/{body['id']}/download", headers=auth(student))
    assert dl.status_code == 200 and dl.content == b"%PDF-1.4 data"


def test_us8_ac2_neither_file_nor_text_is_400(client, student, make_assignment):
    a = make_assignment()
    r = client.post(f"/api/assignments/{a.id}/submissions", data={"text_content": "  "}, headers=auth(student))
    assert r.status_code == 400


def test_us8_ac3_unsupported_file_type_is_400(client, student, make_assignment):
    a = make_assignment()
    r = client.post(
        f"/api/assignments/{a.id}/submissions",
        files={"file": ("evil.exe", b"MZ", "application/octet-stream")},
        headers=auth(student),
    )
    assert r.status_code == 400


def test_us8_ac4_after_due_date_is_403(client, student, make_assignment):
    a = make_assignment(days=-1)
    r = client.post(f"/api/assignments/{a.id}/submissions", data={"text_content": "late"}, headers=auth(student))
    assert r.status_code == 403
    assert r.json()["detail"] == "Due date passed"


def test_us8_instructor_creates_and_reviews(client, instructor, student, make_course):
    course = make_course("Course")
    due = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    r = client.post(
        f"/api/courses/{course.id}/assignments",
        json={"title": "Essay", "description": "x", "due_date": due},
        headers=auth(instructor),
    )
    assert r.status_code == 201
    aid = r.json()["id"]
    client.post(f"/api/assignments/{aid}/submissions", data={"text_content": "hi"}, headers=auth(student))
    subs = client.get(f"/api/assignments/{aid}/submissions", headers=auth(instructor))
    assert subs.status_code == 200 and len(subs.json()) == 1


def test_us8_student_cannot_create_assignment(client, student, make_course):
    course = make_course("Course")
    r = client.post(
        f"/api/courses/{course.id}/assignments",
        json={"title": "x", "due_date": "2999-01-01T00:00:00"},
        headers=auth(student),
    )
    assert r.status_code == 403


def test_us8_requires_authentication(client, make_assignment):
    a = make_assignment()
    assert client.post(f"/api/assignments/{a.id}/submissions", data={"text_content": "x"}).status_code == 401
