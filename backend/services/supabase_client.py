from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from backend.config import get_settings
from backend.models.film import FilmRecord
from backend.models.sequence import FilmSequence
from backend.models.taste_profile import TasteProfile
from backend.services.errors import ServiceUnavailable, UpstreamError


class SupabaseStore:
    def __init__(self) -> None:
        self.settings = get_settings()
        if not (self.settings.supabase_url and self.settings.supabase_anon_key):
            raise ServiceUnavailable("Supabase credentials missing")
        try:
            from supabase import create_client
        except ImportError as exc:  # pragma: no cover
            raise ServiceUnavailable("supabase package missing") from exc
        self.client = create_client(self.settings.supabase_url, self.settings.supabase_anon_key)

    def get_film(self, tmdb_id: int) -> FilmRecord | None:
        response = self.client.table("films").select("*").eq("tmdb_id", tmdb_id).limit(1).execute()
        rows = response.data or []
        return FilmRecord(**rows[0]) if rows else None

    def upsert_film(self, film: FilmRecord) -> FilmRecord:
        payload = film.model_dump(mode="json", exclude_none=True)
        response = self.client.table("films").upsert(payload, on_conflict="tmdb_id").execute()
        if not response.data:
            raise UpstreamError("Supabase film upsert returned no row")
        return FilmRecord(**response.data[0])

    def match_films(
        self,
        query_embedding: list[float],
        language_filter: list[str] | None = None,
        match_count: int = 30,
    ) -> list[FilmRecord]:
        response = self.client.rpc(
            "match_films",
            {
                "query_embedding": query_embedding,
                "language_filter": language_filter,
                "match_count": match_count,
            },
        ).execute()
        return [FilmRecord(**row) for row in (response.data or [])]

    def get_profile(self, user_id: str) -> TasteProfile:
        response = self.client.table("taste_profiles").select("profile").eq("user_id", user_id).limit(1).execute()
        rows = response.data or []
        if not rows:
            profile = TasteProfile(last_updated=datetime.now(timezone.utc))
            self.save_profile(user_id, profile)
            return profile
        return TasteProfile(**rows[0]["profile"])

    def save_profile(self, user_id: str, profile: TasteProfile) -> TasteProfile:
        profile.last_updated = datetime.now(timezone.utc)
        payload = {"user_id": user_id, "profile": profile.model_dump(mode="json")}
        self.client.table("taste_profiles").upsert(payload, on_conflict="user_id").execute()
        return profile

    def add_watchlist(self, user_id: str, film: FilmRecord) -> None:
        self.client.table("watchlist").upsert(
            {
                "user_id": user_id,
                "tmdb_id": film.tmdb_id,
                "title": film.title,
                "poster_path": film.poster_path,
            },
            on_conflict="user_id,tmdb_id",
        ).execute()

    def save_sequence(self, user_id: str, sequence: FilmSequence) -> str | None:
        payload: dict[str, Any] = {
            "user_id": user_id,
            "arc_type": sequence.arc_type.value,
            "films": [slot.model_dump(mode="json") for slot in sequence.films],
            "explanation": sequence.explanation,
        }
        response = self.client.table("sequences").insert(payload).execute()
        rows = response.data or []
        return str(rows[0].get("id")) if rows else None

