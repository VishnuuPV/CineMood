# Setup

## Environment

Copy `.env.example` to `.env` and fill free-tier keys:

- `TMDB_API_KEY`
- `SPOTIFY_CLIENT_ID`
- `SPOTIFY_CLIENT_SECRET`
- `LASTFM_API_KEY`
- `GROQ_API_KEY`
- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`

## Supabase

1. Create a Supabase project.
2. Open SQL editor.
3. Run `supabase/schema.sql`.
4. Confirm `vector` extension exists.

No seed data. Cold start uses live TMDB, Groq scoring, embeddings, and Supabase upsert.

## Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

Health check:

```bash
curl http://localhost:8000/health
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

