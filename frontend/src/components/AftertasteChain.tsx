import { ArrowRight, AlertTriangle } from "lucide-react";
import type { SequenceSlot } from "../types/sequence";

type Props = {
  slots: SequenceSlot[];
};

export function AftertasteChain({ slots }: Props) {
  return (
    <div className="chain-row" aria-label="Aftertaste chain">
      {slots.map((slot, index) => (
        <div className="chain-item" key={slot.film.tmdb_id ?? slot.film.imdb_id ?? slot.film.title}>
          <span>{slot.film.aftertaste ?? "unknown"}</span>
          {index < slots.length - 1 ? (
            <span className={slots[index + 1].transition_valid ? "chain-arrow" : "chain-arrow invalid"}>
              {slots[index + 1].transition_valid ? <ArrowRight size={18} /> : <AlertTriangle size={18} />}
            </span>
          ) : null}
        </div>
      ))}
    </div>
  );
}

