"""Course progress: completed items / total items x 100.

Items are the lessons, quizzes and assignments of a course. A lesson counts when
the student marked it complete, a quiz once they have attempted it, and an
assignment once they have submitted it.
"""
from typing import Dict, List

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models
from ..models import Lesson, LessonCompletion


def _percent(completed: int, total: int) -> int:
    if total <= 0:
        return 0
    return round(completed * 100 / total)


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


def compute_progress(db: Session, student_id: int, course_id: int) -> Dict:
    lesson_ids = [row[0] for row in db.query(models.Lesson.id).filter(models.Lesson.course_id == course_id)]
    quiz_ids = [row[0] for row in db.query(models.Quiz.id).filter(models.Quiz.course_id == course_id)]
    assignment_ids = [
        row[0] for row in db.query(models.Assignment.id).filter(models.Assignment.course_id == course_id)
    ]

    completed_lessons: List[int] = []
    if lesson_ids:
        completed_lessons = sorted(
            row[0]
            for row in db.query(models.LessonCompletion.lesson_id)
            .filter(
                models.LessonCompletion.student_id == student_id,
                models.LessonCompletion.lesson_id.in_(lesson_ids),
            )
            .distinct()
        )

    attempted_quizzes = 0
    if quiz_ids:
        attempted_quizzes = (
            db.query(models.QuizAttempt.quiz_id)
            .filter(models.QuizAttempt.student_id == student_id, models.QuizAttempt.quiz_id.in_(quiz_ids))
            .distinct()
            .count()
        )

    submitted_assignments = 0
    if assignment_ids:
        submitted_assignments = (
            db.query(models.Submission.assignment_id)
            .filter(
                models.Submission.student_id == student_id,
                models.Submission.assignment_id.in_(assignment_ids),
            )
            .distinct()
            .count()
        )

    total = len(lesson_ids) + len(quiz_ids) + len(assignment_ids)
    completed = len(completed_lessons) + attempted_quizzes + submitted_assignments
    return {
        "completed_items": completed,
        "total_items": total,
        "percent": _percent(completed, total),
        "completed_lesson_ids": completed_lessons,
    }


def course_progress(db: Session, student_id: int, course_id: int) -> dict:
    """Summary used by the lesson-complete endpoint (now counts lessons, quizzes and assignments)."""
    full = compute_progress(db, student_id, course_id)
    return {
        "completed_items": full["completed_items"],
        "total_items": full["total_items"],
        "percent": full["percent"],
    }


def course_student_progress(db: Session, course_id: int) -> List[Dict]:
    enrollments = (
        db.query(models.Enrollment)
        .filter(models.Enrollment.course_id == course_id)
        .order_by(models.Enrollment.id)
        .all()
    )
    return [
        {
            "student_id": e.student_id,
            "name": e.student.name,
            "percent": compute_progress(db, e.student_id, course_id)["percent"],
        }
        for e in enrollments
    ]
