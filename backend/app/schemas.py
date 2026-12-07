"""Pydantic schemas (JSON keys are snake_case)."""
from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str
    is_active: bool = True


class UserUpdate(BaseModel):
    role: Optional[Literal["student", "instructor", "admin"]] = None
    is_active: Optional[bool] = None


class AdminStats(BaseModel):
    users: int
    courses: int
    enrollments: int
    certificates: int


class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str = ""
    category: str = ""
    status: str
    instructor_id: int
    instructor_name: Optional[str] = None
    created_at: Optional[datetime] = None


class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    content_type: Optional[str] = None
    size_bytes: Optional[int] = None


class LessonCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    video_url: Optional[str] = None
    position: Optional[int] = Field(default=None, ge=1)

    @field_validator("video_url")
    @classmethod
    def _video_url_http(cls, v):
        if v is None or v == "":
            return None
        if not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("video_url must be an http(s) link")
        return v


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    course_id: int
    title: str
    content: Optional[str] = ""
    video_url: Optional[str] = None
    position: int


class LessonDetail(LessonOut):
    attachments: List[AttachmentOut] = []
    completed: bool = False


class ProgressOut(BaseModel):
    completed_items: int
    total_items: int
    percent: int


class CompleteOut(BaseModel):
    progress: ProgressOut
    certificate_code: Optional[str] = None


class AssignmentCreate(BaseModel):
    title: str
    description: str = ""
    due_date: datetime


class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None


class AssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    course_id: int
    title: str
    description: Optional[str] = ""
    due_date: datetime


class SubmissionOut(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    student_name: Optional[str] = None
    text_content: Optional[str] = None
    original_filename: Optional[str] = None
    has_file: bool = False
    submitted_at: Optional[datetime] = None
    grade: Optional[int] = None
    feedback: Optional[str] = None


class ProgressOut(BaseModel):
    completed_items: int
    total_items: int
    percent: int
    completed_lesson_ids: List[int] = []


class StudentProgressOut(BaseModel):
    student_id: int
    name: str
    percent: int
