"""Pydantic models for the books API."""
from datetime import date
from typing import Annotated, Optional

from pydantic import BaseModel, StringConstraints

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Author = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Genre = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class BookIn(BaseModel):
    title: Title
    author: Author
    genre: Genre
    publication_date: date


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    genre: str
    publication_date: str
    borrowed: bool
    availability: str
    borrower_name: Optional[str] = None
    due_date: Optional[str] = None
