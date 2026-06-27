from __future__ import annotations

import csv
from io import StringIO
from typing import Any

from backend.models.taste_profile import TasteProfile
from backend.services.groq_client import GroqClient


def summarise_profile(profile: TasteProfile | None, seed_mood: str | None = None) -> str:
    if not profile:
        return seed_mood or "open discovery across global and Indian cinema"
    parts = [
        f"tone {profile.preferred_tone_range[0]}-{profile.preferred_tone_range[1]}",
        f"weight {profile.preferred_weight_range[0]}-{profile.preferred_weight_range[1]}",
        f"pacing {profile.preferred_pacing}",
        f"languages {', '.join(profile.languages)}",
        f"genres {', '.join(profile.genres_positive)}",
        f"directors {', '.join(profile.directors_loved)}",
        f"themes {', '.join(profile.themes_loved)}",
    ]
    if seed_mood:
        parts.append(f"current mood: {seed_mood}")
    if profile.negative_signals:
        parts.append(f"avoid: {profile.negative_signals}")
    return "; ".join(part for part in parts if part)


def list_from_letterboxd(raw_csv: str) -> list[str]:
    reader = csv.DictReader(StringIO(raw_csv))
    titles = []
    for row in reader:
        title = row.get("Name") or row.get("Title") or row.get("title")
        year = row.get("Year") or row.get("year")
        if title:
            titles.append(f"{title} ({year})" if year else title)
    return titles


def synthesise_profile(film_lines: list[str]) -> TasteProfile:
    payload: dict[str, Any] = GroqClient().complete_json(
        "taste_synthesis",
        quality=True,
        film_list_with_metadata="\n".join(film_lines),
    )
    return TasteProfile(**payload)


def merge_negative(profile: TasteProfile, film_title: str, constraints: list[dict[str, Any]]) -> TasteProfile:
    for constraint in constraints:
        profile.negative_signals.append(
            {
                "film": film_title,
                "dimension": constraint.get("dimension"),
                "constraint": constraint.get("constraint"),
                "confidence": constraint.get("confidence", "medium"),
            }
        )
    return profile

