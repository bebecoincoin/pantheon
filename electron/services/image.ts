import * as crypto from 'node:crypto';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PNG } from 'pngjs';
import { runCmd, which, fmt, fmtBlock } from './shell';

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

function calcEntropy(data: Buffer): number {
  if (!data.length) return 0;
  const cnt = new Map<number, number>();
  for (const b of data) cnt.set(b, (cnt.get(b) ?? 0) + 1);
  let ent = 0;
  for (const c of cnt.values()) {
    const p = c / data.length;
    ent -= p * Math.log2(p);
  }
  return ent;
}

function decodeLsbFromPng(buf: Buffer): { message: string; bitsAvailable: number } {
  try {
    const png = PNG.sync.read(buf);
    const bits: string[] = [];
    for (const b of png.data) bits.push(String(b & 1));
    let msg = '';
    for (let i = 0; i < bits.length - 7; i += 8) {
      const byte = bits.slice(i, i + 8).join('');
      if (byte === '11111111' && bits.slice(i + 8, i + 16).join('') === '11111110') break;
      const v = parseInt(byte, 2);
      if ((v >= 32 && v <= 126) || [9, 10, 13].includes(v)) msg += String.fromCharCode(v);
    }
    return { message: msg || '(aucun message LSB détecté)', bitsAvailable: bits.length };
  } catch {
    return { message: '(non applicable — pas un PNG valide)', bitsAvailable: 0 };
  }
}

function readPngChunks(buf: Buffer): string[] {
  const chunks: string[] = [];
  if (buf.length < 8 || buf.toString('ascii', 1, 4) !== 'PNG') return chunks;
  let off = 8;
  while (off + 8 <= buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString('ascii', off + 4, off + 8);
    chunks.push(`${type} (${len} o)`);
    off += 12 + len;
    if (type === 'IEND') break;
  }
  return chunks;
}

function colorStatsFromPng(buf: Buffer): ImageAnalysis['colorStats'] {
  try {
    const png = PNG.sync.read(buf);
    let r = 0, g = 0, b = 0;
    const n = png.width * png.height;
    const colors = new Set<string>();
    for (let i = 0; i < png.data.length; i += 4) {
      r += png.data[i];
      g += png.data[i + 1];
      b += png.data[i + 2];
      colors.add(`${png.data[i]},${png.data[i + 1]},${png.data[i + 2]}`);
    }
    return {
      avgR: Math.round(r / n),
      avgG: Math.round(g / n),
      avgB: Math.round(b / n),
      uniqueColors: colors.size,
    };
  } catch {
    return null;
  }
}

function mimeFromExt(ext: string): string {
  const map: Record<string, string> = {
    '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
    '.gif': 'image/gif', '.webp': 'image/webp', '.bmp': 'image/bmp',
    '.tiff': 'image/tiff', '.tif': 'image/tiff', '.ico': 'image/x-icon',
  };
  return map[ext.toLowerCase()] ?? 'application/octet-stream';
}

function stegoHints(entropy: number, lsbMsg: string, chunks: string[], strings: string[]): string[] {
  const hints: string[] = [];
  if (entropy > 7.5) hints.push('Entropie élevée — possible chiffrement ou données compressées');
  if (lsbMsg && !lsbMsg.startsWith('(')) hints.push('Message caché LSB détecté dans les bits de poids faible');
  if (chunks.some((c) => c.startsWith('tEXt') || c.startsWith('iTXt') || c.startsWith('zTXt'))) {
    hints.push('Métadonnées texte présentes dans les chunks PNG');
  }
  const suspicious = strings.filter((s) =>
    /password|secret|flag\{|http|\.exe|hidden|steg/i.test(s)
  );
  if (suspicious.length) hints.push(`Strings suspectes: ${suspicious.slice(0, 3).join(' | ')}`);
  if (!hints.length) hints.push('Aucune anomalie évidente — analyse manuelle recommandée');
  return hints;
}

export async function analyzeImage(filePath: string): Promise<ImageAnalysis> {
  const fp = path.resolve(filePath.trim().replace(/^"|"$/g, ''));
  if (!fs.existsSync(fp) || !fs.statSync(fp).isFile()) {
    throw new Error('Fichier introuvable');
  }

  const buf = fs.readFileSync(fp);
  const ext = path.extname(fp);
  const md5 = crypto.createHash('md5').update(buf).digest('hex');
  const sha256 = crypto.createHash('sha256').update(buf).digest('hex');
  const entropy = calcEntropy(buf);

  let width: number | null = null;
  let height: number | null = null;
  let format = ext.replace('.', '').toUpperCase() || 'INCONNU';

  if (['.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp'].includes(ext.toLowerCase())) {
    try {
      const png = PNG.sync.read(buf);
      width = png.width;
      height = png.height;
      format = 'PNG';
    } catch {
      // JPEG/GIF — dimensions via file command or skip
    }
  }

  const { stdout: fileOut } = await runCmd(['file', '-b', fp]);
  const dimMatch = fileOut.match(/(\d+)\s*x\s*(\d+)/);
  if (dimMatch) {
    width = parseInt(dimMatch[1], 10);
    height = parseInt(dimMatch[2], 10);
  }

  const { message: lsbMessage, bitsAvailable: lsbBitsAvailable } = decodeLsbFromPng(buf);
  const pngChunks = readPngChunks(buf);
  const colorStats = colorStatsFromPng(buf);

  let exif = '';
  if (await which('exiftool')) {
    const { stdout } = await runCmd(['exiftool', fp], 10000);
    exif = stdout.slice(0, 4000);
  } else if (await which('identify')) {
    const { stdout } = await runCmd(['identify', '-verbose', fp], 10000);
    exif = stdout.slice(0, 4000);
  }

  const { stdout: strOut } = await runCmd(['strings', '-n', '5', fp]);
  const strings = strOut.split('\n').filter(Boolean).slice(0, 40);

  let binwalk = '';
  if (await which('binwalk')) {
    const { stdout } = await runCmd(['binwalk', fp], 15000);
    binwalk = stdout.slice(0, 2000);
  }

  const mime = mimeFromExt(ext);
  const previewDataUrl = `data:${mime};base64,${buf.toString('base64')}`;

  return {
    path: fp,
    fileName: path.basename(fp),
    size: buf.length,
    md5,
    sha256,
    mime,
    format,
    width,
    height,
    entropy: parseFloat(entropy.toFixed(4)),
    lsbMessage,
    lsbBitsAvailable,
    pngChunks,
    exif,
    fileType: fileOut || format,
    strings,
    binwalk,
    colorStats,
    stegoHints: stegoHints(entropy, lsbMessage, pngChunks, strings),
    previewDataUrl,
  };
}

export function formatImageReport(a: ImageAnalysis): string {
  const rows: [string, string][] = [
    ['Fichier', a.fileName],
    ['Taille', `${a.size.toLocaleString()} o`],
    ['Type', a.fileType],
    ['Dimensions', a.width && a.height ? `${a.width}×${a.height}` : 'N/A'],
    ['MD5', a.md5],
    ['SHA256', a.sha256],
    ['Entropie', String(a.entropy)],
    ['Bits LSB dispo', String(a.lsbBitsAvailable)],
  ];
  if (a.colorStats) {
    rows.push(['Couleur moyenne', `RGB(${a.colorStats.avgR}, ${a.colorStats.avgG}, ${a.colorStats.avgB})`]);
    rows.push(['Couleurs uniques', String(a.colorStats.uniqueColors)]);
  }
  let out = fmt(rows, 'Analyse image');
  out += '\n\n' + fmtBlock('Indices stéganographie', a.stegoHints.map((h, i) => `${i + 1}. ${h}`).join('\n'));
  out += '\n\n' + fmtBlock('Message LSB', a.lsbMessage);
  if (a.pngChunks.length) out += '\n\n' + fmtBlock('Chunks PNG', a.pngChunks.join('\n'));
  if (a.exif) out += '\n\n' + fmtBlock('EXIF / Métadonnées', a.exif);
  if (a.binwalk) out += '\n\n' + fmtBlock('Binwalk', a.binwalk);
  if (a.strings.length) out += '\n\n' + fmtBlock('Strings', a.strings.join('\n'));
  return out;
}
