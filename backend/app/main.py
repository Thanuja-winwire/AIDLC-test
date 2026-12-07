from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401  (registers tables)
from app.database import Base, engine
from app.routers import lessons


def create_app() -> FastAPI:
    app = FastAPI(title="LMS API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    Base.metadata.create_all(bind=engine)
    app.include_router(lessons.router, prefix="/api")
    return app


app = create_app()
