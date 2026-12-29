"""Plan2BIM AI FastAPI application entrypoint."""

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.api.v1.health import health_check
from app.api.v1.router import api_router
from app.config import get_settings
from app.database import get_db
from app.schemas import HealthResponse

settings = get_settings()
settings.validate_production_secrets()

app = FastAPI(
    title="Plan2BIM AI API",
    description=(
        "AI-assisted architectural drawing conversion platform. "
        "Milestone 1: Authentication, Organization RBAC, Projects, and Drawing Upload."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response

app.include_router(api_router)


@app.get("/health", response_model=HealthResponse, tags=["health"])
def root_health(db: Session = Depends(get_db)) -> HealthResponse:
    return health_check(db)
