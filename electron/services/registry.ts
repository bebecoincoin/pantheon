export type FieldType = 'entry' | 'file' | 'combo';

export interface ToolField {
  key: string;
  label: string;
  placeholder?: string;
  type: FieldType;
  options?: string[];
}

export interface ToolDef {
  key: string;
  label: string;
  description?: string;
  fields: ToolField[];
}

export interface CategoryDef {
  id: string;
  name: string;
  icon: string;
  color: string;
  description: string;
  tools: ToolDef[];
}

export const CATEGORIES: CategoryDef[] = [
  {
    id: 'hardware',
    name: 'Hardware',
    icon: 'cpu',
    color: '#00ff9f',
    description: 'Composants, CPU, RAM, GPU, disques, USB, PCI',
    tools: [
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
    ],
  },
  {
    id: 'osint',
    name: 'OSINT',
    icon: 'search',
    color: '#00aaff',
    description: 'Reconnaissance, géolocalisation, certificats',
    tools: [
      { key: 'osint_ip', label: 'IP / Domaine + GeoIP', fields: [{ key: 'target', label: 'Cible', placeholder: '8.8.8.8 ou example.com', type: 'entry' }] },
      { key: 'osint_dns', label: 'DNS Lookup', fields: [{ key: 'target', label: 'Domaine', placeholder: 'example.com', type: 'entry' }] },
      { key: 'net_dns_full', label: 'DNS complet (A/MX/NS/TXT)', fields: [{ key: 'target', label: 'Domaine', placeholder: 'example.com', type: 'entry' }] },
      { key: 'osint_whois', label: 'WHOIS', fields: [{ key: 'target', label: 'Domaine / IP', placeholder: 'example.com', type: 'entry' }] },
      { key: 'osint_sub', label: 'Sous-domaines', fields: [{ key: 'target', label: 'Domaine', placeholder: 'example.com', type: 'entry' }] },
      { key: 'osint_crt', label: 'Certificats crt.sh', fields: [{ key: 'target', label: 'Domaine', placeholder: 'example.com', type: 'entry' }] },
      { key: 'osint_email', label: 'Analyse email / MX', fields: [{ key: 'target', label: 'Email', placeholder: 'user@domain.com', type: 'entry' }] },
      { key: 'osint_mac', label: 'Lookup MAC / OUI', fields: [{ key: 'target', label: 'Adresse MAC', placeholder: '00:50:56:xx:xx:xx', type: 'entry' }] },
    ],
  },
  {
    id: 'network',
    name: 'Réseau',
    icon: 'network',
    color: '#00ff9f',
    description: 'Scan, traceroute, connexions, CIDR',
    tools: [
      { key: 'net_scan', label: 'Scan ports TCP', fields: [
        { key: 'target', label: 'Hôte', placeholder: '127.0.0.1', type: 'entry' },
        { key: 'extra', label: 'Ports', placeholder: '21,22,80,443,8080', type: 'entry' },
      ]},
      { key: 'net_ping', label: 'Ping', fields: [
        { key: 'target', label: 'Hôte', placeholder: '8.8.8.8', type: 'entry' },
        { key: 'extra', label: 'Nombre', placeholder: '4', type: 'entry' },
      ]},
      { key: 'net_trace', label: 'Traceroute', fields: [{ key: 'target', label: 'Cible', placeholder: '8.8.8.8', type: 'entry' }] },
      { key: 'net_if', label: 'Interfaces réseau', fields: [] },
      { key: 'net_conn', label: 'Connexions actives', fields: [] },
      { key: 'net_cidr', label: 'Calculateur CIDR', fields: [{ key: 'target', label: 'CIDR', placeholder: '192.168.1.0/24', type: 'entry' }] },
      { key: 'ut_port', label: 'Vérifier un port', fields: [
        { key: 'target', label: 'Hôte', placeholder: 'example.com', type: 'entry' },
        { key: 'extra', label: 'Port', placeholder: '443', type: 'entry' },
      ]},
    ],
  },
  {
    id: 'web',
    name: 'Web',
    icon: 'globe',
    color: '#ffd700',
    description: 'Headers, SSL, JWT, robots.txt',
    tools: [
      { key: 'web_hdr', label: 'Headers HTTP', fields: [{ key: 'target', label: 'URL', placeholder: 'https://example.com', type: 'entry' }] },
      { key: 'web_robots', label: 'robots.txt', fields: [{ key: 'target', label: 'URL site', placeholder: 'https://example.com', type: 'entry' }] },
      { key: 'web_ssl', label: 'Certificat SSL/TLS', fields: [
        { key: 'target', label: 'Hôte', placeholder: 'example.com', type: 'entry' },
        { key: 'extra', label: 'Port', placeholder: '443', type: 'entry' },
      ]},
      { key: 'web_jwt', label: 'JWT Decoder', fields: [{ key: 'target', label: 'Token JWT', placeholder: 'eyJ...', type: 'entry' }] },
      { key: 'web_methods', label: 'Méthodes HTTP', fields: [{ key: 'target', label: 'URL', placeholder: 'https://example.com', type: 'entry' }] },
      { key: 'web_redirect', label: 'Chaîne de redirections', fields: [{ key: 'target', label: 'URL', placeholder: 'https://example.com', type: 'entry' }] },
    ],
  },
  {
    id: 'crypto',
    name: 'Crypto',
    icon: 'lock',
    color: '#ff00cc',
    description: 'Hash, encodage, mots de passe',
    tools: [
      { key: 'cr_hash', label: 'Hash texte', fields: [{ key: 'target', label: 'Texte', placeholder: 'hello', type: 'entry' }] },
      { key: 'cr_file', label: 'Hash fichier', fields: [{ key: 'file', label: 'Fichier', type: 'file' }] },
      { key: 'cr_b64', label: 'Base64', fields: [
        { key: 'target', label: 'Texte', type: 'entry' },
        { key: 'extra', label: 'Mode', type: 'combo', options: ['encode', 'decode'] },
      ]},
      { key: 'cr_hex', label: 'Hex encode/decode', fields: [
        { key: 'target', label: 'Texte', type: 'entry' },
        { key: 'extra', label: 'Mode', type: 'combo', options: ['encode', 'decode'] },
      ]},
      { key: 'cr_url', label: 'URL encode/decode', fields: [
        { key: 'target', label: 'Texte', type: 'entry' },
        { key: 'extra', label: 'Mode', type: 'combo', options: ['encode', 'decode'] },
      ]},
      { key: 'cr_rot', label: 'ROT / César', fields: [
        { key: 'target', label: 'Texte', placeholder: 'Hello', type: 'entry' },
        { key: 'extra', label: 'Décalage', placeholder: '13', type: 'entry' },
      ]},
      { key: 'cr_pwd', label: 'Mot de passe', fields: [
        { key: 'extra', label: 'Action', type: 'combo', options: ['generer', 'analyser'] },
        { key: 'target', label: 'Longueur ou mdp', placeholder: '20', type: 'entry' },
      ]},
      { key: 'cr_uuid', label: 'Générer UUID v4', fields: [] },
    ],
  },
  {
    id: 'stego',
    name: 'Stéganographie',
    icon: 'image',
    color: '#00d4ff',
    description: 'LSB, analyse entropie, binwalk',
    tools: [
      { key: 'st_img', label: 'Inspecteur image complet', fields: [{ key: 'file', label: 'Image', type: 'file' }] },
      { key: 'st_an', label: 'Analyse fichier', fields: [{ key: 'file', label: 'Fichier', type: 'file' }] },
      { key: 'st_enc', label: 'LSB Encode PNG', fields: [
        { key: 'file', label: 'Image PNG', type: 'file' },
        { key: 'target', label: 'Message secret', type: 'entry' },
      ]},
      { key: 'st_dec', label: 'LSB Decode PNG', fields: [{ key: 'file', label: 'Image PNG', type: 'file' }] },
      { key: 'st_bw', label: 'Binwalk / Steghide', fields: [
        { key: 'file', label: 'Fichier', type: 'file' },
        { key: 'extra', label: 'Outil', type: 'combo', options: ['binwalk', 'steghide'] },
      ]},
    ],
  },
  {
    id: 'forensics',
    name: 'Forensics',
    icon: 'microscope',
    color: '#ffaa00',
    description: 'Metadata, strings, hex dump, logs',
    tools: [
      { key: 'fo_file', label: 'Metadata fichier', fields: [{ key: 'file', label: 'Fichier', type: 'file' }] },
      { key: 'fo_hex', label: 'Hex dump', fields: [{ key: 'file', label: 'Fichier', type: 'file' }] },
      { key: 'fo_str', label: 'Strings', fields: [
        { key: 'file', label: 'Fichier', type: 'file' },
        { key: 'extra', label: 'Longueur min', placeholder: '6', type: 'entry' },
      ]},
      { key: 'fo_log', label: 'Logs auth', fields: [] },
      { key: 'fo_rec', label: 'Fichiers récents', fields: [{ key: 'target', label: 'Dossier', placeholder: '~', type: 'entry' }] },
      { key: 'fo_hash', label: 'Hash dossier', fields: [{ key: 'target', label: 'Dossier', placeholder: '.', type: 'entry' }] },
    ],
  },
  {
    id: 'system',
    name: 'Système',
    icon: 'terminal',
    color: '#ff6a00',
    description: 'Audit OS, processus, ports, services',
    tools: [
      { key: 'sy_audit', label: 'Audit OS', fields: [] },
      { key: 'sy_ps', label: 'Processus', fields: [] },
      { key: 'sy_suid', label: 'Fichiers SUID', fields: [] },
      { key: 'sy_ports', label: 'Ports locaux', fields: [] },
      { key: 'sy_env', label: 'Variables sensibles', fields: [] },
      { key: 'sy_services', label: 'Services actifs', fields: [] },
    ],
  },
  {
    id: 'utils',
    name: 'Utilitaires',
    icon: 'wrench',
    color: '#888888',
    description: 'Dépendances système, diagnostics',
    tools: [
      { key: 'ut_deps', label: 'Vérifier dépendances', fields: [] },
      { key: 'ut_timestamp', label: 'Timestamp Unix ↔ Date', fields: [
        { key: 'target', label: 'Valeur', placeholder: '1700000000 ou 2024-01-01', type: 'entry' },
        { key: 'extra', label: 'Mode', type: 'combo', options: ['to_date', 'to_unix'] },
      ]},
      { key: 'ut_public_ip', label: 'Mon IP publique', fields: [] },
      { key: 'ut_local_ip', label: 'Mes IP locales', fields: [] },
      { key: 'ut_useragent', label: 'User-Agent aléatoire', fields: [] },
    ],
  },
];

export function getCategory(id: string): CategoryDef | undefined {
  return CATEGORIES.find((c) => c.id === id);
}

export function getTool(key: string): { category: CategoryDef; tool: ToolDef } | undefined {
  for (const cat of CATEGORIES) {
    const tool = cat.tools.find((t) => t.key === key);
    if (tool) return { category: cat, tool };
  }
}
