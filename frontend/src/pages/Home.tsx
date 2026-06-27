import { Compass, Film, Music, RotateCcw, Sparkles } from "lucide-react";
import { useState } from "react";
import { FilmSeedInput } from "../components/FilmSeedInput";
import { LanguageFilter } from "../components/LanguageFilter";
import { MoodInput } from "../components/MoodInput";
import { NegativeSignal } from "../components/NegativeSignal";
import { SongInput } from "../components/SongInput";
import { WatchContext } from "../components/WatchContext";
import type { TasteSignal } from "../types/taste";

type Props = {
  onRecommend: (signal: TasteSignal) => void;
  loading: boolean;
  error: string | null;
};

type Mode = "mood" | "song" | "film" | "negative" | "context" | "list";

export function Home({ onRecommend, loading, error }: Props) {
  const [mode, setMode] = useState<Mode>("mood");
  const [languages, setLanguages] = useState<string[]>(["hi", "ta", "ml", "en"]);
  const [context, setContext] = useState("first_date");
  const [listText, setListText] = useState("Dil Chahta Hai\nMouna Ragam\nKumbalangi Nights");

  return (
    <div className="workspace-grid">
      <section className="panel signal-panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">Signal</p>
            <h1>CineMood</h1>
          </div>
          <Sparkles size={24} aria-hidden="true" />
        </div>
        <div className="mode-tabs" role="tablist" aria-label="Input modes">
          <ModeButton active={mode === "mood"} label="Mood" icon={<Compass size={17} />} onClick={() => setMode("mood")} />
          <ModeButton active={mode === "song"} label="Song" icon={<Music size={17} />} onClick={() => setMode("song")} />
          <ModeButton active={mode === "film"} label="Film" icon={<Film size={17} />} onClick={() => setMode("film")} />
          <ModeButton active={mode === "negative"} label="Avoid" icon={<RotateCcw size={17} />} onClick={() => setMode("negative")} />
        </div>
        <LanguageFilter value={languages} onChange={setLanguages} />
        {mode === "mood" ? <MoodInput languages={languages} onSubmit={onRecommend} loading={loading} /> : null}
        {mode === "song" ? <SongInput languages={languages} onSubmit={onRecommend} loading={loading} /> : null}
        {mode === "film" ? <FilmSeedInput languages={languages} onSubmit={onRecommend} loading={loading} /> : null}
        {mode === "negative" ? <NegativeSignal /> : null}
        {error ? <p className="form-error">{error}</p> : null}
      </section>

      <section className="panel context-panel">
        <div className="panel-head compact">
          <div>
            <p className="eyebrow">Context</p>
            <h2>Tonight</h2>
          </div>
        </div>
        <WatchContext value={context} onChange={setContext} />
        <button
          className="primary-action"
          type="button"
          onClick={() => onRecommend({ mode: "context", watch_context: context, language_filter: languages, limit: 8 })}
          disabled={loading}
        >
          <Compass size={18} aria-hidden="true" />
          <span>{loading ? "Balancing" : "Use context"}</span>
        </button>
      </section>

      <section className="panel list-panel">
        <div className="panel-head compact">
          <div>
            <p className="eyebrow">Taste list</p>
            <h2>Fast profile</h2>
          </div>
        </div>
        <label htmlFor="tasteList">Loved films</label>
        <textarea id="tasteList" rows={8} value={listText} onChange={(event) => setListText(event.target.value)} />
        <button
          className="primary-action secondary"
          type="button"
          onClick={() =>
            onRecommend({
              mode: "list",
              film_list: listText.split("\n").map((line) => line.trim()).filter(Boolean),
              language_filter: languages,
              limit: 8,
            })
          }
          disabled={loading}
        >
          <Sparkles size={18} aria-hidden="true" />
          <span>{loading ? "Synthesising" : "Build from list"}</span>
        </button>
      </section>
    </div>
  );
}

function ModeButton({ active, label, icon, onClick }: { active: boolean; label: string; icon: JSX.Element; onClick: () => void }) {
  return (
    <button className={active ? "active" : ""} type="button" onClick={onClick}>
      {icon}
      <span>{label}</span>
    </button>
  );
}

