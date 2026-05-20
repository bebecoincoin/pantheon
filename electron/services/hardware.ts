import * as os from 'node:os';
import { runCmd, IS_WIN, IS_LINUX, fmt, fmtBlock } from './shell';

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

function bytes(n: number): string {
  const u = ['o', 'Ko', 'Mo', 'Go', 'To'];
  let i = 0;
  let v = n;
  while (v >= 1024 && i < u.length - 1) {
    v /= 1024;
    i++;
  }
  return `${v.toFixed(i > 0 ? 1 : 0)} ${u[i]}`;
}

function uptimeStr(): string {
  const s = os.uptime();
  const d = Math.floor(s / 86400);
  const h = Math.floor((s % 86400) / 3600);
  const m = Math.floor((s % 3600) / 60);
  return d ? `${d}j ${h}h ${m}m` : `${h}h ${m}m`;
}

export async function getHardwareOverview(): Promise<HardwareOverview> {
  const cpus = os.cpus();
  const total = os.totalmem();
  const free = os.freemem();
  const usedPct = Math.round(((total - free) / total) * 100);

  const gpus: string[] = [];
  if (IS_LINUX) {
    const { stdout } = await runCmd(['lspci'], 8000);
    for (const line of stdout.split('\n')) {
      if (/VGA|3D|Display/i.test(line)) gpus.push(line.replace(/^[^:]+:\s*/, '').trim());
    }
  } else if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'path', 'win32_VideoController', 'get', 'name'], 8000);
    gpus.push(...stdout.split('\n').map((l) => l.trim()).filter((l) => l && l !== 'Name'));
  }

  const disks: HardwareOverview['disks'] = [];
  if (IS_LINUX) {
    const { stdout } = await runCmd(['lsblk', '-o', 'NAME,SIZE,MOUNTPOINT', '-n', '-d'], 8000);
    for (const line of stdout.split('\n').filter(Boolean)) {
      const parts = line.trim().split(/\s+/);
      if (parts.length >= 2) {
        disks.push({ device: parts[0], size: parts[1], mount: parts[2] });
      }
    }
  } else if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'logicaldisk', 'get', 'DeviceID,Size,FreeSpace'], 8000);
    for (const line of stdout.split('\n').slice(1).filter((l) => l.trim())) {
      const parts = line.trim().split(/\s+/);
      if (parts[0]) {
        const size = parts[1] ? bytes(parseInt(parts[1], 10)) : '?';
        disks.push({ device: parts[0], size });
      }
    }
  }

  return {
    hostname: os.hostname(),
    platform: os.platform(),
    arch: os.arch(),
    uptime: uptimeStr(),
    cpuModel: cpus[0]?.model ?? 'Inconnu',
    cpuCores: cpus.length,
    cpuSpeed: cpus[0]?.speed ?? 0,
    memoryTotal: bytes(total),
    memoryFree: bytes(free),
    memoryUsedPct: usedPct,
    gpus: gpus.length ? gpus : ['Non détecté'],
    disks,
    osVersion: `${os.type()} ${os.release()}`,
  };
}

export async function execHwCpu(): Promise<string> {
  const cpus = os.cpus();
  const rows: [string, string][] = [
    ['Modèle', cpus[0]?.model ?? '?'],
    ['Cœurs logiques', String(cpus.length)],
    ['Fréquence', `${cpus[0]?.speed ?? '?'} MHz`],
    ['Architecture', os.arch()],
  ];
  if (IS_LINUX) {
    const { stdout } = await runCmd(['lscpu'], 8000);
    if (stdout) return fmtBlock('CPU (lscpu)', stdout);
  } else if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'cpu', 'get', 'Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed'], 8000);
    if (stdout) return fmtBlock('CPU', stdout);
  }
  return fmt(rows, 'Processeur');
}

export async function execHwMemory(): Promise<string> {
  const total = os.totalmem();
  const free = os.freemem();
  const used = total - free;
  const rows: [string, string][] = [
    ['Total', bytes(total)],
    ['Utilisé', bytes(used)],
    ['Libre', bytes(free)],
    ['Usage', `${Math.round((used / total) * 100)}%`],
  ];
  if (IS_LINUX) {
    const { stdout } = await runCmd(['free', '-h'], 5000);
    if (stdout) return fmt(rows, 'Mémoire') + '\n\n' + fmtBlock('free -h', stdout);
  }
  return fmt(rows, 'Mémoire');
}

export async function execHwDisks(): Promise<string> {
  if (IS_LINUX) {
    const { stdout } = await runCmd(['lsblk', '-o', 'NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,MODEL'], 8000);
    return fmtBlock('Disques (lsblk)', stdout || 'N/A');
  }
  if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'diskdrive', 'get', 'Model,Size,InterfaceType'], 8000);
    return fmtBlock('Disques', stdout || 'N/A');
  }
  return 'Plateforme non supportée';
}

export async function execHwGpu(): Promise<string> {
  if (IS_LINUX) {
    const { stdout } = await runCmd(['lspci', '-nnk'], 10000);
    const lines = stdout.split('\n').filter((l) => /VGA|3D|Display|Audio device.*HDMI/i.test(l) || l.startsWith('\t'));
    return fmtBlock('GPU / Graphique (lspci)', lines.join('\n') || 'N/A');
  }
  if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'path', 'win32_VideoController', 'get', 'Name,AdapterRAM,DriverVersion'], 8000);
    return fmtBlock('GPU', stdout || 'N/A');
  }
  return 'Non disponible';
}

export async function execHwUsb(): Promise<string> {
  if (IS_LINUX) {
    const { stdout, stderr } = await runCmd(['lsusb'], 8000);
    return fmtBlock('USB (lsusb)', stdout || stderr);
  }
  if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'path', 'Win32_USBControllerDevice', 'get', 'Dependent'], 10000);
    return fmtBlock('USB', stdout || 'N/A');
  }
  return 'lsusb non disponible';
}

export async function execHwPci(): Promise<string> {
  if (IS_LINUX) {
    const { stdout } = await runCmd(['lspci'], 10000);
    return fmtBlock('Bus PCI (lspci)', stdout || 'N/A');
  }
  return 'lspci — Linux uniquement';
}

export async function execHwNet(): Promise<string> {
  const ifaces = os.networkInterfaces();
  const rows: [string, string][] = [];
  for (const [name, addrs] of Object.entries(ifaces)) {
    if (!addrs) continue;
    for (const a of addrs) {
      if (String(a.family) === 'IPv4') {
        rows.push([name, `${a.address} (${a.mac}) ${a.internal ? 'internal' : ''}`]);
      }
    }
  }
  let out = fmt(rows, 'Adaptateurs réseau');
  if (IS_LINUX) {
    const { stdout } = await runCmd(['ip', 'link'], 8000);
    if (stdout) out += '\n\n' + fmtBlock('ip link', stdout.slice(0, 8000));
  }
  return out;
}

export async function execHwBattery(): Promise<string> {
  if (IS_LINUX) {
    const { stdout } = await runCmd(['upower', '-i', '/org/freedesktop/UPower/devices/battery_BAT0'], 5000);
    if (stdout) return fmtBlock('Batterie', stdout);
    const { stdout: ac } = await runCmd(['cat', '/sys/class/power_supply/BAT0/capacity'], 3000);
    if (ac) return fmt([['Capacité', `${ac}%`]], 'Batterie');
    return 'Pas de batterie détectée (desktop?)';
  }
  if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'path', 'Win32_Battery', 'get', 'EstimatedChargeRemaining,BatteryStatus'], 5000);
    return fmtBlock('Batterie', stdout || 'N/A');
  }
  return 'Non disponible';
}

export async function execHwSensors(): Promise<string> {
  if (IS_LINUX) {
    const has = await runCmd(['which', 'sensors'], 3000);
    if (has.code === 0) {
      const { stdout } = await runCmd(['sensors'], 8000);
      return fmtBlock('Capteurs (lm-sensors)', stdout || 'N/A');
    }
    const temp: string[] = [];
    const { stdout } = await runCmd(['bash', '-c', 'cat /sys/class/thermal/thermal_zone*/temp 2>/dev/null | head -5'], 5000);
    if (stdout) {
      stdout.split('\n').forEach((t, i) => {
        const v = parseInt(t, 10);
        if (!isNaN(v)) temp.push(`Zone ${i}: ${(v / 1000).toFixed(1)}°C`);
      });
    }
    return temp.length ? fmtBlock('Températures', temp.join('\n')) : 'Installez lm-sensors (dnf install lm_sensors)';
  }
  return 'Capteurs — Linux recommandé';
}

export async function execHwDmi(): Promise<string> {
  if (IS_LINUX) {
    const { stdout, stderr, code } = await runCmd(['dmidecode', '-t', 'system'], 8000);
    if (code !== 0) return fmtBlock('DMI', stderr || 'dmidecode requiert root (sudo)');
    return fmtBlock('Carte mère / Système (dmidecode)', stdout);
  }
  if (IS_WIN) {
    const { stdout } = await runCmd(['wmic', 'computersystem', 'get', 'Manufacturer,Model'], 8000);
    return fmtBlock('Système', stdout || 'N/A');
  }
  return 'Non disponible';
}
