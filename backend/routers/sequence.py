from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.core.recommender import Recommender
from backend.core.sequencer import plan_beam
from backend.core.taste_engine import summarise_profile
from backend.models.sequence import FilmSequence, SequenceRequest
from backend.models.signals import TasteSignal
from backend.models.taste_profile import TasteProfile
from backend.routers._shared import raise_http, user_id_header
from backend.services.errors import ServiceUnavailable
from backend.services.groq_client import GroqClient
from backend.services.supabase_client import SupabaseStore

router = APIRouter(prefix="/sequence", tags=["sequence"])


@router.post("/plan")
def plan_sequence(payload: SequenceRequest, user_id: str = Depends(user_id_header)):
    try:
        try:
            profile = SupabaseStore().get_profile(user_id)
        except ServiceUnavailable:
            profile = TasteProfile()
        signal = TasteSignal(
            mode="mood_text",
            mood_text=payload.starting_mood or payload.arc_type.value.replace("_", " "),
            language_filter=payload.language_filter,
            limit=max(payload.n_films * 4, 12),
        )
        candidates = Recommender()._candidate_pool(signal, profile, None, payload.starting_mood or payload.arc_type.value)
        slots = plan_beam(candidates, payload.arc_type, payload.n_films, payload.runtime_budget)
        if not slots:
            raise HTTPException(status_code=404, detail="No sequence candidates available")
        explanation = GroqClient().complete_text(
            "sequence_explain",
            quality=True,
            arc_type=payload.arc_type.value,
            film_list_with_scores_and_aftertastes="\n".join(
                f"{slot.role}: {slot.film.title} weight={slot.film.emotional_weight}, tone={slot.film.tone}, aftertaste={slot.film.aftertaste}"
                for slot in slots
            ),
            seed_mood=payload.starting_mood or "",
            taste_profile_summary=summarise_profile(profile),
        )
        sequence = FilmSequence(
            arc_type=payload.arc_type,
            films=slots,
            explanation=explanation,
            runtime_total=sum(slot.film.runtime or 0 for slot in slots),
        )
        try:
            sequence.id = SupabaseStore().save_sequence(user_id, sequence)
        except ServiceUnavailable:
            pass
        return sequence
    except Exception as exc:
        raise_http(exc)


@router.get("/{sequence_id}")
def get_sequence(sequence_id: str):
    raise HTTPException(status_code=501, detail="Sequence fetch needs Supabase row-level policy for this deployment")

