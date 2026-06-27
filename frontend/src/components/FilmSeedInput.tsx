import { SlidersHorizontal, Target } from "lucide-react";
import { FormEvent, useState } from "react";
import { useFilmSearch } from "../hooks/useFilmSearch";
import type { TasteSignal } from "../types/taste";

type Props = {
  languages: string[];
  onSubmit: (signal: TasteSignal) => void;
  loading: boolean;
};

const axes = [
  ["visual_style", "Visual"],
  ["pacing", "Pacing"],
  ["weight", "Weight"],
  ["genre", "Genre"],
  ["era", "Era"],
  ["language", "Language"],
] as const;

export function FilmSeedInput({ languages, onSubmit, loading }: Props) {
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState<Record<string, unknown> | null>(null);
  const [weights, setWeights] = useState<Record<string, number>>({
    visual_style: 0.7,
    pacing: 0.6,
    weight: 0.7,
    genre: 0.5,
    era: 0.3,
    language: 0.5,
  });
  const { results } = useFilmSearch(query);

  function submit(event: FormEvent) {
    event.preventDefault();
    const tmdbId = selected?.tmdb_id;
    const imdbId = selected?.imdb_id;
    if (typeof tmdbId !== "number" && typeof imdbId !== "string") return;
    onSubmit({
      mode: "film_seed",
      seed_film_tmdb_id: typeof tmdbId === "number" ? tmdbId : undefined,
      seed_film_imdb_id: typeof imdbId === "string" ? imdbId : undefined,
      axis_weights: weights,
      language_filter: languages,
      limit: 10,
    });
  }

  return (
    <form className="signal-form" onSubmit={submit}>
      <label htmlFor="filmSeed">Loved film</label>
      <input id="filmSeed" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Mouna Ragam" />
      {results.length > 0 ? (
        <div className="search-popover">
          {results.slice(0, 6).map((film) => (
            <button key={String(film.tmdb_id ?? film.imdb_id)} type="button" onClick={() => setSelected(film)}>
              <img className="result-thumb" src={String(film.poster_url ?? "/placeholder-poster.svg")} alt="" loading="lazy" />
              <span>{String(film.title)}</span>
              <small>{film.year ? String(film.year) : ""}</small>
            </button>
          ))}
        </div>
      ) : null}
      <div className="selected-line">
        <SlidersHorizontal size={18} aria-hidden="true" />
        <span>{selected ? String(selected.title) : "No film selected"}</span>
      </div>
      <div className="slider-grid">
        {axes.map(([key, label]) => (
          <div key={key} className="slider-row">
            <span>{label}</span>
            <input
              type="range"
              aria-label={label}
              min="0"
              max="1"
              step="0.05"
              value={weights[key]}
              onChange={(event) => setWeights({ ...weights, [key]: Number(event.target.value) })}
            />
            <b>{Math.round(weights[key] * 100)}</b>
          </div>
        ))}
      </div>
      <button className="primary-action" type="submit" disabled={loading || !selected}>
        <Target size={18} aria-hidden="true" />
        <span>{loading ? "Ranking" : "Find this kind"}</span>
      </button>
    </form>
  );
}

