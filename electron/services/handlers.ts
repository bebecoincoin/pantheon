import { ipcMain, dialog, clipboard } from 'electron';
import { CATEGORIES } from './registry';
import { runTool, getHardwareOverview, ToolParams } from './executors';
import { analyzeImage, formatImageReport } from './image';

export function registerToolHandlers() {
  ipcMain.handle('tools:categories', () => CATEGORIES);

  ipcMain.handle('tools:run', async (_e, key: string, params: ToolParams) => {
    const output = await runTool(key, params);
    return { ok: true, output };
  });

  ipcMain.handle('hardware:overview', async () => getHardwareOverview());

  ipcMain.handle('image:analyze', async (_e, filePath: string) => {
    try {
      const analysis = await analyzeImage(filePath);
      return { ok: true, analysis, report: formatImageReport(analysis) };
    } catch (e: any) {
      return { ok: false, error: e?.message ?? 'Erreur analyse' };
    }
  });

  ipcMain.handle('image:pick-and-analyze', async () => {
    const res = await dialog.showOpenDialog({
      properties: ['openFile'],
      title: 'Analyser une image',
      filters: [
        { name: 'Images', extensions: ['png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp', 'tiff', 'ico'] },
        { name: 'Tous', extensions: ['*'] },
      ],
    });
    if (res.canceled || !res.filePaths[0]) return { ok: false, canceled: true };
    try {
      const analysis = await analyzeImage(res.filePaths[0]);
      return { ok: true, analysis, report: formatImageReport(analysis) };
    } catch (e: any) {
      return { ok: false, error: e?.message ?? 'Erreur analyse' };
    }
  });

  ipcMain.handle('system:pick-file', async (_e, filters?: { name: string; extensions: string[] }[]) => {
    const res = await dialog.showOpenDialog({
      properties: ['openFile'],
      title: 'Sélectionner un fichier',
      filters: filters ?? [{ name: 'Tous', extensions: ['*'] }],
    });
    if (res.canceled || !res.filePaths[0]) return { ok: false, canceled: true };
    return { ok: true, path: res.filePaths[0] };
  });

  ipcMain.handle('system:pick-folder', async () => {
    const res = await dialog.showOpenDialog({
      properties: ['openDirectory'],
      title: 'Sélectionner un dossier',
    });
    if (res.canceled || !res.filePaths[0]) return { ok: false, canceled: true };
    return { ok: true, path: res.filePaths[0] };
  });

  ipcMain.handle('system:clipboard', (_e, text: string) => {
    clipboard.writeText(text);
    return { ok: true };
  });
}
