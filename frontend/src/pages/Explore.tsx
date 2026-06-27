import { AudioLines, Compass, GitBranch, Map } from "lucide-react";
import type { TasteSignal } from "../types/taste";

type Props = {
  onRecommend: (signal: TasteSignal) => void;
};

const tracks = [
  ["A.R. Rahman early 90s sweep", "composer"],
  ["Malayalam family aftertaste", "language"],
  ["Bengali memory and rain", "theme"],
  ["Tamil youth noir energy", "register"],
  ["Marathi social drama warmth", "language"],
  ["Masala with ache underneath", "genre"],
];

export function Explore({ onRecommend }: Props) {
  return (
    <div className="explore-grid">
      <section className="panel explore-lead">
        <div className="panel-head">
          <div>
            <p className="eyebrow">Explore</p>
            <h1>Discovery lanes</h1>
          </div>
          <Map size={24} aria-hidden="true" />
        </div>
        <div className="lane-grid">
          {tracks.map(([label, kind]) => (
            <button
              key={label}
              type="button"
              className="lane"
              onClick={() => onRecommend({ mode: "mood_text", mood_text: label, limit: 8 })}
            >
              {kind === "composer" ? <AudioLines size={20} /> : kind === "theme" ? <GitBranch size={20} /> : <Compass size={20} />}
              <span>{label}</span>
              <small>{kind}</small>
            </button>
          ))}
        </div>
      </section>
      <section className="panel bridge-panel">
        <p className="eyebrow">Featured arc</p>
        <h2>Cultural bridge</h2>
        <div className="bridge-line">
          <span>Familiar</span>
          <i />
          <span>Connected</span>
          <i />
          <span>Unfamiliar</span>
        </div>
        <button
          className="primary-action secondary"
          type="button"
          onClick={() => onRecommend({ mode: "mood_text", mood_text: "cultural bridge from familiar Indian cinema into a connected regional film", limit: 8 })}
        >
          <GitBranch size={18} aria-hidden="true" />
          <span>Start bridge</span>
        </button>
      </section>
    </div>
  );
}

