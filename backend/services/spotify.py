from __future__ import annotations

import base64
import re
from statistics import mean
from typing import Any

import requests

from backend.config import get_settings
from backend.services.errors import ServiceUnavailable, UpstreamError


AUDIO_KEYS = [
    "valence",
    "energy",
    "tempo",
    "danceability",
    "acousticness",
    "instrumentalness",
]


class SpotifyClient:
    def __init__(self) -> None:
        self.settings = get_settings()
        if not (self.settings.spotify_client_id and self.settings.spotify_client_secret):
            raise ServiceUnavailable("Spotify credentials missing")
        self._token: str | None = None

    def _access_token(self) -> str:
        if self._token:
            return self._token
        raw = f"{self.settings.spotify_client_id}:{self.settings.spotify_client_secret}".encode()
        response = requests.post(
            "https://accounts.spotify.com/api/token",
            headers={"Authorization": f"Basic {base64.b64encode(raw).decode()}"},
            data={"grant_type": "client_credentials"},
            timeout=20,
        )
        if response.status_code >= 400:
            raise UpstreamError(f"Spotify token {response.status_code}: {response.text[:200]}")
        self._token = response.json()["access_token"]
        return self._token

    def _get(self, path: str, **params: Any) -> dict[str, Any]:
        response = requests.get(
            f"https://api.spotify.com/v1{path}",
            headers={"Authorization": f"Bearer {self._access_token()}"},
            params=params,
            timeout=20,
        )
        if response.status_code >= 400:
            raise UpstreamError(f"Spotify {response.status_code}: {response.text[:200]}")
        return response.json()

    def search_track(self, name: str, artist: str | None = None) -> dict[str, Any] | None:
        query = f"track:{name}"
        if artist:
            query = f"{query} artist:{artist}"
        payload = self._get("/search", q=query, type="track", limit=5)
        items = payload.get("tracks", {}).get("items", [])
        return items[0] if items else None

    def audio_features(self, track_id: str) -> dict[str, float]:
        payload = self._get(f"/audio-features/{track_id}")
        return {key: float(payload[key]) for key in AUDIO_KEYS if payload.get(key) is not None}

    def playlist_id_from_url(self, url: str) -> str | None:
        match = re.search(r"playlist/([A-Za-z0-9]+)", url)
        return match.group(1) if match else None

    def playlist_audio_features(self, playlist_url: str) -> dict[str, Any]:
        playlist_id = self.playlist_id_from_url(playlist_url)
        if not playlist_id:
            raise ValueError("Invalid Spotify playlist URL")
        payload = self._get(f"/playlists/{playlist_id}/tracks", fields="items(track(id,name,artists(name)))", limit=100)
        tracks = [item.get("track") for item in payload.get("items", []) if item.get("track")]
        features = [self.audio_features(track["id"]) for track in tracks if track.get("id")]
        if not features:
            raise UpstreamError("Spotify playlist contained no feature-readable tracks")
        aggregate = {key: mean(row[key] for row in features if key in row) for key in AUDIO_KEYS}
        return {
            "track_count": len(features),
            "features": aggregate,
            "tracks": [
                {
                    "id": track.get("id"),
                    "name": track.get("name"),
                    "artist": ", ".join(artist["name"] for artist in track.get("artists", [])),
                }
                for track in tracks[:20]
            ],
        }

