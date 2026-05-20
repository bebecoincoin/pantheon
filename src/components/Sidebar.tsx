import { NavLink } from 'react-router-dom';
import clsx from 'clsx';
import logoUrl from '@/assets/logo.png';
import {
  LayoutDashboard,
  Cpu,
  Search,
  Network,
  Globe,
  Lock,
  Image,
  Microscope,
  Terminal,
  Wrench,
  Settings,
  Zap,
  ScanEye,
} from 'lucide-react';

const categories = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/hardware', label: 'Composants', icon: Cpu, highlight: true },
  { to: '/image-lab', label: 'Image Lab', icon: ScanEye, highlight: true },
  { to: '/quick-tools', label: 'Outils rapides', icon: Zap },
  { divider: true },
  { to: '/category/osint', label: 'OSINT', icon: Search },
  { to: '/category/network', label: 'Réseau', icon: Network },
  { to: '/category/web', label: 'Web', icon: Globe },
  { to: '/category/crypto', label: 'Crypto', icon: Lock },
  { to: '/category/stego', label: 'Stégano', icon: Image },
  { to: '/category/forensics', label: 'Forensics', icon: Microscope },
  { to: '/category/system', label: 'Système', icon: Terminal },
  { to: '/category/utils', label: 'Utilitaires', icon: Wrench },
  { divider: true },
  { to: '/settings', label: 'Paramètres', icon: Settings },
];

export default function Sidebar() {
  return (
    <aside className="w-[240px] shrink-0 h-full border-r border-bg-border bg-bg-soft/80 glass flex flex-col">
      <div className="px-5 pt-6 pb-4">
        <div className="flex items-center gap-3">
          <img
            src={logoUrl}
            alt="Pantheon"
            className="w-10 h-10 rounded-xl shadow-neon ring-1 ring-accent/30"
            draggable={false}
          />
          <div>
            <div className="font-extrabold tracking-tight text-text leading-none">
              Pan<span className="gradient-text">theon</span>
            </div>
            <div className="text-[10px] uppercase text-text-dim tracking-[0.18em] mt-0.5">
              Cyber Toolkit Pro
            </div>
          </div>
        </div>
      </div>

      <nav className="flex-1 px-3 pb-4 space-y-0.5 overflow-y-auto">
        {categories.map((it, i) => {
          if ('divider' in it) return <div key={i} className="my-2 h-px bg-bg-border" />;
          const Icon = it.icon!;
          return (
            <NavLink
              key={it.to}
              to={it.to!}
              end={it.end}
              className={({ isActive }) =>
                clsx(
                  'flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm transition border',
                  it.highlight && !isActive &&
                    'bg-accent/5 text-accent border-accent/20',
                  isActive
                    ? 'bg-accent/10 text-accent border-accent/30 shadow-neon'
                    : !it.highlight &&
                        'text-text-muted hover:text-text hover:bg-bg-card border-transparent'
                )
              }
            >
              <Icon size={16} />
              <span>{it.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="px-4 py-3 border-t border-bg-border text-[11px] text-text-dim">
        <div className="flex items-center justify-between">
          <span>Pantheon v1.0</span>
          <span className="badge-green">SEC</span>
        </div>
      </div>
    </aside>
  );
}
