"""Platform statistics and admin course removal."""
from typing import Dict

from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models import (
    Assignment,
    Attachment,
    Certificate,
    Course,
    Enrollment,
    Lesson,
    LessonCompletion,
    Question,
    Quiz,
    QuizAttempt,
    Submission,
    User,
)
from .storage_service import delete_stored


def _count(db: Session, model) -> int:
    return db.query(func.count(model.id)).scalar() or 0


def platform_stats(db: Session) -> Dict[str, int]:
    return {
        "users": _count(db, User),
        "courses": _count(db, Course),
        "enrollments": _count(db, Enrollment),
        "certificates": _count(db, Certificate),
    }


def delete_course(db: Session, course: Course) -> None:
    """Remove a course with everything that belongs to it."""
    cid = course.id
    lesson_ids = [row[0] for row in db.query(Lesson.id).filter(Lesson.course_id == cid)]
    quiz_ids = [row[0] for row in db.query(Quiz.id).filter(Quiz.course_id == cid)]
    assignment_ids = [row[0] for row in db.query(Assignment.id).filter(Assignment.course_id == cid)]

    if lesson_ids:
        for att in db.query(Attachment).filter(Attachment.lesson_id.in_(lesson_ids)).all():
            delete_stored(att.stored_path)
            db.delete(att)
        db.flush()
        db.query(LessonCompletion).filter(LessonCompletion.lesson_id.in_(lesson_ids)).delete(
            synchronize_session=False
        )
    if quiz_ids:
        db.query(QuizAttempt).filter(QuizAttempt.quiz_id.in_(quiz_ids)).delete(
            synchronize_session=False
        )
        db.query(Question).filter(Question.quiz_id.in_(quiz_ids)).delete(synchronize_session=False)
        db.query(Quiz).filter(Quiz.id.in_(quiz_ids)).delete(synchronize_session=False)
    if assignment_ids:
        db.query(Submission).filter(Submission.assignment_id.in_(assignment_ids)).delete(
            synchronize_session=False
        )
        db.query(Assignment).filter(Assignment.id.in_(assignment_ids)).delete(
            synchronize_session=False
        )
    if lesson_ids:
        db.query(Lesson).filter(Lesson.id.in_(lesson_ids)).delete(synchronize_session=False)
    db.query(Enrollment).filter(Enrollment.course_id == cid).delete(synchronize_session=False)
    db.query(Certificate).filter(Certificate.course_id == cid).delete(synchronize_session=False)
    db.expire_all()
    db.delete(db.get(Course, cid))
    db.commit()
