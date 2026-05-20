import { contextBridge, ipcRenderer } from 'electron';

export interface CategoryDef {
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

export interface HardwareOverview {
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

export interface ImageAnalysis {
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

const api = {
  app: {
    version: () => ipcRenderer.invoke('app:version') as Promise<string>,
    openExternal: (url: string) => ipcRenderer.invoke('app:open-external', url),
  },
  tools: {
    categories: () => ipcRenderer.invoke('tools:categories') as Promise<CategoryDef[]>,
    run: (key: string, params: Record<string, string>) =>
      ipcRenderer.invoke('tools:run', key, params) as Promise<{ ok: boolean; output: string }>,
  },
  hardware: {
    overview: () => ipcRenderer.invoke('hardware:overview') as Promise<HardwareOverview>,
  },
  image: {
    analyze: (filePath: string) =>
      ipcRenderer.invoke('image:analyze', filePath) as Promise<{
        ok: boolean;
        analysis?: ImageAnalysis;
        report?: string;
        error?: string;
      }>,
    pickAndAnalyze: () =>
      ipcRenderer.invoke('image:pick-and-analyze') as Promise<{
        ok: boolean;
        canceled?: boolean;
        analysis?: ImageAnalysis;
        report?: string;
        error?: string;
      }>,
  },
  system: {
    pickFile: () =>
      ipcRenderer.invoke('system:pick-file') as Promise<{ ok: boolean; path?: string; canceled?: boolean }>,
    pickFolder: () =>
      ipcRenderer.invoke('system:pick-folder') as Promise<{ ok: boolean; path?: string; canceled?: boolean }>,
    copyToClipboard: (text: string) => ipcRenderer.invoke('system:clipboard', text) as Promise<{ ok: boolean }>,
  },
};

contextBridge.exposeInMainWorld('pantheon', api);

export type PantheonAPI = typeof api;
