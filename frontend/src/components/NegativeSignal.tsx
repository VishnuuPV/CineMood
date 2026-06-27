import { Ban, Pencil, Search } from "lucide-react";
import { FormEvent, useState } from "react";
import { inferNegative } from "../api/backend";
import { useFilmSearch } from "../hooks/useFilmSearch";

export function NegativeSignal() {
  const [query, setQuery] = useState("");
  const [reason, setReason] = useState("");
  const [selected, setSelected] = useState<Record<string, unknown> | null>(null);
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(false);
  const { results } = useFilmSearch(query);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const tmdbId = selected?.tmdb_id;
    const imdbId = selected?.imdb_id;
    if (typeof tmdbId !== "number" && typeof imdbId !== "string") return;
    setLoading(true);
    try {
      setResult(
        await inferNegative(
          { tmdb_id: typeof tmdbId === "number" ? tmdbId : undefined, imdb_id: typeof imdbId === "string" ? imdbId : undefined },
          reason.trim() || undefined,
        ),
      );
    } finally {
      setLoading(false);
    }
  }

  const constraints = Array.isArray(result?.constraints) ? result.constraints : [];

  return (
    <form className="signal-form" onSubmit={submit}>
      <label htmlFor="negativeFilm">Never again</label>
      <div className="input-with-icon">
        <Search size={17} aria-hidden="true" />
        <input id="negativeFilm" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Inception" />
      </div>
      {results.length > 0 ? (
        <div className="search-popover">
          {results.slice(0, 5).map((film) => (
            <button key={String(film.tmdb_id ?? film.imdb_id)} type="button" onClick={() => setSelected(film)}>
              <img className="result-thumb" src={String(film.poster_url ?? "/placeholder-poster.svg")} alt="" loading="lazy" />
              <span>{String(film.title)}</span>
              <small>{film.year ? String(film.year) : ""}</small>
            </button>
          ))}
        </div>
      ) : null}
      <label htmlFor="negativeReason">Reason</label>
      <textarea id="negativeReason" rows={3} value={reason} onChange={(event) => setReason(event.target.value)} placeholder="too mechanical, no emotional core" />
      <button className="primary-action danger" type="submit" disabled={!selected || loading}>
        <Ban size={18} aria-hidden="true" />
        <span>{loading ? "Inferring" : "Infer constraints"}</span>
      </button>
      {constraints.length > 0 ? (
        <div className="constraint-list">
          {constraints.map((item, index) => (
            <label key={index}>
              <Pencil size={15} aria-hidden="true" />
              <input defaultValue={String((item as Record<string, unknown>).constraint ?? "")} />
            </label>
          ))}
        </div>
      ) : null}
    </form>
  );
}

