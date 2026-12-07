from app import security
from app.database import get_db
from app.models import Course, Enrollment, Lesson
from app.services import progress_service


def test_us6_ac3_security_roundtrip():
    h = security.hash_password("secret")
    assert security.verify_password("secret", h)
    assert not security.verify_password("wrong", h)
    assert not security.verify_password("x", "not-a-hash")
    token = security.create_access_token(7, "student")
    decoded = security.decode_token(token)
    subject = decoded["sub"] if isinstance(decoded, dict) else decoded
    assert str(subject) == "7"
    assert not security.decode_token("junk")


def test_us6_ac3_get_db_yields_and_closes_session():
    gen = get_db()
    db = next(gen)
    assert db is not None
    gen.close()


def test_us6_ac3_progress_counts_and_idempotence(db_session, make_user):
    inst = make_user("I", "i@x.com", "instructor")
    stu = make_user("S", "s@x.com", "student")
    course = Course(title="C", instructor_id=inst.id, status="published")
    db_session.add(course)
    db_session.commit()
    ls = [Lesson(course_id=course.id, title=f"L{i}", position=i) for i in (1, 2, 3, 4)]
    db_session.add_all(ls)
    db_session.commit()
    assert progress_service.mark_lesson_complete(db_session, stu.id, ls[0].id) is True
    assert progress_service.mark_lesson_complete(db_session, stu.id, ls[0].id) is False
    assert progress_service.completed_lesson_ids(db_session, stu.id, course.id) == [ls[0].id]
    assert progress_service.course_progress(db_session, stu.id, course.id) == {
        "completed_items": 1, "total_items": 4, "percent": 25}


def test_us6_ac1_deps_and_path_rules(client, db_session, make_user, auth_headers):
    inst = make_user("I", "i2@x.com", "instructor")
    other = make_user("O", "o2@x.com", "instructor")
    course = Course(title="C", instructor_id=inst.id, status="published")
    db_session.add(course)
    db_session.commit()
    h = auth_headers(other)
    assert client.get(f"/api/courses/{course.id}/lessons", headers=h).status_code == 403
    ghost = security.create_access_token(99999, "student")
    res = client.get(f"/api/courses/{course.id}/lessons", headers={"Authorization": f"Bearer {ghost}"})
    assert res.status_code == 401
    from jose import jwt
    from app.config import settings
    nosub = jwt.encode({"role": "x"}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    assert client.get(f"/api/courses/{course.id}/lessons",
                      headers={"Authorization": f"Bearer {nosub}"}).status_code == 401
    stu = make_user("S", "s3@x.com", "student")
    db_session.add(Enrollment(student_id=stu.id, course_id=course.id))
    db_session.commit()
    assert client.get(f"/api/courses/{course.id}/lessons", headers=auth_headers(stu)).status_code == 200


def test_us6_ac1_download_relative_path_and_traversal(client, db_session, make_user, auth_headers, tmp_path, monkeypatch):
    from app.config import settings
    from app.models import Attachment
    monkeypatch.setattr(settings, "STORAGE_DIR", str(tmp_path))
    inst = make_user("I", "i4@x.com", "instructor")
    course = Course(title="C", instructor_id=inst.id, status="published")
    db_session.add(course)
    db_session.commit()
    lesson = Lesson(course_id=course.id, title="L", position=1)
    db_session.add(lesson)
    db_session.commit()
    (tmp_path / "ok.txt").write_text("hi")
    good = Attachment(lesson_id=lesson.id, filename="ok.txt", stored_path="ok.txt", content_type="text/plain")
    bad = Attachment(lesson_id=lesson.id, filename="p", stored_path="../../etc/passwd")
    db_session.add_all([good, bad])
    db_session.commit()
    h = auth_headers(inst)
    assert client.get(f"/api/attachments/{good.id}/download", headers=h).content == b"hi"
    assert client.get(f"/api/attachments/{bad.id}/download", headers=h).status_code == 404
