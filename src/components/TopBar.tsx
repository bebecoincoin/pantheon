import { useEffect, useState } from 'react';
import { Activity, Wifi } from 'lucide-react';

export default function TopBar() {
  const [version, setVersion] = useState('1.0.0');
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    window.pantheon?.app.version().then(setVersion).catch(() => {});
    const t = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  return (
    <header className="h-12 shrink-0 border-b border-bg-border bg-bg-soft/60 glass flex items-center justify-between px-6">
      <div className="flex items-center gap-3 text-xs text-text-muted">
        <Activity size={14} className="text-accent animate-pulseSoft" />
        <span>Système opérationnel</span>
        <span className="text-text-dim">·</span>
        <Wifi size={14} className="text-accent-cyan" />
        <span>Réseau actif</span>
      </div>
      <div className="flex items-center gap-4 text-xs font-mono text-text-dim">
        <span>{time.toLocaleTimeString('fr-FR')}</span>
        <span className="badge-cyan">v{version}</span>
      </div>
    </header>
  );
}
