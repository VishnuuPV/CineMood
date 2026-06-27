from __future__ import annotations

from dataclasses import dataclass

from backend.models.film import FilmRecord
from backend.models.sequence import ArcType, SequenceSlot


AFTERTASTE_COMPAT = {
    "warm": ["warm", "joyful", "contemplative"],
    "bittersweet": ["contemplative", "bittersweet", "warm"],
    "aching": ["contemplative", "bittersweet", "aching"],
    "joyful": ["joyful", "warm", "contemplative"],
    "contemplative": ["contemplative", "bittersweet", "aching", "warm"],
    "tense": ["resolved", "contemplative", "warm"],
    "resolved": ["warm", "joyful", "contemplative"],
    "unsettled": ["contemplative", "bittersweet"],
}

ARC_TARGETS = {
    ArcType.classic_evening: [
        {"weight": 3, "tone": 7, "pacing": 6},
        {"weight": 8, "tone": 4, "pacing": 5},
        {"weight": 5, "tone": 6, "pacing": 4},
    ],
    ArcType.escalation: [
        {"weight": 4, "tone": 6, "pacing": 5},
        {"weight": 6, "tone": 5, "pacing": 5},
        {"weight": 8, "tone": 3, "pacing": 4},
        {"weight": 9, "tone": 3, "pacing": 4},
        {"weight": 9, "tone": 2, "pacing": 5},
    ],
    ArcType.contrast_rhythm: [
        {"weight": 8, "tone": 3, "pacing": 4},
        {"weight": 2, "tone": 9, "pacing": 7},
        {"weight": 8, "tone": 3, "pacing": 5},
        {"weight": 2, "tone": 8, "pacing": 7},
        {"weight": 8, "tone": 4, "pacing": 5},
        {"weight": 3, "tone": 8, "pacing": 6},
    ],
    ArcType.emotional_recovery: [
        {"weight": 3, "tone": 7, "pacing": 4},
        {"weight": 3, "tone": 7, "pacing": 5},
        {"weight": 4, "tone": 9, "pacing": 6},
    ],
    ArcType.cultural_bridge: [
        {"weight": 5, "tone": 6, "pacing": 6},
        {"weight": 6, "tone": 5, "pacing": 5},
        {"weight": 7, "tone": 4, "pacing": 4},
        {"weight": 7, "tone": 5, "pacing": 5},
        {"weight": 8, "tone": 4, "pacing": 4},
    ],
    ArcType.thematic_deep_dive: [
        {"weight": 4, "tone": 6, "pacing": 5},
        {"weight": 5, "tone": 5, "pacing": 5},
        {"weight": 6, "tone": 5, "pacing": 4},
        {"weight": 7, "tone": 4, "pacing": 4},
        {"weight": 8, "tone": 4, "pacing": 3},
        {"weight": 8, "tone": 3, "pacing": 4},
        {"weight": 6, "tone": 5, "pacing": 4},
    ],
}

ROLE_LABELS = {
    ArcType.classic_evening: ["Opener", "Main Event", "Cooldown"],
    ArcType.escalation: ["Entry", "Step Two", "Deepen", "Peak", "Aftershock"],
    ArcType.contrast_rhythm: ["Heavy", "Light", "Heavy", "Light", "Heavy", "Release"],
    ArcType.emotional_recovery: ["Gentle Start", "Steady Middle", "Uplift"],
    ArcType.cultural_bridge: ["Familiar Ground", "Bridge", "New Territory", "Deeper Step", "Landing"],
    ArcType.thematic_deep_dive: ["Gateway", "Angle Two", "Counterpoint", "Regional Lens", "Older Lens", "Hard Edge", "Resolution"],
}


@dataclass
class Beam:
    films: list[FilmRecord]
    score: float
    runtime: int


def compatible(prev: FilmRecord | None, film: FilmRecord, contrast: bool = False) -> tuple[bool, str | None]:
    if not prev or not prev.aftertaste:
        return True, None
    allowed = AFTERTASTE_COMPAT.get(prev.aftertaste, [])
    valid = film.opening_register in allowed if film.opening_register else True
    if valid:
        return True, None
    note = f"{prev.aftertaste} into {film.opening_register or 'unknown'} creates deliberate friction"
    return (True, note) if contrast else (False, note)


def slot_score(film: FilmRecord, target: dict[str, float]) -> float:
    if film.emotional_weight is None or film.pacing is None or film.tone is None:
        return 0.0
    return (
        (1 - abs(film.emotional_weight - target["weight"]) / 10) * 0.4
        + (1 - abs(film.pacing - target["pacing"]) / 10) * 0.3
        + (1 - abs(film.tone - target["tone"]) / 10) * 0.3
    )


def plan_beam(
    candidates: list[FilmRecord],
    arc_type: ArcType,
    n_films: int,
    runtime_budget: int | None = None,
    beam_width: int = 8,
) -> list[SequenceSlot]:
    targets = ARC_TARGETS.get(arc_type) or ARC_TARGETS[ArcType.thematic_deep_dive]
    targets = targets[:n_films]
    contrast = arc_type == ArcType.contrast_rhythm
    beams = [Beam(films=[], score=0.0, runtime=0)]
    for index, target in enumerate(targets):
        next_beams: list[Beam] = []
        for beam in beams:
            used = {film.key for film in beam.films}
            previous = beam.films[-1] if beam.films else None
            for film in candidates:
                if film.key in used:
                    continue
                runtime = beam.runtime + (film.runtime or 0)
                if runtime_budget and runtime > runtime_budget:
                    continue
                ok, _note = compatible(previous, film, contrast=contrast)
                if not ok:
                    continue
                transition_bonus = 0.04 if previous and _note is None else 0.0
                score = beam.score + slot_score(film, target) + transition_bonus
                next_beams.append(Beam([*beam.films, film], score, runtime))
        if not next_beams:
            relaxed = []
            for beam in beams:
                used = {film.key for film in beam.films}
                for film in candidates:
                    if film.key not in used:
                        relaxed.append(Beam([*beam.films, film], beam.score + slot_score(film, target) * 0.6, beam.runtime + (film.runtime or 0)))
            next_beams = relaxed
        beams = sorted(next_beams, key=lambda item: item.score, reverse=True)[:beam_width]
    if not beams:
        return []
    best = beams[0].films
    roles = ROLE_LABELS.get(arc_type, [])
    slots: list[SequenceSlot] = []
    for index, film in enumerate(best):
        prev = best[index - 1] if index else None
        ok, note = compatible(prev, film, contrast=True)
        target = targets[index] if index < len(targets) else {}
        slots.append(
            SequenceSlot(
                role=roles[index] if index < len(roles) else f"Slot {index + 1}",
                film=film,
                why_this_slot=slot_reason(film, target),
                target=target,
                transition_valid=ok and note is None,
                transition_note=note,
            )
        )
    return slots


def slot_reason(film: FilmRecord, target: dict[str, float]) -> str:
    return (
        f"Fits target weight {target.get('weight')}, tone {target.get('tone')}, pacing {target.get('pacing')} "
        f"with {film.aftertaste or 'unknown'} aftertaste."
    )

