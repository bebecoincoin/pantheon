import * as crypto from 'node:crypto';
import * as dns from 'node:dns/promises';
import * as fs from 'node:fs';
import * as net from 'node:net';
import * as os from 'node:os';
import * as path from 'node:path';
import * as tls from 'node:tls';
import { PNG } from 'pngjs';
import {
  runCmd,
  which,
  fmt,
  fmtBlock,
  httpFetch,
  IS_WIN,
  IS_LINUX,
  OS_NAME,
} from './shell';
import {
  execHwCpu,
  execHwMemory,
  execHwDisks,
  execHwGpu,
  execHwUsb,
  execHwPci,
  execHwNet,
  execHwBattery,
  execHwSensors,
  execHwDmi,
  getHardwareOverview,
} from './hardware';

export type ToolParams = Record<string, string>;

async function resolve(host: string): Promise<string> {
  try {
    return (await dns.lookup(host)).address;
  } catch {
    return host;
  }
}

async function ping(host: string): Promise<boolean> {
  const { code } = await runCmd(
    IS_WIN ? ['ping', '-n', '1', '-w', '1500', host] : ['ping', '-c', '1', '-W', '2', host],
    5000
  );
  return code === 0;
}

async function scanPorts(host: string, ports: number[]): Promise<[number, string][]> {
  const ip = await resolve(host);
  const open: [number, string][] = [];
  const svc: Record<number, string> = {
    21: 'FTP', 22: 'SSH', 80: 'HTTP', 443: 'HTTPS', 3306: 'MySQL', 8080: 'HTTP-Alt',
  };
  for (const port of ports) {
    await new Promise<void>((resolveP) => {
      const s = net.createConnection({ host: ip, port, timeout: 700 }, () => {
        open.push([port, svc[port] ?? 'open']);
        s.destroy();
        resolveP();
      });
      s.on('error', () => {
        s.destroy();
        resolveP();
      });
      s.on('timeout', () => {
        s.destroy();
        resolveP();
      });
    });
  }
  return open;
}

// ── OSINT ─────────────────────────────────────────────────────

async function osintIp(p: ToolParams): Promise<string> {
  const target = (p.target ?? '').trim();
  if (!target) return 'Erreur: cible vide';
  const ip = await resolve(target);
  const rows: [string, string][] = [
    ['Cible', target],
    ['IP', ip],
    ['Ping', (await ping(ip)) ? 'OK' : 'Timeout'],
  ];
  try {
    const rev = await dns.reverse(ip);
    rows.push(['Reverse DNS', rev[0] ?? 'N/A']);
  } catch {
    rows.push(['Reverse DNS', 'N/A']);
  }
  try {
    const res = await fetch(`http://ip-api.com/json/${ip}?fields=country,city,isp,org,as`, {
      signal: AbortSignal.timeout(8000),
    });
    const g = await res.json();
    for (const k of ['country', 'city', 'isp', 'org', 'as'] as const) {
      if (g[k]) rows.push([k, String(g[k])]);
    }
  } catch { /* ignore */ }
  return fmt(rows, 'IP / Domaine recon');
}

async function osintDns(p: ToolParams): Promise<string> {
  const domain = (p.target ?? '').trim();
  if (IS_WIN) {
    const { stdout } = await runCmd(['nslookup', domain]);
    return fmtBlock('DNS', stdout || 'N/A');
  }
  const { stdout } = await runCmd(['dig', '+noall', '+answer', domain]);
  return fmtBlock('DNS', stdout || 'N/A');
}

async function osintWhois(p: ToolParams): Promise<string> {
  const target = (p.target ?? '').trim();
  const { stdout, stderr, code } = await runCmd(['whois', target], 20000);
  if (code === 127) return 'Installez whois (dnf install whois)';
  return fmtBlock('WHOIS', stdout || stderr);
}

async function osintSub(p: ToolParams): Promise<string> {
  const domain = (p.target ?? '').trim();
  const parts = domain.split('.');
  const base = parts.length === 2 ? domain : parts.slice(-2).join('.');
  const found: string[] = [];
  for (const w of ['www', 'mail', 'api', 'dev', 'admin', 'ftp', 'staging', 'test', 'cdn', 'vpn', 'portal']) {
    const fqdn = `${w}.${base}`;
    try {
      await dns.lookup(fqdn);
      found.push(fqdn);
    } catch { /* skip */ }
  }
  return fmt([['Sous-domaines', found.join(', ') || 'aucun']], 'Subdomains');
}

async function osintCrt(p: ToolParams): Promise<string> {
  const domain = (p.target ?? '').trim();
  const url = `https://crt.sh/?q=${encodeURIComponent(domain)}&output=json`;
  const res = await fetch(url, { signal: AbortSignal.timeout(12000) });
  const data = (await res.json()).slice(0, 20) as { name_value?: string }[];
  const rows = data.map((d, i) => [String(i + 1), d.name_value ?? ''] as [string, string]);
  return fmt(rows, 'crt.sh');
}

async function osintEmail(p: ToolParams): Promise<string> {
  const email = (p.target ?? '').trim();
  const ok = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  const domain = email.split('@')[1] ?? '';
  const rows: [string, string][] = [['Format', ok ? 'Valide' : 'Invalide']];
  if (domain) {
    try {
      const mx = await dns.resolveMx(domain);
      rows.push(['MX', mx.map((m) => `${m.exchange} (${m.priority})`).join(', ') || 'aucun']);
    } catch {
      rows.push(['MX', 'Erreur résolution']);
    }
  }
  return fmt(rows, 'Analyse email');
}

async function osintMac(p: ToolParams): Promise<string> {
  const mac = (p.target ?? '').trim().replace(/-/g, ':').toUpperCase();
  const prefix = mac.slice(0, 8);
  const oui: Record<string, string> = {
    '00:50:56': 'VMware',
    '08:00:27': 'VirtualBox',
    '52:54:00': 'QEMU/KVM',
    '00:0C:29': 'VMware',
    '00:1A:11': 'Google',
    '3C:22:FB': 'Apple',
    'DC:A6:32': 'Raspberry Pi',
    'B8:27:EB': 'Raspberry Pi',
  };
  const vendor = oui[prefix] ?? 'Inconnu (base locale)';
  return fmt([
    ['MAC', mac],
    ['Préfixe OUI', prefix],
    ['Fabricant', vendor],
  ], 'Lookup MAC');
}

// ── Réseau ────────────────────────────────────────────────────

async function netScan(p: ToolParams): Promise<string> {
  const host = (p.target ?? '127.0.0.1').trim();
  const ports = (p.extra ?? '21,22,80,443,8080,3306,5432,6379')
    .split(',')
    .map((x) => parseInt(x.trim(), 10))
    .filter((n) => !isNaN(n));
  const open = await scanPorts(host, ports);
  const rows: [string, string][] = open.length
    ? open.map(([a, b]) => [String(a), b] as [string, string])
    : [['—', 'Aucun port ouvert']];
  return fmt(rows, `Scan ${host}`);
}

async function netTrace(p: ToolParams): Promise<string> {
  const host = (p.target ?? '').trim();
  const { stdout } = await runCmd(
    IS_WIN ? ['tracert', '-d', host] : ['traceroute', '-m', '20', host],
    45000
  );
  return fmtBlock('Traceroute', stdout || 'N/A');
}

async function netIf(): Promise<string> {
  if (IS_WIN) {
    const { stdout } = await runCmd(['ipconfig', '/all']);
    return fmtBlock('Interfaces', stdout);
  }
  let { stdout } = await runCmd(['ip', 'addr']);
  if (!stdout) ({ stdout } = await runCmd(['ifconfig']));
  return fmtBlock('Interfaces', stdout);
}

async function netConn(): Promise<string> {
  if (IS_WIN) {
    const { stdout } = await runCmd(['netstat', '-ano']);
    return fmtBlock('Connexions', stdout.slice(0, 12000));
  }
  let { stdout } = await runCmd(['ss', '-tnp']);
  if (!stdout) ({ stdout } = await runCmd(['netstat', '-tnp']));
  return fmtBlock('Connexions', stdout.slice(0, 12000));
}

async function netCidr(p: ToolParams): Promise<string> {
  const cidr = p.target ?? '192.168.1.0/24';
  const [ip, bits] = cidr.split('/');
  const mask = parseInt(bits, 10);
  const ipParts = ip.split('.').map(Number);
  const ipNum = ipParts.reduce((a, b) => (a << 8) + b, 0);
  const hostBits = 32 - mask;
  const numHosts = Math.max(2 ** hostBits - 2, 0);
  const maskNum = mask === 0 ? 0 : (~0 << hostBits) >>> 0;
  const network = (ipNum & maskNum) >>> 0;
  const broadcast = (network | (~maskNum >>> 0)) >>> 0;
  const toIp = (n: number) => [24, 16, 8, 0].map((s) => (n >> s) & 255).join('.');
  return fmt([
    ['Réseau', cidr],
    ['Masque', `/${mask}`],
    ['Hôtes utilisables', String(numHosts)],
    ['Premier', toIp(network + 1)],
    ['Dernier', toIp(broadcast - 1)],
  ], 'CIDR');
}

async function netPing(p: ToolParams): Promise<string> {
  const host = (p.target ?? '8.8.8.8').trim();
  const count = p.extra ?? '4';
  const { stdout, stderr } = await runCmd(
    IS_WIN ? ['ping', '-n', count, host] : ['ping', '-c', count, host],
    15000
  );
  return fmtBlock(`Ping ${host}`, stdout || stderr);
}

async function netDnsFull(p: ToolParams): Promise<string> {
  const domain = (p.target ?? '').trim();
  const types = ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME'] as const;
  const rows: [string, string][] = [];
  for (const t of types) {
    try {
      let val = '';
      if (t === 'A') val = (await dns.resolve4(domain)).join(', ');
      else if (t === 'AAAA') val = (await dns.resolve6(domain)).join(', ');
      else if (t === 'MX') val = (await dns.resolveMx(domain)).map((m) => m.exchange).join(', ');
      else if (t === 'NS') val = (await dns.resolveNs(domain)).join(', ');
      else if (t === 'TXT') val = (await dns.resolveTxt(domain)).flat().join(' | ');
      else if (t === 'CNAME') {
        try { val = (await dns.resolveCname(domain)).join(', '); } catch { val = 'N/A'; }
      }
      rows.push([t, val || 'N/A']);
    } catch {
      rows.push([t, 'N/A']);
    }
  }
  return fmt(rows, `DNS complet — ${domain}`);
}

// ── Web ───────────────────────────────────────────────────────

async function webHeaders(p: ToolParams): Promise<string> {
  let url = (p.target ?? 'https://example.com').trim();
  if (!url.startsWith('http')) url = 'https://' + url;
  const { status, headers } = await httpFetch(url);
  const rows: [string, string][] = [
    ['Status', String(status)],
    ...Object.entries(headers).map(([k, v]) => [k, v.slice(0, 200)] as [string, string]),
  ];
  return fmt(rows, url);
}

async function webRobots(p: ToolParams): Promise<string> {
  let url = (p.target ?? 'https://example.com').trim().replace(/\/$/, '');
  if (!url.startsWith('http')) url = 'https://' + url;
  const { status, body } = await httpFetch(`${url}/robots.txt`);
  return fmtBlock(`robots.txt (${status})`, body);
}

async function webSsl(p: ToolParams): Promise<string> {
  const host = (p.target ?? 'example.com').trim();
  const port = parseInt(p.extra ?? '443', 10);
  return new Promise((resolveP) => {
    const s = tls.connect({ host, port, servername: host, rejectUnauthorized: false }, () => {
      const cert = s.getPeerCertificate();
      const lines = [
        `Sujet: ${cert.subject?.CN ?? '?'}`,
        `Émetteur: ${cert.issuer?.CN ?? '?'}`,
        `Valide du: ${cert.valid_from}`,
        `Valide jusqu'au: ${cert.valid_to}`,
        `SAN: ${(cert.subjectaltname ?? '').slice(0, 500)}`,
        `Empreinte: ${cert.fingerprint256 ?? '?'}`,
      ];
      s.end();
      resolveP(fmtBlock('Certificat TLS', lines.join('\n')));
    });
    s.on('error', (e) => resolveP(`Erreur TLS: ${e.message}`));
    s.setTimeout(8000, () => {
      s.destroy();
      resolveP('Timeout TLS');
    });
  });
}

async function webJwt(p: ToolParams): Promise<string> {
  const token = (p.target ?? '').trim();
  const parts = token.split('.');
  if (parts.length !== 3) return 'JWT invalide (3 parties attendues)';
  const decode = (part: string) => {
    const pad = '='.repeat((4 - (part.length % 4)) % 4);
    return Buffer.from(part + pad, 'base64url').toString('utf8');
  };
  return [fmtBlock('Header', decode(parts[0])), fmtBlock('Payload', decode(parts[1]))].join('\n\n');
}

async function webMethods(p: ToolParams): Promise<string> {
  let url = (p.target ?? 'https://example.com').trim();
  if (!url.startsWith('http')) url = 'https://' + url;
  const rows: [string, string][] = [];
  for (const m of ['GET', 'HEAD', 'OPTIONS']) {
    try {
      const res = await fetch(url, { method: m, signal: AbortSignal.timeout(8000) });
      rows.push([m, String(res.status)]);
    } catch (e: any) {
      rows.push([m, e?.message?.slice(0, 60) ?? 'Erreur']);
    }
  }
  return fmt(rows, 'Méthodes HTTP');
}

async function webRedirect(p: ToolParams): Promise<string> {
  let url = (p.target ?? 'https://example.com').trim();
  if (!url.startsWith('http')) url = 'https://' + url;
  const chain: string[] = [];
  let current = url;
  for (let i = 0; i < 10; i++) {
    const res = await fetch(current, { redirect: 'manual', signal: AbortSignal.timeout(8000) });
    chain.push(`${res.status} → ${current}`);
    const loc = res.headers.get('location');
    if (!loc || res.status < 300 || res.status >= 400) break;
    current = new URL(loc, current).href;
  }
  return fmtBlock('Chaîne de redirections', chain.join('\n'));
}

// ── Crypto ────────────────────────────────────────────────────

async function crHash(p: ToolParams): Promise<string> {
  const text = p.target ?? '';
  const rows: [string, string][] = [];
  for (const algo of ['md5', 'sha1', 'sha256', 'sha512']) {
    rows.push([algo.toUpperCase(), crypto.createHash(algo).update(text).digest('hex')]);
  }
  rows.push(['BLAKE2b', crypto.createHash('blake2b512').update(text).digest('hex')]);
  return fmt(rows, 'Hashes');
}

async function crFile(p: ToolParams): Promise<string> {
  const fp = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  if (!fs.existsSync(fp) || !fs.statSync(fp).isFile()) return 'Fichier introuvable';
  const rows: [string, string][] = [];
  for (const algo of ['md5', 'sha1', 'sha256']) {
    const hash = crypto.createHash(algo);
    const stream = fs.createReadStream(fp);
    await new Promise<void>((res, rej) => {
      stream.on('data', (c) => hash.update(c));
      stream.on('end', () => res());
      stream.on('error', rej);
    });
    rows.push([algo.toUpperCase(), hash.digest('hex')]);
  }
  return fmt(rows, path.basename(fp));
}

async function crB64(p: ToolParams): Promise<string> {
  const text = p.target ?? '';
  const mode = p.extra ?? 'encode';
  if (mode === 'encode') return Buffer.from(text).toString('base64');
  return Buffer.from(text, 'base64').toString('utf8');
}

async function crRot(p: ToolParams): Promise<string> {
  const text = p.target ?? '';
  const shift = parseInt(p.extra ?? '13', 10) || 13;
  return text
    .split('')
    .map((c) => {
      if (c >= 'a' && c <= 'z') return String.fromCharCode(((c.charCodeAt(0) - 97 + shift) % 26) + 97);
      if (c >= 'A' && c <= 'Z') return String.fromCharCode(((c.charCodeAt(0) - 65 + shift) % 26) + 65);
      return c;
    })
    .join('');
}

async function crPwd(p: ToolParams): Promise<string> {
  const action = p.extra ?? 'generer';
  if (action === 'generer') {
    const n = parseInt(p.target ?? '20', 10) || 20;
    const chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*';
    return Array.from(crypto.randomFillSync(new Uint8Array(n)))
      .map((b) => chars[b % chars.length])
      .join('');
  }
  const pwd = p.target ?? '';
  const score = [
    pwd.length >= 12,
    /[a-z]/.test(pwd),
    /[A-Z]/.test(pwd),
    /\d/.test(pwd),
    /[^a-zA-Z0-9]/.test(pwd),
  ].filter(Boolean).length;
  return fmt([['Score /5', String(score)], ['Longueur', String(pwd.length)]], 'Analyse mot de passe');
}

async function crUuid(): Promise<string> {
  return crypto.randomUUID();
}

async function crHex(p: ToolParams): Promise<string> {
  const text = p.target ?? '';
  const mode = p.extra ?? 'encode';
  if (mode === 'encode') return Buffer.from(text).toString('hex');
  return Buffer.from(text.replace(/\s/g, ''), 'hex').toString('utf8');
}

async function crUrl(p: ToolParams): Promise<string> {
  const text = p.target ?? '';
  const mode = p.extra ?? 'encode';
  return mode === 'encode' ? encodeURIComponent(text) : decodeURIComponent(text);
}

// ── Steganographie ────────────────────────────────────────────

async function stAnalyse(p: ToolParams): Promise<string> {
  const fp = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  if (!fs.existsSync(fp)) return 'Fichier introuvable';
  const st = fs.statSync(fp);
  const rows: [string, string][] = [['Taille', `${st.size.toLocaleString()} o`]];
  const { stdout } = await runCmd(['file', fp]);
  rows.push(['Type', stdout || path.extname(fp)]);
  for (const algo of ['md5', 'sha256']) {
    rows.push([algo.toUpperCase(), crypto.createHash(algo).update(fs.readFileSync(fp)).digest('hex')]);
  }
  const data = fs.readFileSync(fp);
  if (data.length) {
    const cnt = new Map<number, number>();
    for (const b of data) cnt.set(b, (cnt.get(b) ?? 0) + 1);
    let ent = 0;
    for (const c of cnt.values()) {
      const p2 = c / data.length;
      ent -= p2 * Math.log2(p2);
    }
    rows.push(['Entropie', ent.toFixed(4)]);
  }
  let result = fmt(rows, 'Analyse stégo');
  const { stdout: strOut } = await runCmd(['strings', '-n', '6', fp]);
  if (strOut) result += '\n\n=== Strings ===\n' + strOut.split('\n').slice(0, 25).join('\n');
  return result;
}

async function stEnc(p: ToolParams): Promise<string> {
  const src = (p.file ?? '').trim().replace(/^"|"$/g, '');
  const msg = p.target ?? '';
  const outPath = (p.extra ?? path.join(os.tmpdir(), 'pantheon_steg_out.png')).trim();
  if (!fs.existsSync(src)) return 'Image source introuvable';
  const buf = fs.readFileSync(src);
  const png = PNG.sync.read(buf);
  const bits = msg.split('').map((c) => c.charCodeAt(0).toString(2).padStart(8, '0')).join('') + '1111111111111110';
  if (bits.length > png.data.length) return 'Message trop long pour l\'image';
  let idx = 0;
  for (let i = 0; i < png.data.length && idx < bits.length; i++) {
    png.data[i] = (png.data[i] & 0xfe) | parseInt(bits[idx++], 10);
  }
  fs.writeFileSync(outPath, PNG.sync.write(png));
  return `Message encodé dans:\n${outPath}`;
}

async function stDec(p: ToolParams): Promise<string> {
  const src = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  if (!fs.existsSync(src)) return 'Fichier introuvable';
  const png = PNG.sync.read(fs.readFileSync(src));
  const bits: string[] = [];
  for (const b of png.data) bits.push(String(b & 1));
  let msg = '';
  for (let i = 0; i < bits.length - 7; i += 8) {
    const byte = bits.slice(i, i + 8).join('');
    if (byte === '11111111' && bits.slice(i + 8, i + 16).join('') === '11111110') break;
    const v = parseInt(byte, 2);
    if ((v >= 32 && v <= 126) || [9, 10, 13].includes(v)) msg += String.fromCharCode(v);
  }
  return msg || '(aucun message LSB détecté)';
}

async function stBinwalk(p: ToolParams): Promise<string> {
  const fp = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  const tool = p.extra ?? 'binwalk';
  if (!(await which(tool))) return `Installez ${tool}`;
  const cmd = tool === 'binwalk' ? ['binwalk', fp] : ['steghide', 'info', fp];
  const { stdout, stderr } = await runCmd(cmd);
  return fmtBlock(tool, stdout || stderr);
}

// ── Forensics ─────────────────────────────────────────────────

async function foFile(p: ToolParams): Promise<string> {
  const fp = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  if (!fs.existsSync(fp)) return 'Fichier introuvable';
  const st = fs.statSync(fp);
  return fmt([
    ['Chemin', fp],
    ['Taille', `${st.size.toLocaleString()} o`],
    ['Modifié', new Date(st.mtime).toISOString()],
    ['Créé', new Date(st.birthtime ?? st.ctime).toISOString()],
  ], 'Metadata');
}

async function foStr(p: ToolParams): Promise<string> {
  const fp = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  const n = p.extra ?? '6';
  const { stdout, stderr } = await runCmd(['strings', '-n', n, fp]);
  return fmtBlock('Strings', (stdout || stderr).slice(0, 12000));
}

async function foLog(): Promise<string> {
  if (IS_WIN) {
    const { stdout } = await runCmd(['wevtutil', 'qe', 'Security', '/c:20', '/f:text']);
    return fmtBlock('Security log', stdout.slice(0, 12000) || 'N/A');
  }
  for (const log of ['/var/log/auth.log', '/var/log/secure']) {
    if (fs.existsSync(log)) {
      const { stdout } = await runCmd(['tail', '-n', '40', log]);
      return fmtBlock(path.basename(log), stdout);
    }
  }
  return 'Journal auth non trouvé';
}

async function foRec(p: ToolParams): Promise<string> {
  const folder = (p.target ?? os.homedir()).trim();
  if (!fs.existsSync(folder)) return 'Dossier introuvable';
  const files = fs.readdirSync(folder)
    .map((f) => path.join(folder, f))
    .filter((f) => fs.statSync(f).isFile())
    .sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs)
    .slice(0, 20);
  const rows = files.map((f) => [path.basename(f), new Date(fs.statSync(f).mtime).toLocaleString()] as [string, string]);
  return fmt(rows, 'Fichiers récents');
}

async function foHash(p: ToolParams): Promise<string> {
  const folder = (p.target ?? '.').trim();
  if (!fs.existsSync(folder)) return 'Dossier introuvable';
  const rows: [string, string][] = [];
  for (const f of fs.readdirSync(folder).slice(0, 15)) {
    const fp = path.join(folder, f);
    if (fs.statSync(fp).isFile()) {
      const h = crypto.createHash('sha256').update(fs.readFileSync(fp).slice(0, 65536)).digest('hex');
      rows.push([f, h.slice(0, 20) + '...']);
    }
  }
  return fmt(rows, 'Hash dossier');
}

async function foHex(p: ToolParams): Promise<string> {
  const fp = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  if (!fs.existsSync(fp)) return 'Fichier introuvable';
  const buf = fs.readFileSync(fp).slice(0, 256);
  const lines: string[] = [];
  for (let i = 0; i < buf.length; i += 16) {
    const chunk = buf.slice(i, i + 16);
    const hex = [...chunk].map((b) => b.toString(16).padStart(2, '0')).join(' ');
    const ascii = [...chunk].map((b) => (b >= 32 && b <= 126 ? String.fromCharCode(b) : '.')).join('');
    lines.push(`${i.toString(16).padStart(8, '0')}  ${hex.padEnd(48)}  ${ascii}`);
  }
  return fmtBlock('Hex dump (256 premiers octets)', lines.join('\n'));
}

// ── Système ───────────────────────────────────────────────────

async function syAudit(): Promise<string> {
  const rows: [string, string][] = [
    ['OS', `${os.type()} ${os.release()}`],
    ['Machine', os.arch()],
    ['Hostname', os.hostname()],
    ['User', os.userInfo().username],
    ['Node/Electron', process.versions.node],
  ];
  if (IS_LINUX) {
    const { stdout } = await runCmd(['uname', '-a']);
    rows.push(['uname', stdout]);
  }
  return fmt(rows, 'Audit OS');
}

async function syPs(): Promise<string> {
  const { stdout } = await runCmd(
    IS_WIN ? ['tasklist'] : ['ps', 'aux', '--sort=-%mem'],
    15000
  );
  return fmtBlock('Processus', stdout.slice(0, 12000));
}

async function sySuid(): Promise<string> {
  if (IS_WIN) return 'SUID — spécifique Linux/Unix';
  const { stdout } = await runCmd(
    ['bash', '-c', 'find /usr -perm -4000 -type f 2>/dev/null | head -50'],
    30000
  );
  return fmtBlock('Fichiers SUID', stdout.slice(0, 8000) || 'N/A');
}

async function syPorts(): Promise<string> {
  const { stdout } = await runCmd(
    IS_WIN ? ['netstat', '-ano'] : ['ss', '-tlnp'],
    15000
  );
  return fmtBlock('Ports locaux', stdout.slice(0, 12000));
}

async function syEnv(): Promise<string> {
  const sens = ['KEY', 'TOKEN', 'SECRET', 'PASS', 'PWD', 'API'];
  const rows = Object.entries(process.env)
    .filter(([k]) => sens.some((s) => k.toUpperCase().includes(s)))
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([k, v]) => [k, (v ?? '').slice(0, 80)] as [string, string]);
  return fmt(rows.length ? rows : [['—', 'aucune']], 'Variables sensibles');
}

async function syServices(): Promise<string> {
  if (IS_LINUX) {
    const { stdout } = await runCmd(['systemctl', 'list-units', '--type=service', '--state=running', '--no-pager'], 10000);
    return fmtBlock('Services actifs', stdout.slice(0, 12000) || 'N/A');
  }
  if (IS_WIN) {
    const { stdout } = await runCmd(['sc', 'query', 'type=', 'service', 'state=', 'all'], 15000);
    return fmtBlock('Services', stdout.slice(0, 12000));
  }
  return 'Non disponible';
}

// ── Utilitaires ───────────────────────────────────────────────

async function utDeps(): Promise<string> {
  const rows: [string, string][] = [
    ['Node', process.versions.node],
    ['Electron', process.versions.electron],
    ['Plateforme', OS_NAME],
  ];
  const cmds = IS_WIN ? ['curl', 'openssl', 'nslookup'] : ['curl', 'openssl', 'whois', 'strings', 'binwalk'];
  for (const c of cmds) {
    rows.push([c, (await which(c)) ? 'OK' : 'MANQUANT']);
  }
  return fmt(rows, `Dépendances (${OS_NAME})`);
}

async function utPortCheck(p: ToolParams): Promise<string> {
  const target = (p.target ?? '127.0.0.1').trim();
  const port = parseInt(p.extra ?? '443', 10);
  const ip = await resolve(target);
  const open = await scanPorts(ip, [port]);
  return fmt([
    ['Cible', target],
    ['IP', ip],
    ['Port', String(port)],
    ['État', open.length ? 'OUVERT' : 'FERMÉ'],
  ], 'Vérification port');
}

async function utTimestamp(p: ToolParams): Promise<string> {
  const val = (p.target ?? '').trim();
  const mode = p.extra ?? 'to_date';
  if (mode === 'to_date') {
    const ts = parseInt(val, 10);
    if (isNaN(ts)) return 'Timestamp Unix invalide';
    const d = new Date(ts * 1000);
    return fmt([
      ['Unix', String(ts)],
      ['ISO', d.toISOString()],
      ['Local', d.toLocaleString('fr-FR')],
    ], 'Conversion timestamp');
  }
  const d = new Date(val);
  if (isNaN(d.getTime())) return 'Date invalide';
  return fmt([
    ['Entrée', val],
    ['Unix (s)', String(Math.floor(d.getTime() / 1000))],
    ['Unix (ms)', String(d.getTime())],
  ], 'Conversion date');
}

async function utPublicIp(): Promise<string> {
  try {
    const res = await fetch('https://api.ipify.org?format=json', { signal: AbortSignal.timeout(8000) });
    const { ip } = await res.json();
    return fmt([['IP publique', ip]], 'Mon IP');
  } catch (e: any) {
    return `Erreur: ${e?.message ?? 'réseau'}`;
  }
}

async function utLocalIp(): Promise<string> {
  const ifaces = os.networkInterfaces();
  const rows: [string, string][] = [];
  for (const [name, addrs] of Object.entries(ifaces)) {
    if (!addrs) continue;
    for (const a of addrs) {
      if (String(a.family) === 'IPv4' && !a.internal) {
        rows.push([name, a.address]);
      }
    }
  }
  return fmt(rows.length ? rows : [['—', 'aucune']], 'IP locale');
}

async function utUserAgent(): Promise<string> {
  const agents = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_2) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
    'Pantheon/1.0 (Security Research Tool)',
    'curl/8.5.0',
  ];
  const pick = agents[crypto.randomInt(agents.length)];
  return fmt([['User-Agent', pick]], 'Générateur UA');
}

async function imgInspect(p: ToolParams): Promise<string> {
  const fp = (p.file ?? p.target ?? '').trim().replace(/^"|"$/g, '');
  const { analyzeImage, formatImageReport } = await import('./image');
  const analysis = await analyzeImage(fp);
  return formatImageReport(analysis);
}

type Executor = (p: ToolParams) => Promise<string>;

export const EXECUTORS: Record<string, Executor> = {
  hw_overview: async () => JSON.stringify(await getHardwareOverview(), null, 2),
  hw_cpu: () => execHwCpu(),
  hw_memory: () => execHwMemory(),
  hw_disks: () => execHwDisks(),
  hw_gpu: () => execHwGpu(),
  hw_usb: () => execHwUsb(),
  hw_pci: () => execHwPci(),
  hw_net: () => execHwNet(),
  hw_battery: () => execHwBattery(),
  hw_sensors: () => execHwSensors(),
  hw_dmi: () => execHwDmi(),
  osint_ip: osintIp,
  osint_dns: osintDns,
  osint_whois: osintWhois,
  osint_sub: osintSub,
  osint_crt: osintCrt,
  osint_email: osintEmail,
  osint_mac: osintMac,
  net_scan: netScan,
  net_trace: netTrace,
  net_if: netIf,
  net_conn: netConn,
  net_cidr: netCidr,
  net_ping: netPing,
  net_dns_full: netDnsFull,
  web_hdr: webHeaders,
  web_robots: webRobots,
  web_ssl: webSsl,
  web_jwt: webJwt,
  web_methods: webMethods,
  web_redirect: webRedirect,
  cr_hash: crHash,
  cr_file: crFile,
  cr_b64: crB64,
  cr_rot: crRot,
  cr_pwd: crPwd,
  cr_uuid: crUuid,
  cr_hex: crHex,
  cr_url: crUrl,
  st_an: stAnalyse,
  st_img: imgInspect,
  st_enc: stEnc,
  st_dec: stDec,
  st_bw: stBinwalk,
  fo_file: foFile,
  fo_str: foStr,
  fo_log: foLog,
  fo_rec: foRec,
  fo_hash: foHash,
  fo_hex: foHex,
  sy_audit: syAudit,
  sy_ps: syPs,
  sy_suid: sySuid,
  sy_ports: syPorts,
  sy_env: syEnv,
  sy_services: syServices,
  ut_deps: utDeps,
  ut_port: utPortCheck,
  ut_timestamp: utTimestamp,
  ut_public_ip: utPublicIp,
  ut_local_ip: utLocalIp,
  ut_useragent: utUserAgent,
  img_inspect: imgInspect,
};

export async function runTool(key: string, params: ToolParams): Promise<string> {
  const fn = EXECUTORS[key];
  if (!fn) return `Outil inconnu: ${key}`;
  try {
    return await fn(params);
  } catch (e: any) {
    return `Erreur: ${e?.message ?? e}`;
  }
}

export { getHardwareOverview };
