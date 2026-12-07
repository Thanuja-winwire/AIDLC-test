from datetime import datetime, timezone
from pathlib import Path

from app import models
from app.config import settings
from app.models import Attachment, Course, Enrollment, Lesson, LessonCompletion


def _setup(db, make_user, enrolled=True):
    instructor = make_user("Ina", "ina@example.com", "instructor")
    student = make_user("Sam", "sam@example.com", "student")
    course = Course(title="Python", description="d", category="Data", status="published",
                    instructor_id=instructor.id)
    db.add(course)
    db.commit()
    # Added out of order on purpose to prove ordering is by position.
    lessons = [
        Lesson(course_id=course.id, title="Second", content="b", position=2),
        Lesson(course_id=course.id, title="First", content="a", position=1),
    ]
    db.add_all(lessons)
    db.commit()
    if enrolled:
        db.add(Enrollment(student_id=student.id, course_id=course.id,
                          enrolled_at=datetime.now(timezone.utc)))
        db.commit()
    return student, course, lessons


def test_us6_ac1_lessons_listed_in_order_with_materials(client, db_session, make_user, auth_headers):
    student, course, lessons = _setup(db_session, make_user)
    first = next(le for le in lessons if le.position == 1)
    # Downloads are only served from inside the storage directory.
    stored = Path(settings.STORAGE_DIR) / "uploads" / "us6-ac1-notes.txt"
    stored.parent.mkdir(parents=True, exist_ok=True)
    stored.write_text("hello")
    att = Attachment(lesson_id=first.id, filename="notes.txt", stored_path=str(stored),
                     content_type="text/plain", size_bytes=5)
    db_session.add(att)
    db_session.commit()
    headers = auth_headers(student)

    res = client.get(f"/api/courses/{course.id}/lessons", headers=headers)
    assert res.status_code == 200
    assert [le["title"] for le in res.json()] == ["First", "Second"]

    detail = client.get(f"/api/lessons/{first.id}", headers=headers).json()
    assert detail["attachments"][0]["filename"] == "notes.txt"
    assert detail["completed"] is False

    dl = client.get(f"/api/attachments/{att.id}/download", headers=headers)
    assert dl.status_code == 200
    assert dl.content == b"hello"
    stored.unlink()


def test_us6_ac1_not_enrolled_student_is_forbidden(client, db_session, make_user, auth_headers):
    student, course, lessons = _setup(db_session, make_user, enrolled=False)
    headers = auth_headers(student)
    assert client.get(f"/api/courses/{course.id}/lessons", headers=headers).status_code == 403
    assert client.get(f"/api/lessons/{lessons[0].id}", headers=headers).status_code == 403


def test_us6_ac1_missing_records_and_auth(client, db_session, make_user, auth_headers, tmp_path):
    student, course, lessons = _setup(db_session, make_user)
    headers = auth_headers(student)
    assert client.get("/api/courses/999/lessons", headers=headers).status_code == 404
    assert client.get("/api/lessons/999", headers=headers).status_code == 404
    assert client.get("/api/attachments/999/download", headers=headers).status_code == 404
    assert client.get(f"/api/courses/{course.id}/lessons").status_code == 401
    assert client.get(
        f"/api/courses/{course.id}/lessons", headers={"Authorization": "Bearer junk"}
    ).status_code == 401
    missing = Attachment(lesson_id=lessons[0].id, filename="gone.txt",
                         stored_path=str(tmp_path / "nope.txt"))
    db_session.add(missing)
    db_session.commit()
    assert client.get(f"/api/attachments/{missing.id}/download", headers=headers).status_code == 404
    assert client.get("/api/health").json() == {"status": "ok"}


def test_us6_ac2_marking_complete_shows_completed(client, db_session, make_user, auth_headers):
    student, course, lessons = _setup(db_session, make_user)
    headers = auth_headers(student)
    first = next(le for le in lessons if le.position == 1)

    res = client.post(f"/api/lessons/{first.id}/complete", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["progress"] == {"completed_items": 1, "total_items": 2, "percent": 50}
    assert body["certificate_code"] is None

    detail = client.get(f"/api/lessons/{first.id}", headers=headers).json()
    assert detail["completed"] is True


def test_us6_ac3_marking_complete_twice_creates_no_duplicate(client, db_session, make_user, auth_headers):
    student, course, lessons = _setup(db_session, make_user)
    headers = auth_headers(student)
    lesson_id = lessons[0].id

    first = client.post(f"/api/lessons/{lesson_id}/complete", headers=headers)
    second = client.post(f"/api/lessons/{lesson_id}/complete", headers=headers)
    assert first.status_code == second.status_code == 200
    assert first.json() == second.json()
    count = db_session.query(LessonCompletion).filter_by(
        student_id=student.id, lesson_id=lesson_id).count()
    assert count == 1


def test_us6_ac2_complete_rules_roles_and_enrollment(client, db_session, make_user, auth_headers):
    student, course, lessons = _setup(db_session, make_user)
    other = make_user("Olly", "olly@example.com", "student")
    instructor = db_session.query(models.User).filter_by(role="instructor").first()
    assert client.post("/api/lessons/999/complete", headers=auth_headers(student)).status_code == 404
    assert client.post(f"/api/lessons/{lessons[0].id}/complete", headers=auth_headers(other)).status_code == 403
    assert client.post(f"/api/lessons/{lessons[0].id}/complete", headers=auth_headers(instructor)).status_code == 403


def test_us6_ac1_instructor_owner_and_deactivated_user(client, db_session, make_user, auth_headers):
    student, course, lessons = _setup(db_session, make_user)
    owner = db_session.query(models.User).filter_by(role="instructor").first()
    assert client.get(f"/api/courses/{course.id}/lessons", headers=auth_headers(owner)).status_code == 200
    admin = make_user("Ada", "ada@example.com", "admin")
    assert client.get(f"/api/courses/{course.id}/lessons", headers=auth_headers(admin)).status_code == 200
    student.is_active = False
    db_session.commit()
    assert client.get(f"/api/courses/{course.id}/lessons", headers=auth_headers(student)).status_code == 403


def test_us6_ac3_progress_is_zero_for_course_without_lessons(db_session, make_user):
    from app.services import progress_service

    student = make_user("Sam", "s2@example.com", "student")
    assert progress_service.course_progress(db_session, student.id, 12345) == {
        "completed_items": 0, "total_items": 0, "percent": 0}
