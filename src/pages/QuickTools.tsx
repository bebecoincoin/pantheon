import { useState } from 'react';
import { Zap, Clock, Globe, Wifi, Shuffle, Copy, Play, Loader2 } from 'lucide-react';

interface QuickTool {
  id: string;
  label: string;
  desc: string;
  icon: typeof Zap;
  fields?: { key: string; label: string; placeholder?: string; type?: 'text' | 'select'; options?: string[] }[];
  noInput?: boolean;
}

const TOOLS: QuickTool[] = [
  {
    id: 'ut_public_ip',
    label: 'IP publique',
    desc: 'Affiche votre IP visible sur Internet',
    icon: Globe,
    noInput: true,
  },
  {
    id: 'ut_local_ip',
    label: 'IP locales',
    desc: 'Interfaces réseau de cette machine',
    icon: Wifi,
    noInput: true,
  },
  {
    id: 'ut_useragent',
    label: 'User-Agent',
    desc: 'Génère un User-Agent aléatoire',
    icon: Shuffle,
    noInput: true,
  },
  {
    id: 'cr_uuid',
    label: 'UUID v4',
    desc: 'Identifiant unique aléatoire',
    icon: Zap,
    noInput: true,
  },
  {
    id: 'ut_timestamp',
    label: 'Timestamp',
    desc: 'Convertir Unix ↔ date',
    icon: Clock,
    fields: [
      { key: 'target', label: 'Valeur', placeholder: '1700000000 ou 2024-06-01' },
      { key: 'extra', label: 'Mode', type: 'select', options: ['to_date', 'to_unix'] },
    ],
  },
  {
    id: 'cr_pwd',
    label: 'Mot de passe',
    desc: 'Génère un mot de passe sécurisé',
    icon: Zap,
    fields: [{ key: 'target', label: 'Longueur', placeholder: '24' }],
  },
];

export default function QuickTools() {
  const [outputs, setOutputs] = useState<Record<string, string>>({});
  const [inputs, setInputs] = useState<Record<string, Record<string, string>>>({});
  const [loading, setLoading] = useState<string | null>(null);

  const run = async (tool: QuickTool) => {
    setLoading(tool.id);
    const params = inputs[tool.id] ?? {};
    if (tool.id === 'cr_pwd') {
      params.extra = 'generer';
      if (!params.target) params.target = '24';
    }
    if (tool.id === 'ut_timestamp' && !params.extra) params.extra = 'to_date';
    try {
      const res = await window.pantheon.tools.run(tool.id, params);
      setOutputs((o) => ({ ...o, [tool.id]: res.output }));
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2 mb-1">
          <Zap size={22} className="text-accent" />
          <h1 className="text-2xl font-bold">Outils rapides</h1>
        </div>
        <p className="text-text-muted text-sm">Petits utilitaires du quotidien — un clic, un résultat.</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {TOOLS.map((tool) => {
          const Icon = tool.icon;
          const out = outputs[tool.id];
          return (
            <div key={tool.id} className="card p-4 flex flex-col">
              <div className="flex items-start gap-3 mb-3">
                <div className="p-2 rounded-lg bg-accent/10 border border-accent/20">
                  <Icon size={18} className="text-accent" />
                </div>
                <div>
                  <h3 className="font-semibold text-sm">{tool.label}</h3>
                  <p className="text-xs text-text-dim">{tool.desc}</p>
                </div>
              </div>

              {tool.fields?.map((f) => (
                <div key={f.key} className="mb-2">
                  {f.type === 'select' ? (
                    <select
                      className="input text-xs py-2"
                      value={inputs[tool.id]?.[f.key] ?? f.options?.[0] ?? ''}
                      onChange={(e) =>
                        setInputs((i) => ({
                          ...i,
                          [tool.id]: { ...i[tool.id], [f.key]: e.target.value },
                        }))
                      }
                    >
                      {f.options?.map((o) => (
                        <option key={o} value={o}>{o === 'to_date' ? 'Unix → Date' : 'Date → Unix'}</option>
                      ))}
                    </select>
                  ) : (
                    <input
                      className="input text-xs py-2"
                      placeholder={f.placeholder}
                      value={inputs[tool.id]?.[f.key] ?? ''}
                      onChange={(e) =>
                        setInputs((i) => ({
                          ...i,
                          [tool.id]: { ...i[tool.id], [f.key]: e.target.value },
                        }))
                      }
                    />
                  )}
                </div>
              ))}

              <button
                type="button"
                className="btn-primary text-xs mt-auto"
                onClick={() => run(tool)}
                disabled={loading === tool.id}
              >
                {loading === tool.id ? <Loader2 size={14} className="animate-spin" /> : <Play size={14} />}
                Exécuter
              </button>

              {out && (
                <div className="mt-3 relative">
                  <button
                    type="button"
                    className="absolute top-1 right-1 p-1 text-text-dim hover:text-accent"
                    onClick={() => window.pantheon.system.copyToClipboard(out)}
                  >
                    <Copy size={12} />
                  </button>
                  <pre className="bg-bg-soft rounded-lg p-2 pr-7 text-[10px] font-mono text-accent-green whitespace-pre-wrap max-h-24 overflow-auto">
                    {out}
                  </pre>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
