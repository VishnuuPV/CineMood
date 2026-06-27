from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class NegativeConstraint(BaseModel):
    dimension: str
    constraint: str
    confidence: str = "medium"
    source_film: str | None = None


class TasteProfile(BaseModel):
    preferred_tone_range: tuple[float, float] = (3, 7)
    preferred_weight_range: tuple[float, float] = (4, 9)
    preferred_pacing: str = "slow_to_mid"
    languages: list[str] = Field(default_factory=lambda: ["hi", "ta", "en"])
    eras: list[str] = Field(default_factory=list)
    genres_positive: list[str] = Field(default_factory=list)
    genres_negative: list[str] = Field(default_factory=list)
    directors_loved: list[str] = Field(default_factory=list)
    themes_loved: list[str] = Field(default_factory=list)
    themes_avoided: list[str] = Field(default_factory=list)
    negative_signals: list[dict[str, Any]] = Field(default_factory=list)
    song_calibration_notes: list[str] = Field(default_factory=list)
    watch_history: list[dict[str, Any]] = Field(default_factory=list)
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ProfileEnvelope(BaseModel):
    user_id: str
    profile: TasteProfile

