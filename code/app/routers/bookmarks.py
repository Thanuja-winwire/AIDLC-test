from typing import Optional

from fastapi import APIRouter, Depends, Response

from app.db import get_db
from app.schemas import BookmarkIn, FavoriteIn
from app.services import bookmark_service

router = APIRouter(prefix="/api/bookmarks", tags=["bookmarks"])


@router.get("")
def list_bookmarks(q: Optional[str] = None, folder_id: Optional[int] = None, unfiled: bool = False,
                   tag: Optional[str] = None, favorite: bool = False, conn=Depends(get_db)):
    return bookmark_service.list_bookmarks(conn, q, folder_id, unfiled, tag, favorite)


@router.post("", status_code=201)
def create_bookmark(data: BookmarkIn, conn=Depends(get_db)):
    item, duplicate = bookmark_service.create(conn, data)
    return {**item, "duplicate": duplicate}


@router.get("/{bookmark_id}")
def get_bookmark(bookmark_id: int, conn=Depends(get_db)):
    return bookmark_service.get(conn, bookmark_id)


@router.put("/{bookmark_id}")
def update_bookmark(bookmark_id: int, data: BookmarkIn, conn=Depends(get_db)):
    item, duplicate = bookmark_service.update(conn, bookmark_id, data)
    return {**item, "duplicate": duplicate}


@router.delete("/{bookmark_id}", status_code=204)
def delete_bookmark(bookmark_id: int, conn=Depends(get_db)):
    bookmark_service.delete(conn, bookmark_id)
    return Response(status_code=204)


@router.put("/{bookmark_id}/favorite")
def set_favorite(bookmark_id: int, data: FavoriteIn, conn=Depends(get_db)):
    return bookmark_service.set_favorite(conn, bookmark_id, data.favorite)
