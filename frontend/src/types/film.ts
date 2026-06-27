export type FilmRecord = {
  tmdb_id?: number | null;
  title: string;
  original_title?: string | null;
  language?: string | null;
  year?: number | null;
  runtime?: number | null;
  genres_tmdb: string[];
  genres_local: string[];
  overview?: string | null;
  poster_path?: string | null;
  imdb_id?: string | null;
  imdb_rating?: number | null;
  director?: string | null;
  music_director?: string | null;
  emotional_weight?: number | null;
  pacing?: number | null;
  tone?: number | null;
  aftertaste?: string | null;
  opening_register?: string | null;
};

export type AxisBreakdown = {
  visual_style?: number | null;
  pacing?: number | null;
  weight?: number | null;
  genre?: number | null;
  era?: number | null;
  language?: number | null;
};

export type StreamingProvider = {
  provider_name: string;
  logo_path?: string | null;
  provider_id?: number | null;
  link?: string | null;
  type: string;
};

export type Recommendation = {
  film: FilmRecord;
  why: string;
  score: number;
  axis_breakdown?: AxisBreakdown | null;
  streaming: StreamingProvider[];
  source: string;
};

export type RecommendResponse = {
  mode: string;
  signal_summary: string;
  recommendations: Recommendation[];
};

