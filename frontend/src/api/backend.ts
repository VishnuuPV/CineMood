import type { RecommendResponse } from "../types/film";
import type { FilmSequence } from "../types/sequence";
import type { TasteProfile, TasteSignal } from "../types/taste";

const API_BASE = import.meta.env.VITE_BACKEND_URL ?? "http://localhost:8000";
const USER_ID_KEY = "cinemood.userId";

export function userId(): string {
  const existing = localStorage.getItem(USER_ID_KEY);
  if (existing) return existing;
  const created = crypto.randomUUID();
  localStorage.setItem(USER_ID_KEY, created);
  return created;
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-User-Id": userId(),
      ...(init?.headers ?? {}),
    },
  });
  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const body = await response.json();
      detail = body.detail ?? detail;
    } catch {
      // keep status text
    }
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

export function recommend(signal: TasteSignal): Promise<RecommendResponse> {
  return apiFetch("/recommend", { method: "POST", body: JSON.stringify(signal) });
}

export function planSequence(payload: Record<string, unknown>): Promise<FilmSequence> {
  return apiFetch("/sequence/plan", { method: "POST", body: JSON.stringify(payload) });
}

export function getProfile(): Promise<TasteProfile> {
  return apiFetch("/profile");
}

export function saveProfile(profile: TasteProfile): Promise<TasteProfile> {
  return apiFetch("/profile", { method: "PUT", body: JSON.stringify(profile) });
}

export function exportProfileUrl(): string {
  return `${API_BASE}/profile/export`;
}

export function searchFilms(q: string): Promise<{ results: Array<Record<string, unknown>> }> {
  return apiFetch(`/search/film?q=${encodeURIComponent(q)}`);
}

export function searchSongs(q: string, artist?: string): Promise<{ results: Array<Record<string, unknown>> }> {
  const params = new URLSearchParams({ q });
  if (artist) params.set("artist", artist);
  return apiFetch(`/search/song?${params.toString()}`);
}

export function inferNegative(filmId: { tmdb_id?: number; imdb_id?: string }, reasonText?: string): Promise<Record<string, unknown>> {
  return apiFetch("/ingest/negative", {
    method: "POST",
    body: JSON.stringify({ ...filmId, reason_text: reasonText }),
  });
}
