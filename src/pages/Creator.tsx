import type { ReactNode } from 'react';
import { Code, Palette, Sparkles, Github, Heart, Shield, Lock, Globe } from 'lucide-react';
import athenaGif from '@/assets/athena.gif';
import AppLogo from '@/components/AppLogo';

const stack = [
  { name: 'Electron 33', desc: 'Application desktop' },
  { name: 'React + TypeScript', desc: 'Interface utilisateur' },
  { name: 'Tailwind CSS', desc: 'Thème cyber' },
  { name: 'Vite', desc: 'Bundler' },
  { name: 'Node.js', desc: 'Outils backend' },
  { name: 'pngjs', desc: 'Stéganographie LSB' },
];

export default function Creator() {
  return (
    <div className="space-y-6 max-w-5xl">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight flex items-center gap-3">
          <Sparkles size={26} className="text-accent" />
          Créateur
        </h1>
        <p className="text-text-muted mt-1">Une boîte à outils cybersécurité créée avec passion.</p>
      </div>

      <div className="card p-8 relative overflow-hidden">
        <div
          aria-hidden
          className="absolute inset-0 opacity-30 pointer-events-none"
          style={{
            background:
              'radial-gradient(600px 300px at 80% -20%, rgb(var(--accent) / 0.4), transparent 60%), radial-gradient(500px 280px at 0% 100%, rgb(var(--accent-violet) / 0.3), transparent 60%)',
          }}
        />
        <div className="relative flex flex-col md:flex-row items-center gap-8">
          <div className="relative">
            <div className="absolute -inset-1.5 rounded-full bg-gradient-to-br from-accent via-accent-cyan to-accent-violet animate-pulse opacity-60 blur-md" />
            <img
              src={athenaGif}
              alt="Athena"
              className="relative w-40 h-40 rounded-full object-cover object-center ring-4 ring-bg-border shadow-xl"
              draggable={false}
            />
          </div>
          <div className="text-center md:text-left flex-1">
            <div className="text-text-muted text-sm">Conçue, codée et designée par</div>
            <h2 className="text-4xl font-black tracking-tight mt-1 gradient-text">Athena</h2>
            <div className="mt-2 inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-bg-soft border border-bg-border text-sm">
              <Code size={14} className="text-accent" /> Développeur · Cybersécurité · UI
            </div>
            <p className="text-text-muted text-sm mt-4 max-w-md leading-relaxed">
              Rendre les outils de recon, forensics et analyse hardware accessibles dans une interface
              pro — sans rapports HTML inutiles, 100% open source, usage éthique uniquement.
            </p>
          </div>
        </div>
      </div>

      <div className="grid md:grid-cols-3 gap-3">
        <FeatureCard icon={Shield} title="Mission" color="text-accent">
          OSINT, réseau, stégano et hardware réunis dans une seule app desktop pro.
        </FeatureCard>
        <FeatureCard icon={Lock} title="Privacy first" color="text-accent-cyan">
          Analyses locales. Pas de tracking, pas de cloud obligatoire, pas de pub.
        </FeatureCard>
        <FeatureCard icon={Globe} title="Open source" color="text-accent-violet">
          Code sur GitHub — forke, contribue, apprends la cybersécurité.
        </FeatureCard>
      </div>

      <div className="card p-6">
        <div className="flex items-center gap-2 mb-4">
          <Palette size={18} className="text-accent" />
          <h3 className="font-bold">Stack technique</h3>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
          {stack.map((s) => (
            <div key={s.name} className="bg-bg-soft border border-bg-border rounded-lg p-3">
              <div className="font-semibold text-sm">{s.name}</div>
              <div className="text-xs text-text-dim mt-0.5">{s.desc}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="card p-6">
        <div className="flex items-center gap-2 mb-4">
          <AppLogo size={88} />
          <h3 className="font-bold">Suivre le projet</h3>
        </div>
        <div className="flex flex-wrap gap-2">
          <ExtLink href="https://github.com/bebecoincoin/pantheon" icon={Github} label="GitHub Pantheon" />
        </div>
        <p className="text-xs text-text-dim mt-4 flex items-center gap-1.5">
          Made with <Heart size={11} className="text-accent-red fill-accent-red" /> & beaucoup de café.
        </p>
      </div>
    </div>
  );
}

function FeatureCard({
  icon: Icon,
  title,
  color,
  children,
}: {
  icon: typeof Shield;
  title: string;
  color: string;
  children: ReactNode;
}) {
  return (
    <div className="card p-5">
      <Icon size={22} className={color + ' mb-2'} />
      <div className="font-bold mb-1">{title}</div>
      <p className="text-sm text-text-muted leading-relaxed">{children}</p>
    </div>
  );
}

function ExtLink({ href, icon: Icon, label }: { href: string; icon: typeof Github; label: string }) {
  return (
    <button
      type="button"
      onClick={() => window.pantheon.app.openExternal(href)}
      className="btn-soft text-sm"
    >
      <Icon size={14} /> {label}
    </button>
  );
}
