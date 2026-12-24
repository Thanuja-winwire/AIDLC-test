import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+$")


def clean(value, label: str, max_len: int, required: bool):
    """Trim text (BR-6) and enforce required/length rules (BR-5)."""
    if value is None:
        if required:
            raise ValueError(f"{label} is required")
        return None
    if not isinstance(value, str):
        raise ValueError(f"{label} must be text")
    value = value.strip()
    if required and not value:
        raise ValueError(f"{label} is required")
    if len(value) > max_len:
        raise ValueError(f"{label} must be at most {max_len} characters")
    return value


class RegisterIn(BaseModel):
    email: str
    password: str

    @field_validator("email", mode="before")
    @classmethod
    def _email(cls, v):
        v = clean(v, "Email", 320, True).lower()
        if not EMAIL_RE.match(v):
            raise ValueError("Enter a valid email address")
        return v

    @field_validator("password", mode="before")
    @classmethod
    def _password(cls, v):
        if not isinstance(v, str) or len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if len(v) > 200:
            raise ValueError("Password must be at most 200 characters")
        return v


class LoginIn(BaseModel):
    email: str
    password: str


class DecisionIn(BaseModel):
    title: str
    description: Optional[str] = ""

    @field_validator("title", mode="before")
    @classmethod
    def _title(cls, v):
        return clean(v, "Title", 200, True)

    @field_validator("description", mode="before")
    @classmethod
    def _desc(cls, v):
        return clean(v, "Description", 5000, False) or ""


class DecisionUpdateIn(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

    @field_validator("title", mode="before")
    @classmethod
    def _title(cls, v):
        return None if v is None else clean(v, "Title", 200, True)

    @field_validator("description", mode="before")
    @classmethod
    def _desc(cls, v):
        return None if v is None else (clean(v, "Description", 5000, False) or "")


class OptionIn(BaseModel):
    name: str
    notes: Optional[str] = ""

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, v):
        return clean(v, "Option name", 200, True)

    @field_validator("notes", mode="before")
    @classmethod
    def _notes(cls, v):
        return clean(v, "Notes", 2000, False) or ""


class OptionUpdateIn(BaseModel):
    name: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, v):
        return None if v is None else clean(v, "Option name", 200, True)

    @field_validator("notes", mode="before")
    @classmethod
    def _notes(cls, v):
        return None if v is None else (clean(v, "Notes", 2000, False) or "")


def _weight(v):
    if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 5:
        raise ValueError("Weight must be a whole number from 1 to 5")  # BR-7
    return v


class ItemIn(BaseModel):
    type: Literal["pro", "con"]
    text: str
    weight: int

    @field_validator("text", mode="before")
    @classmethod
    def _text(cls, v):
        return clean(v, "Text", 300, True)

    @field_validator("weight", mode="before")
    @classmethod
    def _w(cls, v):
        return _weight(v)


class ItemUpdateIn(BaseModel):
    type: Optional[Literal["pro", "con"]] = None
    text: Optional[str] = None
    weight: Optional[int] = None

    @field_validator("text", mode="before")
    @classmethod
    def _text(cls, v):
        return None if v is None else clean(v, "Text", 300, True)

    @field_validator("weight", mode="before")
    @classmethod
    def _w(cls, v):
        return None if v is None else _weight(v)


class FinalizeIn(BaseModel):
    option_id: int
    rationale: Optional[str] = ""

    @field_validator("rationale", mode="before")
    @classmethod
    def _r(cls, v):
        return clean(v, "Rationale", 2000, False) or ""


class OutcomeIn(BaseModel):
    note: str
    rating: Literal["good", "neutral", "bad"]

    @field_validator("note", mode="before")
    @classmethod
    def _note(cls, v):
        return clean(v, "Outcome note", 2000, True)


class RestoreIn(BaseModel):
    """Optional body for restore (v3). Omitting it behaves as in v2."""

    expected_version: Optional[int] = Field(default=None, ge=1)
