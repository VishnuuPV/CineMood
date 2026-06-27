from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import get_settings, service_status
from backend.routers import ingest, profile, recommend, search, sequence

settings = get_settings()

app = FastAPI(
    title="CineMood API",
    version="0.1.0",
    description="Mood, song, film-axis, negative-signal, and sequence-aware film recommendations.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router)
app.include_router(ingest.router)
app.include_router(recommend.router)
app.include_router(sequence.router)
app.include_router(profile.router)


@app.get("/health")
def health():
    return {"ok": True, "services": service_status()}

