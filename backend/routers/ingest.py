from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.enricher import FilmEnricher
from backend.core.mood_mapper import MoodMapper
from backend.core.taste_engine import list_from_letterboxd, synthesise_profile
from backend.routers._shared import raise_http
from backend.services.groq_client import GroqClient

router = APIRouter(prefix="/ingest", tags=["ingest"])


class SongIngestRequest(BaseModel):
    song_name: str | None = None
    song_artist: str | None = None
    spotify_track_id: str | None = None
    spotify_playlist_url: str | None = None


class FilmIngestRequest(BaseModel):
    tmdb_id: int | None = None
    imdb_id: str | None = None
    title: str | None = None


class ListIngestRequest(BaseModel):
    film_list: list[str] | None = None
    letterboxd_csv: str | None = None


class NegativeIngestRequest(BaseModel):
    tmdb_id: int | None = None
    imdb_id: str | None = None
    reason_text: str | None = None


@router.post("/song")
def ingest_song(payload: SongIngestRequest):
    try:
        mapper = MoodMapper()
        if payload.spotify_playlist_url:
            return mapper.playlist_to_mood(payload.spotify_playlist_url)
        if not payload.song_name:
            raise ValueError("song_name required unless spotify_playlist_url provided")
        return mapper.song_to_mood(payload.song_name, payload.song_artist, payload.spotify_track_id)
    except Exception as exc:
        raise_http(exc)


@router.post("/film")
def ingest_film(payload: FilmIngestRequest):
    try:
        enricher = FilmEnricher()
        if payload.tmdb_id:
            return enricher.get_or_enrich(payload.tmdb_id)
        if payload.imdb_id:
            return enricher.get_or_enrich_by_imdb(payload.imdb_id)
        if payload.title:
            film = enricher.search_and_enrich(payload.title)
            if not film:
                raise ValueError("film not found")
            return film
        raise ValueError("tmdb_id, imdb_id, or title required")
    except Exception as exc:
        raise_http(exc)


@router.post("/list")
def ingest_list(payload: ListIngestRequest):
    try:
        titles = payload.film_list or []
        if payload.letterboxd_csv:
            titles.extend(list_from_letterboxd(payload.letterboxd_csv))
        if not titles:
            raise ValueError("film_list or letterboxd_csv required")
        return synthesise_profile(titles)
    except Exception as exc:
        raise_http(exc)


@router.post("/negative")
def ingest_negative(payload: NegativeIngestRequest):
    try:
        enricher = FilmEnricher()
        if payload.tmdb_id:
            film = enricher.get_or_enrich(payload.tmdb_id)
        elif payload.imdb_id:
            film = enricher.get_or_enrich_by_imdb(payload.imdb_id)
        else:
            raise ValueError("tmdb_id or imdb_id required")
        constraints = GroqClient().complete_json(
            "negative_inference",
            json_object=False,
            title=film.title,
            year=film.year,
            language=film.language,
            director=film.director,
            overview=film.overview,
            genres_tmdb=", ".join(film.genres_tmdb),
            emotional_weight=film.emotional_weight,
            pacing=film.pacing,
            tone=film.tone,
            user_reason_text_if_provided=f"User reason: {payload.reason_text}" if payload.reason_text else "",
        )
        return {"film": film, "constraints": constraints}
    except Exception as exc:
        raise_http(exc)

