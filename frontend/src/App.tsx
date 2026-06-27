import { Clapperboard, Compass, GitBranch, ListOrdered, Moon, Radar, Sun } from "lucide-react";
import type { CSSProperties } from "react";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { useRecommend } from "./hooks/useRecommend";
import { Explore } from "./pages/Explore";
import { Home } from "./pages/Home";
import { Profile } from "./pages/Profile";
import { Recommend } from "./pages/Recommend";
import { Sequence } from "./pages/Sequence";
import type { TasteSignal } from "./types/taste";

type Page = "workbench" | "ranked" | "sequence" | "profile" | "explore";
type Theme = "dark" | "light";
type Accent = "crimson" | "forest" | "indigo" | "marigold";

const PAGES: { id: Page; label: string; icon: JSX.Element }[] = [
  { id: "workbench", label: "Workbench", icon: <Compass size={18} /> },
  { id: "ranked", label: "Ranked", icon: <ListOrdered size={18} /> },
  { id: "sequence", label: "Sequence", icon: <GitBranch size={18} /> },
  { id: "explore", label: "Explore", icon: <Radar size={18} /> },
  { id: "profile", label: "Profile", icon: <Clapperboard size={18} /> },
];

const ACCENTS: { id: Accent; color: string }[] = [
  { id: "crimson", color: "#b3382c" },
  { id: "forest", color: "#3f6b4f" },
  { id: "indigo", color: "#454d78" },
  { id: "marigold", color: "#b3791f" },
];

function usePersisted<T extends string>(key: string, fallback: T): [T, (value: T) => void] {
  const [value, setValue] = useState<T>(() => (localStorage.getItem(key) as T) ?? fallback);
  useEffect(() => {
    localStorage.setItem(key, value);
  }, [key, value]);
  return [value, setValue];
}

export default function App() {
  const [page, setPage] = useState<Page>("workbench");
  const [theme, setTheme] = usePersisted<Theme>("cinemood-theme", "dark");
  const [accent, setAccent] = usePersisted<Accent>("cinemood-accent", "crimson");
  const recommend = useRecommend();
  const navRef = useRef<HTMLElement>(null);
  const [indicator, setIndicator] = useState({ top: 0, height: 0 });

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.documentElement.dataset.accent = accent;
  }, [theme, accent]);

  useLayoutEffect(() => {
    const activeEl = navRef.current?.querySelector<HTMLElement>("button.active");
    if (activeEl && navRef.current) {
      const navRect = navRef.current.getBoundingClientRect();
      const elRect = activeEl.getBoundingClientRect();
      setIndicator({ top: elRect.top - navRect.top, height: elRect.height });
    }
  }, [page]);

  async function run(signal: TasteSignal) {
    await recommend.run(signal);
    setPage("ranked");
  }

  return (
    <div className="app-shell">
      <aside className="sidebar" aria-label="Primary navigation">
        <div className="brand">
          <Clapperboard size={22} aria-hidden="true" />
          <span>CineMood</span>
        </div>
        <nav ref={navRef}>
          <div className="nav-indicator" style={{ top: indicator.top, height: indicator.height }} aria-hidden="true" />
          {PAGES.map((entry) => (
            <NavButton key={entry.id} active={page === entry.id} label={entry.label} icon={entry.icon} onClick={() => setPage(entry.id)} />
          ))}
        </nav>
        <div className="theme-rail">
          <button
            className="theme-toggle"
            type="button"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            aria-label="Toggle light/dark theme"
          >
            {theme === "dark" ? <Moon size={14} aria-hidden="true" /> : <Sun size={14} aria-hidden="true" />}
            <span>{theme === "dark" ? "Night reel" : "Matinee"}</span>
          </button>
          <div className="accent-row" role="group" aria-label="Accent theme">
            {ACCENTS.map((option) => (
              <button
                key={option.id}
                type="button"
                className={`accent-dot${accent === option.id ? " active" : ""}`}
                style={{ "--swatch": option.color } as CSSProperties}
                onClick={() => setAccent(option.id)}
                aria-label={`${option.id} accent`}
                aria-pressed={accent === option.id}
              />
            ))}
          </div>
        </div>
      </aside>
      <main key={page}>
        {page === "workbench" ? <Home onRecommend={(signal) => void run(signal)} loading={recommend.loading} error={recommend.error} /> : null}
        {page === "ranked" ? <Recommend data={recommend.data} loading={recommend.loading} error={recommend.error} /> : null}
        {page === "sequence" ? <Sequence /> : null}
        {page === "profile" ? <Profile /> : null}
        {page === "explore" ? <Explore onRecommend={(signal) => void run(signal)} /> : null}
      </main>
    </div>
  );
}

function NavButton({ active, label, icon, onClick }: { active: boolean; label: string; icon: JSX.Element; onClick: () => void }) {
  return (
    <button className={active ? "active" : ""} type="button" onClick={onClick}>
      {icon}
      <span>{label}</span>
    </button>
  );
}
