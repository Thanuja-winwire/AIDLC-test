"""Folder business rules."""
from datetime import datetime, timezone
from typing import List

from app.errors import Conflict, NotFound, ValidationFailed
from app.repositories import folder_repo

MAX_NAME = 50


def _clean(name: str) -> str:
    name = (name or "").strip()
    if not name:
        raise ValidationFailed("Folder name is required", "name")
    if len(name) > MAX_NAME:
        raise ValidationFailed(f"Folder name must be at most {MAX_NAME} characters", "name")
    return name


def list_folders(conn) -> List[dict]:
    return folder_repo.all_with_counts(conn)


def create(conn, name: str) -> dict:
    name = _clean(name)
    if folder_repo.name_exists(conn, name):
        raise Conflict("A folder with this name already exists", "name")
    now = datetime.now(timezone.utc).isoformat()
    folder_id = folder_repo.insert(conn, name, now)
    conn.commit()
    return folder_repo.get(conn, folder_id)


def rename(conn, folder_id: int, name: str) -> dict:
    if not folder_repo.get(conn, folder_id):
        raise NotFound("Folder not found")
    name = _clean(name)
    if folder_repo.name_exists(conn, name, exclude_id=folder_id):
        raise Conflict("A folder with this name already exists", "name")
    folder_repo.rename(conn, folder_id, name)
    conn.commit()
    return folder_repo.get(conn, folder_id)


def delete(conn, folder_id: int) -> None:
    if not folder_repo.get(conn, folder_id):
        raise NotFound("Folder not found")
    folder_repo.delete(conn, folder_id)
    conn.commit()
