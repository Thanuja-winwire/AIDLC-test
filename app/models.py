"""SQLite repository for books (sqlite3)."""
import os
import sqlite3
from pathlib import Path

_DEFAULT_DB = Path(__file__).resolve().parent.parent / "books.db"
_db_path: str = ""

_SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    genre TEXT NOT NULL,
    publication_date TEXT NOT NULL,
    borrowed INTEGER NOT NULL DEFAULT 0,
    borrower_name TEXT NULL,
    due_date TEXT NULL
)
"""


def resolve_db_path(path: str | None = None) -> str:
    """Explicit path wins, then the BOOKS_DB env var, then books.db in the code root."""
    return str(path or os.environ.get("BOOKS_DB") or _DEFAULT_DB)


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(_db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: str | None = None) -> None:
    """Create the books table if absent and remember the database path."""
    global _db_path
    _db_path = resolve_db_path(path)
    conn = _connect()
    try:
        conn.execute(_SCHEMA)
        conn.commit()
    finally:
        conn.close()


def _to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["borrowed"] = bool(d["borrowed"])
    return d


def list_books() -> list[dict]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT * FROM books ORDER BY title COLLATE NOCASE, id"
        ).fetchall()
        return [_to_dict(r) for r in rows]
    finally:
        conn.close()


def get_book(book_id: int) -> dict | None:
    conn = _connect()
    try:
        row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        return _to_dict(row) if row else None
    finally:
        conn.close()


def create_book(data: dict) -> dict:
    conn = _connect()
    try:
        cur = conn.execute(
            "INSERT INTO books (title, author, genre, publication_date) VALUES (?, ?, ?, ?)",
            (data["title"], data["author"], data["genre"], data["publication_date"]),
        )
        conn.commit()
        new_id = cur.lastrowid
    finally:
        conn.close()
    return get_book(new_id)


def update_book(book_id: int, data: dict) -> dict | None:
    """Update only the catalogue fields; borrowing fields are left untouched."""
    conn = _connect()
    try:
        cur = conn.execute(
            "UPDATE books SET title = ?, author = ?, genre = ?, publication_date = ? WHERE id = ?",
            (data["title"], data["author"], data["genre"], data["publication_date"], book_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            return None
    finally:
        conn.close()
    return get_book(book_id)


def delete_book(book_id: int) -> bool:
    conn = _connect()
    try:
        cur = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()
