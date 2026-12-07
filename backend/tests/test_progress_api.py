from datetime import datetime, timedelta

import pytest

from app import models
from app.security import create_access_token


def _user(db, name, email, role="student"):
    u = models.User(name=name, email=email, password_hash="x", role=role)
    db.add(u)
    db.commit()
    return u


def _auth(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture()
def student(db_session):
    return _user(db_session, "Sam Student", "sam@example.com")


def _seed_items(db, course, lessons=0, quizzes=0, assignments=0):
    lesson_ids, quiz_ids, assignment_ids = [], [], []
    for i in range(lessons):
        lesson = models.Lesson(course_id=course.id, title=f"L{i}", position=i + 1)
        db.add(lesson)
        db.flush()
        lesson_ids.append(lesson.id)
    for i in range(quizzes):
        q = models.Quiz(course_id=course.id, title=f"Q{i}")
        db.add(q)
        db.flush()
        quiz_ids.append(q.id)
    for i in range(assignments):
        a = models.Assignment(
            course_id=course.id, title=f"A{i}", due_date=datetime.utcnow() + timedelta(days=1)
        )
        db.add(a)
        db.flush()
        assignment_ids.append(a.id)
    db.commit()
    return lesson_ids, quiz_ids, assignment_ids


def _enroll(db, student, course):
    db.add(models.Enrollment(student_id=student.id, course_id=course.id))
    db.commit()


def test_us10_ac1_progress_is_completed_over_total(client, db_session, make_course, student):
    course = make_course("Python")
    lessons, quizzes, assignments = _seed_items(db_session, course, lessons=4, quizzes=2, assignments=2)
    _enroll(db_session, student, course)
    for lid in lessons[:2]:
        db_session.add(models.LessonCompletion(student_id=student.id, lesson_id=lid))
    db_session.add(models.QuizAttempt(quiz_id=quizzes[0], student_id=student.id, score=1, total=2))
    db_session.add(models.Submission(assignment_id=assignments[0], student_id=student.id, text_content="x"))
    db_session.commit()

    res = client.get(f"/api/courses/{course.id}/progress", headers=_auth(student))
    assert res.status_code == 200
    body = res.json()
    assert body["completed_items"] == 4
    assert body["total_items"] == 8
    assert body["percent"] == 50
    assert body["completed_lesson_ids"] == sorted(lessons[:2])


def test_us10_ac2_instructor_sees_each_students_progress(client, db_session, make_course, instructor, student):
    course = make_course("Python")
    lessons, _, _ = _seed_items(db_session, course, lessons=2)
    other = _user(db_session, "Olive Other", "olive@example.com")
    _enroll(db_session, student, course)
    _enroll(db_session, other, course)
    db_session.add(models.LessonCompletion(student_id=student.id, lesson_id=lessons[0]))
    db_session.commit()

    res = client.get(f"/api/courses/{course.id}/progress/students", headers=_auth(instructor))
    assert res.status_code == 200
    rows = {r["name"]: r["percent"] for r in res.json()}
    assert rows == {"Sam Student": 50, "Olive Other": 0}


def test_us10_ac2_student_cannot_see_roster_progress(client, db_session, make_course, student):
    course = make_course("Python")
    res = client.get(f"/api/courses/{course.id}/progress/students", headers=_auth(student))
    assert res.status_code == 403


def test_us10_ac2_other_instructor_is_forbidden(client, db_session, make_course):
    course = make_course("Python")
    stranger = _user(db_session, "Ivan Other", "ivan@example.com", role="instructor")
    res = client.get(f"/api/courses/{course.id}/progress/students", headers=_auth(stranger))
    assert res.status_code == 403


def test_us10_ac3_course_without_items_is_zero_percent(client, db_session, make_course, student):
    course = make_course("Empty")
    _enroll(db_session, student, course)
    res = client.get(f"/api/courses/{course.id}/progress", headers=_auth(student))
    assert res.status_code == 200
    assert res.json()["percent"] == 0
    assert res.json()["total_items"] == 0


def test_us10_unenrolled_student_is_forbidden(client, make_course, student):
    course = make_course("Python")
    res = client.get(f"/api/courses/{course.id}/progress", headers=_auth(student))
    assert res.status_code == 403


def test_us10_unknown_course_is_404(client, student):
    res = client.get("/api/courses/999/progress", headers=_auth(student))
    assert res.status_code == 404
