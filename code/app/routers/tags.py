from fastapi import APIRouter, Depends

from app.db import get_db
from app.services import tag_service

router = APIRouter(prefix="/api/tags", tags=["tags"])


@router.get("")
def list_tags(conn=Depends(get_db)):
    return tag_service.list_with_counts(conn)
