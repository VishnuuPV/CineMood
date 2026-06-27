import { ExternalLink } from "lucide-react";
import { providerLogo } from "../api/tmdb";
import type { StreamingProvider } from "../types/film";

type Props = {
  providers: StreamingProvider[];
};

export function StreamingBadges({ providers }: Props) {
  if (!providers.length) return <span className="muted">No India provider returned</span>;
  return (
    <div className="provider-row">
      {providers.slice(0, 6).map((provider) => {
        const logo = providerLogo(provider.logo_path);
        const content = logo ? <img src={logo} alt={provider.provider_name} /> : <span>{provider.provider_name}</span>;
        return provider.link ? (
          <a key={`${provider.provider_id}-${provider.type}`} href={provider.link} target="_blank" rel="noreferrer" aria-label={`Open ${provider.provider_name}`}>
            {content}
            <ExternalLink size={12} aria-hidden="true" />
          </a>
        ) : (
          <span key={`${provider.provider_id}-${provider.type}`} className="provider-badge">
            {content}
          </span>
        );
      })}
    </div>
  );
}

