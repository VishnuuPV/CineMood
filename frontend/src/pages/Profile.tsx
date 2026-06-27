import { Download, Save } from "lucide-react";
import { useMemo, useState } from "react";
import { exportProfileUrl } from "../api/backend";
import { TasteRadar } from "../components/TasteRadar";
import { useTasteProfile } from "../hooks/useTasteProfile";
import type { TasteProfile } from "../types/taste";

const fallbackProfile: TasteProfile = {
  preferred_tone_range: [3, 7],
  preferred_weight_range: [4, 9],
  preferred_pacing: "slow_to_mid",
  languages: ["hi", "ta", "en"],
  eras: ["1990s", "2000s", "2010s"],
  genres_positive: ["parallel_cinema", "regional_new_wave"],
  genres_negative: ["slasher_horror", "superhero"],
  directors_loved: ["Mani Ratnam", "Bong Joon-ho"],
  themes_loved: ["memory", "longing", "family"],
  themes_avoided: ["gratuitous_violence"],
  negative_signals: [],
  song_calibration_notes: [],
  watch_history: [],
};

export function Profile() {
  const { profile, loading, error, save } = useTasteProfile();
  const active = profile ?? fallbackProfile;
  const [draft, setDraft] = useState(() => JSON.stringify(active, null, 2));
  const parsed = useMemo(() => {
    try {
      return JSON.parse(draft) as TasteProfile;
    } catch {
      return null;
    }
  }, [draft]);

  async function persist() {
    if (parsed) await save(parsed);
  }

  return (
    <div className="profile-grid">
      <section className="panel profile-summary">
        <div className="panel-head">
          <div>
            <p className="eyebrow">Taste profile</p>
            <h1>Editable memory</h1>
          </div>
        </div>
        <TasteRadar profile={parsed ?? active} />
        <div className="profile-tags">
          {(parsed ?? active).languages.map((language) => (
            <span key={language}>{language}</span>
          ))}
          {(parsed ?? active).themes_loved.slice(0, 5).map((theme) => (
            <span key={theme}>{theme}</span>
          ))}
        </div>
        {error ? <p className="form-error">{error}</p> : null}
      </section>
      <section className="panel">
        <label htmlFor="profileJson">JSON</label>
        <textarea id="profileJson" className="json-editor" value={draft} onChange={(event) => setDraft(event.target.value)} spellCheck={false} />
        <div className="action-row">
          <button className="primary-action" type="button" onClick={persist} disabled={!parsed || loading}>
            <Save size={18} aria-hidden="true" />
            <span>{loading ? "Saving" : "Save"}</span>
          </button>
          <a className="icon-text" href={exportProfileUrl()}>
            <Download size={18} aria-hidden="true" />
            <span>Export</span>
          </a>
        </div>
      </section>
    </div>
  );
}

