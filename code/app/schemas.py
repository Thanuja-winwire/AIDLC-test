"""Request models. Validation rules live in the services so messages are consistent."""
from typing import List, Optional

from pydantic import BaseModel, Field


class BookmarkIn(BaseModel):
    url: str = ""
    title: str = ""
    description: str = ""
    folder_id: Optional[int] = None
    tags: List[str] = Field(default_factory=list)
    is_favorite: bool = False


class FavoriteIn(BaseModel):
    favorite: bool


class FolderIn(BaseModel):
    name: str = ""
