interface CategoryDef {
  id: string;
  name: string;
  icon: string;
  color: string;
  description: string;
  tools: {
    key: string;
    label: string;
    description?: string;
    fields: {
      key: string;
      label: string;
      placeholder?: string;
      type: 'entry' | 'file' | 'combo';
      options?: string[];
    }[];
  }[];
}

interface HardwareOverview {
  hostname: string;
  platform: string;
  arch: string;
  uptime: string;
  cpuModel: string;
  cpuCores: number;
  cpuSpeed: number;
  memoryTotal: string;
  memoryFree: string;
  memoryUsedPct: number;
  gpus: string[];
  disks: { device: string; size: string; mount?: string }[];
  osVersion: string;
}

interface ImageAnalysis {
  path: string;
  fileName: string;
  size: number;
  md5: string;
  sha256: string;
  mime: string;
  format: string;
  width: number | null;
  height: number | null;
  entropy: number;
  lsbMessage: string;
  lsbBitsAvailable: number;
  pngChunks: string[];
  exif: string;
  fileType: string;
  strings: string[];
  binwalk: string;
  colorStats: {
    avgR: number;
    avgG: number;
    avgB: number;
    uniqueColors: number;
  } | null;
  stegoHints: string[];
  previewDataUrl: string;
}

interface Window {
  pantheon: {
    app: {
      version: () => Promise<string>;
      openExternal: (url: string) => Promise<void>;
    };
    tools: {
      categories: () => Promise<CategoryDef[]>;
      run: (key: string, params: Record<string, string>) => Promise<{ ok: boolean; output: string }>;
    };
    hardware: {
      overview: () => Promise<HardwareOverview>;
    };
    image: {
      analyze: (filePath: string) => Promise<{
        ok: boolean;
        analysis?: ImageAnalysis;
        report?: string;
        error?: string;
      }>;
      pickAndAnalyze: () => Promise<{
        ok: boolean;
        canceled?: boolean;
        analysis?: ImageAnalysis;
        report?: string;
        error?: string;
      }>;
    };
    system: {
      pickFile: () => Promise<{ ok: boolean; path?: string; canceled?: boolean }>;
      pickFolder: () => Promise<{ ok: boolean; path?: string; canceled?: boolean }>;
      copyToClipboard: (text: string) => Promise<{ ok: boolean }>;
    };
  };
}

export type { CategoryDef, HardwareOverview, ImageAnalysis };
