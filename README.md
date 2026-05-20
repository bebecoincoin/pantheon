<div align="center">

# PANTHEON v6

**Framework TUI de cybersécurité et intelligence — 1000+ outils**

Linux · Windows · macOS · Python 3.10+

[![License: MIT](LICENSE)](LICENSE)

[Installation](#installation) · [Lancer](#lancer) · [Outils](#outils) · [GitHub](https://github.com/bebecoincoin/Pantheon)

</div>

---

## Présentation

**Pantheon** est une interface terminal (Rich TUI) regroupant plus de **1000 modules** :

- OSINT, réseau, audit système, web, crypto, mots de passe
- Stéganographie, forensics, CTF, threat intel, DevSecOps
- Rapports HTML exportés dans `pantheon_reports/`

| Type | Détail |
|------|--------|
| **1000+ outils** | **100% interactifs** — prompts, scans, analyses, commandes |
| **25 modules avancés** | IP recon, port scan, stégo, rapport HTML, etc. |
| **Moteur universel** | Chaque numéro lance une vraie session (OSINT, crypto, web, CTF…) |

> **Usage légal uniquement** — tests sur systèmes que vous possédez ou avec autorisation écrite.

---

## Installation

### Linux (Fedora / Debian / Ubuntu)

```bash
git clone https://github.com/bebecoincoin/Pantheon.git
cd Pantheon
python3 -m pip install -r requirements.txt
```

Outils système recommandés (optionnel, pour modules réseau/DNS) :

```bash
# Fedora
sudo dnf install -y nmap bind-utils whois curl openssl traceroute binutils file

# Debian/Ubuntu
sudo apt install -y nmap dnsutils whois curl openssl traceroute binutils file
```

### Windows

```powershell
winget install Python.Python.3.12
pip install -r requirements.txt
```

---

## Lancer

```bash
cd Pantheon
python3 pantheon.py
```

### Navigation

| Touche | Action |
|--------|--------|
| `1`–`1024` | Numéro d'outil |
| `osint`, `net`, `sys`… | Voir une catégorie |
| `/` ou `search` | Recherche |
| `688` | Vérifier les dépendances |
| `683` | Rapport complet |
| `q` | Quitter |

---

## Outils interactifs principaux

| ID | Module |
|----|--------|
| 1 | IP / domaine recon + GeoIP |
| 3 | DNS lookup |
| 4 | WHOIS |
| 5 | Sous-domaines |
| 9 | Headers HTTP |
| 10 | SSL / certificats |
| 61 | Port scan TCP |
| 64 | Traceroute |
| 67–68 | Interfaces / connexions |
| 121 | Audit OS |
| 191 | JWT decoder |
| 231–241 | Hash, Base64, ROT |
| 291–296 | Mots de passe |
| 326–329 | Stéganographie |
| 671 | CIDR calculator |
| 683 | Rapport global HTML |
| 688 | Check dépendances |

Les autres numéros lancent le **moteur interactif** : saisie cible/URL/fichier, résultats immédiats, exécution de commandes (avec confirmation).

---

## Structure du dépôt

```
Pantheon/
├── pantheon.py          # Application principale
├── pantheon_engine.py   # Moteur interactif universel (1000+ outils)
├── pantheon_recipes.py  # (legacy helpers)
├── requirements.txt
├── pantheon_reports/    # Rapports HTML (genere, gitignore)
└── README.md
```

---

## Rapports

Chaque scan peut générer un rapport HTML dans :

```
./pantheon_reports/pantheon_CIBLE_YYYYMMDD_HHMMSS.html
```

Ouvrez le fichier dans un navigateur.

---

## Publier sur GitHub

```bash
cd Pantheon
git init -b main
git add .
git commit -m "Pantheon v6.0.0"
git remote add origin git@github.com:bebecoincoin/Pantheon.git
git push -u origin main
```

---

## Auteur

**Athena** — [Trading Pro](https://github.com/bebecoincoin/Trading-Pro) · [Site](https://trading-pro-e3u.pages.dev/)

---

## Disclaimer

Outil **éducatif et défensif**. L'auteur décline toute responsabilité en cas d'usage non autorisé.

Licence : [MIT](LICENSE)
