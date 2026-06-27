from __future__ import annotations

from fastapi import Header, HTTPException

from backend.services.errors import ServiceUnavailable, UpstreamError


def user_id_header(x_user_id: str | None = Header(default=None)) -> str:
    return x_user_id or "local-demo-user"


def raise_http(exc: Exception) -> None:
    if isinstance(exc, ServiceUnavailable):
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if isinstance(exc, UpstreamError):
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    raise HTTPException(status_code=500, detail=str(exc)) from exc

