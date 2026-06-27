export function posterUrl(path?: string | null, size = "w500"): string {
  if (!path) return "/placeholder-poster.svg";
  if (path.startsWith("http://") || path.startsWith("https://")) return path;
  return `https://image.tmdb.org/t/p/${size}${path}`;
}

export function providerLogo(path?: string | null): string | null {
  if (!path) return null;
  return `https://image.tmdb.org/t/p/w92${path}`;
}

