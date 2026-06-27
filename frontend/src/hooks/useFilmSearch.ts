import { useEffect, useState } from "react";
import { searchFilms } from "../api/backend";

export function useFilmSearch(query: string) {
  const [results, setResults] = useState<Array<Record<string, unknown>>>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (query.trim().length < 2) {
      setResults([]);
      return;
    }
    const timeout = window.setTimeout(() => {
      setLoading(true);
      searchFilms(query)
        .then((payload) => setResults(payload.results))
        .catch(() => setResults([]))
        .finally(() => setLoading(false));
    }, 250);
    return () => window.clearTimeout(timeout);
  }, [query]);

  return { results, loading };
}

