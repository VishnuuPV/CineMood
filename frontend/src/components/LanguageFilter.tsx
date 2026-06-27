import { Check } from "lucide-react";

const languages = [
  ["hi", "Hindi"],
  ["ta", "Tamil"],
  ["te", "Telugu"],
  ["ml", "Malayalam"],
  ["kn", "Kannada"],
  ["bn", "Bengali"],
  ["mr", "Marathi"],
  ["en", "English"],
];

type Props = {
  value: string[];
  onChange: (next: string[]) => void;
};

export function LanguageFilter({ value, onChange }: Props) {
  function toggle(code: string) {
    onChange(value.includes(code) ? value.filter((item) => item !== code) : [...value, code]);
  }

  return (
    <div className="pill-grid" aria-label="Language filters">
      {languages.map(([code, label]) => {
        const selected = value.includes(code);
        return (
          <button key={code} className={`pill ${selected ? "is-selected" : ""}`} type="button" onClick={() => toggle(code)}>
            {selected ? <Check size={14} aria-hidden="true" /> : null}
            <span>{label}</span>
          </button>
        );
      })}
    </div>
  );
}

