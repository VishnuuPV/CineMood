from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from backend.config import INDIAN_GENRE_TAGS, LANGUAGE_NAMES_TO_CODES
from backend.models.film import FilmRecord
from backend.services.embeddings import EmbeddingService
from backend.services.errors import ServiceUnavailable, UpstreamError
from backend.services.groq_client import GroqClient
from backend.services.omdb import (
    OMDBClient,
    parse_genres,
    parse_imdb_rating,
    parse_poster,
    parse_runtime,
    parse_year,
)
from backend.services.supabase_client import SupabaseStore
from backend.services.tmdb import TMDBClient, extract_director


def _year(release_date: str | None) -> int | None:
    if not release_date:
        return None
    try:
        return int(release_date[:4])
    except ValueError:
        return None


def _genres(movie: dict[str, Any]) -> list[str]:
    return [genre["name"] for genre in movie.get("genres", []) if genre.get("name")]


_TRAILING_YEAR = re.compile(r"^(.*?)\s*\((\d{4})\)\s*$")
_LEADING_LABEL = re.compile(r"^[A-Za-z]+\s*[:\-]\s+(?=\S)")


def _split_title_year(raw: str) -> tuple[str, int | None]:
    cleaned = _LEADING_LABEL.sub("", raw.strip())
    match = _TRAILING_YEAR.match(cleaned)
    if match:
        return match.group(1).strip(), int(match.group(2))
    return cleaned, None


def _language_code(value: str | None) -> str | None:
    if not value:
        return None
    first = value.split(",")[0].strip().lower()
    return LANGUAGE_NAMES_TO_CODES.get(first, value)


def _film_text(film: FilmRecord) -> str:
    return " ".join(
        part
        for part in [
            film.title,
            film.original_title or "",
            film.language or "",
            film.director or "",
            ", ".join(film.genres_tmdb),
            ", ".join(film.genres_local),
            film.overview or "",
        ]
        if part
    )


class FilmEnricher:
    def __init__(self) -> None:
        self.embedder = EmbeddingService()

    def _tmdb(self) -> TMDBClient:
        return TMDBClient()

    def search_film(self, query: str, limit: int = 8) -> list[dict[str, Any]]:
        """Unified search across TMDB and OMDb, normalised to a common shape."""
        results: list[dict[str, Any]] = []
        try:
            for movie in self._tmdb().search_film(query, limit=limit):
                results.append(
                    {
                        "tmdb_id": movie.get("id"),
                        "imdb_id": None,
                        "title": movie.get("title") or movie.get("name"),
                        "year": _year(movie.get("release_date")),
                        "poster_url": _tmdb_poster(movie.get("poster_path")),
                        "source": "tmdb",
                    }
                )
        except ServiceUnavailable:
            pass
        if len(results) < limit:
            try:
                for movie in OMDBClient().search(query)[: limit - len(results)]:
                    poster = movie.get("Poster")
                    results.append(
                        {
                            "tmdb_id": None,
                            "imdb_id": movie.get("imdbID"),
                            "title": movie.get("Title"),
                            "year": parse_year(movie.get("Year")),
                            "poster_url": poster if poster and poster != "N/A" else None,
                            "source": "omdb",
                        }
                    )
            except (ServiceUnavailable, UpstreamError):
                pass
        return results[:limit]

    def get_or_enrich(self, tmdb_id: int) -> FilmRecord:
        try:
            cached = SupabaseStore().get_film(tmdb_id)
            if cached and cached.scored_at:
                return cached
        except ServiceUnavailable:
            cached = None
        film = self.enrich(tmdb_id)
        try:
            return SupabaseStore().upsert_film(film)
        except ServiceUnavailable:
            return film

    def get_or_enrich_by_imdb(self, imdb_id: str) -> FilmRecord:
        film = self.enrich_from_imdb(imdb_id)
        try:
            return SupabaseStore().upsert_film(film)
        except ServiceUnavailable:
            return film

    def search_and_enrich(self, title: str) -> FilmRecord | None:
        clean_title, year = _split_title_year(title)
        try:
            match = self._tmdb().best_match(clean_title)
        except ServiceUnavailable:
            match = None
        if match:
            return self.get_or_enrich(int(match["id"]))
        try:
            omdb_match = OMDBClient().by_title(clean_title, year=year)
        except (ServiceUnavailable, UpstreamError):
            return None
        imdb_id = omdb_match.get("imdbID")
        return self.get_or_enrich_by_imdb(imdb_id) if imdb_id else None

    def enrich(self, tmdb_id: int) -> FilmRecord:
        movie = self._tmdb().movie(tmdb_id)
        credits = self._tmdb().credits(tmdb_id)
        director = extract_director(credits)
        film = FilmRecord(
            tmdb_id=movie["id"],
            title=movie.get("title") or movie.get("name") or "Untitled",
            original_title=movie.get("original_title"),
            language=movie.get("original_language"),
            year=_year(movie.get("release_date")),
            runtime=movie.get("runtime"),
            genres_tmdb=_genres(movie),
            overview=movie.get("overview"),
            poster_path=movie.get("poster_path"),
            director=director,
        )
        film = self._augment_with_omdb(film)
        film = self._score(film)
        film.embedding = self.embedder.embed(_film_text(film))
        return film

    def enrich_from_imdb(self, imdb_id: str) -> FilmRecord:
        payload = OMDBClient().by_id(imdb_id, plot="full")
        film = FilmRecord(
            tmdb_id=None,
            imdb_id=payload.get("imdbID") or imdb_id,
            title=payload.get("Title") or "Untitled",
            language=_language_code(payload.get("Language")),
            year=parse_year(payload.get("Year")),
            runtime=parse_runtime(payload.get("Runtime")),
            genres_tmdb=parse_genres(payload.get("Genre")),
            overview=None if payload.get("Plot") in (None, "N/A") else payload.get("Plot"),
            poster_path=parse_poster(payload.get("Poster")),
            director=None if payload.get("Director") in (None, "N/A") else payload.get("Director"),
            imdb_rating=parse_imdb_rating(payload),
        )
        film = self._score(film)
        film.embedding = self.embedder.embed(_film_text(film))
        return film

    def _augment_with_omdb(self, film: FilmRecord) -> FilmRecord:
        try:
            payload = OMDBClient().by_title(film.title, year=film.year)
        except (ServiceUnavailable, UpstreamError):
            return film
        film.imdb_id = payload.get("imdbID") or film.imdb_id
        film.imdb_rating = parse_imdb_rating(payload)
        if not film.overview:
            plot = payload.get("Plot")
            film.overview = plot if plot and plot != "N/A" else film.overview
        if not film.director:
            director = payload.get("Director")
            film.director = director if director and director != "N/A" else film.director
        return film

    def _score(self, film: FilmRecord) -> FilmRecord:
        try:
            scoring = GroqClient().complete_json(
                "score_film",
                title=film.title,
                year=film.year,
                language=film.language,
                director=film.director,
                genres_tmdb=", ".join(film.genres_tmdb),
                overview=film.overview,
                indian_genre_tags=", ".join(INDIAN_GENRE_TAGS),
            )
        except ServiceUnavailable:
            return film
        film.emotional_weight = scoring.get("emotional_weight")
        film.pacing = scoring.get("pacing")
        film.tone = scoring.get("tone")
        film.aftertaste = scoring.get("aftertaste")
        film.opening_register = scoring.get("opening_register")
        film.genres_local = scoring.get("genres_local") or []
        film.music_director = scoring.get("music_director")
        film.scored_at = datetime.now(timezone.utc)
        return film


def _tmdb_poster(path: str | None, size: str = "w342") -> str | None:
    if not path:
        return None
    return f"https://image.tmdb.org/t/p/{size}{path}"
