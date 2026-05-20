<div align="center">

# PANTHEON Lite

**Boite a outils cybersécurité — compacte, claire, Windows & Linux**

Python 3.10+ · MIT · [github.com/bebecoincoin/Pantheon](https://github.com/bebecoincoin/Pantheon)

</div>

---

## Presentation

Pantheon **Lite** remplace la version 1000+ outils par **8 categories** et **37 modules interactifs** :

| # | Categorie | Outils |
|---|-----------|--------|
| 1 | **OSINT** | IP/GeoIP, DNS, WHOIS, sous-domaines, crt.sh |
| 2 | **Reseau** | Scan ports, traceroute, interfaces, connexions, CIDR |
| 3 | **Web** | Headers HTTP, robots.txt, SSL, JWT, methodes |
| 4 | **Crypto** | Hash, fichier, Base64, ROT, mot de passe |
| 5 | **Steganographie** | Analyse, LSB encode/decode, binwalk |
| 6 | **Forensics** | Metadata, strings, logs, fichiers recents, hash |
| 7 | **Systeme** | Audit OS, processus, SUID, ports, env |
| 8 | **Utilitaires** | Dependances, rapport HTML |

> **Usage legal uniquement** — systemes que vous possedez ou autorisation ecrite.

---

## Installation

### Linux (Fedora / Debian / Ubuntu)

```bash
git clone https://github.com/bebecoincoin/Pantheon.git
cd Pantheon
python3 -m pip install -r requirements.txt
```

Outils systeme optionnels :

```bash
# Fedora
sudo dnf install -y nmap bind-utils whois curl openssl binutils file

# Debian/Ubuntu
sudo apt install -y nmap dnsutils whois curl openssl binutils file
```

### Windows 10 / 11

```powershell
winget install Python.Python.3.12
git clone https://github.com/bebecoincoin/Pantheon.git
cd Pantheon
pip install -r requirements.txt
```

Optionnel : `winget install Insecure.Nmap` pour le scan avance.

---

## Lancer

```bash
# Linux / macOS
python3 pantheon.py

# Windows
python pantheon.py
```

### Navigation

```
Menu principal → choisir categorie 1-8
Sous-menu     → choisir outil 1-5
0             → retour / quitter
```

Exemple : `1` → `1` = recon IP/domaine avec GeoIP.

---

## Captures menu

```
┌─────────────────────────────────────┐
│  PANTHEON Lite v6.1-lite — Athena   │
└─────────────────────────────────────┘

 Cat.  Module           Outils
  1    OSINT               5
  2    RESEAU              5
  3    WEB                 5
  4    CRYPTO              5
  5    STEGANOGRAPHIE      4
  6    FORENSICS           5
  7    SYSTEME             5
  8    UTILITAIRES         2
```

---

## Rapports

Les rapports HTML sont dans `./pantheon_reports/` (outil **8 → 2**).

---

## Structure

```
Pantheon/
├── pantheon.py       # Application complete (~900 lignes)
├── requirements.txt
├── install.sh        # Linux
├── README.md
└── LICENSE
```

---

## Depannage

| Probleme | Solution |
|----------|----------|
| `whois` manquant | `sudo dnf install whois` |
| `strings` manquant | `sudo dnf install binutils` |
| Stégo LSB | `pip install pillow` |
| Couleurs Windows | Lancez dans Windows Terminal |

Verifiez tout avec : **Categorie 8 → 1** (dependances).

---

## Auteur

**Athena** — [Trading Pro](https://github.com/bebecoincoin/Trading-Pro)

Licence [MIT](LICENSE)
