import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import ToolRunner from '@/components/ToolRunner';
import type { CategoryDef } from '@/types/global';

const ICONS: Record<string, string> = {
  osint: '🔍', network: '🌐', web: '🕸', crypto: '🔐',
  stego: '🖼', forensics: '🔬', system: '⚙', utils: '🛠',
};

export default function CategoryPage() {
  const { id } = useParams<{ id: string }>();
  const [category, setCategory] = useState<CategoryDef | null>(null);

  useEffect(() => {
    window.pantheon.tools.categories().then((cats) => {
      setCategory(cats.find((c) => c.id === id) ?? null);
    });
  }, [id]);

  if (!category) {
    return <div className="text-text-muted">Chargement…</div>;
  }

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2 mb-1">
          <span className="text-2xl">{ICONS[category.id] ?? '⚡'}</span>
          <h1 className="text-2xl font-bold" style={{ color: category.color }}>{category.name}</h1>
        </div>
        <p className="text-text-muted text-sm">{category.description}</p>
        <div className="mt-2">
          <span className="badge-green">{category.tools.length} outils</span>
        </div>
      </div>

      <div className="space-y-3">
        {category.tools.map((tool) => (
          <ToolRunner key={tool.key} tool={tool} categoryColor={category.color} />
        ))}
      </div>
    </div>
  );
}
