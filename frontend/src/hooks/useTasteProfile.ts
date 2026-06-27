import { useEffect, useState } from "react";
import { getProfile, saveProfile } from "../api/backend";
import type { TasteProfile } from "../types/taste";

export function useTasteProfile() {
  const [profile, setProfile] = useState<TasteProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getProfile()
      .then(setProfile)
      .catch((err) => setError(err instanceof Error ? err.message : "Profile load failed"))
      .finally(() => setLoading(false));
  }, []);

  async function save(next: TasteProfile) {
    setLoading(true);
    setError(null);
    try {
      const saved = await saveProfile(next);
      setProfile(saved);
      return saved;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Profile save failed";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }

  return { profile, setProfile, loading, error, save };
}

