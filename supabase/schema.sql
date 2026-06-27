CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS films (
  id BIGSERIAL PRIMARY KEY,
  tmdb_id INTEGER UNIQUE NOT NULL,
  title TEXT NOT NULL,
  original_title TEXT,
  language TEXT,
  year INTEGER,
  runtime INTEGER,
  genres_tmdb TEXT[],
  genres_local TEXT[],
  overview TEXT,
  poster_path TEXT,
  imdb_id TEXT,
  imdb_rating FLOAT,
  director TEXT,
  music_director TEXT,
  emotional_weight FLOAT,
  pacing FLOAT,
  tone FLOAT,
  aftertaste TEXT,
  opening_register TEXT,
  embedding vector(768),
  scored_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS films_embedding_idx
  ON films USING ivfflat (embedding vector_cosine_ops)
  WITH (lists = 100);

CREATE OR REPLACE FUNCTION match_films(
  query_embedding vector(768),
  language_filter TEXT[],
  match_count INT DEFAULT 30
)
RETURNS TABLE (
  tmdb_id INT,
  title TEXT,
  original_title TEXT,
  language TEXT,
  year INT,
  runtime INT,
  genres_tmdb TEXT[],
  genres_local TEXT[],
  overview TEXT,
  poster_path TEXT,
  imdb_id TEXT,
  imdb_rating FLOAT,
  director TEXT,
  music_director TEXT,
  emotional_weight FLOAT,
  pacing FLOAT,
  tone FLOAT,
  aftertaste TEXT,
  opening_register TEXT,
  similarity FLOAT
)
LANGUAGE SQL
AS $$
  SELECT
    tmdb_id,
    title,
    original_title,
    language,
    year,
    runtime,
    genres_tmdb,
    genres_local,
    overview,
    poster_path,
    imdb_id,
    imdb_rating,
    director,
    music_director,
    emotional_weight,
    pacing,
    tone,
    aftertaste,
    opening_register,
    1 - (embedding <=> query_embedding) AS similarity
  FROM films
  WHERE
    scored_at IS NOT NULL
    AND embedding IS NOT NULL
    AND (language_filter IS NULL OR language = ANY(language_filter))
  ORDER BY embedding <=> query_embedding
  LIMIT match_count;
$$;

CREATE TABLE IF NOT EXISTS taste_profiles (
  id BIGSERIAL PRIMARY KEY,
  user_id TEXT UNIQUE NOT NULL,
  profile JSONB NOT NULL,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS watchlist (
  id BIGSERIAL PRIMARY KEY,
  user_id TEXT NOT NULL,
  tmdb_id INTEGER NOT NULL,
  title TEXT,
  poster_path TEXT,
  added_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id, tmdb_id)
);

CREATE TABLE IF NOT EXISTS watch_history (
  id BIGSERIAL PRIMARY KEY,
  user_id TEXT NOT NULL,
  tmdb_id INTEGER NOT NULL,
  title TEXT,
  rating INTEGER CHECK (rating BETWEEN 1 AND 5),
  watched_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS sequences (
  id BIGSERIAL PRIMARY KEY,
  user_id TEXT NOT NULL,
  arc_type TEXT NOT NULL,
  films JSONB NOT NULL,
  explanation TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

