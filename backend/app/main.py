from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models  # noqa: F401  (registers tables on Base)
from .database import Base, engine
from .routers import assignments, courses, lessons, progress


def create_app() -> FastAPI:
    app = FastAPI(title="LMS API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    Base.metadata.create_all(bind=engine)
    app.include_router(courses.router, prefix="/api")
    app.include_router(lessons.router, prefix="/api")
    app.include_router(assignments.router, prefix="/api")
    app.include_router(progress.router, prefix="/api")
    return app


app = create_app()
