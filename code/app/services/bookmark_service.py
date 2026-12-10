"""Bookmark business rules."""
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from urllib.parse import urlparse

from app.errors import NotFound, ValidationFailed
from app.repositories import bookmark_repo, folder_repo, tag_repo
from app.services import tag_service

MAX_URL = 2048
MAX_TITLE = 200
MAX_DESC = 2000


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _validate(conn, data) -> Tuple[str, str, str, Optional[int], List[str]]:
    url = (data.url or "").strip()
    if not url:
        raise ValidationFailed("URL is required", "url")
    if len(url) > MAX_URL:
        raise ValidationFailed(f"URL must be at most {MAX_URL} characters", "url")
    parsed = urlparse(url)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc or not parsed.hostname:
        raise ValidationFailed("URL must start with http:// or https:// and include a host", "url")
    title = (data.title or "").strip()
    if len(title) > MAX_TITLE:
        raise ValidationFailed(f"Title must be at most {MAX_TITLE} characters", "title")
    if not title:
        title = url
    description = (data.description or "").strip()
    if len(description) > MAX_DESC:
        raise ValidationFailed(f"Description must be at most {MAX_DESC} characters", "description")
    folder_id = data.folder_id
    if folder_id is not None and not folder_repo.get(conn, folder_id):
        raise ValidationFailed("Selected folder does not exist", "folder_id")
    tags = tag_service.normalize(data.tags)
    return url, title, description, folder_id, tags


def _apply_tags(conn, bookmark_id: int, tags: List[str]) -> None:
    ids = [tag_repo.get_or_create(conn, t) for t in tags]
    bookmark_repo.replace_tags(conn, bookmark_id, ids)


def create(conn, data) -> Tuple[dict, bool]:
    url, title, description, folder_id, tags = _validate(conn, data)
    duplicate = bool(bookmark_repo.exists_url(conn, url))
    bid = bookmark_repo.insert(conn, url, title, description, data.is_favorite, folder_id, _now())
    _apply_tags(conn, bid, tags)
    conn.commit()
    return bookmark_repo.get(conn, bid), duplicate


def get(conn, bookmark_id: int) -> dict:
    item = bookmark_repo.get(conn, bookmark_id)
    if not item:
        raise NotFound("Bookmark not found")
    return item


def update(conn, bookmark_id: int, data) -> Tuple[dict, bool]:
    get(conn, bookmark_id)
    url, title, description, folder_id, tags = _validate(conn, data)
    duplicate = bool(bookmark_repo.exists_url(conn, url, exclude_id=bookmark_id))
    bookmark_repo.update(conn, bookmark_id, url, title, description, data.is_favorite, folder_id, _now())
    _apply_tags(conn, bookmark_id, tags)
    conn.commit()
    return bookmark_repo.get(conn, bookmark_id), duplicate


def delete(conn, bookmark_id: int) -> None:
    get(conn, bookmark_id)
    bookmark_repo.delete(conn, bookmark_id)
    conn.commit()


def set_favorite(conn, bookmark_id: int, value: bool) -> dict:
    get(conn, bookmark_id)
    bookmark_repo.set_favorite(conn, bookmark_id, value, _now())
    conn.commit()
    return bookmark_repo.get(conn, bookmark_id)


def list_bookmarks(conn, q: Optional[str], folder_id: Optional[int], unfiled: bool,
                   tag: Optional[str], favorite: bool) -> List[dict]:
    q = (q or "").strip() or None
    tag = (tag or "").strip().lower() or None
    return bookmark_repo.find(conn, q=q, folder_id=folder_id, unfiled=unfiled, tag=tag, favorite=favorite)
