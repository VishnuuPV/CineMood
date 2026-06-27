from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class MoodVector(BaseModel):
    tone: float = Field(ge=0, le=10)
    weight: float = Field(ge=0, le=10)
    pacing: float = Field(ge=0, le=10)
    suggested_genres: list[str] = Field(default_factory=list)
    aftertaste_target: str | None = None
    language_affinity: list[str] = Field(default_factory=list)
    mood_summary: str | None = None
    mood_description: str | None = None


class TasteSignal(BaseModel):
    mode: Literal["mood_text", "song_seed", "film_seed", "negative", "context", "list"]
    mood_text: str | None = None
    song_name: str | None = None
    song_artist: str | None = None
    spotify_track_id: str | None = None
    spotify_playlist_url: str | None = None
    seed_film_tmdb_id: int | None = None
    seed_film_imdb_id: str | None = None
    axis_weights: dict[str, float] | None = None
    negative_film_tmdb_id: int | None = None
    negative_film_imdb_id: str | None = None
    negative_reason_text: str | None = None
    watch_context: str | None = None
    film_list: list[str] | None = None
    letterboxd_csv: str | None = None
    language_filter: list[str] | None = None
    era_filter: list[str] | None = None
    max_runtime: int | None = None
    limit: int = Field(default=6, ge=1, le=50)

    @field_validator("axis_weights")
    @classmethod
    def validate_axis_weights(cls, value: dict[str, float] | None) -> dict[str, float] | None:
        if value is None:
            return value
        allowed = {"visual_style", "pacing", "weight", "genre", "era", "language"}
        unknown = set(value) - allowed
        if unknown:
            raise ValueError(f"unknown axis weights: {sorted(unknown)}")
        return {key: max(0.0, min(1.0, float(score))) for key, score in value.items()}
