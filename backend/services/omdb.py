from __future__ import annotations

from typing import Any

import requests

from backend.config import get_settings
from backend.services.errors import ServiceUnavailable, UpstreamError


class OMDBClient:
    base_url = "http://www.omdbapi.com/"
    poster_base_url = "http://img.omdbapi.com/"

    def __init__(self) -> None:
        self.settings = get_settings()
        if not self.settings.omdb_api_key:
            raise ServiceUnavailable("OMDB_API_KEY missing")

    def _get(self, **params: Any) -> dict[str, Any]:
        params["apikey"] = self.settings.omdb_api_key
        response = requests.get(self.base_url, params=params, timeout=20)
        if response.status_code >= 400:
            raise UpstreamError(f"OMDb {response.status_code}: {response.text[:200]}")
        payload = response.json()
        if payload.get("Response") == "False":
            raise UpstreamError(f"OMDb error: {payload.get('Error', 'unknown error')}")
        return payload

    def by_id(self, imdb_id: str, plot: str = "short") -> dict[str, Any]:
        return self._get(i=imdb_id, plot=plot)

    def by_title(self, title: str, year: int | None = None, plot: str = "short") -> dict[str, Any]:
        params: dict[str, Any] = {"t": title, "plot": plot}
        if year:
            params["y"] = year
        return self._get(**params)

    def search(self, title: str, year: int | None = None, page: int = 1) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"s": title, "page": page}
        if year:
            params["y"] = year
        payload = self._get(**params)
        return payload.get("Search", [])

    def poster_url(self, imdb_id: str) -> str:
        return f"{self.poster_base_url}?apikey={self.settings.omdb_api_key}&i={imdb_id}"


def parse_imdb_rating(payload: dict[str, Any]) -> float | None:
    rating = payload.get("imdbRating")
    if not rating or rating == "N/A":
        return None
    try:
        return float(rating)
    except ValueError:
        return None


def parse_year(value: str | None) -> int | None:
    if not value:
        return None
    digits = "".join(ch for ch in value[:4] if ch.isdigit())
    return int(digits) if len(digits) == 4 else None


def parse_runtime(value: str | None) -> int | None:
    if not value or value == "N/A":
        return None
    digits = "".join(ch for ch in value if ch.isdigit())
    return int(digits) if digits else None


def parse_genres(value: str | None) -> list[str]:
    if not value or value == "N/A":
        return []
    return [genre.strip() for genre in value.split(",") if genre.strip()]


def parse_poster(value: str | None) -> str | None:
    if not value or value == "N/A":
        return None
    return value


def clean(value: str | None) -> str | None:
    if not value or value == "N/A":
        return None
    return value
