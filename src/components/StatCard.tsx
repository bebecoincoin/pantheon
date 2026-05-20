import clsx from 'clsx';
import type { LucideIcon } from 'lucide-react';

interface Props {
  label: string;
  value: string;
  sub?: string;
  icon: LucideIcon;
  accent?: 'green' | 'cyan' | 'violet';
  pct?: number;
}

export default function StatCard({ label, value, sub, icon: Icon, accent = 'green', pct }: Props) {
  const colors = {
    green: 'text-accent-green border-accent-green/20 bg-accent-green/5',
    cyan: 'text-accent-cyan border-accent-cyan/20 bg-accent-cyan/5',
    violet: 'text-accent-violet border-accent-violet/20 bg-accent-violet/5',
  };

  return (
    <div className={clsx('card p-4 border', colors[accent])}>
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0 flex-1">
          <div className="text-[11px] uppercase tracking-wider text-text-muted font-semibold">{label}</div>
          <div className="text-lg font-bold text-text mt-1 truncate" title={value}>{value}</div>
          {sub && <div className="text-xs text-text-dim mt-0.5 truncate">{sub}</div>}
          {pct != null && (
            <div className="mt-3">
              <div className="h-1.5 rounded-full bg-bg-border overflow-hidden">
                <div
                  className="h-full rounded-full bg-accent transition-all"
                  style={{ width: `${Math.min(pct, 100)}%` }}
                />
              </div>
              <div className="text-[10px] text-text-dim mt-1">{pct}% utilisé</div>
            </div>
          )}
        </div>
        <div className={clsx('p-2 rounded-lg border', colors[accent])}>
          <Icon size={18} />
        </div>
      </div>
    </div>
  );
}
