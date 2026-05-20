import { useState } from 'react';
import { Play, Copy, Download, FileUp, Loader2 } from 'lucide-react';
import clsx from 'clsx';

interface ToolField {
  key: string;
  label: string;
  placeholder?: string;
  type: 'entry' | 'file' | 'combo';
  options?: string[];
}

interface ToolDef {
  key: string;
  label: string;
  fields: ToolField[];
}

interface Props {
  tool: ToolDef;
  categoryColor?: string;
}

export default function ToolRunner({ tool, categoryColor }: Props) {
  const [params, setParams] = useState<Record<string, string>>(() => {
    const init: Record<string, string> = {};
    for (const f of tool.fields) {
      if (f.type === 'combo' && f.options?.[0]) init[f.key] = f.options[0];
      else init[f.key] = '';
    }
    return init;
  });
  const [output, setOutput] = useState('');
  const [loading, setLoading] = useState(false);
  const [expanded, setExpanded] = useState(false);

  const setField = (key: string, val: string) => setParams((p) => ({ ...p, [key]: val }));

  const pickFile = async (key: string) => {
    const res = await window.pantheon.system.pickFile();
    if (res.ok && res.path) setField(key, res.path);
  };

  const run = async () => {
    setLoading(true);
    setOutput('');
    try {
      const res = await window.pantheon.tools.run(tool.key, params);
      setOutput(res.output);
      setExpanded(true);
    } catch (e: any) {
      setOutput(`Erreur: ${e?.message ?? e}`);
    } finally {
      setLoading(false);
    }
  };

  const copy = () => window.pantheon.system.copyToClipboard(output);

  const download = () => {
    const blob = new Blob([output], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `pantheon_${tool.key}_${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="card overflow-hidden">
      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-bg-soft/50 transition"
      >
        <div className="flex items-center gap-3">
          <div
            className="w-2 h-2 rounded-full"
            style={{ backgroundColor: categoryColor ?? '#00ff88', boxShadow: `0 0 8px ${categoryColor ?? '#00ff88'}` }}
          />
          <span className="font-medium text-sm">{tool.label}</span>
        </div>
        <span className="text-text-dim text-xs">{expanded ? '▲' : '▼'}</span>
      </button>

      {expanded && (
        <div className="px-4 pb-4 border-t border-bg-border pt-4 space-y-4">
          {tool.fields.length > 0 && (
            <div className="grid gap-3 sm:grid-cols-2">
              {tool.fields.map((f) => (
                <div key={f.key} className={f.type === 'entry' && f.key === 'target' ? 'sm:col-span-2' : ''}>
                  <label className="label">{f.label}</label>
                  {f.type === 'combo' ? (
                    <select
                      className="input"
                      value={params[f.key] ?? ''}
                      onChange={(e) => setField(f.key, e.target.value)}
                    >
                      {f.options?.map((o) => (
                        <option key={o} value={o}>{o}</option>
                      ))}
                    </select>
                  ) : f.type === 'file' ? (
                    <div className="flex gap-2">
                      <input
                        className="input flex-1"
                        value={params[f.key] ?? ''}
                        onChange={(e) => setField(f.key, e.target.value)}
                        placeholder="Chemin du fichier..."
                      />
                      <button type="button" className="btn-soft shrink-0" onClick={() => pickFile(f.key)}>
                        <FileUp size={16} />
                      </button>
                    </div>
                  ) : (
                    <input
                      className="input"
                      value={params[f.key] ?? ''}
                      onChange={(e) => setField(f.key, e.target.value)}
                      placeholder={f.placeholder}
                    />
                  )}
                </div>
              ))}
            </div>
          )}

          <div className="flex gap-2">
            <button type="button" className="btn-primary" onClick={run} disabled={loading}>
              {loading ? <Loader2 size={16} className="animate-spin" /> : <Play size={16} />}
              Exécuter
            </button>
          </div>

          {output && (
            <div className="relative">
              <div className="flex gap-2 mb-2">
                <button type="button" className="btn-ghost text-xs py-1 px-2" onClick={copy}>
                  <Copy size={14} /> Copier
                </button>
                <button type="button" className="btn-ghost text-xs py-1 px-2" onClick={download}>
                  <Download size={14} /> Export TXT
                </button>
              </div>
              <pre className={clsx(
                'bg-bg-soft border border-bg-border rounded-lg p-4 text-xs font-mono',
                'text-accent-green/90 overflow-auto max-h-[400px] whitespace-pre-wrap'
              )}>
                {output}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export type { CategoryDef, ToolDef };
