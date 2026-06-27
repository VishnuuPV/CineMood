from __future__ import annotations

import math

from backend.models.film import AxisBreakdown, FilmRecord


DEFAULT_AXIS_WEIGHTS = {
    "visual_style": 0.25,
    "pacing": 0.2,
    "weight": 0.2,
    "genre": 0.15,
    "era": 0.1,
    "language": 0.1,
}


def cosine(a: list[float] | None, b: list[float] | None) -> float | None:
    if not a or not b:
        return None
    n = min(len(a), len(b))
    dot = sum(a[i] * b[i] for i in range(n))
    na = math.sqrt(sum(a[i] * a[i] for i in range(n)))
    nb = math.sqrt(sum(b[i] * b[i] for i in range(n)))
    if not na or not nb:
        return None
    return max(0.0, min(1.0, (dot / (na * nb) + 1) / 2))


def scalar_similarity(a: float | int | None, b: float | int | None, span: float = 10) -> float | None:
    if a is None or b is None:
        return None
    return max(0.0, 1 - abs(float(a) - float(b)) / span)


def genre_similarity(a: FilmRecord, b: FilmRecord) -> float:
    left = set(a.genres_tmdb + a.genres_local)
    right = set(b.genres_tmdb + b.genres_local)
    if not left or not right:
        return 0.5
    return len(left & right) / len(left | right)


def era_similarity(a: FilmRecord, b: FilmRecord) -> float | None:
    if not a.year or not b.year:
        return None
    return max(0.0, 1 - abs(a.year - b.year) / 50)


def language_similarity(a: FilmRecord, b: FilmRecord) -> float:
    if not a.language or not b.language:
        return 0.5
    return 1.0 if a.language == b.language else 0.25


def axis_breakdown(seed: FilmRecord, candidate: FilmRecord) -> AxisBreakdown:
    return AxisBreakdown(
        visual_style=cosine(seed.embedding, candidate.embedding),
        pacing=scalar_similarity(seed.pacing, candidate.pacing),
        weight=scalar_similarity(seed.emotional_weight, candidate.emotional_weight),
        genre=genre_similarity(seed, candidate),
        era=era_similarity(seed, candidate),
        language=language_similarity(seed, candidate),
    )


def weighted_axis_score(breakdown: AxisBreakdown, weights: dict[str, float] | None = None) -> float:
    weights = {**DEFAULT_AXIS_WEIGHTS, **(weights or {})}
    values = breakdown.model_dump()
    numerator = 0.0
    denominator = 0.0
    for axis, weight in weights.items():
        value = values.get(axis)
        if value is None:
            continue
        numerator += value * weight
        denominator += weight
    return numerator / denominator if denominator else 0.0

