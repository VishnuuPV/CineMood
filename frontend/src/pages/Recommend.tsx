import { ArrowDownUp, ListFilter } from "lucide-react";
import { FilmCard } from "../components/FilmCard";
import type { RecommendResponse } from "../types/film";

type Props = {
  data: RecommendResponse | null;
  loading: boolean;
  error: string | null;
};

export function Recommend({ data, loading, error }: Props) {
  if (!data && !loading) {
    return (
      <section className="panel empty-panel">
        <ListFilter size={32} aria-hidden="true" />
        <h1>Ranked list</h1>
        <p>Run a mood, song, film seed, context, or list signal.</p>
      </section>
    );
  }

  return (
    <section className="recommend-page">
      <header className="page-head">
        <div>
          <p className="eyebrow">Recommendations</p>
          <h1>{data?.signal_summary ?? "Working"}</h1>
        </div>
        <button className="icon-text" type="button" aria-label="Sort recommendations">
          <ArrowDownUp size={18} aria-hidden="true" />
          <span>Sort</span>
        </button>
      </header>
      {error ? <p className="form-error">{error}</p> : null}
      {loading ? <div className="skeleton-list" aria-label="Loading recommendations" /> : null}
      <div className="film-list">
        {data?.recommendations.map((recommendation) => (
          <FilmCard key={recommendation.film.tmdb_id ?? recommendation.film.imdb_id ?? recommendation.film.title} recommendation={recommendation} />
        ))}
      </div>
    </section>
  );
}

