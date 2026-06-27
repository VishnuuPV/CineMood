from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.core.recommender import Recommender
from backend.models.signals import TasteSignal
from backend.models.taste_profile import TasteProfile
from backend.routers._shared import raise_http, user_id_header
from backend.services.errors import ServiceUnavailable
from backend.services.supabase_client import SupabaseStore

router = APIRouter(tags=["recommendations"])


@router.post("/recommend")
def recommend(signal: TasteSignal, user_id: str = Depends(user_id_header)):
    try:
        try:
            profile = SupabaseStore().get_profile(user_id)
        except ServiceUnavailable:
            profile = TasteProfile()
        return Recommender().recommend(signal, profile)
    except Exception as exc:
        raise_http(exc)

