import { CalendarHeart } from "lucide-react";

const contexts = [
  ["first_date", "First date"],
  ["alone_2am", "Alone at 2am"],
  ["family_night", "Family night"],
  ["need_to_cry", "Need to cry"],
  ["need_to_laugh", "Need to laugh"],
  ["background", "Background"],
  ["challenged", "Challenged"],
  ["post_breakup", "Post-breakup"],
  ["celebratory", "Celebratory"],
];

type Props = {
  value: string;
  onChange: (value: string) => void;
};

export function WatchContext({ value, onChange }: Props) {
  return (
    <div className="context-grid">
      {contexts.map(([id, label]) => (
        <button
          key={id}
          className={`context-tile ${value === id ? "is-selected" : ""}`}
          type="button"
          onClick={() => onChange(id)}
        >
          <CalendarHeart size={18} aria-hidden="true" />
          <span>{label}</span>
        </button>
      ))}
    </div>
  );
}

