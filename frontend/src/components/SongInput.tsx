import { AudioLines, ListMusic, Send } from "lucide-react";
import { FormEvent, useState } from "react";
import type { TasteSignal } from "../types/taste";

type Props = {
  languages: string[];
  onSubmit: (signal: TasteSignal) => void;
  loading: boolean;
};

export function SongInput({ languages, onSubmit, loading }: Props) {
  const [song, setSong] = useState("");
  const [artist, setArtist] = useState("");
  const [playlist, setPlaylist] = useState("");
  const [mode, setMode] = useState<"track" | "playlist">("track");

  function submit(event: FormEvent) {
    event.preventDefault();
    if (mode === "playlist" && playlist.trim()) {
      onSubmit({ mode: "song_seed", spotify_playlist_url: playlist.trim(), language_filter: languages, limit: 8 });
      return;
    }
    if (!song.trim()) return;
    onSubmit({
      mode: "song_seed",
      song_name: song.trim(),
      song_artist: artist.trim() || undefined,
      language_filter: languages,
      limit: 8,
    });
  }

  return (
    <form className="signal-form" onSubmit={submit}>
      <div className="segmented" role="tablist" aria-label="Song input type">
        <button className={mode === "track" ? "active" : ""} type="button" onClick={() => setMode("track")}>
          <AudioLines size={16} aria-hidden="true" />
          <span>Track</span>
        </button>
        <button className={mode === "playlist" ? "active" : ""} type="button" onClick={() => setMode("playlist")}>
          <ListMusic size={16} aria-hidden="true" />
          <span>Playlist</span>
        </button>
      </div>
      {mode === "track" ? (
        <div className="two-col">
          <div>
            <label htmlFor="songName">Song</label>
            <input id="songName" value={song} onChange={(event) => setSong(event.target.value)} placeholder="Poongatru Puthithanathu" />
          </div>
          <div>
            <label htmlFor="songArtist">Artist</label>
            <input id="songArtist" value={artist} onChange={(event) => setArtist(event.target.value)} placeholder="Ilaiyaraaja" />
          </div>
        </div>
      ) : (
        <div>
          <label htmlFor="playlistUrl">Spotify playlist URL</label>
          <input id="playlistUrl" value={playlist} onChange={(event) => setPlaylist(event.target.value)} placeholder="https://open.spotify.com/playlist/..." />
        </div>
      )}
      <button className="primary-action" type="submit" disabled={loading}>
        <Send size={18} aria-hidden="true" />
        <span>{loading ? "Fingerprinting" : "Map to films"}</span>
      </button>
    </form>
  );
}

