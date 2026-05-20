<div align="center">

<img src="src/assets/logo.png" width="100" alt="Pantheon" />

# Pantheon

**Boîte à outils cybersécurité professionnelle — Windows & Linux**

[![License: MIT](LICENSE)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-green)](https://github.com/bebecoincoin/Pantheon)
[![Electron](https://img.shields.io/badge/Electron-33-47848F)](https://www.electronjs.org/)

**Site :** [pantheon-cyber.pages.dev](https://pantheon-cyber.pages.dev) · [GitHub](https://github.com/bebecoincoin/Pantheon) · [Releases](https://github.com/bebecoincoin/Pantheon/releases)

</div>

---

## Présentation

**Pantheon** est une application desktop **Electron + React** avec **50+ outils** cybersécurité :

| Module | Outils |
|--------|--------|
| **Hardware** | CPU, RAM, GPU, disques, USB, PCI, DMI, capteurs |
| **Image Lab** | Upload image → stégano, LSB, entropie, EXIF, binwalk |
| **OSINT** | IP/GeoIP, WHOIS, DNS, crt.sh, email/MX, MAC OUI |
| **Réseau** | Scan ports, ping, traceroute, CIDR |
| **Web / Crypto** | Headers, SSL, JWT, hash, Base64, UUID |
| **Forensics** | Hex dump, strings, metadata, logs |
| **Outils rapides** | IP publique, timestamp, User-Agent, mots de passe |

> Pas de rapports HTML — résultats dans l'app + export TXT. Usage **légal uniquement**.

---

## Téléchargement

| Plateforme | Fichier |
|------------|---------|
| **Linux** | [Pantheon-1.0.0.AppImage](https://github.com/bebecoincoin/Pantheon/releases/download/v1.0.0/Pantheon-1.0.0.AppImage) |
| **Windows** | [Pantheon-Windows-1.0.0.zip](https://github.com/bebecoincoin/Pantheon/releases/download/v1.0.0/Pantheon-Windows-1.0.0.zip) |

---

## Installation & développement

```bash
git clone https://github.com/bebecoincoin/Pantheon.git
cd Pantheon
npm install
npm run dev
```

```bash
# Build AppImage
npm run package:linux
```

### Outils système recommandés (Fedora)

```bash
sudo dnf install -y whois bind-utils curl openssl binutils file usbutils pciutils lm_sensors exiftool
```

---

## Site web

Le dossier `website/` contient la page de téléchargement. Déployez sur Cloudflare Pages :

```bash
# Root directory: website/
# Build command: (aucun)
```

---

## Structure

```
Pantheon/
├── electron/       # Backend (hardware, OSINT, image analysis…)
├── src/            # Interface React
├── website/        # Site de téléchargement
├── legacy/         # Version Python CustomTkinter
└── build/          # Icône app
```

---

## Auteur

**Athena** — MIT License
