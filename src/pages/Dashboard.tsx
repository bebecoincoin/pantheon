import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Cpu, HardDrive, MemoryStick, Monitor, Server, ArrowRight, RefreshCw } from 'lucide-react';
import StatCard from '@/components/StatCard';
import type { HardwareOverview } from '@/types/global';

export default function Dashboard() {
  const [hw, setHw] = useState<HardwareOverview | null>(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const data = await window.pantheon.hardware.overview();
      setHw(data);
    } catch { /* ignore */ }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, []);

  const quickLinks = [
    { to: '/image-lab', label: 'Image Lab', desc: 'Upload image → stégano, LSB, métadonnées' },
    { to: '/hardware', label: 'Composants détaillés', desc: 'CPU, GPU, USB, PCI, DMI' },
    { to: '/quick-tools', label: 'Outils rapides', desc: 'IP, timestamp, UUID, mots de passe' },
    { to: '/category/osint', label: 'OSINT', desc: 'IP, WHOIS, crt.sh, sous-domaines' },
    { to: '/category/network', label: 'Réseau', desc: 'Scan ports, traceroute, ping' },
    { to: '/category/forensics', label: 'Forensics', desc: 'Hex dump, strings, metadata' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">
            <span className="gradient-text">Pantheon</span> Dashboard
          </h1>
          <p className="text-text-muted text-sm mt-1">
            Boîte à outils cybersécurité — hardware, OSINT, réseau, forensics
          </p>
        </div>
        <button type="button" className="btn-soft" onClick={load} disabled={loading}>
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          Actualiser
        </button>
      </div>

      {hw && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              label="Processeur"
              value={hw.cpuModel.split(' ').slice(0, 4).join(' ')}
              sub={`${hw.cpuCores} cœurs · ${hw.cpuSpeed} MHz`}
              icon={Cpu}
              accent="green"
            />
            <StatCard
              label="Mémoire"
              value={hw.memoryTotal}
              sub={`${hw.memoryFree} libre`}
              icon={MemoryStick}
              accent="cyan"
              pct={hw.memoryUsedPct}
            />
            <StatCard
              label="Système"
              value={hw.hostname}
              sub={hw.osVersion}
              icon={Server}
              accent="violet"
            />
            <StatCard
              label="Uptime"
              value={hw.uptime}
              sub={`${hw.arch} · ${hw.platform}`}
              icon={Monitor}
              accent="green"
            />
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <div className="card p-4">
              <div className="flex items-center gap-2 mb-3">
                <Monitor size={16} className="text-accent-cyan" />
                <h2 className="font-semibold text-sm">GPU / Graphique</h2>
              </div>
              <ul className="space-y-1.5">
                {hw.gpus.map((g, i) => (
                  <li key={i} className="text-xs font-mono text-text-muted truncate">{g}</li>
                ))}
              </ul>
            </div>
            <div className="card p-4">
              <div className="flex items-center gap-2 mb-3">
                <HardDrive size={16} className="text-accent" />
                <h2 className="font-semibold text-sm">Disques</h2>
              </div>
              {hw.disks.length ? (
                <ul className="space-y-1.5">
                  {hw.disks.map((d, i) => (
                    <li key={i} className="flex justify-between text-xs font-mono">
                      <span className="text-text">{d.device}</span>
                      <span className="text-text-muted">{d.size}{d.mount ? ` · ${d.mount}` : ''}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-text-dim">Aucun disque détecté</p>
              )}
            </div>
          </div>
        </>
      )}

      <div>
        <h2 className="text-sm font-semibold text-text-muted uppercase tracking-wider mb-3">Accès rapide</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          {quickLinks.map((l) => (
            <Link
              key={l.to}
              to={l.to}
              className="card p-4 flex items-center justify-between hover:border-accent/30 transition group"
            >
              <div>
                <div className="font-medium text-sm group-hover:text-accent transition">{l.label}</div>
                <div className="text-xs text-text-dim mt-0.5">{l.desc}</div>
              </div>
              <ArrowRight size={16} className="text-text-dim group-hover:text-accent transition" />
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
