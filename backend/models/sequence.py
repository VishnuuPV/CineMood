from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

from backend.models.film import FilmRecord


class ArcType(str, Enum):
    classic_evening = "classic_evening"
    escalation = "escalation"
    contrast_rhythm = "contrast_rhythm"
    director_retrospective = "director_retrospective"
    genre_journey = "genre_journey"
    cultural_bridge = "cultural_bridge"
    emotional_recovery = "emotional_recovery"
    thematic_deep_dive = "thematic_deep_dive"


class SequenceRequest(BaseModel):
    arc_type: ArcType
    n_films: int = Field(default=3, ge=3, le=7)
    format: str = "evening"
    runtime_budget: int | None = Field(default=None, ge=180, le=900)
    starting_mood: str | None = None
    language_filter: list[str] | None = None


class SequenceSlot(BaseModel):
    role: str
    film: FilmRecord
    why_this_slot: str
    target: dict[str, float] = Field(default_factory=dict)
    transition_valid: bool = True
    transition_note: str | None = None


class FilmSequence(BaseModel):
    id: str | None = None
    arc_type: ArcType
    films: list[SequenceSlot]
    explanation: str
    runtime_total: int | None = None

