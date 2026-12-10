"""Tag persistence."""
import sqlite3
from typing import Dict, List


def get_or_create(conn: sqlite3.Connection, name: str) -> int:
    row = conn.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()
    if row:
        return row["id"]
    cur = conn.execute("INSERT INTO tags (name) VALUES (?)", (name,))
    return cur.lastrowid


def all_with_counts(conn: sqlite3.Connection) -> List[dict]:
    rows = conn.execute(
        """SELECT t.id, t.name, COUNT(bt.bookmark_id) AS usage_count
           FROM tags t LEFT JOIN bookmark_tags bt ON bt.tag_id = t.id
           GROUP BY t.id ORDER BY t.name"""
    ).fetchall()
    return [dict(r) for r in rows]


def tags_for(conn: sqlite3.Connection, bookmark_ids: List[int]) -> Dict[int, List[str]]:
    result: Dict[int, List[str]] = {bid: [] for bid in bookmark_ids}
    if not bookmark_ids:
        return result
    placeholders = ",".join("?" for _ in bookmark_ids)
    rows = conn.execute(
        f"""SELECT bt.bookmark_id, t.name FROM bookmark_tags bt
            JOIN tags t ON t.id = bt.tag_id
            WHERE bt.bookmark_id IN ({placeholders}) ORDER BY t.name""",
        bookmark_ids,
    ).fetchall()
    for r in rows:
        result[r["bookmark_id"]].append(r["name"])
    return result
