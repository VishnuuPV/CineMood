from __future__ import annotations

from typing import Any

import requests

from backend.config import get_settings
from backend.services.errors import ServiceUnavailable, UpstreamError


class LastFMClient:
    base_url = "https://ws.audioscrobbler.com/2.0/"

    def __init__(self) -> None:
        self.settings = get_settings()
        if not self.settings.lastfm_api_key:
            raise ServiceUnavailable("LASTFM_API_KEY missing")

    def track_tags(self, artist: str, track: str, limit: int = 10) -> list[str]:
        params: dict[str, Any] = {
            "method": "track.getTopTags",
            "api_key": self.settings.lastfm_api_key,
            "artist": artist,
            "track": track,
            "format": "json",
        }
        response = requests.get(self.base_url, params=params, timeout=20)
        if response.status_code >= 400:
            raise UpstreamError(f"Last.fm {response.status_code}: {response.text[:200]}")
        tags = response.json().get("toptags", {}).get("tag", [])
        return [tag["name"] for tag in tags[:limit] if tag.get("name")]

