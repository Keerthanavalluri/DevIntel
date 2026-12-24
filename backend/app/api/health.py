"""Liveness of the API process and connectivity to PostgreSQL."""

from typing import Literal

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.db import check_database

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database: Literal["ok", "unavailable"]


@router.get("/health")
def health(request: Request) -> JSONResponse:
    database_ok = check_database(request.app.state.engine)
    payload = HealthResponse(
        status="ok" if database_ok else "degraded",
        database="ok" if database_ok else "unavailable",
    )
    return JSONResponse(
        status_code=200 if database_ok else 503,
        content=payload.model_dump(),
    )
