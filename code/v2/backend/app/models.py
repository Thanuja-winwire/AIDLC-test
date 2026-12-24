from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Decision(Base):
    __tablename__ = "decisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(10), default="Draft")  # Draft | Decided
    final_option_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rationale: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    options: Mapped[list["Option"]] = relationship(
        back_populates="decision", cascade="all, delete-orphan", order_by="Option.position, Option.id"
    )
    outcome: Mapped["Outcome | None"] = relationship(
        back_populates="decision", cascade="all, delete-orphan", uselist=False
    )

    @property
    def display_status(self) -> str:
        if self.status == "Decided" and self.outcome is not None:
            return "Reviewed"
        return self.status


class Option(Base):
    __tablename__ = "options"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    decision_id: Mapped[int] = mapped_column(ForeignKey("decisions.id"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    notes: Mapped[str] = mapped_column(Text, default="")
    position: Mapped[int] = mapped_column(Integer, default=0)

    decision: Mapped[Decision] = relationship(back_populates="options")
    items: Mapped[list["ProCon"]] = relationship(
        back_populates="option", cascade="all, delete-orphan", order_by="ProCon.id"
    )


class ProCon(Base):
    __tablename__ = "pro_cons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    option_id: Mapped[int] = mapped_column(ForeignKey("options.id"), index=True)
    type: Mapped[str] = mapped_column(String(3))  # pro | con
    text: Mapped[str] = mapped_column(String(300))
    weight: Mapped[int] = mapped_column(Integer)

    option: Mapped[Option] = relationship(back_populates="items")


class Outcome(Base):
    __tablename__ = "outcomes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    decision_id: Mapped[int] = mapped_column(ForeignKey("decisions.id"), unique=True)
    note: Mapped[str] = mapped_column(Text)
    rating: Mapped[str] = mapped_column(String(7))  # good | neutral | bad
    reviewed_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    decision: Mapped[Decision] = relationship(back_populates="outcome")
