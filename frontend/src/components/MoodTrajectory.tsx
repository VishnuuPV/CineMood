import { GripVertical } from "lucide-react";
import { useState } from "react";
import type { SequenceSlot } from "../types/sequence";
import { ArcCanvas } from "./ArcCanvas";

type Props = {
  slots: SequenceSlot[];
};

const compat: Record<string, string[]> = {
  warm: ["warm", "joyful", "contemplative"],
  bittersweet: ["contemplative", "bittersweet", "warm"],
  aching: ["contemplative", "bittersweet", "aching"],
  joyful: ["joyful", "warm", "contemplative"],
  contemplative: ["contemplative", "bittersweet", "aching", "warm"],
  tense: ["resolved", "contemplative", "warm"],
  resolved: ["warm", "joyful", "contemplative"],
  unsettled: ["contemplative", "bittersweet"],
};

export function MoodTrajectory({ slots }: Props) {
  const [items, setItems] = useState(slots);
  const [dragIndex, setDragIndex] = useState<number | null>(null);

  function move(to: number) {
    if (dragIndex === null || dragIndex === to) return;
    const next = [...items];
    const [item] = next.splice(dragIndex, 1);
    next.splice(to, 0, item);
    setItems(next);
    setDragIndex(to);
  }

  const flagged = items.map((slot, index) => {
    if (index === 0) return false;
    const previous = items[index - 1].film.aftertaste;
    const opening = slot.film.opening_register;
    return Boolean(previous && opening && !compat[previous]?.includes(opening));
  });

  return (
    <div className="trajectory">
      <ArcCanvas slots={items} />
      <div className="trajectory-list">
        {items.map((slot, index) => (
          <div
            key={slot.film.tmdb_id ?? slot.film.imdb_id ?? slot.film.title}
            className={`trajectory-row ${flagged[index] ? "invalid" : ""}`}
            draggable
            onDragStart={() => setDragIndex(index)}
            onDragEnter={() => move(index)}
            onDragEnd={() => setDragIndex(null)}
          >
            <GripVertical size={18} aria-hidden="true" />
            <b>{index + 1}</b>
            <span>{slot.film.title}</span>
            <small>{flagged[index] ? "mismatch" : slot.role}</small>
          </div>
        ))}
      </div>
    </div>
  );
}

