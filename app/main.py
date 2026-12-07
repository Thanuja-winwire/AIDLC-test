"""FastAPI application factory and book routes."""
from fastapi import APIRouter, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import models, services
from app.schemas import BookIn, BookOut

router = APIRouter(prefix="/api/books", tags=["books"])


@router.get("", response_model=list[BookOut])
def list_books():
    return services.list_books()


@router.post("", response_model=BookOut, status_code=201)
def create_book(payload: BookIn):
    return services.add_book(payload)


@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: int):
    return services.get_book(book_id)


@router.put("/{book_id}", response_model=BookOut)
def update_book(book_id: int, payload: BookIn):
    return services.edit_book(book_id, payload)


@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int):
    services.remove_book(book_id)
    return Response(status_code=204)


def _validation_message(exc: RequestValidationError) -> str:
    parts = []
    for err in exc.errors():
        loc = [str(p) for p in err["loc"] if p not in ("body", "query", "path")]
        field = ".".join(loc) or "request"
        parts.append(f"{field}: {err['msg']}")
    return "; ".join(parts)


def create_app(db_path: str | None = None) -> FastAPI:
    models.init_db(db_path)
    app = FastAPI(title="Book Catalogue")

    @app.exception_handler(services.NotFound)
    async def not_found_handler(request: Request, exc: services.NotFound):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={"detail": _validation_message(exc)})

    app.include_router(router)
    return app


app = create_app()
