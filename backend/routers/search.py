from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from backend.core.enricher import FilmEnricher
from backend.routers._shared import raise_http
from backend.services.spotify import SpotifyClient

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/film")
def search_film(q: str = Query(min_length=1), limit: int = Query(default=8, ge=1, le=20)):
    try:
        return {"results": FilmEnricher().search_film(q, limit=limit)}
    except Exception as exc:
        raise_http(exc)


@router.get("/song")
def search_song(q: str = Query(min_length=1), artist: str | None = None):
    try:
        track = SpotifyClient().search_track(q, artist)
        return {"results": [track] if track else []}
    except Exception as exc:
        raise_http(exc)

