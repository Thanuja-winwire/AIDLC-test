import uuid

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import DATABASE_URL


class Base(DeclarativeBase):
    pass


_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def _ensure_option_stable_id() -> None:
    """Add options.stable_id to an existing database and backfill it (idempotent)."""
    insp = inspect(engine)
    if "options" not in insp.get_table_names():
        return
    cols = {c["name"] for c in insp.get_columns("options")}
    with engine.begin() as conn:
        if "stable_id" not in cols:
            conn.execute(text("ALTER TABLE options ADD COLUMN stable_id VARCHAR(36)"))
        rows = conn.execute(text("SELECT id FROM options WHERE stable_id IS NULL OR stable_id = ''")).fetchall()
        for (oid,) in rows:
            conn.execute(
                text("UPDATE options SET stable_id = :s WHERE id = :i"), {"s": str(uuid.uuid4()), "i": oid}
            )


def init_db() -> None:
    from app import models  # noqa: F401  (register tables)

    Base.metadata.create_all(bind=engine)
    _ensure_option_stable_id()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
