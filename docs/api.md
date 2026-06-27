# API

## Health

`GET /health`

Returns configured service flags.

## Search

`GET /search/film?q=...`

TMDB autocomplete proxy.

`GET /search/song?q=...&artist=...`

Spotify track search proxy.

## Ingest

`POST /ingest/song`

Body:

```json
{
  "song_name": "Poongatru Puthithanathu",
  "song_artist": "Ilaiyaraaja"
}
```

Also accepts `spotify_playlist_url`.

`POST /ingest/film`

Body:

```json
{ "tmdb_id": 123 }
```

Fetches TMDB metadata, scores through Groq, embeds, and upserts Supabase.

`POST /ingest/list`

Body:

```json
{ "film_list": ["Dil Chahta Hai", "Mouna Ragam"] }
```

Synthesises taste profile JSON.

`POST /ingest/negative`

Body:

```json
{ "tmdb_id": 27205, "reason_text": "too mechanical" }
```

Returns editable constraints.

## Recommend

`POST /recommend`

Accepts `TasteSignal`. Modes:

- `mood_text`
- `song_seed`
- `film_seed`
- `negative`
- `context`
- `list`

## Sequence

`POST /sequence/plan`

Body:

```json
{
  "arc_type": "cultural_bridge",
  "n_films": 3,
  "runtime_budget": 420,
  "starting_mood": "familiar to unfamiliar through longing",
  "language_filter": ["hi", "ta", "ml", "en"]
}
```

## Profile

`GET /profile`

`PUT /profile`

`GET /profile/export`

Profile is JSONB and user-editable.

