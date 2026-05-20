import { useEffect, useState } from 'react';
import { Settings as SettingsIcon, ExternalLink, Terminal } from 'lucide-react';

export default function Settings() {
  const [version, setVersion] = useState('1.0.0');
  const [deps, setDeps] = useState('');

  useEffect(() => {
    window.pantheon.app.version().then(setVersion);
  }, []);

  const checkDeps = async () => {
    const res = await window.pantheon.tools.run('ut_deps', {});
    setDeps(res.output);
  };

  return (
    <div className="space-y-6 max-w-2xl">
      <div className="flex items-center gap-2">
        <SettingsIcon size={22} className="text-accent" />
        <h1 className="text-2xl font-bold">Paramètres</h1>
      </div>

      <div className="card p-5 space-y-4">
        <div>
          <h2 className="font-semibold text-sm">À propos</h2>
          <p className="text-text-muted text-sm mt-1">
            Pantheon v{version} — Application desktop cybersécurité (Electron + React).
            Résultats affichés directement dans l'app, export TXT disponible.
          </p>
        </div>

        <div className="flex gap-2">
          <button type="button" className="btn-soft" onClick={checkDeps}>
            <Terminal size={16} />
            Vérifier dépendances système
          </button>
          <button
            type="button"
            className="btn-ghost"
            onClick={() => window.pantheon.app.openExternal('https://github.com/bebecoincoin/pantheon')}
          >
            <ExternalLink size={16} />
            GitHub
          </button>
        </div>

        {deps && (
          <pre className="bg-bg-soft border border-bg-border rounded-lg p-4 text-xs font-mono text-accent-green/90 overflow-auto">
            {deps}
          </pre>
        )}
      </div>

      <div className="card p-5">
        <h2 className="font-semibold text-sm mb-2">Version Python legacy</h2>
        <p className="text-text-muted text-sm">
          L'ancienne interface CustomTkinter est disponible dans le dossier <code className="text-accent">legacy/</code>.
          Lancez avec : <code className="text-accent">python legacy/pantheon.py</code>
        </p>
      </div>
    </div>
  );
}
