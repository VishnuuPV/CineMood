import type { FilmRecord } from "./film";

export type ArcType =
  | "classic_evening"
  | "escalation"
  | "contrast_rhythm"
  | "director_retrospective"
  | "genre_journey"
  | "cultural_bridge"
  | "emotional_recovery"
  | "thematic_deep_dive";

export type SequenceSlot = {
  role: string;
  film: FilmRecord;
  why_this_slot: string;
  target: Record<string, number>;
  transition_valid: boolean;
  transition_note?: string | null;
};

export type FilmSequence = {
  id?: string | null;
  arc_type: ArcType;
  films: SequenceSlot[];
  explanation: string;
  runtime_total?: number | null;
};

