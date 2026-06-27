export type TasteProfile = {
  preferred_tone_range: [number, number];
  preferred_weight_range: [number, number];
  preferred_pacing: string;
  languages: string[];
  eras: string[];
  genres_positive: string[];
  genres_negative: string[];
  directors_loved: string[];
  themes_loved: string[];
  themes_avoided: string[];
  negative_signals: Array<Record<string, unknown>>;
  song_calibration_notes: string[];
  watch_history: Array<Record<string, unknown>>;
  last_updated?: string;
};

export type TasteSignal = {
  mode: "mood_text" | "song_seed" | "film_seed" | "negative" | "context" | "list";
  mood_text?: string;
  song_name?: string;
  song_artist?: string;
  spotify_track_id?: string;
  spotify_playlist_url?: string;
  seed_film_tmdb_id?: number;
  seed_film_imdb_id?: string;
  axis_weights?: Record<string, number>;
  negative_film_tmdb_id?: number;
  negative_film_imdb_id?: string;
  negative_reason_text?: string;
  watch_context?: string;
  film_list?: string[];
  letterboxd_csv?: string;
  language_filter?: string[];
  era_filter?: string[];
  max_runtime?: number;
  limit?: number;
};

