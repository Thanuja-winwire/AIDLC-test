import os
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from ..config import settings

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".zip", ".png", ".jpg", ".jpeg"}


def _root() -> Path:
    return Path(settings.STORAGE_DIR)


async def save_assignment_file(assignment_id: int, upload: UploadFile) -> tuple:
    """Validate type/size and store under STORAGE_DIR/assignments/<id>/ with a random name.

    Returns (relative_path, original_filename).
    """
    original = os.path.basename(upload.filename or "")
    ext = os.path.splitext(original)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    data = await upload.read(settings.MAX_UPLOAD_BYTES + 1)
    if len(data) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File too large")

    rel = Path("assignments") / str(assignment_id) / f"{uuid.uuid4().hex}{ext}"
    dest = _root() / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return rel.as_posix(), original


def resolve_path(relative_path: str) -> Path:
    root = _root().resolve()
    path = (root / relative_path).resolve()
    if root not in path.parents:
        raise HTTPException(status_code=404, detail="File not found")
    return path
