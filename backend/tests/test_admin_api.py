import pytest

from app import models


@pytest.fixture()
def admin(make_user):
    return make_user("Root Admin", "admin@example.com", "admin")


def test_us12_ac1_dashboard_shows_platform_counts(client, db_session, admin, auth_headers, make_user, make_course):
    student = make_user("Stu", "stu@example.com", "student")
    course = make_course(title="Python")
    db_session.add(models.Enrollment(student_id=student.id, course_id=course.id))
    db_session.add(models.Certificate(code="C-1", student_id=student.id, course_id=course.id))
    db_session.commit()

    r = client.get("/api/admin/stats", headers=auth_headers(admin))
    assert r.status_code == 200
    body = r.json()
    # admin + student + instructor (from make_course)
    assert body == {"users": 3, "courses": 1, "enrollments": 1, "certificates": 1}


def test_us12_ac2_deactivated_user_is_blocked(client, admin, auth_headers, make_user):
    student = make_user("Stu", "stu@example.com", "student")
    headers = auth_headers(student)
    assert client.get("/api/courses/1/lessons", headers=headers).status_code != 403

    r = client.patch(
        f"/api/users/{student.id}", json={"is_active": False}, headers=auth_headers(admin)
    )
    assert r.status_code == 200
    assert r.json()["is_active"] is False

    blocked = client.get("/api/courses/1/lessons", headers=headers)
    assert blocked.status_code == 403
    assert "deactivated" in blocked.json()["detail"].lower()

    r = client.patch(
        f"/api/users/{student.id}", json={"is_active": True}, headers=auth_headers(admin)
    )
    assert r.json()["is_active"] is True
    assert client.get("/api/courses/1/lessons", headers=headers).status_code != 403


def test_us12_ac3_role_change_grants_instructor_access(
    client, db_session, admin, auth_headers, make_user
):
    user = make_user("Newbie", "newbie@example.com", "student")
    course = models.Course(title="Mine", instructor_id=user.id)
    db_session.add(course)
    db_session.commit()
    url = f"/api/courses/{course.id}/lessons"
    payload = {"title": "L1", "content": "x"}

    assert client.post(url, json=payload, headers=auth_headers(user)).status_code == 403

    r = client.patch(
        f"/api/users/{user.id}", json={"role": "instructor"}, headers=auth_headers(admin)
    )
    assert r.status_code == 200
    assert r.json()["role"] == "instructor"

    # Authorisation reads the role from the database, so the same token now works.
    assert client.post(url, json=payload, headers=auth_headers(user)).status_code == 201


def test_us12_ac4_admin_removes_course(client, db_session, admin, auth_headers, make_course):
    course = make_course(title="Old course")
    db_session.add(models.Lesson(course_id=course.id, title="L", content="", position=1))
    db_session.commit()

    listing = client.get("/api/admin/courses", headers=auth_headers(admin))
    assert [c["title"] for c in listing.json()] == ["Old course"]

    r = client.delete(f"/api/admin/courses/{course.id}", headers=auth_headers(admin))
    assert r.status_code == 204
    assert client.get("/api/admin/courses", headers=auth_headers(admin)).json() == []
    assert db_session.query(models.Lesson).count() == 0
    assert client.get("/api/courses").json() == []
    assert client.delete(f"/api/admin/courses/{course.id}", headers=auth_headers(admin)).status_code == 404


def test_us12_admin_cannot_deactivate_self(client, admin, auth_headers):
    r = client.patch(f"/api/users/{admin.id}", json={"is_active": False}, headers=auth_headers(admin))
    assert r.status_code == 400
    r = client.patch(f"/api/users/{admin.id}", json={"role": "student"}, headers=auth_headers(admin))
    assert r.status_code == 400


def test_us12_list_users_and_unknown_user(client, admin, auth_headers, make_user):
    make_user("Stu", "stu@example.com", "student")
    r = client.get("/api/users", headers=auth_headers(admin))
    assert r.status_code == 200
    assert {u["email"] for u in r.json()} == {"admin@example.com", "stu@example.com"}
    assert client.patch("/api/users/999", json={"is_active": False}, headers=auth_headers(admin)).status_code == 404
    bad = client.patch(f"/api/users/{admin.id}", json={"role": "wizard"}, headers=auth_headers(admin))
    assert bad.status_code == 422


@pytest.mark.parametrize("role", ["student", "instructor"])
def test_us12_non_admin_gets_403(client, auth_headers, make_user, role):
    user = make_user("Non Admin", f"{role}@example.com", role)
    h = auth_headers(user)
    assert client.get("/api/admin/stats", headers=h).status_code == 403
    assert client.get("/api/admin/courses", headers=h).status_code == 403
    assert client.get("/api/users", headers=h).status_code == 403
    assert client.patch(f"/api/users/{user.id}", json={"role": "admin"}, headers=h).status_code == 403
    assert client.delete("/api/admin/courses/1", headers=h).status_code == 403


def test_us12_anonymous_gets_401(client):
    assert client.get("/api/admin/stats").status_code == 401
