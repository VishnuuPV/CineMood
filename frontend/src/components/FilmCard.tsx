import { Ban, Bookmark, Clock, Gauge, Languages, Star } from "lucide-react";
import { posterUrl } from "../api/tmdb";
import type { Recommendation } from "../types/film";
import { StreamingBadges } from "./StreamingBadges";

type Props = {
  recommendation: Recommendation;
};

export function FilmCard({ recommendation }: Props) {
  const { film, why, score, axis_breakdown: breakdown } = recommendation;
  const titleLine = film.original_title && film.original_title !== film.title ? `${film.title} / ${film.original_title}` : film.title;

  return (
    <article className="film-card">
      <img className="poster" src={posterUrl(film.poster_path)} alt={`${film.title} poster`} loading="lazy" />
      <div className="film-body">
        <header className="film-head">
          <div>
            <h3>{titleLine}</h3>
            <p>
              {film.year ?? "Year n/a"} · {film.language ?? "lang n/a"} · {film.runtime ? `${film.runtime} min` : "runtime n/a"}
              {film.imdb_rating ? (
                <span className="imdb-rating">
                  <Star size={13} aria-hidden="true" />
                  {film.imdb_rating.toFixed(1)}
                </span>
              ) : null}
            </p>
          </div>
          <strong>{Math.round(score * 100)}</strong>
        </header>
        <p className="why">{why}</p>
        <div className="metric-row">
          <Metric icon={<Gauge size={15} />} label="Weight" value={film.emotional_weight} />
          <Metric icon={<Clock size={15} />} label="Pacing" value={film.pacing} />
          <Metric icon={<Languages size={15} />} label="Tone" value={film.tone} />
        </div>
        <div className="tag-row">
          {[film.aftertaste, film.opening_register, ...(film.genres_local || []).slice(0, 2)].filter(Boolean).map((tag) => (
            <span key={String(tag)}>{tag}</span>
          ))}
        </div>
        {breakdown ? <AxisRows breakdown={breakdown} /> : null}
        <StreamingBadges providers={recommendation.streaming} />
        <div className="card-actions">
          <button type="button" aria-label={`Save ${film.title}`}>
            <Bookmark size={17} aria-hidden="true" />
            <span>Save</span>
          </button>
          <button type="button" aria-label={`Mark ${film.title} not for me`}>
            <Ban size={17} aria-hidden="true" />
            <span>Not for me</span>
          </button>
        </div>
      </div>
    </article>
  );
}

function Metric({ icon, label, value }: { icon: JSX.Element; label: string; value?: number | null }) {
  const percent = value == null ? 0 : Math.max(0, Math.min(100, value * 10));
  return (
    <div className="metric">
      {icon}
      <span>{label}</span>
      <b>{value == null ? "--" : value.toFixed(1)}</b>
      <i style={{ width: `${percent}%` }} />
    </div>
  );
}

function AxisRows({ breakdown }: { breakdown: NonNullable<Recommendation["axis_breakdown"]> }) {
  return (
    <div className="axis-rows">
      {Object.entries(breakdown).map(([axis, value]) => (
        <div key={axis}>
          <span>{axis.replace("_", " ")}</span>
          <progress value={value ?? 0} max={1} />
          <b>{value == null ? "--" : Math.round(value * 10)}</b>
        </div>
      ))}
    </div>
  );
}

