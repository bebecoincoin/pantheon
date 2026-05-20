import { execFile, spawn } from 'node:child_process';
import { promisify } from 'node:util';

const execFileAsync = promisify(execFile);

export const IS_WIN = process.platform === 'win32';
export const IS_LINUX = process.platform === 'linux';
export const OS_NAME = process.platform === 'win32' ? 'Windows' : process.platform === 'darwin' ? 'macOS' : 'Linux';

export async function runCmd(
  cmd: string[],
  timeout = 15000,
  maxBuffer = 1024 * 1024
): Promise<{ stdout: string; stderr: string; code: number }> {
  if (!cmd.length) return { stdout: '', stderr: 'Commande vide', code: 1 };
  const [bin, ...args] = cmd;
  try {
    const { stdout, stderr } = await execFileAsync(bin, args, {
      timeout,
      maxBuffer,
      encoding: 'utf8',
      windowsHide: true,
    });
    return { stdout: stdout.trim(), stderr: stderr.trim(), code: 0 };
  } catch (e: any) {
    if (e?.code === 'ENOENT') {
      return { stdout: '', stderr: `Commande absente: ${bin}`, code: 127 };
    }
    if (e?.killed || e?.signal === 'SIGTERM') {
      return { stdout: '', stderr: 'Timeout', code: 1 };
    }
    return {
      stdout: (e?.stdout ?? '').toString().trim(),
      stderr: (e?.stderr ?? e?.message ?? 'Erreur').toString().trim(),
      code: typeof e?.code === 'number' ? e.code : 1,
    };
  }
}

export async function which(name: string): Promise<boolean> {
  const { code } = await runCmd(IS_WIN ? ['where', name] : ['which', name], 5000);
  return code === 0;
}

export function fmt(rows: [string, string][], title = ''): string {
  if (!rows.length) return '(aucun résultat)';
  const w = Math.min(28, Math.max(...rows.map(([k]) => k.length)));
  const lines = title ? [`=== ${title} ===`] : [];
  for (const [k, v] of rows) lines.push(`${k.padEnd(w)}  ${v}`);
  return lines.join('\n');
}

export function fmtBlock(title: string, body: string): string {
  return `=== ${title} ===\n${body || '(vide)'}`;
}

export async function httpFetch(url: string): Promise<{ status: number; headers: Record<string, string>; body: string }> {
  try {
    const res = await fetch(url, {
      headers: { 'User-Agent': 'Pantheon/1.0' },
      signal: AbortSignal.timeout(12000),
    });
    const headers: Record<string, string> = {};
    res.headers.forEach((v, k) => {
      headers[k] = v;
    });
    const body = (await res.text()).slice(0, 12000);
    return { status: res.status, headers, body };
  } catch (e: any) {
    return { status: 0, headers: {}, body: e?.message ?? 'Erreur réseau' };
  }
}
