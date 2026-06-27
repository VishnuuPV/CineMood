from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from backend.models.taste_profile import TasteProfile
from backend.routers._shared import raise_http, user_id_header
from backend.services.supabase_client import SupabaseStore

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("")
def get_profile(user_id: str = Depends(user_id_header)):
    try:
        return SupabaseStore().get_profile(user_id)
    except Exception as exc:
        raise_http(exc)


@router.put("")
def put_profile(profile: TasteProfile, user_id: str = Depends(user_id_header)):
    try:
        return SupabaseStore().save_profile(user_id, profile)
    except Exception as exc:
        raise_http(exc)


@router.get("/export")
def export_profile(user_id: str = Depends(user_id_header)):
    try:
        profile = SupabaseStore().get_profile(user_id)
        return JSONResponse(
            content=profile.model_dump(mode="json"),
            headers={"Content-Disposition": f'attachment; filename="cinemood-{user_id}-taste-profile.json"'},
        )
    except Exception as exc:
        raise_http(exc)

