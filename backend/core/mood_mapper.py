from __future__ import annotations

from statistics import mean
from typing import Any

from backend.models.signals import MoodVector
from backend.services.errors import ServiceUnavailable
from backend.services.groq_client import GroqClient
from backend.services.lastfm import LastFMClient
from backend.services.spotify import AUDIO_KEYS, SpotifyClient


class MoodMapper:
    def mood_from_text(self, mood_text: str) -> MoodVector:
        payload = GroqClient().complete_json("mood_from_text", mood_text=mood_text)
        return MoodVector(**payload)

    def song_to_mood(
        self,
        song_name: str,
        song_artist: str | None = None,
        spotify_track_id: str | None = None,
    ) -> dict[str, Any]:
        spotify = SpotifyClient()
        track = None
        track_id = spotify_track_id
        if not track_id:
            track = spotify.search_track(song_name, song_artist)
            if track:
                track_id = track["id"]
        if not track_id:
            return self._lastfm_only(song_name, song_artist)
        features = spotify.audio_features(track_id)
        artist = song_artist or _artist_name(track) or "unknown artist"
        tags = self._tags(artist, song_name)
        mood = self._llm_song(song_name, artist, features, tags)
        return {"track": track, "features": features, "lastfm_tags": tags, "mood": mood}

    def playlist_to_mood(self, playlist_url: str) -> dict[str, Any]:
        spotify = SpotifyClient()
        aggregate = spotify.playlist_audio_features(playlist_url)
        features = aggregate["features"]
        mood = self._llm_song(
            "Spotify playlist",
            "multiple artists",
            features,
            [],
            extra_tags=f"playlist with {aggregate['track_count']} tracks",
        )
        return {**aggregate, "mood": mood}

    def _lastfm_only(self, song_name: str, artist: str | None) -> dict[str, Any]:
        if not artist:
            raise ServiceUnavailable("Spotify track not found and Last.fm fallback needs artist")
        tags = self._tags(artist, song_name)
        features = {key: 0.0 for key in AUDIO_KEYS}
        mood = self._llm_song(song_name, artist, features, tags)
        return {"track": None, "features": None, "lastfm_tags": tags, "mood": mood}

    def _tags(self, artist: str, song_name: str) -> list[str]:
        try:
            return LastFMClient().track_tags(artist, song_name)
        except ServiceUnavailable:
            return []

    def _llm_song(
        self,
        song_name: str,
        artist: str,
        features: dict[str, float],
        tags: list[str],
        extra_tags: str = "",
    ) -> MoodVector:
        payload = GroqClient().complete_json(
            "song_to_film",
            song_name=song_name,
            artist=artist,
            valence=features.get("valence", 0),
            energy=features.get("energy", 0),
            tempo=features.get("tempo", 0),
            danceability=features.get("danceability", 0),
            acousticness=features.get("acousticness", 0),
            instrumentalness=features.get("instrumentalness", 0),
            lastfm_tags=", ".join([*tags, extra_tags]),
        )
        return MoodVector(**payload)


def _artist_name(track: dict[str, Any] | None) -> str | None:
    if not track:
        return None
    artists = track.get("artists") or []
    return artists[0].get("name") if artists else None


def aggregate_features(rows: list[dict[str, float]]) -> dict[str, float]:
    return {key: mean(row[key] for row in rows if key in row) for key in AUDIO_KEYS}

