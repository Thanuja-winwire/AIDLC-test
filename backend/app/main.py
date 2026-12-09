import importlib

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, engine
from app.core.errors import register_error_handlers

# Feature routers, one per story. A module that does not exist yet (its story
# is not merged) is skipped; any other import error is raised.
ROUTER_MODULES = ["app.auth.router", "app.courses.router", "app.certificates.router"]


def _include_feature_routers(api: APIRouter) -> None:
    for name in ROUTER_MODULES:
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as exc:
            if exc.name and name.startswith(exc.name):
                continue
            raise
        api.include_router(module.router)


def create_app() -> FastAPI:
    from app import models  # noqa: F401  (register tables)

    Base.metadata.create_all(bind=engine)
    app = FastAPI(title="Learning Management System")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)

    api = APIRouter(prefix="/api")

    @api.get("/health")
    def health():
        return {"status": "ok"}

    _include_feature_routers(api)
    app.include_router(api)
    return app


app = create_app()
