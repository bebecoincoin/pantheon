import type { ReactNode } from 'react';
import { useCallback, useState } from 'react';
import {
  Upload, Image as ImageIcon, Shield, Copy, Download, Loader2,
  AlertTriangle, FileSearch, Binary, Type,
} from 'lucide-react';
import clsx from 'clsx';
import type { ImageAnalysis } from '@/types/global';

type Tab = 'overview' | 'stego' | 'meta' | 'strings';

export default function ImageLab() {
  const [analysis, setAnalysis] = useState<ImageAnalysis | null>(null);
  const [report, setReport] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const [tab, setTab] = useState<Tab>('overview');

  const runAnalysis = useCallback(async (filePath: string) => {
    setLoading(true);
    setError('');
    try {
      const res = await window.pantheon.image.analyze(filePath);
      if (res.ok && res.analysis) {
        setAnalysis(res.analysis);
        setReport(res.report ?? '');
        setTab('overview');
      } else {
        setError(res.error ?? 'Analyse échouée');
      }
    } catch (e: any) {
      setError(e?.message ?? 'Erreur');
    } finally {
      setLoading(false);
    }
  }, []);

  const pickFile = async () => {
    const res = await window.pantheon.image.pickAndAnalyze();
    if (res.canceled) return;
    if (res.ok && res.analysis) {
      setAnalysis(res.analysis);
      setReport(res.report ?? '');
      setTab('overview');
      setError('');
    } else {
      setError(res.error ?? 'Erreur');
    }
  };

  const onDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const path = (file as File & { path?: string }).path;
    if (path) await runAnalysis(path);
    else setError('Glissez un fichier depuis le gestionnaire de fichiers');
  };

  const copyReport = () => window.pantheon.system.copyToClipboard(report);
  const downloadReport = () => {
    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `pantheon_image_${analysis?.fileName ?? 'report'}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const tabs: { id: Tab; label: string; icon: typeof ImageIcon }[] = [
    { id: 'overview', label: 'Vue d\'ensemble', icon: ImageIcon },
    { id: 'stego', label: 'Stégano / LSB', icon: Shield },
    { id: 'meta', label: 'Métadonnées', icon: FileSearch },
    { id: 'strings', label: 'Strings', icon: Type },
  ];

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2 mb-1">
          <ImageIcon size={22} className="text-accent-cyan" />
          <h1 className="text-2xl font-bold">Image Lab</h1>
          <span className="badge-cyan">Stégano</span>
        </div>
        <p className="text-text-muted text-sm">
          Uploadez une image pour analyser métadonnées, entropie, LSB, chunks PNG, binwalk et strings cachées.
        </p>
      </div>

      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={onDrop}
        className={clsx(
          'card p-8 border-2 border-dashed transition text-center cursor-pointer',
          dragOver ? 'border-accent bg-accent/5 shadow-neon' : 'border-bg-border hover:border-accent/40'
        )}
        onClick={pickFile}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === 'Enter' && pickFile()}
      >
        {loading ? (
          <Loader2 size={40} className="mx-auto text-accent animate-spin mb-3" />
        ) : (
          <Upload size={40} className="mx-auto text-accent-cyan mb-3" />
        )}
        <p className="font-medium">Glissez une image ici ou cliquez pour parcourir</p>
        <p className="text-text-dim text-xs mt-1">PNG, JPG, GIF, WebP, BMP, TIFF</p>
      </div>

      {error && (
        <div className="card p-4 border-accent-red/30 bg-accent-red/5 text-accent-red text-sm flex items-center gap-2">
          <AlertTriangle size={16} /> {error}
        </div>
      )}

      {analysis && (
        <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
          <div className="space-y-4">
            <div className="card p-3 overflow-hidden">
              <img
                src={analysis.previewDataUrl}
                alt={analysis.fileName}
                className="w-full rounded-lg object-contain max-h-[280px] bg-bg-soft"
              />
              <p className="text-xs font-mono text-text-dim mt-2 truncate">{analysis.fileName}</p>
            </div>

            <div className="grid grid-cols-2 gap-2">
              {[
                ['Taille', `${(analysis.size / 1024).toFixed(1)} Ko`],
                ['Format', analysis.format],
                ['Dimensions', analysis.width ? `${analysis.width}×${analysis.height}` : 'N/A'],
                ['Entropie', String(analysis.entropy)],
              ].map(([k, v]) => (
                <div key={k} className="card p-3">
                  <div className="text-[10px] uppercase text-text-dim">{k}</div>
                  <div className="text-sm font-mono font-semibold truncate">{v}</div>
                </div>
              ))}
            </div>

            <div className="flex gap-2">
              <button type="button" className="btn-soft text-xs flex-1" onClick={copyReport}>
                <Copy size={14} /> Copier
              </button>
              <button type="button" className="btn-soft text-xs flex-1" onClick={downloadReport}>
                <Download size={14} /> Export
              </button>
            </div>
          </div>

          <div className="card overflow-hidden">
            <div className="flex border-b border-bg-border overflow-x-auto">
              {tabs.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  type="button"
                  onClick={() => setTab(id)}
                  className={clsx(
                    'flex items-center gap-2 px-4 py-3 text-sm whitespace-nowrap transition border-b-2 -mb-px',
                    tab === id
                      ? 'border-accent text-accent bg-accent/5'
                      : 'border-transparent text-text-muted hover:text-text'
                  )}
                >
                  <Icon size={14} /> {label}
                </button>
              ))}
            </div>

            <div className="p-4 max-h-[520px] overflow-y-auto">
              {tab === 'overview' && (
                <div className="space-y-4">
                  <Section title="Hashes">
                    <Row label="MD5" value={analysis.md5} />
                    <Row label="SHA256" value={analysis.sha256} mono />
                  </Section>
                  <Section title="Type fichier">
                    <p className="text-sm font-mono text-text-muted">{analysis.fileType}</p>
                  </Section>
                  {analysis.colorStats && (
                    <Section title="Couleurs">
                      <Row label="Moyenne RGB" value={`${analysis.colorStats.avgR}, ${analysis.colorStats.avgG}, ${analysis.colorStats.avgB}`} />
                      <Row label="Couleurs uniques" value={String(analysis.colorStats.uniqueColors)} />
                      <div
                        className="mt-2 h-8 rounded-lg border border-bg-border"
                        style={{
                          background: `rgb(${analysis.colorStats.avgR},${analysis.colorStats.avgG},${analysis.colorStats.avgB})`,
                        }}
                      />
                    </Section>
                  )}
                  <Section title="Indices stéganographie">
                    <ul className="space-y-2">
                      {analysis.stegoHints.map((h, i) => (
                        <li key={i} className="text-sm flex gap-2 text-accent-cyan">
                          <Binary size={14} className="shrink-0 mt-0.5" /> {h}
                        </li>
                      ))}
                    </ul>
                  </Section>
                </div>
              )}

              {tab === 'stego' && (
                <div className="space-y-4">
                  <Section title="Message LSB (bits de poids faible)">
                    <pre className="bg-bg-soft rounded-lg p-3 text-sm font-mono text-accent-green whitespace-pre-wrap">
                      {analysis.lsbMessage}
                    </pre>
                    <p className="text-xs text-text-dim mt-2">{analysis.lsbBitsAvailable.toLocaleString()} bits analysés</p>
                  </Section>
                  {analysis.pngChunks.length > 0 && (
                    <Section title="Chunks PNG">
                      <ul className="font-mono text-xs space-y-1 text-text-muted">
                        {analysis.pngChunks.map((c, i) => (
                          <li key={i} className="flex gap-2">
                            <span className="text-accent">{String(i + 1).padStart(2, '0')}</span> {c}
                          </li>
                        ))}
                      </ul>
                    </Section>
                  )}
                  {analysis.binwalk && (
                    <Section title="Binwalk">
                      <pre className="bg-bg-soft rounded-lg p-3 text-xs font-mono text-text-muted overflow-auto">{analysis.binwalk}</pre>
                    </Section>
                  )}
                </div>
              )}

              {tab === 'meta' && (
                <div>
                  {analysis.exif ? (
                    <pre className="bg-bg-soft rounded-lg p-3 text-xs font-mono text-text-muted whitespace-pre-wrap">{analysis.exif}</pre>
                  ) : (
                    <p className="text-text-dim text-sm">
                      Pas de métadonnées EXIF détectées. Installez <code className="text-accent">exiftool</code> pour plus de détails.
                    </p>
                  )}
                </div>
              )}

              {tab === 'strings' && (
                <div>
                  {analysis.strings.length ? (
                    <ul className="font-mono text-xs space-y-1">
                      {analysis.strings.map((s, i) => (
                        <li key={i} className="text-text-muted border-b border-bg-border/50 py-1">{s}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-text-dim text-sm">Aucune string trouvée (min 5 caractères)</p>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div>
      <h3 className="text-xs uppercase tracking-wider text-text-muted font-semibold mb-2">{title}</h3>
      {children}
    </div>
  );
}

function Row({ label, value, mono }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="flex justify-between gap-4 py-1 text-sm border-b border-bg-border/40 last:border-0">
      <span className="text-text-dim shrink-0">{label}</span>
      <span className={clsx('text-right break-all', mono && 'font-mono text-xs text-accent-green')}>{value}</span>
    </div>
  );
}
