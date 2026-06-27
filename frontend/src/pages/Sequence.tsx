import { GitBranch, Play, TimerReset } from "lucide-react";
import { FormEvent, useState } from "react";
import { AftertasteChain } from "../components/AftertasteChain";
import { ArcCanvas } from "../components/ArcCanvas";
import { LanguageFilter } from "../components/LanguageFilter";
import { MoodTrajectory } from "../components/MoodTrajectory";
import { useSequence } from "../hooks/useSequence";
import type { ArcType } from "../types/sequence";

const arcs: Array<[ArcType, string]> = [
  ["cultural_bridge", "Cultural bridge"],
  ["classic_evening", "Classic evening"],
  ["emotional_recovery", "Recovery"],
  ["contrast_rhythm", "Contrast rhythm"],
  ["escalation", "Escalation"],
  ["thematic_deep_dive", "Deep dive"],
];

export function Sequence() {
  const [arc, setArc] = useState<ArcType>("cultural_bridge");
  const [count, setCount] = useState(3);
  const [runtime, setRuntime] = useState(420);
  const [mood, setMood] = useState("familiar cinema into unfamiliar, connected by longing");
  const [languages, setLanguages] = useState(["hi", "ta", "ml", "en"]);
  const sequence = useSequence();

  function submit(event: FormEvent) {
    event.preventDefault();
    void sequence.run({
      arc_type: arc,
      n_films: count,
      runtime_budget: runtime,
      starting_mood: mood,
      language_filter: languages,
    });
  }

  return (
    <div className="sequence-grid">
      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">Sequence planner</p>
            <h1>Arc builder</h1>
          </div>
          <GitBranch size={24} aria-hidden="true" />
        </div>
        <form className="signal-form" onSubmit={submit}>
          <label htmlFor="arcType">Arc</label>
          <select id="arcType" value={arc} onChange={(event) => setArc(event.target.value as ArcType)}>
            {arcs.map(([id, label]) => (
              <option key={id} value={id}>
                {label}
              </option>
            ))}
          </select>
          <div className="two-col">
            <div>
              <label htmlFor="filmCount">Films</label>
              <input id="filmCount" type="number" min={3} max={7} value={count} onChange={(event) => setCount(Number(event.target.value))} />
            </div>
            <div>
              <label htmlFor="runtimeBudget">Minutes</label>
              <input id="runtimeBudget" type="number" min={180} max={900} value={runtime} onChange={(event) => setRuntime(Number(event.target.value))} />
            </div>
          </div>
          <label htmlFor="startMood">Starting register</label>
          <textarea id="startMood" rows={3} value={mood} onChange={(event) => setMood(event.target.value)} />
          <LanguageFilter value={languages} onChange={setLanguages} />
          <button className="primary-action" type="submit" disabled={sequence.loading}>
            <Play size={18} aria-hidden="true" />
            <span>{sequence.loading ? "Planning" : "Plan sequence"}</span>
          </button>
          {sequence.error ? <p className="form-error">{sequence.error}</p> : null}
        </form>
      </section>

      <section className="panel sequence-output">
        <div className="panel-head compact">
          <div>
            <p className="eyebrow">Arc canvas</p>
            <h2>{sequence.data ? sequence.data.arc_type.replace("_", " ") : "No sequence"}</h2>
          </div>
          <TimerReset size={22} aria-hidden="true" />
        </div>
        {sequence.data ? (
          <>
            <ArcCanvas slots={sequence.data.films} />
            <AftertasteChain slots={sequence.data.films} />
            <MoodTrajectory slots={sequence.data.films} />
            <p className="sequence-copy">{sequence.data.explanation}</p>
          </>
        ) : (
          <div className="empty-state">Arc output waits for candidate films.</div>
        )}
      </section>
    </div>
  );
}

