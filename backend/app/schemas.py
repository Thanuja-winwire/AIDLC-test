"""Pydantic schemas (JSON keys are snake_case)."""
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
