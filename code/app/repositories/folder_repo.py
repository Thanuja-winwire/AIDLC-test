"""Folder persistence."""
import sqlite3
from typing import List, Optional


def all_with_counts(conn: sqlite3.Connection) -> List[dict]:
    rows = conn.execute(
        """SELECT f.id, f.name, f.created_at, COUNT(b.id) AS bookmark_count
           FROM folders f LEFT JOIN bookmarks b ON b.folder_id = f.id
           GROUP BY f.id ORDER BY f.name COLLATE NOCASE"""
    ).fetchall()
    return [dict(r) for r in rows]


def get(conn: sqlite3.Connection, folder_id: int) -> Optional[dict]:
    row = conn.execute(
        """SELECT f.id, f.name, f.created_at,
                  (SELECT COUNT(*) FROM bookmarks b WHERE b.folder_id = f.id) AS bookmark_count
           FROM folders f WHERE f.id = ?""",
        (folder_id,),
    ).fetchone()
    return dict(row) if row else None


def insert(conn: sqlite3.Connection, name: str, now: str) -> int:
    cur = conn.execute("INSERT INTO folders (name, created_at) VALUES (?, ?)", (name, now))
    return cur.lastrowid


def rename(conn: sqlite3.Connection, folder_id: int, name: str) -> None:
    conn.execute("UPDATE folders SET name = ? WHERE id = ?", (name, folder_id))


def delete(conn: sqlite3.Connection, folder_id: int) -> None:
    conn.execute("UPDATE bookmarks SET folder_id = NULL WHERE folder_id = ?", (folder_id,))
    conn.execute("DELETE FROM folders WHERE id = ?", (folder_id,))


def name_exists(conn: sqlite3.Connection, name: str, exclude_id: Optional[int] = None) -> bool:
    row = conn.execute(
        "SELECT id FROM folders WHERE name = ? COLLATE NOCASE AND id != ?",
        (name, exclude_id if exclude_id is not None else -1),
    ).fetchone()
    return row is not None
