<div align="center">

<img src="src/assets/logo.png" width="100" alt="Pantheon" />

# Pantheon

**Boîte à outils cybersécurité professionnelle — Linux**

[![License: MIT](LICENSE)](LICENSE)
[![Release](https://img.shields.io/github/v/release/bebecoincoin/pantheon)](https://github.com/bebecoincoin/pantheon/releases)
[![Platform](https://img.shields.io/badge/Platform-Linux-green)](https://github.com/bebecoincoin/pantheon)
[![Electron](https://img.shields.io/badge/Electron-33-47848F)](https://www.electronjs.org/)
[![Site web](https://img.shields.io/badge/Site-pantheon--d58.pages.dev-00ff88)](https://pantheon-d58.pages.dev/)

**Site officiel :** [https://pantheon-d58.pages.dev/](https://pantheon-d58.pages.dev/)

[Site web](https://pantheon-d58.pages.dev/) · [Télécharger](#téléchargement) · [Installation](#installation) · [Code source](#code-source)

</div>

---

## Présentation

**Pantheon** est une application desktop **Electron + React** avec **50+ outils** cybersécurité :

| Module | Outils |
|--------|--------|
| **Hardware** | CPU, RAM, GPU, disques, USB, PCI, DMI, capteurs |
| **Image Lab** | Upload image → stégano, LSB, entropie, EXIF, binwalk, strings |
| **OSINT** | IP/GeoIP, WHOIS, DNS, crt.sh, email/MX, MAC OUI |
| **Réseau** | Scan ports, ping, traceroute, CIDR |
| **Web / Crypto** | Headers, SSL, JWT, hash, Base64, UUID |
| **Forensics** | Hex dump, strings, metadata, logs |
| **Outils rapides** | IP publique, timestamp, User-Agent, mots de passe |

> Pas de rapports HTML — résultats dans l'app + export TXT. Usage **légal uniquement** sur systèmes autorisés.

---

## Téléchargement

Page de téléchargement : **[pantheon-d58.pages.dev](https://pantheon-d58.pages.dev/)**

Binaires sur **[GitHub Releases](https://github.com/bebecoincoin/pantheon/releases)** (v1.0.0) :

| Plateforme | Fichier |
|------------|---------|
| **Linux** | [Pantheon-1.0.0.AppImage](https://github.com/bebecoincoin/pantheon/releases/download/v1.0.0/Pantheon-1.0.0.AppImage) |
| **Source** | [Code ZIP](https://github.com/bebecoincoin/pantheon/archive/refs/tags/v1.0.0.zip) ou `git clone` |

---

## Installation

### Linux — AppImage (rapide)

```bash
wget -O Pantheon-1.0.0.AppImage \
  https://github.com/bebecoincoin/pantheon/releases/download/v1.0.0/Pantheon-1.0.0.AppImage
chmod +x Pantheon-1.0.0.AppImage
./Pantheon-1.0.0.AppImage
```

### Linux — Menu Activités (icône dans le lanceur)

```bash
git clone https://github.com/bebecoincoin/pantheon.git
cd pantheon
# après avoir téléchargé l'AppImage dans ce dossier :
./scripts/install-linux.sh ./Pantheon-1.0.0.AppImage
```

---

## Code source

```bash
git clone https://github.com/bebecoincoin/pantheon.git
cd pantheon
npm install
npm run dev
```

L'app s'ouvre en mode développement (Vite + Electron).

### Build AppImage

```bash
npm run package:linux
# → release/Pantheon-1.0.0.AppImage
```

### Outils système recommandés (Fedora)

```bash
sudo dnf install -y whois bind-utils curl openssl binutils file usbutils pciutils lm_sensors exiftool
```

---

## Site web

Le dossier `website/` contient la page vitrine (téléchargement, installation, créateur).

**URL en production :** [https://pantheon-d58.pages.dev/](https://pantheon-d58.pages.dev/)

### Prévisualiser en local

```bash
./scripts/serve-site.sh
# → http://localhost:8080
```

### Déployer sur Cloudflare Pages

1. Connecter le repo [github.com/bebecoincoin/pantheon](https://github.com/bebecoincoin/pantheon)
2. **Root directory :** `website/`
3. **Build command :** *(aucun)*
4. **Output directory :** `/`

Ou via Wrangler :

```bash
./scripts/deploy-pages.sh
```

Les liens de téléchargement sont centralisés dans `website/config.js` (AppImage GitHub Releases).

---

## Structure

```
pantheon/
├── electron/       # Backend (hardware, OSINT, image analysis…)
├── src/            # Interface React
├── website/        # Site vitrine (Cloudflare Pages)
├── scripts/        # install-linux.sh, serve-site, deploy-pages
├── legacy/         # Version Python CustomTkinter
└── build/          # Icône application
```

Assets in-app : `src/assets/logo.png`, `src/assets/athena.gif`

---

## Publier sur GitHub

```bash
# Push code + tag
./scripts/publish-github.sh

# Uploader l'AppImage sur Releases (si gh CLI installé)
gh release upload v1.0.0 release/Pantheon-1.0.0.AppImage --clobber
```

---

## Licence

[MIT](LICENSE) — Athena, 2026

**Disclaimer :** outils à usage éducatif et professionnel. L'utilisateur est responsable de l'usage conforme à la loi.

---

<div align="center">

[Site](https://pantheon-d58.pages.dev/) · [Releases](https://github.com/bebecoincoin/pantheon/releases) · [Code](https://github.com/bebecoincoin/pantheon)

</div>
