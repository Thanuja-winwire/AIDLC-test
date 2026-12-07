from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_roles
from ..models import Assignment, Course, Submission, User
from ..schemas import AssignmentCreate, AssignmentOut, AssignmentUpdate, SubmissionOut
from ..services import storage_service

router = APIRouter(tags=["assignments"])


def _naive_utc(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _get_assignment(db: Session, assignment_id: int) -> Assignment:
    assignment = db.get(Assignment, assignment_id)
    if assignment is None:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return assignment


def _ensure_manager(user: User, course: Course) -> None:
    if user.role != "admin" and course.instructor_id != user.id:
        raise HTTPException(status_code=403, detail="Forbidden")


def _submission_out(s: Submission) -> SubmissionOut:
    return SubmissionOut(
        id=s.id,
        assignment_id=s.assignment_id,
        student_id=s.student_id,
        student_name=s.student.name if s.student else None,
        text_content=s.text_content,
        original_filename=s.original_filename,
        has_file=bool(s.file_path),
        submitted_at=s.submitted_at,
        grade=s.grade,
        feedback=s.feedback,
    )


@router.post("/courses/{course_id}/assignments", response_model=AssignmentOut, status_code=201)
def create_assignment(
    course_id: int,
    body: AssignmentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("instructor", "admin")),
):
    course = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    _ensure_manager(user, course)
    if not body.title.strip():
        raise HTTPException(status_code=400, detail="Title is required")
    assignment = Assignment(
        course_id=course_id,
        title=body.title.strip(),
        description=body.description,
        due_date=_naive_utc(body.due_date),
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.get("/courses/{course_id}/assignments", response_model=List[AssignmentOut])
def list_assignments(
    course_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if db.get(Course, course_id) is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return (
        db.query(Assignment)
        .filter(Assignment.course_id == course_id)
        .order_by(Assignment.due_date, Assignment.id)
        .all()
    )


@router.get("/assignments/{assignment_id}", response_model=AssignmentOut)
def get_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _get_assignment(db, assignment_id)


@router.patch("/assignments/{assignment_id}", response_model=AssignmentOut)
def update_assignment(
    assignment_id: int,
    body: AssignmentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("instructor", "admin")),
):
    assignment = _get_assignment(db, assignment_id)
    _ensure_manager(user, assignment.course)
    if body.title is not None:
        if not body.title.strip():
            raise HTTPException(status_code=400, detail="Title is required")
        assignment.title = body.title.strip()
    if body.description is not None:
        assignment.description = body.description
    if body.due_date is not None:
        assignment.due_date = _naive_utc(body.due_date)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.delete("/assignments/{assignment_id}", status_code=204)
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("instructor", "admin")),
):
    assignment = _get_assignment(db, assignment_id)
    _ensure_manager(user, assignment.course)
    db.delete(assignment)
    db.commit()


@router.post("/assignments/{assignment_id}/submissions", response_model=SubmissionOut, status_code=201)
async def submit_assignment(
    assignment_id: int,
    text_content: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("student")),
):
    assignment = _get_assignment(db, assignment_id)
    has_text = bool(text_content and text_content.strip())
    has_file = file is not None and bool(file.filename)
    if not has_text and not has_file:
        raise HTTPException(status_code=400, detail="Provide a file or text")
    if _now() > assignment.due_date:
        raise HTTPException(status_code=403, detail="Due date passed")

    file_path = original = None
    if has_file:
        file_path, original = await storage_service.save_assignment_file(assignment_id, file)

    # One submission per student: a resubmission before the due date replaces the previous one.
    submission = (
        db.query(Submission)
        .filter(Submission.assignment_id == assignment_id, Submission.student_id == user.id)
        .first()
    )
    if submission is None:
        submission = Submission(assignment_id=assignment_id, student_id=user.id)
        db.add(submission)
    submission.text_content = text_content.strip() if has_text else None
    submission.file_path = file_path
    submission.original_filename = original
    submission.submitted_at = _now()
    db.commit()
    db.refresh(submission)
    return _submission_out(submission)


@router.get("/assignments/{assignment_id}/submissions", response_model=List[SubmissionOut])
def list_submissions(
    assignment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    assignment = _get_assignment(db, assignment_id)
    query = db.query(Submission).filter(Submission.assignment_id == assignment_id)
    if user.role == "student":
        query = query.filter(Submission.student_id == user.id)
    else:
        _ensure_manager(user, assignment.course)
    return [_submission_out(s) for s in query.order_by(Submission.submitted_at.desc()).all()]


@router.get("/submissions/{submission_id}/download")
def download_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    submission = db.get(Submission, submission_id)
    if submission is None or not submission.file_path:
        raise HTTPException(status_code=404, detail="File not found")
    if user.role == "student":
        if submission.student_id != user.id:
            raise HTTPException(status_code=403, detail="Forbidden")
    else:
        _ensure_manager(user, submission.assignment.course)
    path = storage_service.resolve_path(submission.file_path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, filename=submission.original_filename or path.name)
