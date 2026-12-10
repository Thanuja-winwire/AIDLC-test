"""Bookmark persistence and search. All SQL is parameterized."""
import sqlite3
from typing import List, Optional

from app.repositories import tag_repo

_SELECT = """SELECT b.id, b.url, b.title, b.description, b.is_favorite, b.folder_id,
                    f.name AS folder_name, b.created_at, b.updated_at
             FROM bookmarks b LEFT JOIN folders f ON f.id = b.folder_id"""


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _hydrate(conn: sqlite3.Connection, rows) -> List[dict]:
    items = [dict(r) for r in rows]
    tags = tag_repo.tags_for(conn, [i["id"] for i in items])
    for item in items:
        item["is_favorite"] = bool(item["is_favorite"])
        item["tags"] = tags[item["id"]]
    return items


def insert(conn, url, title, description, is_favorite, folder_id, now) -> int:
    cur = conn.execute(
        """INSERT INTO bookmarks (url, title, description, is_favorite, folder_id, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (url, title, description, 1 if is_favorite else 0, folder_id, now, now),
    )
    return cur.lastrowid


def update(conn, bookmark_id, url, title, description, is_favorite, folder_id, now) -> None:
    conn.execute(
        """UPDATE bookmarks SET url = ?, title = ?, description = ?, is_favorite = ?,
           folder_id = ?, updated_at = ? WHERE id = ?""",
        (url, title, description, 1 if is_favorite else 0, folder_id, now, bookmark_id),
    )


def set_favorite(conn, bookmark_id: int, value: bool, now: str) -> None:
    conn.execute(
        "UPDATE bookmarks SET is_favorite = ?, updated_at = ? WHERE id = ?",
        (1 if value else 0, now, bookmark_id),
    )


def delete(conn, bookmark_id: int) -> None:
    conn.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,))


def get(conn, bookmark_id: int) -> Optional[dict]:
    rows = conn.execute(_SELECT + " WHERE b.id = ?", (bookmark_id,)).fetchall()
    items = _hydrate(conn, rows)
    return items[0] if items else None


def exists_url(conn, url: str, exclude_id: Optional[int] = None) -> List[int]:
    rows = conn.execute(
        "SELECT id FROM bookmarks WHERE url = ? AND id != ?",
        (url, exclude_id if exclude_id is not None else -1),
    ).fetchall()
    return [r["id"] for r in rows]


def replace_tags(conn, bookmark_id: int, tag_ids: List[int]) -> None:
    conn.execute("DELETE FROM bookmark_tags WHERE bookmark_id = ?", (bookmark_id,))
    for tag_id in tag_ids:
        conn.execute(
            "INSERT OR IGNORE INTO bookmark_tags (bookmark_id, tag_id) VALUES (?, ?)",
            (bookmark_id, tag_id),
        )


def find(conn, q: Optional[str] = None, folder_id: Optional[int] = None,
         unfiled: bool = False, tag: Optional[str] = None, favorite: bool = False) -> List[dict]:
    where: List[str] = []
    params: list = []
    if q:
        like = f"%{_escape_like(q)}%"
        where.append(
            "(b.title LIKE ? ESCAPE '\\' OR b.url LIKE ? ESCAPE '\\' OR b.description LIKE ? ESCAPE '\\' "
            "OR EXISTS (SELECT 1 FROM bookmark_tags bt JOIN tags t ON t.id = bt.tag_id "
            "WHERE bt.bookmark_id = b.id AND t.name LIKE ? ESCAPE '\\'))"
        )
        params.extend([like, like, like, like])
    if folder_id is not None:
        where.append("b.folder_id = ?")
        params.append(folder_id)
    if unfiled:
        where.append("b.folder_id IS NULL")
    if tag:
        where.append(
            "EXISTS (SELECT 1 FROM bookmark_tags bt JOIN tags t ON t.id = bt.tag_id "
            "WHERE bt.bookmark_id = b.id AND t.name = ?)"
        )
        params.append(tag)
    if favorite:
        where.append("b.is_favorite = 1")
    sql = _SELECT
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY b.created_at DESC, b.id DESC"
    return _hydrate(conn, conn.execute(sql, params).fetchall())
