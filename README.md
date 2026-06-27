# CineMood

Mood-first film recommendation engine with Indian cinema as a primary product surface.

## Stack

- Backend: FastAPI
- Frontend: React, Vite, editorial-themed CSS (light/dark + accent switcher)
- Metadata: TMDB and OMDb, used together — film search and enrichment fall back across both, so either key alone is enough to search and select films
- Song features: Spotify, Last.fm fallback
- Reasoning, scoring, embeddings: Groq OpenAI-compatible API (required for the mood/song/list recommend pipeline; falls back to a local hash embedding if unset)
- Cache and vectors: Supabase PostgreSQL with pgvector (optional; recommend/search degrade gracefully without it)

## Local Setup

```bash
cp .env.example .env   # fill in at least OMDB_API_KEY or TMDB_API_KEY
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

```bash
cd frontend
npm install
npm run dev
```

Check `GET /health` for which integrations are active. Run `supabase/schema.sql` in the Supabase SQL editor if you're using Supabase. No seed script exists; film rows are cached only after lookup.

### What needs which key

- **Film search/typeahead and film-seed scoring** — works with just `OMDB_API_KEY` or `TMDB_API_KEY` (either, or both).
- **Mood text / song / taste-list recommend modes** — need `GROQ_API_KEY` for candidate generation; without it these return a clear 503 rather than failing silently.
- **Streaming provider badges** — TMDB only.
- **Cross-session taste profile, cached film rows, vector similarity matching** — need Supabase; without it, recommend still works per-request, just uncached.

## Product Surface

- Mood text
- Song seed and Spotify playlist mood fingerprint
- Film seed with weighted similarity axes
- Negative-signal inference
- Watch context
- Taste list seed
- Sequence planner with aftertaste chaining and beam search
- Editable/exportable taste profile
- Night reel / Matinee theme toggle with four accent palettes (crimson, forest, indigo, marigold)
