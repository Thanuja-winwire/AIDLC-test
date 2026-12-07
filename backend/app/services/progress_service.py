"""Progress calculation. This story counts lessons only; quizzes and
assignments are added to the item totals by the progress-tracking story."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Lesson, LessonCompletion


def mark_lesson_complete(db: Session, student_id: int, lesson_id: int) -> bool:
    """Record a completion. Idempotent: returns True only when a new row was created."""
    existing = (
        db.query(LessonCompletion)
        .filter(
            LessonCompletion.student_id == student_id,
            LessonCompletion.lesson_id == lesson_id,
        )
        .first()
    )
    if existing:
        return False
    db.add(LessonCompletion(student_id=student_id, lesson_id=lesson_id))
    try:
        db.commit()
    except IntegrityError:
        # A concurrent request already recorded it; the unique constraint kept one row.
        db.rollback()
        return False
    return True


def completed_lesson_ids(db: Session, student_id: int, course_id: int) -> list:
    rows = (
        db.query(LessonCompletion.lesson_id)
        .join(Lesson, Lesson.id == LessonCompletion.lesson_id)
        .filter(LessonCompletion.student_id == student_id, Lesson.course_id == course_id)
        .all()
    )
    return [r[0] for r in rows]


def course_progress(db: Session, student_id: int, course_id: int) -> dict:
    total = db.query(Lesson).filter(Lesson.course_id == course_id).count()
    done = len(completed_lesson_ids(db, student_id, course_id))
    percent = int(round(done * 100 / total)) if total else 0
    return {"completed_items": done, "total_items": total, "percent": percent}
