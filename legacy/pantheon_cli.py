#!/usr/bin/env python3
"""
PANTHEON Lite — Cybersecurity toolkit
Windows 10/11 · Linux · macOS
Usage legal uniquement (systemes autorises).
"""

from __future__ import annotations

import base64
import collections
import getpass
import hashlib
import ipaddress
import json
import math
import os
import platform
import re
import secrets
import socket
import ssl
import string
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

# ── OS ────────────────────────────────────────────────────────
IS_WIN = platform.system() == "Windows"
IS_LINUX = platform.system() == "Linux"
OS_NAME = platform.system()
VERSION = "6.1-lite"
AUTHOR = "Athena"
GITHUB = "github.com/bebecoincoin/Pantheon"

# ── Rich ──────────────────────────────────────────────────────
try:
    from rich import box
    from rich.console import Console
    from rich.markup import escape
    from rich.panel import Panel
    from rich.prompt import Confirm, Prompt
    from rich.table import Table
    from rich.text import Text
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "rich", "-q"])
    from rich import box
    from rich.console import Console
    from rich.markup import escape
    from rich.panel import Panel
    from rich.prompt import Confirm, Prompt
    from rich.table import Table
    from rich.text import Text

if IS_WIN:
    try:
        import ctypes
        k = ctypes.windll.kernel32
        k.SetConsoleMode(k.GetStdHandle(-11), 7)
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

console = Console(highlight=False)
REPORT_DIR = Path("./pantheon_reports")
REPORT_DIR.mkdir(exist_ok=True)

# ── Couleurs categories ───────────────────────────────────────
COL = {
    "osint": "#00aaff",
    "network": "#00ff9f",
    "web": "#ffd700",
    "crypto": "#ff00cc",
    "stego": "#00d4ff",
    "forensics": "#ffaa00",
    "system": "#ff6a00",
    "utils": "#aaaaaa",
}

# ── Menu compact ──────────────────────────────────────────────
# (id, nom, couleur, [(code, label, handler_key), ...])
MENU: List[dict] = []  # filled after handlers defined


def run_cmd(cmd: List[str], timeout: int = 15) -> Tuple[str, str, int]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return r.stdout.strip(), r.stderr.strip(), r.returncode
    except FileNotFoundError:
        return "", f"Commande absente: {cmd[0]}", 127
    except subprocess.TimeoutExpired:
        return "", "Timeout", 1
    except Exception as e:
        return "", str(e), 1


def which(name: str) -> bool:
    cmd = ["where", name] if IS_WIN else ["which", name]
    _, _, rc = run_cmd(cmd)
    return rc == 0


def pause() -> None:
    console.print()
    Prompt.ask("  [dim]Entree pour continuer[/dim]", default="")


def header(title: str, color: str) -> None:
    console.clear()
    console.print()
    console.print(Panel(f"[bold {color}]{title}[/bold {color}]", border_style=color, padding=(0, 2)))


def show_table(title: str, rows: List[Tuple[str, str]], color: str) -> None:
    t = Table("Cle", "Valeur", box=box.SIMPLE, expand=True, header_style=f"bold {color}")
    for k, v in rows:
        t.add_row(k, escape(str(v)[:600]))
    console.print(Panel(t, title=title, border_style=color))


def show_text(title: str, text: str, color: str) -> None:
    console.print(Panel(text[:14000] or "(vide)", title=title, border_style=color))


def resolve(host: str) -> str:
    try:
        return socket.gethostbyname(host)
    except Exception:
        return host


def ping(host: str) -> bool:
    if IS_WIN:
        _, _, rc = run_cmd(["ping", "-n", "1", "-w", "1500", host])
    else:
        _, _, rc = run_cmd(["ping", "-c", "1", "-W", "2", host])
    return rc == 0


def http_fetch(url: str) -> Tuple[int, dict, str]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"Pantheon/{VERSION}"})
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            return r.status, dict(r.headers), r.read(12000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read(6000).decode("utf-8", "replace")
    except Exception as e:
        return 0, {}, str(e)


def scan_ports(host: str, ports: List[int]) -> List[Tuple[int, str]]:
    ip = resolve(host)
    open_p: List[Tuple[int, str]] = []
    svc = {21: "FTP", 22: "SSH", 80: "HTTP", 443: "HTTPS", 3306: "MySQL", 8080: "HTTP-Alt"}
    for port in ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.7)
            if s.connect_ex((ip, port)) == 0:
                banner = ""
                try:
                    s.send(b"\r\n")
                    banner = s.recv(80).decode("utf-8", "replace").strip()
                except Exception:
                    pass
                open_p.append((port, banner or svc.get(port, "open")))
            s.close()
        except Exception:
            pass
    return open_p


# ══════════════════════════════════════════════════════════════
#  OSINT
# ══════════════════════════════════════════════════════════════

def osint_ip_recon() -> None:
    header("OSINT — IP / Domaine", COL["osint"])
    target = Prompt.ask("  IP ou domaine").strip()
    if not target:
        return
    ip = resolve(target)
    rows = [("Cible", target), ("IP", ip), ("Ping", "OK" if ping(ip) else "Timeout")]
    try:
        rows.append(("Reverse DNS", socket.gethostbyaddr(ip)[0]))
    except Exception:
        rows.append(("Reverse DNS", "N/A"))
    try:
        with urllib.request.urlopen(f"http://ip-api.com/json/{ip}?fields=country,city,isp,org", timeout=8) as r:
            g = json.loads(r.read().decode())
            for k in ("country", "city", "isp", "org"):
                if g.get(k):
                    rows.append((k, g[k]))
    except Exception:
        pass
    show_table("Resultat", rows, COL["osint"])
    pause()


def osint_dns() -> None:
    header("OSINT — DNS", COL["osint"])
    domain = Prompt.ask("  Domaine").strip()
    if not domain:
        return
    if IS_WIN:
        out, _, _ = run_cmd(["nslookup", domain])
    else:
        out, _, _ = run_cmd(["dig", "+noall", "+answer", domain])
    show_text("DNS", out or "N/A", COL["osint"])
    pause()


def osint_whois() -> None:
    header("OSINT — WHOIS", COL["osint"])
    target = Prompt.ask("  Domaine ou IP").strip()
    if not target:
        return
    out, err, rc = run_cmd(["whois", target], timeout=20)
    if rc == 127:
        show_text("WHOIS", "Installez whois (dnf install whois / apt install whois)", COL["osint"])
    else:
        show_text("WHOIS", out or err, COL["osint"])
    pause()


def osint_subdomains() -> None:
    header("OSINT — Sous-domaines", COL["osint"])
    domain = Prompt.ask("  Domaine").strip()
    if not domain or "." not in domain:
        return
    base = domain if domain.count(".") == 1 else ".".join(domain.split(".")[-2:])
    words = ("www", "mail", "api", "dev", "admin", "ftp", "staging", "test", "cdn", "vpn")
    found = []
    for w in words:
        fqdn = f"{w}.{base}"
        try:
            socket.gethostbyname(fqdn)
            found.append(fqdn)
        except Exception:
            pass
    show_table("Trouves", [("Sous-domaines", ", ".join(found) or "aucun (liste courte)")], COL["osint"])
    pause()


def osint_crt() -> None:
    header("OSINT — Certificats (crt.sh)", COL["osint"])
    domain = Prompt.ask("  Domaine").strip()
    if not domain:
        return
    try:
        url = f"https://crt.sh/?q={urllib.parse.quote(domain)}&output=json"
        with urllib.request.urlopen(url, timeout=12) as r:
            data = json.loads(r.read().decode())[:15]
        rows = [(str(i + 1), d.get("name_value", "")) for i, d in enumerate(data)]
        show_table("crt.sh", rows, COL["osint"])
    except Exception as e:
        show_text("Erreur", str(e), COL["osint"])
    pause()


# ══════════════════════════════════════════════════════════════
#  RESEAU
# ══════════════════════════════════════════════════════════════

def net_portscan() -> None:
    header("RESEAU — Scan ports", COL["network"])
    host = Prompt.ask("  Cible", default="127.0.0.1").strip()
    ports_s = Prompt.ask("  Ports", default="21,22,80,443,3306,8080")
    ports = [int(p.strip()) for p in ports_s.split(",") if p.strip().isdigit()]
    open_p = scan_ports(host, ports)
    rows = [(str(p), b) for p, b in open_p] or [("—", "Aucun port ouvert")]
    show_table(f"Scan {host}", rows, COL["network"])
    pause()


def net_traceroute() -> None:
    header("RESEAU — Traceroute", COL["network"])
    host = Prompt.ask("  Cible").strip()
    if not host:
        return
    if IS_WIN:
        out, _, _ = run_cmd(["tracert", "-d", host], timeout=45)
    else:
        out, _, _ = run_cmd(["traceroute", "-m", "20", host], timeout=45)
    show_text("Traceroute", out or "N/A", COL["network"])
    pause()


def net_interfaces() -> None:
    header("RESEAU — Interfaces", COL["network"])
    if IS_WIN:
        out, _, _ = run_cmd(["ipconfig", "/all"])
    else:
        out, _, _ = run_cmd(["ip", "addr"])
        if not out:
            out, _, _ = run_cmd(["ifconfig"])
    show_text("Interfaces", out, COL["network"])
    pause()


def net_connections() -> None:
    header("RESEAU — Connexions", COL["network"])
    if IS_WIN:
        out, _, _ = run_cmd(["netstat", "-ano"])
    else:
        out, _, _ = run_cmd(["ss", "-tnp"])
        if not out:
            out, _, _ = run_cmd(["netstat", "-tnp"])
    show_text("Connexions", out[:12000], COL["network"])
    pause()


def net_cidr() -> None:
    header("RESEAU — CIDR", COL["network"])
    cidr = Prompt.ask("  CIDR", default="192.168.1.0/24")
    try:
        net = ipaddress.ip_network(cidr, strict=False)
        show_table("CIDR", [
            ("Reseau", str(net)),
            ("Hotes", str(max(net.num_addresses - 2, 0))),
            ("Plage", f"{net[0]} — {net[-1]}"),
        ], COL["network"])
    except Exception as e:
        show_text("Erreur", str(e), COL["network"])
    pause()


# ══════════════════════════════════════════════════════════════
#  WEB
# ══════════════════════════════════════════════════════════════

def web_headers() -> None:
    header("WEB — Headers HTTP", COL["web"])
    url = Prompt.ask("  URL", default="https://example.com").strip()
    if not url.startswith("http"):
        url = "https://" + url
    code, headers, _ = http_fetch(url)
    rows = [("Status", str(code))] + [(k, v[:200]) for k, v in headers.items()]
    show_table(url, rows, COL["web"])
    pause()


def web_robots() -> None:
    header("WEB — robots.txt", COL["web"])
    url = Prompt.ask("  URL site", default="https://example.com").strip().rstrip("/")
    if not url.startswith("http"):
        url = "https://" + url
    code, _, body = http_fetch(f"{url}/robots.txt")
    show_text(f"robots.txt ({code})", body, COL["web"])
    pause()


def web_ssl() -> None:
    header("WEB — SSL / TLS", COL["web"])
    host = Prompt.ask("  Hote", default="example.com").strip()
    port = Prompt.ask("  Port", default="443")
    if which("openssl"):
        out, err, _ = run_cmd(["openssl", "s_client", "-connect", f"{host}:{port}",
                               "-servername", host], timeout=12)
        show_text("OpenSSL", (out or err)[:8000], COL["web"])
    else:
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((host, int(port)), timeout=8) as s:
                with ctx.wrap_socket(s, server_hostname=host) as ss:
                    cert = ss.getpeercert()
                    show_text("Certificat", json.dumps(cert, indent=2, default=str)[:8000], COL["web"])
        except Exception as e:
            show_text("Erreur", str(e), COL["web"])
    pause()


def web_jwt() -> None:
    header("WEB — JWT Decoder", COL["web"])
    token = Prompt.ask("  Token JWT").strip()
    parts = token.split(".")
    if len(parts) != 3:
        show_text("Erreur", "JWT invalide (3 parties)", COL["web"])
    else:
        for name, part in (("Header", parts[0]), ("Payload", parts[1])):
            pad = "=" * (-len(part) % 4)
            dec = base64.urlsafe_b64decode(part + pad).decode("utf-8", "replace")
            show_text(name, dec, COL["web"])
    pause()


def web_methods() -> None:
    header("WEB — Methodes HTTP", COL["web"])
    url = Prompt.ask("  URL", default="https://example.com").strip()
    if not url.startswith("http"):
        url = "https://" + url
    rows = []
    for m in ("GET", "HEAD", "OPTIONS"):
        try:
            req = urllib.request.Request(url, method=m, headers={"User-Agent": "Pantheon"})
            with urllib.request.urlopen(req, timeout=8) as r:
                rows.append((m, str(r.status)))
        except Exception as e:
            rows.append((m, str(e)[:60]))
    show_table("Methodes", rows, COL["web"])
    pause()


# ══════════════════════════════════════════════════════════════
#  CRYPTO
# ══════════════════════════════════════════════════════════════

def crypto_hash() -> None:
    header("CRYPTO — Hash texte", COL["crypto"])
    text = Prompt.ask("  Texte").strip()
    if not text:
        return
    rows = []
    for algo in ("md5", "sha1", "sha256", "sha512", "blake2b"):
        try:
            rows.append((algo.upper(), hashlib.new(algo, text.encode()).hexdigest()))
        except Exception:
            pass
    show_table("Hashes", rows, COL["crypto"])
    pause()


def crypto_file_hash() -> None:
    header("CRYPTO — Hash fichier", COL["crypto"])
    path = Path(Prompt.ask("  Fichier").strip().strip('"'))
    if not path.is_file():
        show_text("Erreur", "Fichier introuvable", COL["crypto"])
        pause()
        return
    rows = []
    for algo in ("md5", "sha1", "sha256"):
        h = hashlib.new(algo)
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        rows.append((algo.upper(), h.hexdigest()))
    show_table(str(path.name), rows, COL["crypto"])
    pause()


def crypto_base64() -> None:
    header("CRYPTO — Base64", COL["crypto"])
    mode = Prompt.ask("  Mode", choices=["encode", "decode"], default="encode")
    text = Prompt.ask("  Texte").strip()
    try:
        out = base64.b64encode(text.encode()).decode() if mode == "encode" else base64.b64decode(text).decode("utf-8", "replace")
        show_text("Resultat", out, COL["crypto"])
    except Exception as e:
        show_text("Erreur", str(e), COL["crypto"])
    pause()


def crypto_rot() -> None:
    header("CRYPTO — ROT / Caesar", COL["crypto"])
    text = Prompt.ask("  Texte").strip()
    shift = int(Prompt.ask("  Decalage", default="13"))
    out = "".join(
        chr((ord(c) - 97 + shift) % 26 + 97) if c.islower()
        else chr((ord(c) - 65 + shift) % 26 + 65) if c.isupper()
        else c
        for c in text
    )
    show_text("Resultat", out, COL["crypto"])
    pause()


def crypto_password() -> None:
    header("CRYPTO — Mot de passe", COL["crypto"])
    action = Prompt.ask("  Action", choices=["generer", "analyser"], default="generer")
    if action == "generer":
        n = int(Prompt.ask("  Longueur", default="20"))
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        show_text("Genere", "".join(secrets.choice(chars) for _ in range(n)), COL["crypto"])
    else:
        pwd = getpass.getpass("  Mot de passe: ")
        score = sum([len(pwd) >= 12, bool(re.search(r"[a-z]", pwd)), bool(re.search(r"[A-Z]", pwd)),
                     bool(re.search(r"\d", pwd)), bool(re.search(r"[^a-zA-Z0-9]", pwd))])
        show_table("Analyse", [("Score /5", str(score)), ("Longueur", str(len(pwd)))], COL["crypto"])
    pause()


# ══════════════════════════════════════════════════════════════
#  STEGANOGRAPHIE
# ══════════════════════════════════════════════════════════════

def stego_analyse() -> None:
    header("STEGO — Analyse fichier", COL["stego"])
    path = Path(Prompt.ask("  Fichier (image ou autre)").strip().strip('"'))
    if not path.is_file():
        show_text("Erreur", "Introuvable", COL["stego"])
        pause()
        return
    rows = [("Taille", f"{path.stat().st_size:,} o")]
    out, _, _ = run_cmd(["file", str(path)])
    rows.append(("Type", out or path.suffix))
    for algo in ("md5", "sha256"):
        h = hashlib.new(algo)
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        rows.append((algo.upper(), h.hexdigest()))
    data = path.read_bytes()
    if data:
        cnt = collections.Counter(data)
        ent = -sum((c / len(data)) * math.log2(c / len(data)) for c in cnt.values())
        rows.append(("Entropie", f"{ent:.4f}"))
    show_table("Analyse", rows, COL["stego"])
    s_out, _, _ = run_cmd(["strings", "-n", "6", str(path)])
    if s_out:
        show_text("Strings (extrait)", "\n".join(s_out.splitlines()[:25]), COL["stego"])
    pause()


def stego_lsb_encode() -> None:
    header("STEGO — LSB Encode (PNG)", COL["stego"])
    try:
        from PIL import Image
    except ImportError:
        show_text("Erreur", "pip install pillow", COL["stego"])
        pause()
        return
    src = Path(Prompt.ask("  Image source PNG").strip().strip('"'))
    msg = Prompt.ask("  Message secret").strip()
    out = Path(Prompt.ask("  Sortie", default=str(REPORT_DIR / "steg_out.png")).strip())
    if not src.is_file() or not msg:
        return
    img = Image.open(src).convert("RGB")
    pixels = list(img.getdata())
    bits = "".join(format(ord(c), "08b") for c in msg) + "1111111111111110"
    if len(bits) > len(pixels) * 3:
        show_text("Erreur", "Message trop long", COL["stego"])
        pause()
        return
    idx = 0
    new_px = []
    for px in pixels:
        np = list(px)
        for c in range(3):
            if idx < len(bits):
                np[c] = (np[c] & ~1) | int(bits[idx])
                idx += 1
        new_px.append(tuple(np))
    oimg = Image.new("RGB", img.size)
    oimg.putdata(new_px)
    oimg.save(out, "PNG")
    show_text("OK", f"Message cache dans {out}", COL["stego"])
    pause()


def stego_lsb_decode() -> None:
    header("STEGO — LSB Decode", COL["stego"])
    try:
        from PIL import Image
    except ImportError:
        show_text("Erreur", "pip install pillow", COL["stego"])
        pause()
        return
    src = Path(Prompt.ask("  Image PNG").strip().strip('"'))
    if not src.is_file():
        return
    img = Image.open(src).convert("RGB")
    bits = [str(p[c] & 1) for p in img.getdata() for c in range(3)]
    msg = ""
    for i in range(0, len(bits) - 7, 8):
        byte = "".join(bits[i:i + 8])
        if byte == "11111111" and "".join(bits[i + 8:i + 16]) == "11111110":
            break
        v = int(byte, 2)
        if 32 <= v <= 126 or v in (9, 10, 13):
            msg += chr(v)
    show_text("Message", msg or "(aucun)", COL["stego"])
    pause()


def stego_binwalk() -> None:
    header("STEGO — Binwalk / Steghide", COL["stego"])
    path = Prompt.ask("  Fichier").strip().strip('"')
    tool = Prompt.ask("  Outil", choices=["binwalk", "steghide"], default="binwalk")
    if not which(tool):
        show_text("Erreur", f"Installez {tool}", COL["stego"])
        pause()
        return
    cmd = ["binwalk", path] if tool == "binwalk" else ["steghide", "info", path]
    out, err, _ = run_cmd(cmd)
    show_text(tool, out or err, COL["stego"])
    pause()


# ══════════════════════════════════════════════════════════════
#  FORENSICS
# ══════════════════════════════════════════════════════════════

def forensics_file() -> None:
    header("FORENSICS — Timeline fichier", COL["forensics"])
    path = Path(Prompt.ask("  Fichier").strip().strip('"'))
    if not path.is_file():
        show_text("Erreur", "Introuvable", COL["forensics"])
        pause()
        return
    st = path.stat()
    show_table("Metadata", [
        ("Chemin", str(path)),
        ("Taille", f"{st.st_size:,} o"),
        ("Modifie", datetime.fromtimestamp(st.st_mtime).isoformat()),
        ("Cree", datetime.fromtimestamp(st.st_ctime).isoformat()),
    ], COL["forensics"])
    pause()


def forensics_strings() -> None:
    header("FORENSICS — Strings", COL["forensics"])
    path = Prompt.ask("  Fichier").strip().strip('"')
    n = Prompt.ask("  Longueur min", default="6")
    out, err, rc = run_cmd(["strings", "-n", n, path])
    show_text("Strings", out[:12000] if out else err or "N/A", COL["forensics"])
    pause()


def forensics_logs() -> None:
    header("FORENSICS — Logs auth", COL["forensics"])
    if IS_WIN:
        out, _, _ = run_cmd(["wevtutil", "qe", "Security", "/c:20", "/f:text"])
        show_text("Security (20 events)", out[:12000] or "wevtutil indisponible", COL["forensics"])
    elif Path("/var/log/auth.log").exists():
        out, _, _ = run_cmd(["tail", "-n", "40", "/var/log/auth.log"])
        show_text("auth.log", out, COL["forensics"])
    elif Path("/var/log/secure").exists():
        out, _, _ = run_cmd(["tail", "-n", "40", "/var/log/secure"])
        show_text("secure", out, COL["forensics"])
    else:
        show_text("Info", "Journal auth non trouve sur ce systeme", COL["forensics"])
    pause()


def forensics_recent() -> None:
    header("FORENSICS — Fichiers recents", COL["forensics"])
    folder = Prompt.ask("  Dossier", default=str(Path.home())).strip()
    p = Path(folder)
    if not p.is_dir():
        show_text("Erreur", "Dossier invalide", COL["forensics"])
        pause()
        return
    files = sorted(p.rglob("*") if Confirm.ask("  Recursif ?", default=False) else p.glob("*"),
                    key=lambda x: x.stat().st_mtime if x.is_file() else 0, reverse=True)
    rows = []
    for f in files:
        if f.is_file():
            rows.append((f.name, datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")))
        if len(rows) >= 20:
            break
    show_table("20 fichiers recents", rows, COL["forensics"])
    pause()


def forensics_hash_dir() -> None:
    header("FORENSICS — Hash dossier", COL["forensics"])
    folder = Path(Prompt.ask("  Dossier").strip())
    if not folder.is_dir():
        pause()
        return
    rows = []
    for f in sorted(folder.iterdir()):
        if f.is_file():
            h = hashlib.sha256()
            with open(f, "rb") as fp:
                h.update(fp.read(65536))
            rows.append((f.name, h.hexdigest()[:16] + "..."))
        if len(rows) >= 15:
            break
    show_table("SHA256 (extrait)", rows, COL["forensics"])
    pause()


# ══════════════════════════════════════════════════════════════
#  SYSTEME
# ══════════════════════════════════════════════════════════════

def sys_audit() -> None:
    header("SYSTEME — Audit OS", COL["system"])
    rows = [
        ("OS", f"{platform.system()} {platform.release()}"),
        ("Machine", platform.machine()),
        ("Hostname", socket.gethostname()),
        ("User", os.getenv("USER") or os.getenv("USERNAME") or "?"),
        ("Python", platform.python_version()),
    ]
    if IS_LINUX:
        out, _, _ = run_cmd(["uname", "-a"])
        rows.append(("uname", out))
    show_table("Systeme", rows, COL["system"])
    pause()


def sys_processes() -> None:
    header("SYSTEME — Processus", COL["system"])
    if IS_WIN:
        out, _, _ = run_cmd(["tasklist"])
    else:
        out, _, _ = run_cmd(["ps", "aux", "--sort=-%mem"])
    show_text("Processus", out[:12000], COL["system"])
    pause()


def sys_suid() -> None:
    header("SYSTEME — SUID (Linux)", COL["system"])
    if IS_WIN:
        show_text("Info", "SUID specifique Linux/Unix", COL["system"])
    else:
        out, _, _ = run_cmd(["find", "/usr", "-perm", "-4000", "-type", "f", "2>/dev/null"], timeout=30)
        show_text("SUID", out[:8000] or "N/A", COL["system"])
    pause()


def sys_ports_local() -> None:
    header("SYSTEME — Ports locaux", COL["system"])
    if IS_WIN:
        out, _, _ = run_cmd(["netstat", "-ano"])
    else:
        out, _, _ = run_cmd(["ss", "-tlnp"])
        if not out:
            out, _, _ = run_cmd(["netstat", "-tlnp"])
    show_text("Ports en ecoute", out[:12000], COL["system"])
    pause()


def sys_env() -> None:
    header("SYSTEME — Variables env", COL["system"])
    sensitive = ("KEY", "TOKEN", "SECRET", "PASS", "PWD", "API")
    rows = [(k, v[:80] + "..." if len(v) > 80 else v)
            for k, v in sorted(os.environ.items())
            if any(s in k.upper() for s in sensitive)]
    show_table("Variables sensibles", rows or [("—", "aucune evidente")], COL["system"])
    pause()


# ══════════════════════════════════════════════════════════════
#  UTILITAIRES
# ══════════════════════════════════════════════════════════════

def util_deps() -> None:
    header("UTILS — Dependances", COL["utils"])
    py_pkgs = ("rich", "requests", "PIL")
    sys_cmds = (["nmap", "whois", "curl", "openssl", "strings", "file"] if not IS_WIN
                else ["curl", "openssl", "nslookup", "tracert", "ipconfig"])
    rows = []
    for p in py_pkgs:
        try:
            __import__("PIL" if p == "PIL" else p)
            rows.append((p, "OK"))
        except ImportError:
            rows.append((p, "MANQUANT"))
    for c in sys_cmds:
        rows.append((c, "OK" if which(c) else "MANQUANT"))
    show_table(f"Dependances ({OS_NAME})", rows, COL["utils"])
    console.print()
    if IS_WIN:
        console.print("  [dim]pip install rich requests pillow[/dim]")
        console.print("  [dim]winget install Insecure.Nmap[/dim]")
    else:
        console.print("  [dim]pip3 install -r requirements.txt[/dim]")
        console.print("  [dim]sudo dnf install nmap whois bind-utils binutils[/dim]")
    pause()


def util_report() -> None:
    header("UTILS — Rapport rapide", COL["utils"])
    target = Prompt.ask("  Cible IP/domaine").strip()
    if not target:
        return
    ip = resolve(target)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = REPORT_DIR / f"report_{ts}.html"
    geo = {}
    try:
        with urllib.request.urlopen(f"http://ip-api.com/json/{ip}", timeout=8) as r:
            geo = json.loads(r.read().decode())
    except Exception:
        pass
    ports = scan_ports(ip, [22, 80, 443, 8080])
    html = f"""<!DOCTYPE html><html><head><meta charset=utf-8><title>Pantheon {target}</title>
<style>body{{font-family:monospace;background:#0a0a0a;color:#0f0;padding:2rem}}
table{{border-collapse:collapse}}td,th{{border:1px solid #333;padding:8px}}</style></head><body>
<h1>Pantheon Report — {escape(target)}</h1><p>{ts} · {OS_NAME}</p>
<table><tr><th>IP</th><td>{ip}</td></tr>"""
    for k in ("country", "city", "isp"):
        if geo.get(k):
            html += f"<tr><th>{k}</th><td>{geo[k]}</td></tr>"
    html += "</table><h2>Ports</h2><ul>"
    for p, b in ports:
        html += f"<li>{p} — {escape(b)}</li>"
    html += "</ul></body></html>"
    path.write_text(html, encoding="utf-8")
    show_text("Rapport sauve", str(path), COL["utils"])
    pause()


# ── Handlers map ──────────────────────────────────────────────
HANDLERS: Dict[str, Callable[[], None]] = {
    "osint_ip": osint_ip_recon, "osint_dns": osint_dns, "osint_whois": osint_whois,
    "osint_sub": osint_subdomains, "osint_crt": osint_crt,
    "net_scan": net_portscan, "net_trace": net_traceroute, "net_if": net_interfaces,
    "net_conn": net_connections, "net_cidr": net_cidr,
    "web_hdr": web_headers, "web_robots": web_robots, "web_ssl": web_ssl,
    "web_jwt": web_jwt, "web_methods": web_methods,
    "cr_hash": crypto_hash, "cr_file": crypto_file_hash, "cr_b64": crypto_base64,
    "cr_rot": crypto_rot, "cr_pwd": crypto_password,
    "st_an": stego_analyse, "st_enc": stego_lsb_encode, "st_dec": stego_lsb_decode,
    "st_bw": stego_binwalk,
    "fo_file": forensics_file, "fo_str": forensics_strings, "fo_log": forensics_logs,
    "fo_rec": forensics_recent, "fo_hash": forensics_hash_dir,
    "sy_audit": sys_audit, "sy_ps": sys_processes, "sy_suid": sys_suid,
    "sy_ports": sys_ports_local, "sy_env": sys_env,
    "ut_deps": util_deps, "ut_report": util_report,
}

CATEGORIES = [
    {"key": "1", "name": "OSINT", "color": COL["osint"], "tools": [
        ("1", "IP / Domaine + GeoIP", "osint_ip"),
        ("2", "DNS lookup", "osint_dns"),
        ("3", "WHOIS", "osint_whois"),
        ("4", "Sous-domaines", "osint_sub"),
        ("5", "Certificats crt.sh", "osint_crt"),
    ]},
    {"key": "2", "name": "RESEAU", "color": COL["network"], "tools": [
        ("1", "Scan ports TCP", "net_scan"),
        ("2", "Traceroute", "net_trace"),
        ("3", "Interfaces reseau", "net_if"),
        ("4", "Connexions actives", "net_conn"),
        ("5", "Calculateur CIDR", "net_cidr"),
    ]},
    {"key": "3", "name": "WEB", "color": COL["web"], "tools": [
        ("1", "Headers HTTP", "web_hdr"),
        ("2", "robots.txt", "web_robots"),
        ("3", "SSL / TLS", "web_ssl"),
        ("4", "JWT decoder", "web_jwt"),
        ("5", "Methodes HTTP", "web_methods"),
    ]},
    {"key": "4", "name": "CRYPTO", "color": COL["crypto"], "tools": [
        ("1", "Hash texte", "cr_hash"),
        ("2", "Hash fichier", "cr_file"),
        ("3", "Base64", "cr_b64"),
        ("4", "ROT / Caesar", "cr_rot"),
        ("5", "Mot de passe", "cr_pwd"),
    ]},
    {"key": "5", "name": "STEGANOGRAPHIE", "color": COL["stego"], "tools": [
        ("1", "Analyse fichier", "st_an"),
        ("2", "LSB encode (PNG)", "st_enc"),
        ("3", "LSB decode", "st_dec"),
        ("4", "Binwalk / Steghide", "st_bw"),
    ]},
    {"key": "6", "name": "FORENSICS", "color": COL["forensics"], "tools": [
        ("1", "Metadata fichier", "fo_file"),
        ("2", "Strings", "fo_str"),
        ("3", "Logs auth", "fo_log"),
        ("4", "Fichiers recents", "fo_rec"),
        ("5", "Hash dossier", "fo_hash"),
    ]},
    {"key": "7", "name": "SYSTEME", "color": COL["system"], "tools": [
        ("1", "Audit OS", "sy_audit"),
        ("2", "Processus", "sy_ps"),
        ("3", "Fichiers SUID", "sy_suid"),
        ("4", "Ports locaux", "sy_ports"),
        ("5", "Variables env", "sy_env"),
    ]},
    {"key": "8", "name": "UTILITAIRES", "color": COL["utils"], "tools": [
        ("1", "Verifier dependances", "ut_deps"),
        ("2", "Rapport HTML rapide", "ut_report"),
    ]},
]


def main_menu() -> None:
    console.clear()
    console.print()
    console.print(Panel(
        f"[bold #00ff41]PANTHEON Lite v{VERSION}[/bold #00ff41]  [dim]— {AUTHOR} · {OS_NAME}[/dim]",
        border_style="#00ff41",
    ))
    console.print()
    t = Table("Cat.", "Module", "Outils", box=box.ROUNDED, expand=True, header_style="bold white")
    for cat in CATEGORIES:
        t.add_row(
            f"[bold {cat['color']}]{cat['key']}[/bold {cat['color']}]",
            f"[{cat['color']}]{cat['name']}[/{cat['color']}]",
            str(len(cat["tools"])),
        )
    console.print(t)
    console.print()
    console.print("  [dim]0[/dim] Quitter  ·  [dim]8[/dim] Utilitaires  ·  [dim]q[/dim] Quitter")
    console.print()


def category_menu(cat: dict) -> None:
    header(cat["name"], cat["color"])
    t = Table("#", "Outil", box=box.SIMPLE, expand=True, header_style=f"bold {cat['color']}")
    for num, label, _ in cat["tools"]:
        t.add_row(num, label)
    console.print(t)
    console.print()
    console.print("  [dim]0[/dim] Retour")


def run_category(key: str) -> None:
    cat = next((c for c in CATEGORIES if c["key"] == key), None)
    if not cat:
        return
    while True:
        category_menu(cat)
        choice = Prompt.ask(f"  [{cat['name']}]", default="0").strip()
        if choice in ("0", "b", "back", "q"):
            return
        tool = next((t for t in cat["tools"] if t[0] == choice), None)
        if tool:
            HANDLERS[tool[2]]()
        else:
            console.print("  [red]Choix invalide[/red]")
            pause()


def main() -> None:
    console.print(f"\n  [green]Pantheon Lite[/green] — Chargement... ({OS_NAME})\n")
    time.sleep(0.3)
    while True:
        try:
            main_menu()
            choice = Prompt.ask("  Categorie", default="").strip().lower()
            if choice in ("0", "q", "quit", "exit"):
                console.print("\n  [green]Bye.[/green]\n")
                break
            if choice in [c["key"] for c in CATEGORIES]:
                run_category(choice)
            else:
                console.print("  [yellow]Entrez 1-8 ou 0[/yellow]")
                pause()
        except KeyboardInterrupt:
            console.print("\n  [green]Bye.[/green]\n")
            break


if __name__ == "__main__":
    main()
