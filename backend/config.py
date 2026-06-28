from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

if load_dotenv:
    load_dotenv()


INDIAN_GENRE_TAGS = [
    "masala",
    "social_drama",
    "parallel_cinema",
    "new_wave_bollywood",
    "mythological",
    "masala_noir",
    "devotional",
    "regional_new_wave",
    "commercial_south",
    "middle_cinema",
    "nativity",
    "campus_romance",
    "revenge_drama",
    "anthology",
]

LANGUAGE_CODES = {
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "ml": "Malayalam",
    "kn": "Kannada",
    "bn": "Bengali",
    "mr": "Marathi",
    "pa": "Punjabi",
    "en": "English",
}

LANGUAGE_NAMES_TO_CODES = {name.lower(): code for code, name in LANGUAGE_CODES.items()}

AFTERTASTE_ENUM = [
    "warm",
    "bittersweet",
    "aching",
    "joyful",
    "contemplative",
    "tense",
    "resolved",
    "unsettled",
]

ARC_TYPE_ENUM = [
    "classic_evening",
    "escalation",
    "contrast_rhythm",
    "director_retrospective",
    "genre_journey",
    "cultural_bridge",
    "emotional_recovery",
    "thematic_deep_dive",
]

WATCH_CONTEXT_CONSTRAINTS = {
    "first_date": {"tone_min": 5, "weight_max": 6, "pacing_min": 4, "runtime_max": 150},
    "alone_2am": {"tone_max": 7, "weight_min": 4, "pacing_max": 6},
    "family_night": {"tone_min": 5, "weight_max": 6, "runtime_max": 165},
    "need_to_cry": {"weight_min": 7, "aftertaste": ["aching", "bittersweet"]},
    "need_to_laugh": {"tone_min": 7, "weight_max": 4, "pacing_min": 5},
    "background": {"weight_max": 4, "pacing_min": 4, "tone_min": 5},
    "challenged": {"weight_min": 6, "pacing_max": 6},
    "post_breakup": {"aftertaste": ["warm", "resolved", "bittersweet"], "tone_min": 4},
    "celebratory": {"tone_min": 7, "pacing_min": 6, "aftertaste": ["joyful", "warm"]},
}


@dataclass(frozen=True)
class Settings:
    tmdb_api_key: str | None = os.getenv("TMDB_API_KEY") or None
    omdb_api_key: str | None = os.getenv("OMDB_API_KEY") or None
    spotify_client_id: str | None = os.getenv("SPOTIFY_CLIENT_ID") or None
    spotify_client_secret: str | None = os.getenv("SPOTIFY_CLIENT_SECRET") or None
    lastfm_api_key: str | None = os.getenv("LASTFM_API_KEY") or None
    groq_api_key: str | None = os.getenv("GROQ_API_KEY") or None
    groq_model_fast: str = os.getenv("GROQ_MODEL_FAST", "llama-3.1-8b-instant")
    groq_model_quality: str = os.getenv("GROQ_MODEL_QUALITY", "llama-3.3-70b-versatile")
    groq_embed_model: str = os.getenv("GROQ_EMBED_MODEL", "nomic-embed-text")
    supabase_url: str | None = os.getenv("SUPABASE_URL") or None
    supabase_anon_key: str | None = os.getenv("SUPABASE_ANON_KEY") or None
    frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    backend_url: str = os.getenv("BACKEND_URL", "http://localhost:8000")
    default_region: str = os.getenv("DEFAULT_REGION", "IN")

    @property
    def cors_origins(self) -> list[str]:
        return [self.frontend_url, "http://localhost:5173", "http://127.0.0.1:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


def service_status() -> dict[str, bool]:
    settings = get_settings()
    return {
        "tmdb": bool(settings.tmdb_api_key),
        "omdb": bool(settings.omdb_api_key),
        "spotify": bool(settings.spotify_client_id and settings.spotify_client_secret),
        "lastfm": bool(settings.lastfm_api_key),
        "groq": bool(settings.groq_api_key),
        "supabase": bool(settings.supabase_url and settings.supabase_anon_key),
    }

