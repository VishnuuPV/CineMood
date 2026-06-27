import { Send } from "lucide-react";
import { FormEvent, useState } from "react";
import type { TasteSignal } from "../types/taste";

type Props = {
  languages: string[];
  onSubmit: (signal: TasteSignal) => void;
  loading: boolean;
};

const prompts = [
  "rainy Sunday in Bangalore",
  "melancholy but not punishing",
  "warm film after a hard week",
  "something that stays for days",
];

export function MoodInput({ languages, onSubmit, loading }: Props) {
  const [text, setText] = useState("");

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!text.trim()) return;
    onSubmit({ mode: "mood_text", mood_text: text.trim(), language_filter: languages, limit: 8 });
  }

  return (
    <form className="signal-form" onSubmit={submit}>
      <label htmlFor="moodText">Mood</label>
      <textarea
        id="moodText"
        value={text}
        onChange={(event) => setText(event.target.value)}
        rows={4}
        placeholder="something melancholy but not depressing"
      />
      <div className="chip-row">
        {prompts.map((prompt) => (
          <button key={prompt} className="text-chip" type="button" onClick={() => setText(prompt)}>
            {prompt}
          </button>
        ))}
      </div>
      <button className="primary-action" type="submit" disabled={loading || !text.trim()}>
        <Send size={18} aria-hidden="true" />
        <span>{loading ? "Mapping" : "Recommend"}</span>
      </button>
    </form>
  );
}

