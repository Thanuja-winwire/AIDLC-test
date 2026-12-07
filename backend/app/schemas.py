from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    content_type: str
    size_bytes: int


class LessonCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    video_url: Optional[str] = None
    position: Optional[int] = Field(default=None, ge=1)


class LessonUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    video_url: Optional[str] = None
    position: Optional[int] = Field(default=None, ge=1)


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    course_id: int
    title: str
    content: str
    video_url: Optional[str] = None
    position: int
    attachments: List[AttachmentOut] = []
    completed: bool = False
