from __future__ import annotations

from typing import Any

import requests

from backend.config import get_settings
from backend.services.errors import ServiceUnavailable, UpstreamError


class TMDBClient:
    base_url = "https://api.themoviedb.org/3"

    def __init__(self) -> None:
        self.settings = get_settings()
        if not self.settings.tmdb_api_key:
            raise ServiceUnavailable("TMDB_API_KEY missing")

    def _get(self, path: str, **params: Any) -> dict[str, Any]:
        params["api_key"] = self.settings.tmdb_api_key
        response = requests.get(f"{self.base_url}{path}", params=params, timeout=20)
        if response.status_code >= 400:
            raise UpstreamError(f"TMDB {response.status_code}: {response.text[:200]}")
        return response.json()

    def search_film(self, query: str, limit: int = 8) -> list[dict[str, Any]]:
        payload = self._get("/search/movie", query=query, include_adult=False)
        return payload.get("results", [])[:limit]

    def best_match(self, query: str) -> dict[str, Any] | None:
        results = self.search_film(query, limit=1)
        return results[0] if results else None

    def movie(self, tmdb_id: int) -> dict[str, Any]:
        return self._get(f"/movie/{tmdb_id}")

    def credits(self, tmdb_id: int) -> dict[str, Any]:
        return self._get(f"/movie/{tmdb_id}/credits")

    def watch_providers(self, tmdb_id: int, region: str | None = None) -> dict[str, Any]:
        region = region or self.settings.default_region
        payload = self._get(f"/movie/{tmdb_id}/watch/providers")
        return payload.get("results", {}).get(region, {})


def poster_url(path: str | None, size: str = "w500") -> str | None:
    if not path:
        return None
    return f"https://image.tmdb.org/t/p/{size}{path}"


def extract_director(credits: dict[str, Any]) -> str | None:
    for crew in credits.get("crew", []):
        if crew.get("job") == "Director":
            return crew.get("name")
    return None

