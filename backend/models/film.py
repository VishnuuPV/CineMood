from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class FilmRecord(BaseModel):
    tmdb_id: int | None = None
    title: str
    original_title: str | None = None
    language: str | None = None
    year: int | None = None
    runtime: int | None = None
    genres_tmdb: list[str] = Field(default_factory=list)
    genres_local: list[str] = Field(default_factory=list)
    overview: str | None = None
    poster_path: str | None = None
    imdb_id: str | None = None
    imdb_rating: float | None = None
    director: str | None = None
    music_director: str | None = None
    emotional_weight: float | None = None
    pacing: float | None = None
    tone: float | None = None
    aftertaste: str | None = None
    opening_register: str | None = None
    embedding: list[float] | None = None
    scored_at: datetime | None = None

    @property
    def key(self) -> str:
        if self.tmdb_id is not None:
            return f"tmdb:{self.tmdb_id}"
        if self.imdb_id:
            return f"imdb:{self.imdb_id}"
        return f"title:{self.title}:{self.year}"


class StreamingProvider(BaseModel):
    provider_name: str
    logo_path: str | None = None
    provider_id: int | None = None
    link: str | None = None
    type: str = "flatrate"


class AxisBreakdown(BaseModel):
    visual_style: float | None = None
    pacing: float | None = None
    weight: float | None = None
    genre: float | None = None
    era: float | None = None
    language: float | None = None


class Recommendation(BaseModel):
    film: FilmRecord
    why: str
    score: float = 0.0
    axis_breakdown: AxisBreakdown | None = None
    streaming: list[StreamingProvider] = Field(default_factory=list)
    source: str = "generated"
    raw: dict[str, Any] = Field(default_factory=dict)


class RecommendResponse(BaseModel):
    mode: str
    signal_summary: str
    recommendations: list[Recommendation]

