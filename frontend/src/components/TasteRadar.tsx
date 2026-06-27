import type { TasteProfile } from "../types/taste";

type Props = {
  profile: TasteProfile;
};

export function TasteRadar({ profile }: Props) {
  const values = [
    average(profile.preferred_tone_range),
    average(profile.preferred_weight_range),
    pacingScore(profile.preferred_pacing),
    Math.min(profile.languages.length, 8) * 1.25,
    Math.min(profile.themes_loved.length, 8) * 1.25,
  ];
  const labels = ["Tone", "Weight", "Pacing", "Lang", "Theme"];
  const center = 110;
  const radius = 78;
  const points = values.map((value, index) => {
    const angle = -Math.PI / 2 + (index * Math.PI * 2) / values.length;
    const scaled = (value / 10) * radius;
    return [center + Math.cos(angle) * scaled, center + Math.sin(angle) * scaled];
  });

  return (
    <svg className="taste-radar" viewBox="0 0 220 220" role="img" aria-label="Taste radar">
      {[0.35, 0.7, 1].map((scale) => (
        <polygon key={scale} points={labels.map((_, index) => ringPoint(index, labels.length, radius * scale, center)).join(" ")} />
      ))}
      <polygon className="radar-fill" points={points.map(([x, y]) => `${x},${y}`).join(" ")} />
      {labels.map((label, index) => {
        const [x, y] = ringPoint(index, labels.length, radius + 20, center).split(",").map(Number);
        return (
          <text key={label} x={x} y={y} textAnchor="middle">
            {label}
          </text>
        );
      })}
    </svg>
  );
}

function average(pair: [number, number]) {
  return (pair[0] + pair[1]) / 2;
}

function pacingScore(value: string) {
  return { slow: 2, slow_to_mid: 4, mid: 5, mid_to_fast: 7, fast: 9 }[value] ?? 5;
}

function ringPoint(index: number, count: number, radius: number, center: number) {
  const angle = -Math.PI / 2 + (index * Math.PI * 2) / count;
  return `${center + Math.cos(angle) * radius},${center + Math.sin(angle) * radius}`;
}

