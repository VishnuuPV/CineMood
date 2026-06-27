from __future__ import annotations

from typing import Any

from backend.core.enricher import FilmEnricher
from backend.core.mood_mapper import MoodMapper
from backend.core.similarity import axis_breakdown, weighted_axis_score
from backend.core.taste_engine import summarise_profile
from backend.models.film import Recommendation, RecommendResponse, StreamingProvider
from backend.models.signals import MoodVector, TasteSignal
from backend.models.taste_profile import TasteProfile
from backend.services.embeddings import EmbeddingService
from backend.services.errors import ServiceUnavailable
from backend.services.groq_client import GroqClient
from backend.services.supabase_client import SupabaseStore
from backend.services.tmdb import TMDBClient


class Recommender:
    def __init__(self) -> None:
        self.enricher = FilmEnricher()

    def recommend(self, signal: TasteSignal, profile: TasteProfile | None = None) -> RecommendResponse:
        mood, summary = self._signal_to_summary(signal)
        candidates = self._candidate_pool(signal, profile, mood, summary)
        if signal.mode == "film_seed" and (signal.seed_film_tmdb_id or signal.seed_film_imdb_id):
            seed = (
                self.enricher.get_or_enrich(signal.seed_film_tmdb_id)
                if signal.seed_film_tmdb_id
                else self.enricher.get_or_enrich_by_imdb(signal.seed_film_imdb_id)
            )
            ranked = []
            for candidate in candidates:
                breakdown = axis_breakdown(seed, candidate)
                ranked.append((weighted_axis_score(breakdown, signal.axis_weights), candidate, breakdown))
            ranked.sort(key=lambda row: row[0], reverse=True)
            recommendations = [
                self._recommendation(film, signal, profile, score, breakdown)
                for score, film, breakdown in ranked[: signal.limit]
                if film.key != seed.key
            ]
        else:
            recommendations = [
                self._recommendation(film, signal, profile, score=max(0.0, 1.0 - index * 0.07))
                for index, film in enumerate(candidates[: signal.limit])
            ]
        return RecommendResponse(mode=signal.mode, signal_summary=summary, recommendations=recommendations)

    def _signal_to_summary(self, signal: TasteSignal) -> tuple[MoodVector | None, str]:
        if signal.mode == "mood_text" and signal.mood_text:
            mood = MoodMapper().mood_from_text(signal.mood_text)
            return mood, mood.mood_summary or signal.mood_text
        if signal.mode == "song_seed" and signal.spotify_playlist_url:
            result = MoodMapper().playlist_to_mood(signal.spotify_playlist_url)
            mood = result["mood"]
            return mood, mood.mood_description or "playlist mood fingerprint"
        if signal.mode == "song_seed" and signal.song_name:
            result = MoodMapper().song_to_mood(signal.song_name, signal.song_artist, signal.spotify_track_id)
            mood = result["mood"]
            return mood, mood.mood_description or f"{signal.song_name} mood"
        if signal.mode == "context":
            return None, f"watch context: {signal.watch_context}"
        if signal.mode == "film_seed":
            seed_ref = signal.seed_film_tmdb_id or signal.seed_film_imdb_id
            return None, f"film seed {seed_ref} with weighted axes"
        if signal.mode == "list":
            return None, "taste list seed"
        return None, signal.mode

    def _candidate_pool(
        self,
        signal: TasteSignal,
        profile: TasteProfile | None,
        mood: MoodVector | None,
        summary: str,
    ) -> list:
        language_filter = signal.language_filter or (mood.language_affinity if mood else None)
        try:
            query_text = summarise_profile(profile, summary)
            embedding = EmbeddingService().embed(query_text)
            matches = SupabaseStore().match_films(embedding, language_filter=language_filter, match_count=60)
            if matches:
                return self._apply_filters(matches, signal)
        except ServiceUnavailable:
            pass
        titles = self._llm_candidate_titles(signal, profile, mood, summary)
        films = [film for title in titles if (film := self.enricher.search_and_enrich(title))]
        return self._apply_filters(films, signal)

    def _llm_candidate_titles(
        self,
        signal: TasteSignal,
        profile: TasteProfile | None,
        mood: MoodVector | None,
        summary: str,
    ) -> list[str]:
        payload = GroqClient().complete_json(
            "candidate_generation",
            taste_signal_summary=summary,
            taste_profile_summary=summarise_profile(profile),
            language_filter=", ".join(signal.language_filter or []),
            mood_vector=mood.model_dump_json() if mood else "{}",
            limit=max(signal.limit * 2, 12),
        )
        return payload.get("titles", [])

    def _apply_filters(self, films: list, signal: TasteSignal) -> list:
        filtered = []
        for film in films:
            if signal.language_filter and film.language not in signal.language_filter:
                continue
            if signal.era_filter and film.year and f"{film.year // 10 * 10}s" not in signal.era_filter:
                continue
            if signal.max_runtime and film.runtime and film.runtime > signal.max_runtime:
                continue
            filtered.append(film)
        return filtered

    def _recommendation(
        self,
        film,
        signal: TasteSignal,
        profile: TasteProfile | None,
        score: float,
        breakdown=None,
    ) -> Recommendation:
        why = GroqClient().complete_text(
            "recommendation",
            taste_signal_summary=signal.model_dump_json(exclude_none=True),
            taste_profile_summary=summarise_profile(profile),
            title=film.title,
            year=film.year,
            language=film.language,
            director=film.director,
            music_director=film.music_director,
            emotional_weight=film.emotional_weight,
            pacing=film.pacing,
            tone=film.tone,
            aftertaste=film.aftertaste,
            overview=film.overview,
        )
        return Recommendation(
            film=film,
            why=why,
            score=score,
            axis_breakdown=breakdown,
            streaming=self._streaming(film.tmdb_id),
        )

    def _streaming(self, tmdb_id: int | None) -> list[StreamingProvider]:
        if tmdb_id is None:
            return []
        try:
            providers = TMDBClient().watch_providers(tmdb_id)
        except ServiceUnavailable:
            return []
        rows: list[StreamingProvider] = []
        link = providers.get("link")
        for group in ("flatrate", "rent", "buy"):
            for item in providers.get(group, []):
                rows.append(
                    StreamingProvider(
                        provider_name=item.get("provider_name"),
                        provider_id=item.get("provider_id"),
                        logo_path=item.get("logo_path"),
                        link=link,
                        type=group,
                    )
                )
        return rows

