
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import get_engine
from app.schemas.health import (
    DatabaseHealthResponse,
    ErrorResponse,
    HealthResponse,
)


router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Checks whether the ME009 API is running.",
)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get(
    "/health/db",
    response_model=DatabaseHealthResponse,
    responses={
        503: {
            "model": ErrorResponse,
            "description": "Database is unavailable.",
        }
    },
    summary="Database Health Check",
    description="Checks connectivity to the PostgreSQL database.",
)
def database_health_check() -> DatabaseHealthResponse:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except (SQLAlchemyError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from None

    return DatabaseHealthResponse(
        status="ok",
        database="connected",
    )
