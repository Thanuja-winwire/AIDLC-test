import os
import re
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app import config

ALLOWED_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx",
    ".txt", ".md", ".csv", ".png", ".jpg", ".jpeg", ".gif", ".zip",
}


def sanitize_filename(name: str) -> str:
    """Strip any path components and unsafe characters from a client filename."""
    base = (name or "").replace("\\", "/").split("/")[-1]
    base = re.sub(r"[^A-Za-z0-9._ -]", "_", base).strip(" .")
    return base or "file"


def _storage_dir() -> Path:
    path = Path(config.STORAGE_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


async def save_upload(file: UploadFile) -> dict:
    """Validate type and size, then store under a random name. Returns metadata."""
    filename = sanitize_filename(file.filename or "")
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File type '{ext or 'unknown'}' is not allowed")

    data = await file.read(config.MAX_UPLOAD_BYTES + 1)
    if len(data) > config.MAX_UPLOAD_BYTES:
        limit_mb = config.MAX_UPLOAD_BYTES // (1024 * 1024)
        raise HTTPException(status_code=413, detail=f"File exceeds the {limit_mb} MB limit")

    stored_path = _storage_dir() / f"{uuid.uuid4().hex}{ext}"
    stored_path.write_bytes(data)
    return {
        "filename": filename,
        "stored_path": str(stored_path),
        "content_type": file.content_type or "application/octet-stream",
        "size_bytes": len(data),
    }


def delete_stored(stored_path: str) -> None:
    try:
        os.remove(stored_path)
    except OSError:
        pass


async def save_assignment_file(assignment_id: int, upload: UploadFile) -> tuple:
    """Validate type/size and store under STORAGE_DIR/assignments/<id>/ with a random name.

    Returns (relative_path, original_filename).
    """
    original = sanitize_filename(upload.filename or "")
    ext = os.path.splitext(original)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    data = await upload.read(config.MAX_UPLOAD_BYTES + 1)
    if len(data) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large")

    rel = Path("assignments") / str(assignment_id) / f"{uuid.uuid4().hex}{ext}"
    dest = _storage_dir() / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return rel.as_posix(), original


def resolve_path(relative_path: str) -> Path:
    root = _storage_dir().resolve()
    path = (root / relative_path).resolve()
    if root not in path.parents:
        raise HTTPException(status_code=404, detail="File not found")
    return path
