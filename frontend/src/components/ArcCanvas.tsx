import type { SequenceSlot } from "../types/sequence";

type Props = {
  slots: SequenceSlot[];
};

export function ArcCanvas({ slots }: Props) {
  const width = 640;
  const height = 220;
  const points = slots.map((slot, index) => {
    const x = slots.length === 1 ? width / 2 : 42 + (index * (width - 84)) / (slots.length - 1);
    const weight = slot.film.emotional_weight ?? slot.target.weight ?? 5;
    const y = height - 34 - (weight / 10) * (height - 68);
    return `${x},${y}`;
  });

  return (
    <svg className="arc-canvas" viewBox={`0 0 ${width} ${height}`} role="img" aria-label="Emotional weight arc">
      <line x1="38" y1="28" x2="38" y2={height - 28} />
      <line x1="28" y1={height - 32} x2={width - 28} y2={height - 32} />
      {[2, 5, 8].map((tick) => {
        const y = height - 34 - (tick / 10) * (height - 68);
        return <line key={tick} className="grid-line" x1="38" y1={y} x2={width - 28} y2={y} />;
      })}
      <polyline points={points.join(" ")} />
      {slots.map((slot, index) => {
        const [x, y] = points[index].split(",").map(Number);
        return (
          <g key={slot.film.tmdb_id ?? slot.film.imdb_id ?? slot.film.title}>
            <circle cx={x} cy={y} r="7" />
            <text x={x} y={height - 12} textAnchor="middle">
              {index + 1}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

