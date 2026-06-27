import { useState } from "react";
import { recommend } from "../api/backend";
import type { RecommendResponse } from "../types/film";
import type { TasteSignal } from "../types/taste";

export function useRecommend() {
  const [data, setData] = useState<RecommendResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run(signal: TasteSignal) {
    setLoading(true);
    setError(null);
    try {
      const result = await recommend(signal);
      setData(result);
      return result;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Recommendation failed";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }

  return { data, loading, error, run };
}

