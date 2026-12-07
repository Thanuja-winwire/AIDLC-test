from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import relationship

from app.database import Base


def _now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    email = Column(Text, unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role = Column(Text, nullable=False, default="student")  # admin|instructor|student
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=_now)


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True)
    title = Column(Text, nullable=False)
    description = Column(Text, default="")
    category = Column(Text, default="")
    status = Column(Text, nullable=False, default="draft")  # draft|published
    instructor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=_now)

    lessons = relationship(
        "Lesson", back_populates="course", cascade="all, delete-orphan", order_by="Lesson.position"
    )


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    title = Column(Text, nullable=False)
    content = Column(Text, default="")
    video_url = Column(Text, nullable=True)
    position = Column(Integer, nullable=False, default=1)

    course = relationship("Course", back_populates="lessons")
    attachments = relationship(
        "Attachment", back_populates="lesson", cascade="all, delete-orphan", order_by="Attachment.id"
    )


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    filename = Column(Text, nullable=False)
    stored_path = Column(Text, nullable=False)
    content_type = Column(Text, default="application/octet-stream")
    size_bytes = Column(Integer, nullable=False, default=0)

    lesson = relationship("Lesson", back_populates="attachments")
