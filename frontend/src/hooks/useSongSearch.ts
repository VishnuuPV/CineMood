import { useEffect, useState } from "react";
import { searchSongs } from "../api/backend";

export function useSongSearch(query: string, artist?: string) {
  const [results, setResults] = useState<Array<Record<string, unknown>>>([]);

  useEffect(() => {
    if (query.trim().length < 2) {
      setResults([]);
      return;
    }
    const timeout = window.setTimeout(() => {
      searchSongs(query, artist)
        .then((payload) => setResults(payload.results))
        .catch(() => setResults([]));
    }, 250);
    return () => window.clearTimeout(timeout);
  }, [query, artist]);

  return results;
}

