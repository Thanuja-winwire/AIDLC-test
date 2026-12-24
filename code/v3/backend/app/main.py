from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import config
from app.database import init_db
from app.routers import auth, decisions, options, outcomes, versions
from app.services import ServiceError


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Decision Journal", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"],
)


@app.exception_handler(ServiceError)
async def service_error(_: Request, exc: ServiceError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.message})


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    """Field-level messages: {"detail": "...", "fields": {"title": "..."}}"""
    fields = {}
    for err in exc.errors():
        loc = [str(p) for p in err["loc"] if p not in ("body", "query", "path")]
        msg = err["msg"].removeprefix("Value error, ")
        fields[".".join(loc) or "request"] = msg
    first = next(iter(fields.values()), "Invalid request")
    return JSONResponse(status_code=422, content={"detail": first, "fields": fields})


@app.get("/api/health")
def health():
    return {"status": "ok"}


for r in (auth.router, decisions.router, options.router, outcomes.router, versions.router):
    app.include_router(r)
