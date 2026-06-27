import { useState } from "react";
import { planSequence } from "../api/backend";
import type { FilmSequence } from "../types/sequence";

export function useSequence() {
  const [data, setData] = useState<FilmSequence | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run(payload: Record<string, unknown>) {
    setLoading(true);
    setError(null);
    try {
      const result = await planSequence(payload);
      setData(result);
      return result;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Sequence planning failed";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }

  return { data, loading, error, run };
}

