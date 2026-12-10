"""FastAPI application: JSON API under /api, static frontend at /."""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.db import init_schema
from app.errors import AppError
from app.routers import bookmarks, folders, tags

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Bookmark Manager")


@app.on_event("startup")
def _startup() -> None:
    init_schema()


@app.exception_handler(AppError)
async def _app_error(_: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message, "field": exc.field})


@app.exception_handler(RequestValidationError)
async def _validation_error(_: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": "Invalid request", "field": None})


app.include_router(bookmarks.router)
app.include_router(folders.router)
app.include_router(tags.router)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
