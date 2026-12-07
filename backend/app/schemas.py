"""Pydantic schemas (JSON keys are snake_case)."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: str
    status: str
    instructor_id: int
    instructor_name: Optional[str] = None
    created_at: Optional[datetime] = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str


class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    content_type: Optional[str] = None
    size_bytes: Optional[int] = None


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
    content_type: str
    size_bytes: int
class LessonCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    position: Optional[int] = Field(default=None, ge=1)
class LessonUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    position: Optional[int] = Field(default=None, ge=1)
    content: str
