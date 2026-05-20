import { useState } from 'react';
import ToolRunner from '@/components/ToolRunner';
import { Cpu } from 'lucide-react';

const HW_TOOLS = [
  { key: 'hw_cpu', label: 'Processeur (CPU)', fields: [] },
  { key: 'hw_memory', label: 'Mémoire RAM', fields: [] },
  { key: 'hw_disks', label: 'Disques & stockage', fields: [] },
  { key: 'hw_gpu', label: 'Carte graphique (GPU)', fields: [] },
  { key: 'hw_usb', label: 'Périphériques USB', fields: [] },
  { key: 'hw_pci', label: 'Bus PCI / composants', fields: [] },
  { key: 'hw_net', label: 'Adaptateurs réseau', fields: [] },
  { key: 'hw_battery', label: 'Batterie', fields: [] },
  { key: 'hw_sensors', label: 'Capteurs / températures', fields: [] },
  { key: 'hw_dmi', label: 'Carte mère / DMI', fields: [] },
];

export default function Hardware() {
  const [openAll, setOpenAll] = useState(false);

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2 mb-1">
          <Cpu size={22} className="text-accent" />
          <h1 className="text-2xl font-bold">Composants & Hardware</h1>
        </div>
        <p className="text-text-muted text-sm">
          Visualisez CPU, RAM, GPU, disques, USB, PCI et informations DMI de votre machine.
        </p>
      </div>

      <div className="flex gap-2">
        <button type="button" className="btn-soft text-xs" onClick={() => setOpenAll(!openAll)}>
          {openAll ? 'Tout replier' : 'Tout déplier'}
        </button>
      </div>

      <div className="space-y-3">
        {HW_TOOLS.map((tool) => (
          <ToolRunner key={tool.key} tool={tool} categoryColor="#00ff9f" />
        ))}
      </div>
    </div>
  );
}
