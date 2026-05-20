<div align="center">

# PANTHEON

**Application desktop de cybersécurité — Windows & Linux**

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

</div>

---

## Presentation

**Pantheon** est une **application graphique** (CustomTkinter) avec 8 modules et 37 outils interactifs :

| Module | Outils |
|--------|--------|
| OSINT | IP/GeoIP, DNS, WHOIS, sous-domaines, crt.sh |
| Reseau | Scan ports, traceroute, interfaces, connexions, CIDR |
| Web | Headers, robots.txt, SSL, JWT, methodes HTTP |
| Crypto | Hash, Base64, ROT, mots de passe |
| Steganographie | Analyse, LSB encode/decode, binwalk |
| Forensics | Metadata, strings, logs, fichiers recents |
| Systeme | Audit OS, processus, SUID, ports, env |
| Utilitaires | Dependances, rapport HTML |

> Usage **legal uniquement** — systemes autorises.

---

## Installation

### Linux (Fedora / Debian)

```bash
git clone https://github.com/bebecoincoin/Pantheon.git
cd Pantheon
python3 -m pip install -r requirements.txt
python3 pantheon.py
```

Sur Fedora, installez aussi Tk si besoin :

```bash
sudo dnf install python3-tkinter
sudo dnf install -y nmap bind-utils whois curl openssl binutils file
```

### Windows 10 / 11

```powershell
winget install Python.Python.3.12
git clone https://github.com/bebecoincoin/Pantheon.git
cd Pantheon
pip install -r requirements.txt
python pantheon.py
```

---

## Lancer l'application

```bash
python3 pantheon.py          # Interface graphique (defaut)
python3 pantheon.py --cli    # Mode terminal
python3 pantheon_gui.py      # GUI directement
```

### Interface

1. Choisis une **categorie** dans la barre de gauche
2. Choisis un **outil** en haut au centre
3. Remplis les champs (ou parcours fichier avec **...**)
4. Clique **Executer** — resultat dans la zone verte

---

## Structure

```
Pantheon/
├── pantheon.py        # Lanceur (GUI par defaut)
├── pantheon_gui.py    # Application graphique
├── pantheon_core.py   # Logique metier
├── pantheon_cli.py    # Mode terminal
├── requirements.txt
└── pantheon_reports/  # Rapports HTML
```

---

## Depannage

| Probleme | Solution |
|----------|----------|
| GUI ne s'ouvre pas | `pip install customtkinter` |
| `_tkinter` manquant (Linux) | `sudo dnf install python3-tkinter` |
| whois manquant | `sudo dnf install whois` |
| Stégo LSB | `pip install pillow` |

Secours : `python3 pantheon.py --cli`

---

## Auteur

**Athena** — MIT License
