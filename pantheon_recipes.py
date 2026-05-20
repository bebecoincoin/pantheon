#!/usr/bin/env python3
"""Pantheon v6 — recipes, helpers et modules supplementaires."""

from __future__ import annotations

import base64
import getpass
import hashlib
import json
import math
import os
import platform
import re
import secrets
import socket
import string
import subprocess
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text
from rich import box
from rich.markup import escape


def _run(cmd: List[str], timeout: int = 10) -> Tuple[str, str, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return r.stdout.strip(), r.stderr.strip(), r.returncode
    except FileNotFoundError:
        return "", f"Commande absente: {cmd[0]}", 127
    except Exception as e:
        return "", str(e), 1


# Outils Pantheon deja implementes — rediriger depuis l'aide
PANTHEON_LINKS: Dict[str, str] = {
    "2": "1", "6": "1", "17": "1", "28": "1",
    "3": "3", "19": "3", "20": "3", "21": "3", "22": "3", "23": "3", "24": "3", "25": "3",
    "4": "4", "31": "4", "32": "4",
    "5": "5", "33": "5", "34": "5", "42": "5", "59": "5",
    "10": "10", "97": "10", "171": "9", "172": "9", "176": "9", "177": "9", "190": "9",
    "61": "61", "62": "61", "63": "61", "79": "61", "144": "61",
    "64": "64", "57": "64",
    "67": "67", "150": "67",
    "68": "68", "78": "68", "144": "68",
    "72": "72", "71": "64",
    "121": "121", "131": "121", "145": "121",
    "231": "231", "232": "231", "233": "233", "234": "231", "250": "231", "251": "231",
    "235": "235", "236": "236", "237": "237", "241": "241",
    "277": "277", "291": "291", "292": "292", "293": "293", "294": "294", "295": "295",
    "296": "296", "318": "277", "319": "231",
    "326": "326", "327": "326", "328": "328", "329": "329", "331": "331", "355": "331",
    "671": "671", "30": "671", "683": "683", "688": "688",
    "191": "191", "225": "225", "46": "46", "48": "48",
    "124": "124", "130": "130", "292": "292",
}


def _kw_recipes(label: str, cat_id: str) -> List[Tuple[str, str]]:
    ll = label.lower()
    rows: List[Tuple[str, str]] = []

    def add(title: str, body: str) -> None:
        rows.append((title, body))

    if "nmap" in ll:
        add("Commande", "nmap -sV -sC -p- TARGET")
    if "masscan" in ll:
        add("Commande", "masscan -p1-65535 TARGET --rate 1000")
    if "hashcat" in ll:
        add("Commande", "hashcat -m 0 hash.txt wordlist.txt")
    if "john" in ll:
        add("Commande", "john --wordlist=wordlist.txt hash.txt")
    if "sqlmap" in ll:
        add("Commande", "sqlmap -u 'URL?id=1' --batch --dbs")
    if "nikto" in ll:
        add("Commande", "nikto -h https://TARGET")
    if "gobuster" in ll or "dir" in ll and "brute" in ll:
        add("Commande", "gobuster dir -u https://TARGET -w /usr/share/wordlists/dirb/common.txt")
    if "hydra" in ll or "spray" in ll:
        add("Commande", "hydra -L users.txt -P pass.txt ssh://TARGET")
    if "whois" in ll:
        add("Commande", "whois domaine.tld")
    if "dig" in ll or "dns" in ll:
        add("Commande", "dig +short ANY domaine.tld")
    if "openssl" in ll or "ssl" in ll or "tls" in ll or "certificate" in ll:
        add("Commande", "openssl s_client -connect HOST:443 -servername HOST </dev/null")
    if "steghide" in ll:
        add("Commande", "steghide extract -sf image.jpg")
    if "binwalk" in ll:
        add("Commande", "binwalk -e fichier")
    if "strings" in ll:
        add("Commande", "strings -n 8 fichier | head -50")
    if "jwt" in ll:
        add("Pantheon", "Utilisez [191] JWT decoder")
    if "shodan" in ll:
        add("Pantheon", "Utilisez [48] Shodan query builder")
    if "github" in ll and "dork" in ll:
        add("Pantheon", "Utilisez [46] GitHub dorks")
    if "gtfobins" in ll:
        add("URL", "https://gtfobins.github.io/")
    if "lolbas" in ll:
        add("URL", "https://lolbas-project.github.io/")
    if "cve" in ll or "nvd" in ll:
        add("URL", "https://nvd.nist.gov/vuln/search")
    if "virustotal" in ll:
        add("URL", "https://www.virustotal.com/")
    if "have i been pwned" in ll or "breach" in ll:
        add("URL", "https://haveibeenpwned.com/")
    if "wireshark" in ll or "tshark" in ll:
        add("Commande", "tshark -i eth0 -f 'tcp port 80'")
    if "tcpdump" in ll:
        add("Commande", "tcpdump -i any -nn port 443")
    if "ssh" in ll and "audit" in ll:
        add("Commande", "grep -E '^(PermitRootLogin|PasswordAuthentication)' /etc/ssh/sshd_config")
    if "sudo" in ll:
        add("Commande", "sudo -l")
    if "suid" in ll:
        add("Commande", "find / -perm -4000 -type f 2>/dev/null")
    if "crontab" in ll:
        add("Commande", "crontab -l; ls -la /etc/cron*")
    if "docker" in ll:
        add("Commande", "docker ps; docker inspect --format '{{.HostConfig.Privileged}}' ID")
    if "kubectl" in ll or "kubernetes" in ll:
        add("Commande", "kubectl auth can-i --list")
    if "trivy" in ll:
        add("Commande", "trivy image IMAGE:TAG")
    if "gitleaks" in ll or "secret scan" in ll:
        add("Commande", "gitleaks detect --source . -v")
    if "rsa" in ll and "ctf" in ll:
        add("Note", "Essayer factordb.com, RsaCtfTool, ou attacks small e / Wiener")
    if "rot" in ll or "caesar" in ll:
        add("Pantheon", "Utilisez [241] ROT13/Caesar")
    if "base64" in ll:
        add("Pantheon", "Utilisez [235] Base64")
    if "wordlist" in ll:
        add("Pantheon", "Utilisez [296] Wordlist generator")
    if "password" in ll and "gen" in ll:
        add("Pantheon", "Utilisez [292] Generateur securise")
    if "strength" in ll or "force" in ll and "mdp" in ll:
        add("Pantheon", "Utilisez [291] Analyseur de mot de passe")
    if "port scan" in ll or "port scan" in label.lower():
        add("Pantheon", "Utilisez [61] Port scan TCP")
    if cat_id == "wireless":
        add("Legal", "Tests uniquement sur votre propre lab / autorisation ecrite")
    if cat_id == "exploit" or cat_id == "privesc":
        add("Legal", "Usage autorise uniquement — pentest contractuel ou lab personnel")

    if not rows:
        add("Description", label)
        add("Categorie", cat_id.upper())
        add("Aide", "Consultez la doc Pantheon ou un outil lie dans la colonne Pantheon")

    return rows


def make_smart_handler(num: int, label: str, cat_id: str, catname: str, col: str,
                       dispatch: dict, console, press_enter, clear, info, ok, warn) -> Callable:
    key = str(num)

    def handler() -> None:
        clear()
        console.print()
        console.print(Panel(
            Text(f"  [{num}]  {label}  ", style=f"bold {col}"),
            border_style=col, padding=(0, 2),
        ))
        console.print()
        info(f"Categorie: {catname}")

        tbl = Table("Type", "Contenu", box=box.SIMPLE_HEAVY, expand=True,
                    header_style=f"bold {col}")
        tbl.columns[0].style = f"dim {col}"
        tbl.columns[0].width = 12

        for title, body in _kw_recipes(label, cat_id):
            tbl.add_row(title, escape(body))

        linked = PANTHEON_LINKS.get(key)
        if linked and linked != key:
            tbl.add_row("Pantheon", f"[bold green]Outil actif #{linked}[/bold green] — lancez-le depuis le menu")

        console.print(Panel(tbl, border_style=col, title=f"[bold {col}]Aide & commandes[/bold {col}]"))
        console.print()

        if linked and linked in dispatch and Confirm.ask(
            f"  [cyan]Lancer l'outil Pantheon #{linked} maintenant ?[/cyan]", default=False
        ):
            dispatch[linked]()
            return

        press_enter()

    return handler


# ── Modules supplementaires ───────────────────────────────────

def build_extra_modules(ctx: dict) -> Dict[str, Callable]:
    """ctx: console, clear, ok, err, info, warn, press_enter, Prompt, Panel, Text, box, escape, REPORT_DIR, run_cmd, IS_LINUX, IS_WINDOWS, VERSION"""
    c = ctx
    console = c["console"]
    clear = c["clear"]
    ok = c["ok"]
    err = c["err"]
    info = c["info"]
    warn = c["warn"]
    press_enter = c["press_enter"]
    Prompt = c["Prompt"]
    Panel = c["Panel"]
    Text = c["Text"]
    box = c["box"]
    escape = c["escape"]
    run_cmd = c["run_cmd"]
    REPORT_DIR = c["REPORT_DIR"]

    def mod_hex():
        clear()
        console.print(Panel("[bold #ff00cc]HEX ENCODE / DECODE[/bold #ff00cc]", border_style="#ff00cc"))
        mode = Prompt.ask("Mode", choices=["encode", "decode"], default="encode")
        text = Prompt.ask("Texte").strip()
        if not text:
            return
        try:
            if mode == "encode":
                out = text.encode().hex()
            else:
                out = bytes.fromhex(text.replace(" ", "")).decode("utf-8", "replace")
            console.print(Panel(out, border_style="green"))
        except Exception as e:
            err(str(e))
        press_enter()

    def mod_url():
        clear()
        console.print(Panel("[bold #ff00cc]URL ENCODE / DECODE[/bold #ff00cc]", border_style="#ff00cc"))
        mode = Prompt.ask("Mode", choices=["encode", "decode"], default="encode")
        text = Prompt.ask("Texte").strip()
        if not text:
            return
        out = urllib.parse.quote(text) if mode == "encode" else urllib.parse.unquote(text)
        console.print(Panel(out, border_style="green"))
        press_enter()

    def mod_file_hash():
        clear()
        console.print(Panel("[bold #ff00cc]HASH FICHIER[/bold #ff00cc]", border_style="#ff00cc"))
        path = Path(Prompt.ask("Chemin fichier").strip().strip('"'))
        if not path.is_file():
            err("Fichier introuvable")
            press_enter()
            return
        tbl = Table("Algo", "Hash", box=box.SIMPLE)
        for algo in ("md5", "sha1", "sha256", "sha512"):
            h = hashlib.new(algo)
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    h.update(chunk)
            tbl.add_row(algo.upper(), h.hexdigest())
        console.print(tbl)
        press_enter()

    def mod_password_gen():
        clear()
        console.print(Panel("[bold #7b2fff]GENERATEUR MOT DE PASSE[/bold #7b2fff]", border_style="#7b2fff"))
        length = int(Prompt.ask("Longueur", default="20"))
        chars = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
        pwd = "".join(secrets.choice(chars) for _ in range(max(8, length)))
        console.print(Panel(pwd, title="Mot de passe", border_style="green"))
        press_enter()

    def mod_entropy():
        clear()
        console.print(Panel("[bold #ff00cc]ENTROPIE MOT DE PASSE[/bold #ff00cc]", border_style="#ff00cc"))
        pwd = getpass.getpass("Mot de passe: ")
        if not pwd:
            return
        pool = 0
        if re.search(r"[a-z]", pwd):
            pool += 26
        if re.search(r"[A-Z]", pwd):
            pool += 26
        if re.search(r"\d", pwd):
            pool += 10
        if re.search(r"[^a-zA-Z0-9]", pwd):
            pool += 32
        pool = max(pool, 1)
        bits = len(pwd) * math.log2(pool)
        info(f"Entropie estimee: {bits:.1f} bits")
        press_enter()

    def mod_strings():
        clear()
        console.print(Panel("[bold #00d4ff]STRINGS FICHIER[/bold #00d4ff]", border_style="#00d4ff"))
        path = Prompt.ask("Fichier").strip().strip('"')
        min_len = Prompt.ask("Longueur min", default="6")
        out, err_out, rc = run_cmd(["strings", "-n", min_len, path])
        if rc == 127:
            err("Installez binutils (strings)")
        elif out:
            console.print(Panel("\n".join(out.splitlines()[:80]), border_style="dim white"))
        else:
            warn(err_out or "Aucune chaine")
        press_enter()

    def mod_jwt():
        clear()
        console.print(Panel("[bold #ffd700]JWT DECODER[/bold #ffd700]", border_style="#ffd700"))
        token = Prompt.ask("Token JWT").strip()
        parts = token.split(".")
        if len(parts) != 3:
            err("JWT invalide (3 parties attendues)")
            press_enter()
            return

        def dec(part: str) -> str:
            pad = "=" * (-len(part) % 4)
            return base64.urlsafe_b64decode(part + pad).decode("utf-8", "replace")

        for name, part in (("Header", parts[0]), ("Payload", parts[1])):
            try:
                console.print(Panel(json.dumps(json.loads(dec(part)), indent=2), title=name))
            except Exception:
                console.print(Panel(dec(part), title=name))
        press_enter()

    def mod_robots():
        clear()
        console.print(Panel("[bold #ffd700]ROBOTS.TXT PARSER[/bold #ffd700]", border_style="#ffd700"))
        url = Prompt.ask("URL site (ex: https://example.com)").strip().rstrip("/")
        import urllib.request
        try:
            with urllib.request.urlopen(f"{url}/robots.txt", timeout=8) as r:
                body = r.read().decode("utf-8", "replace")
            console.print(Panel(body[:4000], border_style="green"))
        except Exception as e:
            err(str(e))
        press_enter()

    def mod_github_dorks():
        clear()
        console.print(Panel("[bold #00aaff]GITHUB DORKS[/bold #00aaff]", border_style="#00aaff"))
        domain = Prompt.ask("Domaine ou mot-cle", default="example.com")
        dorks = [
            f'site:github.com "{domain}" password',
            f'site:github.com "{domain}" api_key OR secret OR token',
            f'site:github.com "{domain}" filename:.env',
            f'site:github.com org:{domain.split(".")[0]}',
            f'site:github.com "{domain}" extension:pem OR extension:key',
        ]
        for d in dorks:
            console.print(f"  [cyan]{escape(d)}[/cyan]")
        press_enter()

    def mod_shodan_dork():
        clear()
        console.print(Panel("[bold #00aaff]SHODAN QUERY BUILDER[/bold #00aaff]", border_style="#00aaff"))
        ip = Prompt.ask("IP ou org", default="")
        queries = []
        if ip:
            queries = [f"hostname:{ip}", f"net:{ip}/24", f"ssl.cert.subject.cn:{ip}"]
        else:
            queries = ["port:22 product:OpenSSH", "http.title:\"admin\"", "org:\"Example Corp\""]
        q = Prompt.ask("Requete custom ou Entree pour exemples", default="")
        if q:
            queries.insert(0, q)
        for x in queries:
            console.print(f"  [green]{escape(x)}[/green]")
            console.print(f"  [dim]https://www.shodan.io/search?query={urllib.parse.quote(x)}[/dim]")
        press_enter()

    def mod_suid():
        clear()
        console.print(Panel("[bold #ff6a00]AUDIT SUID/SGID[/bold #ff6a00]", border_style="#ff6a00"))
        info("Recherche locale (peut prendre du temps)...")
        out, _, rc = run_cmd(["find", "/", "-perm", "-4000", "-type", "f", "-o", "-perm", "-2000", "-type", "f"],
                             timeout=60)
        if rc == 127:
            err("find non disponible")
        else:
            lines = [l for l in out.splitlines() if l][:40]
            console.print(Panel("\n".join(lines) or "Aucun resultat", border_style="yellow"))
        press_enter()

    def mod_processes():
        clear()
        console.print(Panel("[bold #ff6a00]PROCESSUS ACTIFS[/bold #ff6a00]", border_style="#ff6a00"))
        if c["IS_WINDOWS"]:
            out, _, _ = run_cmd(["tasklist"])
        else:
            out, _, _ = run_cmd(["ps", "aux", "--sort=-%mem"])
        console.print(Panel((out or "N/A")[:5000], border_style="dim white"))
        press_enter()

    def mod_routes():
        clear()
        console.print(Panel("[bold #00ff9f]TABLE DE ROUTAGE[/bold #00ff9f]", border_style="#00ff9f"))
        if c["IS_WINDOWS"]:
            out, _, _ = run_cmd(["route", "print"])
        else:
            out, _, _ = run_cmd(["ip", "route"])
            if not out:
                out, _, _ = run_cmd(["netstat", "-rn"])
        console.print(Panel(out[:4000], border_style="dim white"))
        press_enter()

    return {
        "236": mod_hex,
        "237": mod_url,
        "233": mod_file_hash,
        "292": mod_password_gen,
        "277": mod_entropy,
        "318": mod_entropy,
        "331": mod_strings,
        "191": mod_jwt,
        "225": mod_robots,
        "46": mod_github_dorks,
        "48": mod_shodan_dork,
        "124": mod_suid,
        "130": mod_processes,
        "72": mod_routes,
    }
