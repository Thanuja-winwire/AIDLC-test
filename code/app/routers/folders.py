from fastapi import APIRouter, Depends, Response

from app.db import get_db
from app.schemas import FolderIn
from app.services import folder_service

router = APIRouter(prefix="/api/folders", tags=["folders"])


@router.get("")
def list_folders(conn=Depends(get_db)):
    return folder_service.list_folders(conn)


@router.post("", status_code=201)
def create_folder(data: FolderIn, conn=Depends(get_db)):
    return folder_service.create(conn, data.name)


@router.put("/{folder_id}")
def rename_folder(folder_id: int, data: FolderIn, conn=Depends(get_db)):
    return folder_service.rename(conn, folder_id, data.name)


@router.delete("/{folder_id}", status_code=204)
def delete_folder(folder_id: int, conn=Depends(get_db)):
    folder_service.delete(conn, folder_id)
    return Response(status_code=204)
