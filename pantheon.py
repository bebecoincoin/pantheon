#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║   PANTHEON v6 — Cybersecurity & Intelligence Framework     ║
║   Compatible: Windows 10/11 · Linux · macOS                ║
║   Copyright (c) 2025 Athena300 — All rights reserved       ║
║   Pantheon Public License v1.0                             ║
╠══════════════════════════════════════════════════════════════════╣
║  INSTALLATION                                              ║
║                                                            ║
║  Linux / macOS:                                            ║
║    python3 -m pip install rich requests                    ║
║    python3 pantheon.py                                     ║
║                                                            ║
║  Windows (PowerShell / cmd):                               ║
║    pip install rich requests                               ║
║    python pantheon.py                                      ║
║                                                            ║
║  Windows (sans Python installé) — installer Python d'abord:║
║    winget install Python.Python.3.12                       ║
║    pip install rich requests                               ║
║    python pantheon.py                                      ║
╠══════════════════════════════════════════════════════════════════╣
║  USAGE LÉGAL UNIQUEMENT                                    ║
║  Tests uniquement sur systèmes que vous possédez ou avec   ║
║  autorisation écrite explicite. L'auteur décline toute     ║
║  responsabilité en cas d'usage abusif.                     ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import time
import random
import socket
import hashlib
import subprocess
import platform
import re
import struct
import base64
import ipaddress
import math
import json
import urllib.request
import urllib.parse
import urllib.error
import ssl
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Tuple, Dict

# ── Détection OS ──────────────────────────────────────────────
IS_WINDOWS = platform.system() == "Windows"
IS_LINUX   = platform.system() == "Linux"
IS_MAC     = platform.system() == "Darwin"
OS_NAME    = platform.system()

# ── Rich TUI ─────────────────────────────────────────────────
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.progress import (Progress, SpinnerColumn, BarColumn,
                               TextColumn, TaskProgressColumn)
    from rich.prompt import Prompt
    from rich.columns import Columns
    from rich.rule import Rule
    from rich.align import Align
    from rich.markup import escape
    from rich import box
except ImportError:
    print("[*] Installation de Rich en cours...")
    os.system(f'"{sys.executable}" -m pip install rich -q')
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
    from rich.prompt import Prompt
    from rich.columns import Columns
    from rich.rule import Rule
    from rich.align import Align
    from rich.markup import escape
    from rich import box

# ── Requests (optionnel) ──────────────────────────────────────
try:
    import requests as _requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    try:
        import subprocess as _sp
        _sp.check_call([sys.executable, "-m", "pip", "install", "requests", "-q"])
        import requests as _requests
        HAS_REQUESTS = True
    except Exception:
        HAS_REQUESTS = False

# ── Windows: activer les couleurs ANSI ───────────────────────
if IS_WINDOWS:
    import ctypes
    try:
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except Exception:
        pass
    # Encoder stdout en UTF-8 pour les caractères box-drawing
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

console = Console(highlight=False)

# ── Constantes ────────────────────────────────────────────────
VERSION    = "6.0.0"
AUTHOR     = "Athena"
APP_NAME   = "PANTHEON"
GITHUB     = "github.com/bebecoincoin/Pantheon"
REPO_URL   = "https://github.com/bebecoincoin/Pantheon"
REPORT_DIR = Path("./pantheon_reports")
REPORT_DIR.mkdir(exist_ok=True)
SESSION_ID = datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_FILE   = REPORT_DIR / f"session_{SESSION_ID}.log"

# ── Palette ───────────────────────────────────────────────────
C = {
    "osint":     "#00aaff",
    "network":   "#00ff9f",
    "system":    "#ff6a00",
    "web":       "#ffd700",
    "crypto":    "#ff00cc",
    "passwords": "#7b2fff",
    "stego":     "#00d4ff",
    "forensics": "#ffaa00",
    "logs":      "#88cc99",
    "intel":     "#00ff41",
    "exploit":   "#ff2244",
    "ad":        "#aa00ff",
    "cloud":     "#00ffcc",
    "mobile":    "#ff9900",
    "social":    "#ff6a6a",
    "evasion":   "#c7ff00",
    "utils":     "#aaaaaa",
    "reporting": "#ff4488",
    "privesc":   "#ff44aa",
    "ctf":       "#44ffcc",
    "wireless":  "#ff88ff",
    "hardware":  "#aaffaa",
    "threat":    "#ff6644",
    "devsecops": "#44aaff",
}

RAINBOW = ["#ff0000","#ff6600","#ffcc00","#00ff41","#00aaff","#aa00ff","#ff00cc"]
MULTI   = list(C.values())

# ── Helpers ───────────────────────────────────────────────────
def log(msg: str, lvl: str = "INFO") -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}][{lvl}] {msg}\n")
    except Exception:
        pass

def clear() -> None:
    console.clear()

def ok(m: str)   -> None: console.print(f"  [bold green]OK  [/bold green]  {m}")
def warn(m: str) -> None: console.print(f"  [bold yellow]WARN[/bold yellow]  {m}")
def err(m: str)  -> None: console.print(f"  [bold red]ERR [/bold red]  {m}")
def info(m: str) -> None: console.print(f"  [bold cyan]INFO[/bold cyan]  {m}")
def find(m: str) -> None: console.print(f"  [bold magenta]FIND[/bold magenta]  {m}")

def press_enter() -> None:
    console.print()
    Prompt.ask("  [dim yellow]-- Entrée pour continuer --[/dim yellow]")

def rainbow_text(text: str) -> Text:
    t = Text()
    for i, ch in enumerate(text):
        t.append(ch, style=f"bold {RAINBOW[i % len(RAINBOW)]}")
    return t

def multicolor_bar(width: int = 70) -> Text:
    t = Text()
    for i in range(width):
        t.append("─", style=MULTI[i % len(MULTI)])
    return t

def spin(msg: str, duration: float = 1.2) -> None:
    with Progress(
        SpinnerColumn(spinner_name="dots12", style="cyan"),
        TextColumn(f"[cyan]{msg}[/cyan]"),
        console=console, transient=True,
    ) as p:
        p.add_task("", total=None)
        time.sleep(duration)

# ── Outil cross-platform : appel subprocess sûr ──────────────
def run_cmd(cmd: List[str], timeout: int = 8) -> Tuple[str, str, int]:
    """Lance une commande cross-platform, retourne (stdout, stderr, returncode)."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except FileNotFoundError:
        return "", f"Commande non trouvée: {cmd[0]}", 127
    except subprocess.TimeoutExpired:
        return "", "Timeout", 1
    except Exception as e:
        return "", str(e), 1

def http_get(url: str, timeout: int = 8) -> Optional[str]:
    """Requête HTTP GET cross-platform (urllib ou requests)."""
    if HAS_REQUESTS:
        try:
            import requests
            r = requests.get(url, timeout=timeout,
                             headers={"User-Agent": f"Pantheon/{VERSION}"})
            return r.text
        except Exception:
            return None
    else:
        try:
            ctx = ssl.create_default_context()
            req = urllib.request.Request(
                url, headers={"User-Agent": f"Pantheon/{VERSION}"}
            )
            with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception:
            return None

def http_get_json(url: str, timeout: int = 8) -> Optional[dict]:
    data = http_get(url, timeout)
    if data:
        try:
            return json.loads(data)
        except Exception:
            return None
    return None

# ── Commandes cross-platform ──────────────────────────────────
def ping_host(host: str) -> bool:
    if IS_WINDOWS:
        _, _, rc = run_cmd(["ping", "-n", "2", "-w", "2000", host])
    else:
        _, _, rc = run_cmd(["ping", "-c", "2", "-W", "2", host])
    return rc == 0

def traceroute_cmd(host: str) -> str:
    if IS_WINDOWS:
        out, err, _ = run_cmd(["tracert", "-d", "-h", "20", host], timeout=30)
    else:
        out, err, _ = run_cmd(["traceroute", "-m", "20", host], timeout=30)
    return out or err

def netstat_cmd() -> str:
    if IS_WINDOWS:
        out, _, _ = run_cmd(["netstat", "-ano"])
    else:
        out, _, _ = run_cmd(["ss", "-tnp"])
        if not out:
            out, _, _ = run_cmd(["netstat", "-tnp"])
    return out

def dns_query(rtype: str, domain: str) -> str:
    if IS_WINDOWS:
        # nslookup disponible sur Windows
        out, _, _ = run_cmd(["nslookup", f"-type={rtype}", domain])
        return out
    else:
        out, _, _ = run_cmd(["dig", "+short", rtype, domain])
        return out

def interfaces_cmd() -> str:
    if IS_WINDOWS:
        out, _, _ = run_cmd(["ipconfig", "/all"])
    else:
        out, _, _ = run_cmd(["ip", "addr"])
        if not out:
            out, _, _ = run_cmd(["ifconfig"])
    return out

def routes_cmd() -> str:
    if IS_WINDOWS:
        out, _, _ = run_cmd(["route", "print"])
    else:
        out, _, _ = run_cmd(["ip", "route"])
        if not out:
            out, _, _ = run_cmd(["netstat", "-rn"])
    return out

def whois_cmd(target: str) -> str:
    out, err, rc = run_cmd(["whois", target], timeout=12)
    if rc == 127 or not out:
        # Fallback WHOIS via HTTP
        data = http_get_json(f"https://rdap.org/domain/{target}")
        if data:
            return json.dumps(data, indent=2, ensure_ascii=False)[:2000]
        return "whois non disponible — installez-le ou utilisez rdap.org"
    return out

# ── HTML Report Engine ────────────────────────────────────────
class HTMLReport:
    def __init__(self, title: str):
        self.title = title
        safe = re.sub(r"[^a-zA-Z0-9._-]", "_", title)
        self.path = REPORT_DIR / f"pantheon_{safe}_{SESSION_ID}.html"
        self.sections: List[Tuple] = []

    def add(self, icon: str, title: str, sub: str, html: str) -> None:
        self.sections.append((icon, title, sub, html))

    def save(self) -> Path:
        nav = "".join(
            f'<a href="#{re.sub(chr(92)+"W+","_",t.lower())}">{t}</a>'
            for _, t, _, _ in self.sections
        )
        secs = ""
        for i, (icon, title, sub, html) in enumerate(self.sections, 1):
            sid = re.sub(r"\W+", "_", title.lower())
            secs += f"""
<div class="section" id="{sid}">
  <div class="section-header">
    <span class="s-icon">{icon}</span>
    <div><div class="s-title">{title}</div><div class="s-sub">{sub}</div></div>
    <div class="s-num">0{i}</div>
  </div>
  <div class="card">{html}</div>
</div>"""

        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        content = f"""<!DOCTYPE html>
<html lang="fr"><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pantheon — {escape(self.title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@700;900&family=Rajdhani:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{--bg:#04070f;--panel:#0b1423;--border:#1a3a5c;--acc:#00ff41;--acc2:#00aaff;--text:#c8e0c8;--muted:#4a7a4a}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{background:var(--bg);color:var(--text);font-family:"Share Tech Mono",monospace;min-height:100vh}}
body::before{{content:"";position:fixed;inset:0;background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,0,0,.12) 2px,rgba(0,0,0,.12) 4px);pointer-events:none;z-index:1000}}
header{{padding:40px 40px 24px;border-bottom:1px solid var(--border);background:linear-gradient(180deg,rgba(0,255,65,.05),transparent)}}
h1{{font-family:"Orbitron",sans-serif;font-size:clamp(28px,5vw,52px);font-weight:900;background:linear-gradient(135deg,var(--acc),var(--acc2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;letter-spacing:4px}}
.meta{{font-size:11px;color:var(--muted);margin-top:8px;letter-spacing:1px}}
nav{{position:sticky;top:0;background:rgba(4,7,15,.95);border-bottom:1px solid var(--border);padding:0 40px;backdrop-filter:blur(10px);z-index:100;overflow-x:auto;white-space:nowrap}}
nav a{{display:inline-block;padding:12px 16px;font-size:10px;letter-spacing:2px;text-transform:uppercase;color:var(--muted);text-decoration:none;border-bottom:2px solid transparent;transition:.2s;font-family:"Rajdhani",sans-serif;font-weight:600}}
nav a:hover{{color:var(--acc);border-bottom-color:var(--acc)}}
main{{max-width:1100px;margin:0 auto;padding:32px 40px 80px}}
.section{{margin-bottom:40px;animation:fu .4s ease both}}
@keyframes fu{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
.section-header{{display:flex;align-items:center;gap:14px;padding-bottom:12px;margin-bottom:16px;border-bottom:1px solid var(--border)}}
.s-icon{{font-size:20px;width:38px;height:38px;display:flex;align-items:center;justify-content:center;background:rgba(0,255,65,.06);border:1px solid var(--border)}}
.s-title{{font-family:"Orbitron",sans-serif;font-size:12px;letter-spacing:3px;text-transform:uppercase;color:var(--acc)}}
.s-sub{{font-size:10px;color:var(--muted);margin-top:3px;letter-spacing:1px}}
.s-num{{margin-left:auto;font-family:"Orbitron",sans-serif;font-size:26px;font-weight:900;color:var(--border)}}
.card{{background:var(--panel);border:1px solid var(--border);overflow:hidden}}
.kv{{width:100%;border-collapse:collapse}}
.kv tr{{border-bottom:1px solid rgba(26,58,92,.5)}}
.kv tr:last-child{{border-bottom:none}}
.kv tr:hover{{background:rgba(0,255,65,.02)}}
.kv td{{padding:9px 14px;font-size:12px;vertical-align:top}}
.kv .k{{color:var(--muted);width:180px;font-size:10px;letter-spacing:1px;text-transform:uppercase}}
.kv .ok{{color:#00ff9f}}.kv .bad{{color:#ff3d6b}}.kv .warn{{color:#ffdc00}}.kv .hi{{color:var(--acc2)}}
pre.code{{background:rgba(0,0,0,.5);padding:14px 18px;font-size:11px;line-height:1.8;color:var(--muted);overflow-x:auto;max-height:280px;overflow-y:auto}}
footer{{border-top:1px solid var(--border);padding:32px 40px;text-align:center;font-size:11px;color:var(--muted)}}
::-webkit-scrollbar{{width:5px}}::-webkit-scrollbar-track{{background:var(--bg)}}::-webkit-scrollbar-thumb{{background:var(--border)}}
</style></head><body>
<header>
  <h1>PANTHEON</h1>
  <div class="meta">v{VERSION} · {AUTHOR} · {OS_NAME} · Session {SESSION_ID} · {ts}</div>
  <div class="meta" style="margin-top:4px;color:#00aaff">Cible / Scope: {escape(self.title)}</div>
</header>
<nav><div id="nav-links">{nav}</div></nav>
<main>{secs}</main>
<footer>Pantheon Public License v1.0 · Copyright © 2025 {AUTHOR} · {GITHUB}</footer>
<script>
const obs=new IntersectionObserver(e=>{{e.forEach(x=>{{if(x.isIntersecting){{document.querySelectorAll("nav a").forEach(a=>a.style.color="");const l=document.querySelector(`nav a[href="#${{x.target.id}}"]`);if(l)l.style.color="var(--acc)";}}}});}},{{threshold:.3}});
document.querySelectorAll(".section").forEach(s=>obs.observe(s));
</script></body></html>"""
        self.path.write_text(content, encoding="utf-8")
        return self.path

# ══════════════════════════════════════════════════════════════
#  BASE DE DONNÉES — 1000+ OUTILS (identique à l'original)
# ══════════════════════════════════════════════════════════════
CATEGORIES = [
    {"id":"osint","name":"OSINT & RECON","color":C["osint"],"tools":[
        (1,"IP / Domaine RECON + GeoIP"),(2,"Analyse email complet (MX/SPF/DMARC)"),
        (3,"Enumération DNS (12 types)"),(4,"WHOIS lookup"),
        (5,"Sous-domaines (crt.sh + bruteforce)"),(6,"ASN / BGP lookup"),
        (7,"Reverse IP lookup"),(8,"Shodan dork generator"),
        (9,"HTTP headers + technologies"),(10,"Analyse SSL/TLS certificat"),
        (11,"Recherche sous-domaines passifs"),(12,"Google dork generator"),
        (13,"Analyse robots.txt & sitemap"),(14,"Wayback Machine lookup"),
        (15,"Email breach check (HIBP API)"),(16,"Phone number OSINT"),
        (17,"Geolocation IP (multi-sources)"),(18,"Certificate transparency logs"),
        (19,"DKIM record analyse"),(20,"SPF record validator"),
        (21,"DMARC policy analyser"),(22,"PTR record bulk lookup"),
        (23,"SRV record discovery"),(24,"CAA record check"),
        (25,"DNSSEC validation"),(26,"Zone transfer attempt"),
        (27,"BGP hijack detector"),(28,"IP reputation check"),
        (29,"Autonomous system mapper"),(30,"IP range CIDR expander"),
        (31,"Registrar history lookup"),(32,"Domain age calculator"),
        (33,"Similar domain finder"),(34,"Typosquatting generator"),
        (35,"IDN homograph detector"),(36,"Email header analyser"),
        (37,"Email spoofing tester"),(38,"Phishing domain detector"),
        (39,"Brand abuse scanner"),(40,"DGA domain detector"),
        (41,"Passive DNS analyser"),(42,"DNS brute force (wordlist custom)"),
        (43,"Wildcard DNS detector"),(44,"IPv6 OSINT"),
        (45,"Cloud asset discovery (S3/Azure/GCP)"),(46,"GitHub recon (dorks)"),
        (47,"LinkedIn scraper URL generator"),(48,"Shodan API query builder"),
        (49,"Censys search generator"),(50,"FOFA query builder"),
        (51,"ZoomEye dork generator"),(52,"Hunter.io email format finder"),
        (53,"BuiltWith stack scanner"),(54,"Wappalyzer offline fingerprint"),
        (55,"Netloc parser & normalizer"),(56,"URL deobfuscation engine"),
        (57,"Redirect chain tracer"),(58,"HTTP parameter discovery"),
        (59,"Virtual host finder"),(60,"Cloud provider identifier"),
    ]},
    {"id":"network","name":"ANALYSE RÉSEAU","color":C["network"],"tools":[
        (61,"Port scan TCP"),(62,"Port scan UDP basique"),
        (63,"Banner grabbing multi-ports"),(64,"Traceroute + hop analyse"),
        (65,"Ping sweep plage réseau"),(66,"ARP scan LAN"),
        (67,"Analyse interfaces réseau"),(68,"Connexions actives"),
        (69,"Analyse DNS over HTTPS"),(70,"Test MTU & fragmentation"),
        (71,"Latence & jitter mesure"),(72,"Analyse routes"),
        (73,"Firewall rule dump"),(74,"IPv6 recon"),
        (75,"SNMP walk basique"),(76,"Port knock detector"),
        (77,"Analyse trafic passif"),(78,"Netstat statistiques"),
        (79,"Service fingerprinting"),(80,"Analyse protocoles L7"),
        (81,"TCP flags analyser"),(82,"ICMP type/code mapper"),
        (83,"Network latency heatmap"),(84,"BGP path analyser"),
        (85,"OSPF topology mapper"),(86,"Multicast group scanner"),
        (87,"Broadcast storm detector"),(88,"VLAN hop tester"),
        (89,"802.1Q double tag generator"),(90,"CDP / LLDP sniffer"),
        (91,"Nmap XML parser"),(92,"Masscan result processor"),
        (93,"Zmap wrapper"),(94,"Rustscan output analyser"),
        (95,"Port state correlator"),(96,"Service version guesser"),
        (97,"SSL/TLS cipher scanner"),(98,"STARTTLS checker"),
        (99,"SMTP relay test"),(100,"FTP anonymous login test"),
        (101,"SSH algorithm enumerator"),(102,"RDP NLA checker"),
        (103,"SMB share enumerator"),(104,"NetBIOS name scanner"),
        (105,"WMI endpoint prober"),(106,"RPC endpoint mapper"),
        (107,"LDAP anonymous bind test"),(108,"Kerberos preauth checker"),
        (109,"NTP amplification calculator"),(110,"DNS amplification calculator"),
        (111,"UDP amplification factor"),(112,"TCP idle scan helper"),
        (113,"Covert channel detector"),(114,"Traffic entropy analyser"),
        (115,"DPI evasion generator"),(116,"Packet fragmentation tool"),
        (117,"IP TTL manipulator"),(118,"Decoy IP generator"),
        (119,"Random MAC generator"),(120,"IPv6 extension header gen"),
    ]},
    {"id":"system","name":"AUDIT SYSTÈME","color":C["system"],"tools":[
        (121,"Audit OS & kernel"),(122,"Audit configuration SSH"),
        (123,"Audit SUDO & privilèges"),(124,"Audit fichiers SUID/SGID"),
        (125,"Audit world-writable files"),(126,"Audit comptes utilisateurs"),
        (127,"Audit groupes & memberships"),(128,"Audit crontabs"),
        (129,"Audit services actifs"),(130,"Audit processus suspects"),
        (131,"Audit variables d'environnement"),(132,"Audit PATH hijacking"),
        (133,"Audit capabilities Linux"),(134,"Audit NFS exports"),
        (135,"Audit fichiers config sensibles"),(136,"Audit sudoers NOPASSWD"),
        (137,"Audit authorized_keys"),(138,"Audit /etc/hosts"),
        (139,"Audit PAM config"),(140,"Audit fail2ban status"),
        (141,"Audit AppArmor / SELinux"),(142,"Audit kernel modules"),
        (143,"Audit sysctl params"),(144,"Audit open ports (local)"),
        (145,"Audit installed packages"),(146,"Audit systemd units"),
        (147,"Audit init scripts"),(148,"Audit logrotate config"),
        (149,"Audit rsyslog config"),(150,"Audit network config"),
        (151,"Audit firewall rules"),(152,"Audit mount points"),
        (153,"Audit /proc/net/tcp"),(154,"Audit shared libs"),
        (155,"Audit interpreter versions"),(156,"Audit Docker daemon"),
        (157,"Audit container seccomp"),(158,"Audit namespace isolation"),
        (159,"Audit cgroup limits"),(160,"Audit tmpfs execution"),
        (161,"Audit USB devices"),(162,"Audit PCI devices"),
        (163,"Memory mapped file analyser"),(164,"Swap space credential leak"),
        (165,"Tmpfs sensitive data check"),(166,"Inode timing forensics"),
        (167,"Extended attributes audit"),(168,"ACL misconfig finder"),
        (169,"Immutable file detector"),(170,"POSIX capability abuse finder"),
    ]},
    {"id":"web","name":"WEB ANALYSE","color":C["web"],"tools":[
        (171,"Audit headers sécurité HTTP"),(172,"Analyse cookies & flags"),
        (173,"Scan fichiers/endpoints sensibles"),(174,"Analyse CSP"),
        (175,"Fingerprint CMS"),(176,"Analyse CORS policy"),
        (177,"Audit redirections HTTP"),(178,"Analyse cache HTTP"),
        (179,"Test HTTP methods"),(180,"Analyse server info disclosure"),
        (181,"Crawl liens internes"),(182,"Analyse formulaires web"),
        (183,"Detect login panels"),(184,"Analyse API endpoints"),
        (185,"Test rate limiting"),(186,"Analyse WebSockets"),
        (187,"Detect version frameworks"),(188,"Analyse .well-known"),
        (189,"Analyse error pages"),(190,"Audit HTTPS enforcement"),
        (191,"JWT token decoder"),(192,"OAuth flow tester"),
        (193,"SAML assertion decoder"),(194,"Cookie jar analyser"),
        (195,"Session token entropy"),(196,"IDOR pattern finder"),
        (197,"Mass assignment tester"),(198,"GraphQL introspection"),
        (199,"REST API fuzz generator"),(200,"Swagger/OpenAPI parser"),
        (201,"gRPC endpoint prober"),(202,"WebSocket hijack tester"),
        (203,"SSRF payload generator"),(204,"XXE payload builder"),
        (205,"SSTI template detector"),(206,"Path traversal payloads"),
        (207,"LFI/RFI payload generator"),(208,"Open redirect tester"),
        (209,"Host header injection test"),(210,"Cache poisoning checker"),
        (211,"HTTP request smuggling"),(212,"HTTP/2 downgrade tester"),
        (213,"MIME type confusion finder"),(214,"Content sniffing test"),
        (215,"Clickjacking frame test"),(216,"CSRF token analyser"),
        (217,"Referrer policy checker"),(218,"Feature policy audit"),
        (219,"Subresource integrity"),(220,"Mixed content scanner"),
        (221,"HSTS preload checker"),(222,"Certificate pinning detector"),
        (223,"Web archive diff tool"),(224,"Sitemap extractor"),
        (225,"robots.txt parser"),(226,"security.txt parser"),
        (227,".htaccess rule extractor"),(228,"Backup file finder"),
        (229,"Git/.svn/.hg leak scanner"),(230,"Environment file finder (.env)"),
    ]},
    {"id":"crypto","name":"CRYPTOGRAPHIE","color":C["crypto"],"tools":[
        (231,"Hash MD5 / SHA-1 / SHA-256 / SHA-512"),(232,"Hash SHA3 / BLAKE2 / RIPEMD"),
        (233,"Hash fichier (vérif intégrité)"),(234,"HMAC generator"),
        (235,"Encodage / décodage Base64"),(236,"Encodage / décodage Hex"),
        (237,"Encodage URL"),(238,"Chiffrement AES-256 (texte)"),
        (239,"Déchiffrement AES-256"),(240,"Chiffrement XOR simple"),
        (241,"Chiffrement ROT13 / Caesar"),(242,"Chiffrement Vigenère"),
        (243,"Analyse fréquence (cryptanalyse)"),(244,"Detect encodage inconnu"),
        (245,"RSA key info"),(246,"Générateur de clés aléatoires"),
        (247,"PBKDF2 key derivation"),(248,"Bcrypt hash & verify"),
        (249,"Argon2 hash"),(250,"CRC32 checksum"),
        (251,"Adler32 checksum"),(252,"Pearson hash"),
        (253,"Murmur hash generator"),(254,"xxHash calculator"),
        (255,"FNV hash"),(256,"Poly1305 MAC"),
        (257,"ChaCha20 encrypt/decrypt"),(258,"Salsa20 stream cipher"),
        (259,"RC4 encrypt/decrypt"),(260,"Blowfish cipher"),
        (261,"Twofish cipher info"),(262,"3DES legacy crypto"),
        (263,"DH key exchange simulator"),(264,"ECDH key exchange"),
        (265,"EdDSA signature"),(266,"ECDSA analyser"),
        (267,"PGP key info reader"),(268,"GPG signature checker"),
        (269,"OpenSSL CLI helper"),(270,"Certificate chain validator"),
        (271,"CSR generator"),(272,"Self-signed cert creator"),
        (273,"Certificate revocation check"),(274,"OCSP stapling tester"),
        (275,"CRL fetcher & parser"),(276,"Key derivation KDF tester"),
        (277,"Password entropy calculator"),(278,"Diceware passphrase gen"),
        (279,"BIP39 mnemonic gen"),(280,"Shamir secret sharing"),
        (281,"One-time pad generator"),(282,"Visual hash comparison"),
        (283,"Rainbow table resistance"),(284,"Salt entropy analyser"),
        (285,"IV collision detector"),(286,"Padding oracle simulator"),
        (287,"CBC bit flip demo"),(288,"ECB mode weakness demo"),
        (289,"Timing side-channel sim"),(290,"Crypto primitive selector"),
    ]},
    {"id":"passwords","name":"MOTS DE PASSE","color":C["passwords"],"tools":[
        (291,"Analyseur de force de mdp"),(292,"Générateur de mdp sécurisé"),
        (293,"Crack hash MD5 (wordlist)"),(294,"Crack hash SHA1 (wordlist)"),
        (295,"Crack hash SHA256 (wordlist)"),(296,"Générateur de wordlist custom"),
        (297,"Wordlist mutations (leetspeak)"),(298,"Wordlist par date/année"),
        (299,"Combinateur de wordlists"),(300,"Filtre wordlist par critères"),
        (301,"NTLM hash generator"),(302,"NetNTLMv2 hash cracker prep"),
        (303,"Kerberos ticket analyser"),(304,"AS-REP roasting helper"),
        (305,"Kerberoasting wordlist gen"),(306,"Password spray tool"),
        (307,"Default credential database"),(308,"Vendor default login list"),
        (309,"Common password top 1M check"),(310,"Hybrid attack generator"),
        (311,"Rule-based mutation engine"),(312,"Hashcat rule creator"),
        (313,"John the Ripper rule gen"),(314,"Mask attack builder"),
        (315,"Toggle case mutator"),(316,"Reverse word generator"),
        (317,"Password complexity analyser"),(318,"Entropy bits calculator"),
        (319,"Hash identifier"),(320,"Multi-hash cracker interface"),
        (321,"Hashcat potfile parser"),(322,"CrackStation lookup URLs"),
        (323,"Online hash lookup URLs"),(324,"Breach data checker URLs"),
        (325,"Credential harvest formatter"),
    ]},
    {"id":"stego","name":"STEGANOGRAPHIE","color":C["stego"],"tools":[
        (326,"Analyser image (EXIF + metadata)"),(327,"Extraire données cachées (binwalk)"),
        (328,"Encoder message LSB dans image"),(329,"Decoder message LSB image"),
        (330,"Analyse magic bytes fichier"),(331,"Extraire strings"),
        (332,"Comparer deux images (diff)"),(333,"Steghide info / extract"),
        (334,"Analyse LSB statistique"),(335,"Cacher données dans fichier"),
        (336,"Zsteg PNG analyser"),(337,"StegSolve filter simulator"),
        (338,"Colour channel separator"),(339,"Bit plane viewer"),
        (340,"DCT coefficient analyser"),(341,"Audio steganography (MP3)"),
        (342,"WAV LSB encoder"),(343,"Spectral audio analysis"),
        (344,"Video frame extractor"),(345,"PDF metadata stripper"),
        (346,"Office document metadata"),(347,"JPEG comment extractor"),
        (348,"PNG chunk reader"),(349,"IDAT chunk analyser"),
        (350,"GIF frame dumper"),(351,"BMP data appender"),
        (352,"SVG hidden text scanner"),(353,"Font steganography check"),
        (354,"Whitespace stego detector"),(355,"Zero-width char detector"),
        (356,"Homoglyph text analyser"),(357,"Unicode tag scanner"),
        (358,"HTML comment extractor"),(359,"CSS hidden content finder"),
        (360,"JavaScript obfuscation detector"),(361,"Network stego checker"),
        (362,"ICMP data payload analyser"),(363,"TCP timestamp covert channel"),
        (364,"IP ID covert channel detector"),(365,"DNS covert channel analyser"),
    ]},
    {"id":"forensics","name":"FORENSICS","color":C["forensics"],"tools":[
        (366,"Timeline de fichiers (mtime/atime)"),(367,"Recherche fichiers modifiés récemment"),
        (368,"Analyse logs auth / syslog"),(369,"Analyse logs web (Apache/Nginx)"),
        (370,"Détecter fichiers effacés"),(371,"Analyse mémoire /proc"),
        (372,"Audit /tmp & /var/tmp"),(373,"Recherche IoC"),
        (374,"Analyse fichiers config modifiés"),(375,"Générer hash fichiers système"),
        (376,"Vérif intégrité vs baseline"),(377,"Analyse .bash_history"),
        (378,"Détecter backdoors (persistence)"),(379,"Analyse boot & autostart"),
        (380,"Analyse accès récents (lastlog)"),(381,"Recherche credentials en clair"),
        (382,"Analyse archives suspectes"),(383,"Recherche clés SSH exposées"),
        (384,"Analyse coredumps"),(385,"Rapport forensics complet"),
        (386,"Volatility profile selector"),(387,"Memory image analyser"),
        (388,"Hibernation file parser"),(389,"Crash dump analyser"),
        (390,"Browser history forensics"),(391,"Cookie forensics extractor"),
        (392,"Email forensics (Thunderbird)"),(393,"Registry hive analyser (Windows)"),
        (394,"Prefetch file reader"),(395,"LNK file parser"),
        (396,"Shellbags analyser"),(397,"MFT parser helper"),
        (398,"USN journal reader"),(399,"$LogFile analyser"),
        (400,"Volume shadow copy lister"),(401,"Recycle bin forensics"),
        (402,"Event log parser (Windows)"),(403,"Sysmon log analyser"),
        (404,"PowerShell script block log"),(405,"WMI persistence detector"),
        (406,"COM object hijack finder"),(407,"DLL injection detector"),
        (408,"Process hollow detector"),(409,"Shellcode signature scanner"),
        (410,"Yara rule runner"),
    ]},
    {"id":"logs","name":"ANALYSE LOGS","color":C["logs"],"tools":[
        (411,"Analyse auth failures (SSH brute)"),(412,"Top IP sources (access.log)"),
        (413,"Analyse codes HTTP access.log"),(414,"Detect scans dans logs"),
        (415,"Analyse sudo usage"),(416,"Detect connexions inhabituelles"),
        (417,"Analyse UFW blocked log"),(418,"Statistiques login/logout"),
        (419,"Detect cron executions suspectes"),(420,"Export logs filtré en CSV"),
        (421,"SIEM correlation helper"),(422,"ELK query builder"),
        (423,"Splunk SPL generator"),(424,"Graylog search builder"),
        (425,"QRadar AQL helper"),(426,"Sentinel KQL query gen"),
        (427,"Log4j pattern scanner"),(428,"Log rotation analyser"),
        (429,"Log integrity checker"),(430,"Syslog severity filter"),
        (431,"Journal systemd analyser"),(432,"Audit trail verifier"),
        (433,"PII detector in logs"),(434,"Log timestamp normaliser"),
        (435,"Anomaly baseline builder"),
    ]},
    {"id":"intel","name":"INTELLIGENCE / OSINT++","color":C["intel"],"tools":[
        (436,"Analyse domaine complet (all-in-one)"),(437,"Cartographier infrastructure"),
        (438,"Détecter technologie stack"),(439,"Analyser liens entre domaines"),
        (440,"Recherche Pastebin / Hastebin"),(441,"Analyse metadata documents"),
        (442,"Recherche username multi-platforms"),(443,"Analyse image (reverse search URL)"),
        (444,"Analyse réseau social (structure)"),(445,"Générer rapport OSINT complet"),
        (446,"Dark web monitor link gen"),(447,"Telegram OSINT (group info)"),
        (448,"Twitter/X OSINT query gen"),(449,"Instagram data extractor URLs"),
        (450,"LinkedIn scraper dorks"),(451,"Discord server OSINT"),
        (452,"Reddit user analyser"),(453,"GitHub org/user OSINT"),
        (454,"GitLab public project scanner"),(455,"Trello public board finder"),
        (456,"Notion public page scanner"),(457,"Confluence anonymous access"),
        (458,"Jira public issue finder"),(459,"LinkedIn employee extractor"),
        (460,"Company org chart mapper"),(461,"Supply chain mapper"),
        (462,"SEC filing OSINT"),(463,"Court record searcher"),
        (464,"Business registration lookup"),(465,"Open corporate searcher"),
        (466,"Offshore leaks searcher"),(467,"Sanctions list checker"),
        (468,"PEP database lookup"),(469,"ICIJ database searcher"),
        (470,"Property ownership lookup"),(471,"Aircraft registration search"),
        (472,"Maritime AIS tracker"),(473,"Amateur radio callsign lookup"),
    ]},
    {"id":"exploit","name":"VULN & EXPLOIT (REFERENCE)","color":C["exploit"],"tools":[
        (474,"CVE lookup & enricher"),(475,"NVD vulnerability search"),
        (476,"ExploitDB query builder"),(477,"Metasploit module finder"),
        (478,"Searchsploit wrapper"),(479,"POC exploit finder (GitHub)"),
        (480,"CVSS score calculator"),(481,"EPSS score lookup"),
        (482,"KEV catalog checker"),(483,"CISA advisory parser"),
        (484,"Vendor advisory aggregator"),(485,"Patch Tuesday analyser"),
        (486,"Version comparison tool"),(487,"EOL product checker"),
        (488,"Default credential checker"),(489,"Misconfigured cloud storage"),
        (490,"Public Kubernetes dashboard finder"),(491,"Jenkins exposure checker"),
        (492,"GitLab CE instance finder"),(493,"Log4Shell checker"),
        (494,"Spring4Shell check"),(495,"ProxyLogon MS Exchange check"),
        (496,"Citrix CVE scanner"),(497,"Fortinet CVE check"),
        (498,"VMware ESXi checker"),(499,"F5 BIG-IP checker"),
        (500,"Cisco IOS check"),(501,"Juniper JunOS check"),
        (502,"Palo Alto PAN-OS check"),(503,"SonicWall checker"),
        (504,"MikroTik CVE checker"),(505,"Ivanti CVE scanner"),
    ]},
    {"id":"ad","name":"ACTIVE DIRECTORY","color":C["ad"],"tools":[
        (506,"Domain enumeration (basic)"),(507,"User enumeration LDAP"),
        (508,"Group policy dump"),(509,"SPN enumeration"),
        (510,"AS-REP roasting targets"),(511,"Kerberoastable accounts"),
        (512,"DCSync rights check"),(513,"BloodHound query builder"),
        (514,"SharpHound command gen"),(515,"Domain trust mapper"),
        (516,"Domain controller finder"),(517,"SYSVOL share scanner"),
        (518,"NETLOGON share checker"),(519,"MS14-068 check"),
        (520,"ZeroLogon checker"),(521,"PrintNightmare check"),
        (522,"noPac checker"),(523,"Sam the Admin check"),
        (524,"PetitPotam test"),(525,"ADCS misconfiguration check"),
        (526,"Exchange relay check"),(527,"Forest trust analyser"),
        (528,"ACL abuse finder"),(529,"GPO abuse identifier"),
        (530,"AdminSDHolder analyser"),(531,"Protected groups checker"),
        (532,"Privileged account auditor"),(533,"Service account finder"),
        (534,"Managed service account lister"),(535,"gMSA account auditor"),
        (536,"Constrained delegation finder"),(537,"Unconstrained delegation finder"),
        (538,"Resource-based delegation"),(539,"Pass-the-ticket helper"),
        (540,"Overpass-the-hash builder"),(541,"Remote credential guard check"),
        (542,"LAPS deployment checker"),(543,"Fine-grained password policy"),
        (544,"AD recycle bin status"),(545,"AD CS cert services audit"),
        (546,"ADCS ESC1-8 checker"),(547,"ADCS template abuse finder"),
        (548,"Domain admin session finder"),(549,"Local admin path finder"),
        (550,"AD lateral movement paths"),
    ]},
    {"id":"cloud","name":"CLOUD SECURITY","color":C["cloud"],"tools":[
        (551,"AWS CLI audit helper"),(552,"AWS IAM policy analyser"),
        (553,"AWS S3 bucket finder"),(554,"AWS public AMI scanner"),
        (555,"AWS Lambda exposure check"),(556,"AWS API Gateway auditor"),
        (557,"AWS CloudTrail checker"),(558,"AWS GuardDuty status"),
        (559,"AWS SCPs auditor"),(560,"Azure tenant enumerator"),
        (561,"Azure storage finder"),(562,"Azure AD guest abuse finder"),
        (563,"Azure RBAC analyser"),(564,"Azure DevOps exposure"),
        (565,"GCP project lister"),(566,"GCP bucket finder"),
        (567,"GCP IAM policy checker"),(568,"GCP service account abuse"),
        (569,"GCP compute metadata SSRF"),(570,"Cloud IP range mapper"),
        (571,"CDN origin IP finder"),(572,"Cloud function endpoint finder"),
        (573,"Container registry lister"),(574,"Docker Hub secret scanner"),
        (575,"Kubernetes RBAC auditor"),(576,"K8s exposed API finder"),
        (577,"K8s secret scanner"),(578,"Helm chart exposure finder"),
        (579,"Terraform state file finder"),(580,"Terraform secret scanner"),
        (581,"Ansible vault identifier"),(582,"CI/CD pipeline secret scanner"),
        (583,"GitHub Actions secret check"),(584,"GitLab CI variable auditor"),
        (585,"Jenkins credential exposure"),
    ]},
    {"id":"mobile","name":"MOBILE & IOT","color":C["mobile"],"tools":[
        (586,"APK info extractor"),(587,"APK permission auditor"),
        (588,"Android manifest parser"),(589,"iOS IPA analyser"),
        (590,"Mobile SSL pinning detector"),(591,"Frida script generator"),
        (592,"ADB command builder"),(593,"Fastboot command helper"),
        (594,"Android backup extractor"),(595,"iOS plist reader"),
        (596,"Mobile app secret scanner"),(597,"React Native bundle extractor"),
        (598,"Flutter binary analyser"),(599,"Mobile deep link finder"),
        (600,"Universal link auditor"),(601,"Mobile intent sniffer helper"),
        (602,"Content provider finder"),(603,"IoT device fingerprinter"),
        (604,"IoT default cred database"),(605,"Zigbee network scanner helper"),
        (606,"Z-Wave device finder"),(607,"BLE device scanner"),
        (608,"WiFi WPS scanner"),(609,"WiFi evil twin detector"),
        (610,"RFID protocol analyser"),(611,"NFC attack builder"),
        (612,"Flipper Zero payload gen"),(613,"firmware.bin analyser"),
        (614,"Binwalk wrapper"),(615,"Ghidra project helper"),
        (616,"Radare2 command builder"),(617,"JTAG/UART probe helper"),
        (618,"OBD-II CAN bus scanner"),(619,"Smart meter protocol check"),
        (620,"Industrial HMI finder"),
    ]},
    {"id":"social","name":"SOCIAL ENGINEERING","color":C["social"],"tools":[
        (621,"Phishing awareness template gen"),(622,"Email header analyser"),
        (623,"Pretexting scenario builder"),(624,"Vishing awareness script"),
        (625,"Smishing awareness template"),(626,"QRLjacking awareness gen"),
        (627,"Typosquatting domain gen"),(628,"Unicode lookalike gen"),
        (629,"Homograph domain builder"),(630,"IDN punycode converter"),
        (631,"Domain doppelganger gen"),(632,"Pixel tracker detection"),
        (633,"Document tracking detection"),(634,"IP logger URL detection"),
        (635,"Canary token generator URLs"),(636,"HoneyDoc creator"),
        (637,"Fake WiFi captive portal detect"),(638,"USB attack awareness"),
        (639,"BadUSB HID awareness gen"),(640,"O.MG cable detection"),
    ]},
    {"id":"evasion","name":"EVASION & OBFUSCATION","color":C["evasion"],"tools":[
        (641,"AV evasion technique list"),(642,"EDR bypass method list"),
        (643,"AMSI bypass generator"),(644,"PowerShell obfuscator"),
        (645,"Python obfuscation wrapper"),(646,"Shellcode encoder"),
        (647,"XOR shellcode encryptor"),(648,"AES shellcode wrapper"),
        (649,"Syscall stub generator"),(650,"API hashing helper"),
        (651,"DLL unhooking technique"),(652,"ETW patching helper"),
        (653,"Sandbox detection methods"),(654,"VM detection bypass"),
        (655,"Sleep obfuscation helper"),(656,"Process injection methods"),
        (657,"Reflective DLL injection"),(658,"Thread hijacking info"),
        (659,"Heaven's gate technique"),(660,"Direct syscall helper"),
        (661,"Indirect syscall builder"),(662,"NTDLL fresh copy loader"),
        (663,"Phantom DLL hollowing"),(664,"Module stomping helper"),
        (665,"Token impersonation helper"),(666,"Token duplication tool"),
        (667,"Named pipe impersonation"),(668,"Binary padding technique"),
        (669,"LOLBin list"),(670,"GTFOBins web lookup"),
    ]},
    {"id":"utils","name":"UTILITAIRES","color":C["utils"],"tools":[
        (671,"Convertisseur IP / CIDR"),(672,"Calcul sous-réseau"),
        (673,"Convertisseur base (bin/oct/hex/dec)"),(674,"Encodeur / décodeur ASCII"),
        (675,"Générateur UUID / token sécurisé"),(676,"Comparateur de fichiers (diff)"),
        (677,"Vérif port ouvert"),(678,"Ping avancé (TTL analyse)"),
        (679,"Résolveur DNS rapide"),(680,"Lookup reverse DNS massif"),
        (681,"Convertisseur timestamp Unix"),(682,"Analyse certificate PEM"),
        (683,"Générateur de rapport global"),(684,"Afficher logs session"),
        (685,"Exporter session en JSON"),(686,"Nettoyer rapports anciens"),
        (687,"Benchmark performances"),(688,"Vérifier dépendances"),
        (689,"Regex tester / builder"),(690,"Bash one-liner library"),
        (691,"PowerShell one-liner library"),(692,"Netcat cheat sheet"),
        (693,"Socat tunnel helper"),(694,"SSH tunnel builder"),
        (695,"ProxyChains config gen"),(696,"VPN leak test URLs"),
        (697,"DNS leak test URLs"),(698,"Timezone leak detector"),
        (699,"Secure wipe helper"),(700,"Evidence collection guide"),
        (701,"Regex101 link gen"),(702,"CyberChef URL builder"),
        (703,"DCode timestamp decoder"),(704,"Base conversion chain"),
        (705,"URL scheme validator"),(706,"Punycode encoder/decoder"),
        (707,"HTML entity encoder"),(708,"JSON formatter / minifier"),
        (709,"YAML to JSON converter"),(710,"XML to JSON converter"),
        (711,"TOML parser helper"),(712,"INI config parser"),
        (713,"CSV/TSV analyser"),(714,"Binary to text converter"),
        (715,"Morse code encoder"),(716,"NATO phonetic alphabet"),
        (717,"Phone DTMF decoder"),(718,"QR code gen URL"),
        (719,"Barcode type identifier"),(720,"Color hex/rgb converter"),
        (721,"Epoch time converter"),(722,"Cron expression parser"),
        (723,"Semver version parser"),(724,"JWT expiry checker"),
        (725,"UUID version identifier"),(726,"MAC OUI vendor lookup"),
        (727,"IANA port database"),(728,"RFC number lookup"),
        (729,"Error code decoder"),(730,"HTTP status code lookup"),
    ]},
    {"id":"reporting","name":"REPORTING & DOCS","color":C["reporting"],"tools":[
        (731,"Pentest report template gen"),(732,"Executive summary builder"),
        (733,"Vulnerability report formatter"),(734,"CVSS narrative generator"),
        (735,"Risk matrix builder"),(736,"Finding remediation suggester"),
        (737,"Attack timeline creator"),(738,"MITRE ATT&CK mapper"),
        (739,"Kill chain mapper"),(740,"Diamond model mapper"),
        (741,"STRIDE threat model"),(742,"PASTA threat model helper"),
        (743,"DREAD scoring calculator"),(744,"OWASP Top 10 mapper"),
        (745,"OWASP API Top 10 mapper"),(746,"NIST CSF mapper"),
        (747,"ISO 27001 control mapper"),(748,"SOC 2 control checker"),
        (749,"GDPR article mapper"),(750,"HIPAA control mapper"),
        (751,"PCI-DSS requirement checker"),(752,"CIS Benchmark mapper"),
        (753,"NIS2 requirements mapper"),(754,"CVE submission helper"),
        (755,"Bug bounty report formatter"),(756,"HackerOne report template"),
        (757,"Bugcrowd submission helper"),(758,"Responsible disclosure template"),
        (759,"Red team engagement template"),(760,"IR plan gen"),
        (761,"Tabletop exercise builder"),(762,"CTF writeup template"),
        (763,"MITRE ATT&CK navigator helper"),(764,"D3FEND mapping tool"),
        (765,"Threat intel report formatter"),(766,"IOC sharing (STIX/TAXII) helper"),
        (767,"Sigma rule generator"),(768,"Yara rule skeleton gen"),
        (769,"Snort/Suricata rule builder"),(770,"Zeek script skeleton"),
    ]},
    {"id":"privesc","name":"PRIVESC & POST-EXPLOIT","color":C["privesc"],"tools":[
        (771,"Linux privilege escalation checklist"),(772,"Windows privesc checklist"),
        (773,"LinPEAS command builder"),(774,"WinPEAS command builder"),
        (775,"PEASS-ng helper"),(776,"BeRoot wrapper"),
        (777,"GTFOBins quick lookup"),(778,"LOLBAS lookup"),
        (779,"Sudo -l analyser"),(780,"SUID abuse one-liner gen"),
        (781,"Writable path exploit"),(782,"Crontab injection helper"),
        (783,"Weak service binary hijack"),(784,"Unquoted service path finder"),
        (785,"DLL hijacking path finder"),(786,"AlwaysInstallElevated check"),
        (787,"Stored credential finder"),(788,"GPP password extractor"),
        (789,"SAM hive extraction helper"),(790,"SYSTEM hive extraction helper"),
        (791,"LSA secrets dump helper"),(792,"Credential Manager lister"),
        (793,"Vault credential extractor"),(794,"DPAPI blob decryptor helper"),
        (795,"MasterKey extractor"),(796,"Pass-the-hash helper"),
        (797,"Pass-the-ticket helper"),(798,"Overpass-the-hash technique"),
        (799,"Token impersonation sequence"),(800,"Potato family exploit selector"),
        (801,"PrintSpoofer info"),(802,"RoguePotato info"),
        (803,"JuicyPotato alternative"),(804,"GodPotato info"),
        (805,"SeImpersonatePrivilege check"),(806,"SeAssignPrimaryToken check"),
        (807,"SeBackupPrivilege abuse"),(808,"SeRestorePrivilege abuse"),
        (809,"SeTakeOwnershipPrivilege"),(810,"SeLoadDriverPrivilege exploit"),
    ]},
    {"id":"ctf","name":"CTF & CHALLENGES","color":C["ctf"],"tools":[
        (811,"CTF category identifier"),(812,"Cipher identification tool"),
        (813,"Frequency analysis (text)"),(814,"Known-plaintext attack helper"),
        (815,"Rail fence cipher solver"),(816,"Columnar transposition solver"),
        (817,"Playfair cipher breaker"),(818,"Bifid cipher solver"),
        (819,"Four-square cipher helper"),(820,"Bacon cipher decoder"),
        (821,"Tap code decoder"),(822,"Braille decoder"),
        (823,"Semaphore decoder"),(824,"Book cipher helper"),
        (825,"Number station decoder"),(826,"RSA CTF toolkit (small e)"),
        (827,"RSA low public exponent attack"),(828,"Wiener's attack helper"),
        (829,"Hastad broadcast attack"),(830,"Common modulus attack"),
        (831,"Coppersmith attack helper"),(832,"LSB oracle attack"),
        (833,"Pwntools skeleton gen"),(834,"ROPgadget command builder"),
        (835,"GDB peda/pwndbg helper"),(836,"patchelf command builder"),
        (837,"checksec output analyser"),(838,"ret2libc chain builder"),
        (839,"ret2plt technique helper"),(840,"ASLR bypass one-liner"),
        (841,"Heap tcache poisoning"),(842,"FastBin dup technique"),
        (843,"Unsorted bin attack"),(844,"Large bin attack helper"),
        (845,"Format string exploit gen"),(846,"Shellcode generator (linux x64)"),
        (847,"Shellcode generator (win x64)"),(848,"Egghunter shellcode gen"),
        (849,"Stageless reverse shell gen (éducatif)"),(850,"Web CTF cheatsheet"),
    ]},
    {"id":"wireless","name":"WIRELESS & RF","color":C["wireless"],"tools":[
        (851,"WiFi WEP cracking helper"),(852,"WPA2 handshake capture guide"),
        (853,"PMKID attack helper"),(854,"WPS Pixie Dust attack"),
        (855,"Evil Twin AP setup guide"),(856,"Deauth flood command gen"),
        (857,"Beacon flood helper"),(858,"KARMA attack setup"),
        (859,"Rogue DHCP server"),(860,"Captive portal phishing"),
        (861,"Bluetooth reconnaissance"),(862,"BLE MITM setup guide"),
        (863,"Zigbee sniffing helper"),(864,"Z-Wave packet analyser"),
        (865,"433MHz RF replay attack"),(866,"SDR frequency scanner"),
        (867,"IMSI catcher detection"),(868,"GSM sniffing setup guide"),
        (869,"LoRa/LoRaWAN recon"),(870,"RF fingerprinting helper"),
        (871,"ADS-B aircraft tracker"),(872,"AIS ship tracker"),
        (873,"GPS spoofing concept"),(874,"DECT protocol analyser"),
        (875,"APRS amateur radio OSINT"),
    ]},
    {"id":"hardware","name":"HARDWARE & PHYSICAL","color":C["hardware"],"tools":[
        (876,"JTAG interface guide"),(877,"UART serial console finder"),
        (878,"SPI flash dump helper"),(879,"I2C bus enumeration"),
        (880,"CAN bus scanning guide"),(881,"PCIe DMA attack overview"),
        (882,"USB protocol analyser"),(883,"USB keystroke injection"),
        (884,"BadUSB payload library"),(885,"Rubber Ducky script gen"),
        (886,"Malduino payload builder"),(887,"DigiSpark payload gen"),
        (888,"HID Gadget payload helper"),(889,"LAN Turtle setup guide"),
        (890,"Shark Jack payload gen"),(891,"WiFi Pineapple modules"),
        (892,"RFID cloning guide"),(893,"Mifare card attack helper"),
        (894,"HID card emulator"),(895,"Lock picking technique guide"),
        (896,"Physical pentest checklist"),(897,"Camera blind spot finder"),
        (898,"Tailgating detection bypass"),(899,"Cold boot attack guide"),
        (900,"TPM bypass techniques"),(901,"BIOS/UEFI persistence"),
        (902,"iLO/IPMI exploitation"),(903,"BMC firmware analysis"),
        (904,"Supply chain attack vectors"),(905,"Hardware implant detection"),
        (906,"TEMPEST emanation guide"),(907,"Voltage glitching helper"),
        (908,"Clock glitching technique"),(909,"Fault injection guide"),
        (910,"Power analysis side-channel"),
    ]},
    {"id":"threat","name":"THREAT INTEL & HUNTING","color":C["threat"],"tools":[
        (911,"IOC extractor from reports"),(912,"STIX/TAXII feed parser"),
        (913,"MISP event builder"),(914,"OpenCTI query helper"),
        (915,"ThreatFox lookup"),(916,"MalwareBazaar search"),
        (917,"URLhaus lookup"),(918,"VirusTotal URL builder"),
        (919,"Any.run sandbox link gen"),(920,"Hybrid Analysis link gen"),
        (921,"CAPE sandbox helper"),(922,"Joe Sandbox query"),
        (923,"Tria.ge sandbox link"),(924,"Malware family identifier"),
        (925,"APT group profiler"),(926,"TTPs extractor (ATT&CK)"),
        (927,"Threat actor mapper"),(928,"Campaign tracker"),
        (929,"Infrastructure overlap finder"),(930,"Diamond model builder"),
        (931,"Threat hunt hypothesis gen"),(932,"SIEM hunt query builder"),
        (933,"EDR hunt query gen"),(934,"Velociraptor artifact helper"),
        (935,"GRR Rapid Response helper"),(936,"OSquery query builder"),
        (937,"Threat score calculator"),(938,"Risk heat map builder"),
        (939,"Vulnerability exposure calc"),(940,"Attack path simulator"),
    ]},
    {"id":"devsecops","name":"DEVSECOPS & SAST","color":C["devsecops"],"tools":[
        (941,"SAST tool selector"),(942,"SonarQube query helper"),
        (943,"Semgrep rule builder"),(944,"CodeQL query gen"),
        (945,"Snyk CLI wrapper"),(946,"Dependabot config gen"),
        (947,"OWASP Dependency Check"),(948,"Trivy container scanner"),
        (949,"Grype vulnerability scanner"),(950,"Syft SBOM generator"),
        (951,"Docker Bench for Security"),(952,"Kubernetes CIS benchmark"),
        (953,"Checkov IaC scanner"),(954,"Terrascan config"),
        (955,"tfsec Terraform scanner"),(956,"kube-bench config"),
        (957,"Falco rule builder"),(958,"OPA policy gen"),
        (959,"Conftest helper"),(960,"Gatekeeper policy builder"),
        (961,"Secret scanning (trufflehog)"),(962,"GitLeaks config gen"),
        (963,"DAST integration helper"),(964,"ZAP automation config"),
        (965,"Burp Suite extension list"),(966,"Pipeline security gate"),
        (967,"Software composition analysis"),(968,"License compliance checker"),
        (969,"Container image signing"),(970,"Sigstore cosign helper"),
        (971,"SLSA level checker"),(972,"SBOM comparison tool"),
        (973,"VEX document generator"),(974,"CycloneDX formatter"),
        (975,"SPDX formatter"),(976,"NVD API query builder"),
        (977,"OSV database lookup"),(978,"Package vulnerability check"),
        (979,"CVE binary checker"),(980,"Firmware vulnerability scan"),
        (981,"API security linter"),(982,"OpenAPI security checker"),
        (983,"GraphQL schema auditor"),(984,"Postman security test gen"),
        (985,"k6 security load test"),(986,"Artillery stress test gen"),
        (987,"CI/CD misconfiguration check"),(988,"Secrets rotation helper"),
        (989,"Vault dynamic secrets"),(990,"Cloud secrets manager"),
        (991,"HSM integration guide"),(992,"Key rotation policy gen"),
        (993,"Certificate lifecycle manager"),(994,"mTLS configuration gen"),
        (995,"Zero trust policy builder"),(996,"Network segmentation checker"),
        (997,"Micro-segmentation helper"),(998,"East-west traffic analyser"),
        (999,"Service mesh security audit"),(1000,"Istio policy generator"),
        (1001,"Linkerd config auditor"),(1002,"Consul ACL checker"),
        (1003,"Envoy proxy security"),(1004,"API gateway rate limit config"),
        (1005,"WAF rule generator"),(1006,"Bot protection config"),
        (1007,"DDoS mitigation config"),(1008,"CDN security hardening"),
        (1009,"Edge function security"),(1010,"Serverless security checklist"),
        (1011,"Function permission auditor"),(1012,"Event-driven security check"),
        (1013,"Message queue security"),(1014,"Kafka ACL auditor"),
        (1015,"RabbitMQ security config"),(1016,"Redis AUTH checker"),
        (1017,"MongoDB auth checker"),(1018,"Elasticsearch access audit"),
        (1019,"Cassandra hardening guide"),(1020,"PostgreSQL security audit"),
        (1021,"MySQL hardening checklist"),(1022,"MSSQL security config"),
        (1023,"Oracle DB hardening"),(1024,"Database encryption checker"),
    ]},
]

# ══════════════════════════════════════════════════════════════
#  MODULES FONCTIONNELS CROSS-PLATFORM
# ══════════════════════════════════════════════════════════════

# ── Module 1 : IP/Domaine RECON ───────────────────────────────
def mod_ip_recon():
    clear(); console.print()
    console.print(Panel(rainbow_text("// IP / DOMAINE RECON + GeoIP //"),
                        border_style="#00aaff", padding=(0,4)))
    console.print()
    target = Prompt.ask("  [cyan]Cible (IP ou domaine)[/cyan]").strip()
    if not target: return

    report = HTMLReport(target)
    html = '<table class="kv">'

    with Progress(SpinnerColumn(), TextColumn("[cyan]{task.description}"),
                  console=console, transient=True) as p:
        t = p.add_task("Résolution DNS...", total=None)

        # DNS resolution
        ip = target
        try:
            ip = socket.gethostbyname(target)
        except Exception:
            pass

        p.update(t, description="GeoIP lookup...")
        geo = http_get_json(f"http://ip-api.com/json/{ip}?fields=status,country,countryCode,regionName,city,isp,org,as,lat,lon,timezone,zip") or {}
        if geo.get("status") == "fail": geo = {}

        p.update(t, description="Reverse DNS...")
        try:
            rdns = socket.gethostbyaddr(ip)[0]
        except Exception:
            rdns = "N/A"

        p.update(t, description="Ping check...")
        ping_ok = ping_host(ip)

    rows = [
        ("Cible", target, "hi"), ("IP résolue", ip, "ok"),
        ("Reverse DNS", rdns, ""), ("Ping", "✔ OK" if ping_ok else "✘ Timeout",
                                     "ok" if ping_ok else "bad"),
    ]
    if geo:
        rows += [
            ("Pays", f"{geo.get('country','N/A')} ({geo.get('countryCode','')})", ""),
            ("Région", geo.get("regionName","N/A"), ""),
            ("Ville", f"{geo.get('city','N/A')} {geo.get('zip','')}".strip(), ""),
            ("ISP", geo.get("isp","N/A"), ""),
            ("Organisation", geo.get("org","N/A"), ""),
            ("Coordonnées", f"{geo.get('lat','?')}°, {geo.get('lon','?')}°", ""),
            ("Fuseau", geo.get("timezone","N/A"), ""),
        ]
    else:
        warn("GeoIP indisponible — vérifier la connexion")

    t2 = Table(show_header=False, box=box.SIMPLE, expand=False)
    t2.add_column(style="dim cyan", width=24)
    t2.add_column(style="white")
    for k, v, cls in rows:
        color = {"ok":"green","bad":"red","hi":"cyan","warn":"yellow"}.get(cls,"white")
        t2.add_row(k, f"[{color}]{escape(str(v))}[/{color}]")
        html += f"<tr><td class='k'>{k}</td><td class='v {cls}'>{escape(str(v))}</td></tr>"

    console.print(Panel(t2, border_style="#00aaff", title="[cyan]Résultats[/cyan]"))
    html += "</table>"
    report.add("🌐","IP / Domaine RECON","GeoIP · DNS · Ping · Reverse DNS", html)
    path = report.save()
    ok(f"Rapport: {path}")
    log(f"RECON target={target} ip={ip}")
    press_enter()

# ── Module 3 : DNS Enum ───────────────────────────────────────
def mod_dns():
    clear(); console.print()
    console.print(Panel(rainbow_text("// ENUMÉRATION DNS //"),
                        border_style="#00aaff", padding=(0,4)))
    console.print()
    domain = Prompt.ask("  [cyan]Domaine[/cyan]").strip()
    if not domain: return

    report = HTMLReport(domain)
    html = '<table class="kv">'
    rtypes = ["A","AAAA","MX","NS","TXT","SOA","CNAME","SRV","CAA"]

    with Progress(SpinnerColumn(), TextColumn("[cyan]{task.description}"),
                  BarColumn(bar_width=28), TextColumn("{task.percentage:.0f}%"),
                  console=console, transient=True) as p:
        task = p.add_task("DNS enum", total=len(rtypes))
        for rtype in rtypes:
            p.update(task, description=f"DNS {rtype}")
            val = dns_query(rtype, domain)
            if val and not ("NXDOMAIN" in val or "no type" in val.lower()):
                console.print(f"  [magenta][{rtype}][/magenta]")
                for line in val.splitlines()[:5]:
                    line = line.strip()
                    if line:
                        console.print(f"    [dim cyan]▸[/dim cyan]  [white]{escape(line)}[/white]")
                html += f"<tr><td class='k'>{rtype}</td><td class='v'>{escape(val[:200])}</td></tr>"
            p.advance(task)
            time.sleep(0.05)

    # AXFR
    if not IS_WINDOWS:
        out, _, _ = run_cmd(["dig", "+short", "NS", domain])
        ns = out.splitlines()[0].strip() if out.strip() else None
        if ns:
            axfr_out, _, _ = run_cmd(["dig", "AXFR", domain, f"@{ns}"], timeout=8)
            if axfr_out and "Transfer failed" not in axfr_out and "failed" not in axfr_out.lower():
                err("⚠ ZONE TRANSFER POSSIBLE !")
                html += "<tr><td class='k'>AXFR</td><td class='v bad'>⚠ Zone transfer possible</td></tr>"
            else:
                ok("Transfert de zone refusé")
                html += "<tr><td class='k'>AXFR</td><td class='v ok'>Refusé (sécurisé)</td></tr>"

    html += "</table>"
    report.add("🕸️","DNS Complet","A · AAAA · MX · NS · TXT · SOA · AXFR", html)
    path = report.save()
    ok(f"Rapport: {path}")
    press_enter()

# ── Module 4 : WHOIS ─────────────────────────────────────────
def mod_whois():
    clear(); console.print()
    console.print(Panel(rainbow_text("// WHOIS LOOKUP //"),
                        border_style="#00aaff", padding=(0,4)))
    console.print()
    target = Prompt.ask("  [cyan]Domaine ou IP[/cyan]").strip()
    if not target: return

    spin("WHOIS Query", 1.0)
    raw = whois_cmd(target)

    report = HTMLReport(target)
    html = f'<pre class="code">{escape(raw[:3000])}</pre>'

    console.print()
    console.print(Panel(
        Text(raw[:800], style="dim white"),
        border_style="#00aaff", title="[cyan]WHOIS[/cyan]"
    ))
    report.add("🗂️","WHOIS","Registrar · Dates · Contacts · NS", html)
    path = report.save()
    ok(f"Rapport: {path}")
    press_enter()

# ── Module 5 : Sous-domaines ──────────────────────────────────
def mod_subdomains():
    clear(); console.print()
    console.print(Panel(rainbow_text("// SOUS-DOMAINES //"),
                        border_style="#00aaff", padding=(0,4)))
    console.print()
    domain = Prompt.ask("  [cyan]Domaine racine[/cyan]").strip()
    if not domain: return

    report = HTMLReport(domain)
    found: List[str] = []
    html = '<div style="padding:12px">'

    info("Source 1: Certificate Transparency (crt.sh)")
    data = http_get_json(f"https://crt.sh/?q=%.{domain}&output=json", timeout=14)
    if data:
        crt_subs = list(set(
            e.get("name_value","").replace("*.","")
            for e in data
            if domain in e.get("name_value","")
        ))
        ok(f"{len(crt_subs)} sous-domaines via crt.sh")
        for s in crt_subs[:30]:
            console.print(f"  [dim magenta]▰[/dim magenta]  [white]{s}[/white]")
            html += f'<div style="padding:6px 12px;border-left:2px solid #7b2fff;margin:3px;font-size:12px">{escape(s)}</div>'
        found.extend(crt_subs)
    else:
        warn("crt.sh injoignable")

    info("Source 2: Brute-force wordlist")
    wl = ["www","mail","ftp","admin","api","dev","staging","test","vpn","remote",
          "portal","app","beta","secure","login","blog","shop","cdn","images",
          "static","media","docs","git","gitlab","jenkins","jira","support","ns1","ns2"]

    with Progress(SpinnerColumn(), TextColumn("[cyan]Brute-force"),
                  BarColumn(bar_width=28), TextColumn("{task.percentage:.0f}%"),
                  console=console, transient=True) as p:
        task = p.add_task("", total=len(wl))
        for sub in wl:
            fqdn = f"{sub}.{domain}"
            try:
                ip = socket.gethostbyname(fqdn)
                console.print(f"  [green]✔[/green]  {fqdn}  [dim cyan]{ip}[/dim cyan]")
                html += f'<div style="padding:6px 12px;border-left:2px solid #00ff9f;margin:3px;font-size:12px">{escape(fqdn)} — {ip}</div>'
                found.append(fqdn)
            except Exception:
                pass
            p.advance(task)
            time.sleep(0.02)

    html += "</div>"
    report.add("🔗","Sous-domaines","crt.sh · Brute-force · DNS", html)
    path = report.save()
    ok(f"Rapport: {path}")
    press_enter()

# ── Module 10 : SSL ───────────────────────────────────────────
def mod_ssl():
    clear(); console.print()
    console.print(Panel(rainbow_text("// ANALYSE SSL/TLS //"),
                        border_style="#ff00cc", padding=(0,4)))
    console.print()
    domain = Prompt.ask("  [cyan]Domaine (sans https://)[/cyan]").strip()
    if not domain: return

    spin("SSL Handshake", 1.2)

    # Cross-platform SSL via openssl ou Python ssl
    raw = ""
    out, err2, rc = run_cmd(
        ["openssl","s_client","-connect",f"{domain}:443","-servername",domain],
        timeout=10
    )
    raw = out + err2

    if not raw or rc == 127:
        # Fallback Python ssl
        try:
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.create_connection((domain, 443), timeout=8),
                                  server_hostname=domain) as s:
                cert = s.getpeercert()
                raw = str(cert)
        except Exception as ex:
            raw = str(ex)

    def extract(pat): 
        m = re.search(pat, raw, re.I)
        return m.group(1).strip() if m else "N/A"

    subject   = extract(r"subject=(.+)")
    issuer    = extract(r"issuer=(.+)")
    not_after = extract(r"Not After\s*:\s*(.+)")
    protocol  = extract(r"Protocol\s*:\s*(.+)")
    cipher    = extract(r"Cipher\s*:\s*(.+)")

    days_left = None
    try:
        exp = datetime.strptime(not_after.strip(), "%b %d %H:%M:%S %Y %Z")
        days_left = (exp - datetime.utcnow()).days
    except Exception:
        pass

    report = HTMLReport(domain)
    html = '<table class="kv">'
    t2 = Table(show_header=False, box=box.SIMPLE, expand=False)
    t2.add_column(style="dim cyan", width=20)
    t2.add_column(style="white")

    for k, v in [("Sujet",subject),("Émetteur",issuer),("Expire",not_after),
                  ("Protocole",protocol),("Cipher",cipher)]:
        t2.add_row(k, escape(str(v)))
        html += f"<tr><td class='k'>{k}</td><td class='v'>{escape(str(v))}</td></tr>"

    if days_left is not None:
        style = "ok" if days_left > 30 else "warn" if days_left > 0 else "bad"
        color = {"ok":"green","warn":"yellow","bad":"red"}[style]
        t2.add_row("Expiration", f"[{color}]{days_left} jours[/{color}]")
        html += f"<tr><td class='k'>Expiration</td><td class='v {style}'>{days_left} jours</td></tr>"

    html += "</table>"
    console.print(Panel(t2, border_style="#ff00cc", title="[magenta]SSL/TLS[/magenta]"))
    if days_left is not None:
        (err if days_left < 0 else (warn if days_left < 30 else ok))(
            f"Certificat: {days_left} jours restants")

    report.add("🔒","SSL/TLS","Certificat · Expiration · Cipher", html)
    path = report.save()
    ok(f"Rapport: {path}")
    press_enter()

# ── Module 67 : Interfaces réseau ─────────────────────────────
def mod_interfaces():
    clear(); console.print()
    console.print(Panel(rainbow_text("// INTERFACES RÉSEAU //"),
                        border_style="#00ff9f", padding=(0,4)))
    console.print()
    out = interfaces_cmd()
    if out:
        console.print(Text(out[:2000], style="dim white"))
    else:
        warn("Commande non disponible sur ce système")
    press_enter()

# ── Module 68 : Connexions actives ────────────────────────────
def mod_connections():
    clear(); console.print()
    console.print(Panel(rainbow_text("// CONNEXIONS ACTIVES //"),
                        border_style="#00ff9f", padding=(0,4)))
    console.print()
    out = netstat_cmd()
    if out:
        console.print(Text(out[:2000], style="dim white"))
    else:
        warn("Commande non disponible sur ce système")
    press_enter()

# ── Module 64 : Traceroute ────────────────────────────────────
def mod_traceroute():
    clear(); console.print()
    console.print(Panel(rainbow_text("// TRACEROUTE //"),
                        border_style="#00ff9f", padding=(0,4)))
    console.print()
    target = Prompt.ask("  [cyan]Cible[/cyan]").strip()
    if not target: return

    info(f"Traceroute vers {target} (peut prendre 30 sec)...")
    console.print()
    out = traceroute_cmd(target)
    console.print(Text(out[:3000] or "Traceroute non disponible", style="dim white"))
    press_enter()

# ── Module 61 : Port Scan ─────────────────────────────────────
def mod_portscan():
    clear(); console.print()
    console.print(Panel(rainbow_text("// PORT SCAN TCP //"),
                        border_style="#00ff9f", padding=(0,4)))
    console.print()
    target = Prompt.ask("  [cyan]Cible (IP ou domaine)[/cyan]").strip()
    if not target: return
    ports_str = Prompt.ask("  [cyan]Ports (ex: 22,80,443 ou 1-1024)[/cyan]",
                            default="21,22,23,25,53,80,110,143,443,445,3306,3389,5432,6379,8080,8443,27017").strip()

    # Parser les ports
    ports: List[int] = []
    for part in ports_str.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            try: ports.extend(range(int(a), min(int(b)+1, 65536)))
            except: pass
        else:
            try: ports.append(int(part))
            except: pass

    if not ports:
        err("Aucun port valide")
        return

    # Résoudre l'IP
    try:
        ip = socket.gethostbyname(target)
    except Exception:
        ip = target

    open_ports = []
    report = HTMLReport(target)
    html = '<table class="kv"><tr style="background:rgba(0,0,0,.3)"><td class="k">PORT</td><td class="k">SERVICE</td><td class="k">ÉTAT</td><td class="k">BANNER</td></tr>'

    common_services = {
        21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",80:"HTTP",
        110:"POP3",143:"IMAP",443:"HTTPS",445:"SMB",3306:"MySQL",
        3389:"RDP",5432:"PostgreSQL",6379:"Redis",8080:"HTTP-Alt",
        8443:"HTTPS-Alt",27017:"MongoDB",6443:"K8s API",9200:"Elasticsearch",
    }

    with Progress(SpinnerColumn(), TextColumn("[cyan]{task.description}"),
                  BarColumn(bar_width=28), TextColumn("{task.percentage:.0f}%"),
                  console=console, transient=True) as p:
        task = p.add_task("Scan", total=len(ports))
        for port in ports:
            p.update(task, description=f"Port {port}")
            banner = ""
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1.0)
                if s.connect_ex((ip, port)) == 0:
                    try:
                        s.send(b"\r\n")
                        banner = s.recv(128).decode("utf-8","replace").strip()[:50]
                    except Exception:
                        pass
                    svc = common_services.get(port, "")
                    open_ports.append((port, svc, banner))
                    html += f"<tr><td class='k'>{port}</td><td class='v hi'>{svc}</td><td class='v ok'>OUVERT</td><td class='v'>{escape(banner)}</td></tr>"
                s.close()
            except Exception:
                pass
            p.advance(task)

    html += "</table>"

    if open_ports:
        t2 = Table("PORT","SERVICE","BANNER",
                   box=box.SIMPLE_HEAVY, expand=True, header_style="bold #00ff9f")
        t2.columns[0].style = "bold #ffd700"
        t2.columns[0].width = 8
        for port, svc, banner in open_ports:
            t2.add_row(str(port), svc or "—", banner)
        console.print(Panel(t2, border_style="#00ff9f",
                            title=f"[green]{len(open_ports)} port(s) ouvert(s)[/green]"))
    else:
        warn("Aucun port ouvert détecté")

    report.add("🔍","Port Scan TCP","Ports ouverts · Services · Banners", html)
    path = report.save()
    ok(f"Rapport: {path}")
    press_enter()

# ── Module 231 : Hash Generator ───────────────────────────────
def mod_hash():
    clear(); console.print()
    console.print(Panel(rainbow_text("// HASH GENERATOR //"),
                        border_style="#ff00cc", padding=(0,4)))
    console.print()
    text = Prompt.ask("  [cyan]Texte à hasher[/cyan]").strip()
    if not text: return

    report = HTMLReport("hash_generator")
    html = '<table class="kv">'
    t2 = Table(show_header=True, box=box.SIMPLE, expand=True, header_style="bold #ff00cc")
    t2.add_column("Algorithme", style="dim #ff00cc", width=14)
    t2.add_column("Hash", style="white")

    algos = ["md5","sha1","sha224","sha256","sha384","sha512","blake2b","blake2s"]
    for algo in algos:
        try:
            h = hashlib.new(algo, text.encode()).hexdigest()
            t2.add_row(algo.upper(), h)
            html += f"<tr><td class='k'>{algo.upper()}</td><td class='v' style='font-size:11px'>{h}</td></tr>"
        except Exception:
            pass

    html += "</table>"
    console.print(Panel(t2, border_style="#ff00cc", title="[magenta]Hashes[/magenta]"))
    report.add("#","Hash Generator","MD5 · SHA · BLAKE2", html)
    path = report.save()
    ok(f"Rapport: {path}")
    press_enter()

# ── Module 235 : Base64 ───────────────────────────────────────
def mod_base64():
    clear(); console.print()
    console.print(Panel(rainbow_text("// BASE64 ENCODE / DECODE //"),
                        border_style="#ff00cc", padding=(0,4)))
    console.print()
    mode = Prompt.ask("  [cyan]Mode[/cyan]", choices=["encode","decode"], default="encode")
    text = Prompt.ask("  [cyan]Texte[/cyan]").strip()
    if not text: return
    try:
        if mode == "encode":
            result = base64.b64encode(text.encode()).decode()
        else:
            result = base64.b64decode(text).decode("utf-8","replace")
        console.print()
        console.print(Panel(Text(result, style="bold green"),
                            border_style="#ff00cc", title=f"[magenta]Résultat ({mode})[/magenta]"))
    except Exception as e:
        err(f"Erreur: {e}")
    press_enter()

# ── Module 291 : Analyseur mot de passe ──────────────────────
def mod_password_strength():
    clear(); console.print()
    console.print(Panel(rainbow_text("// ANALYSEUR DE MOT DE PASSE //"),
                        border_style="#7b2fff", padding=(0,4)))
    console.print()

    import getpass
    pwd = getpass.getpass("  Mot de passe (masqué): ")
    if not pwd: return

    length = len(pwd)
    score = 0
    issues = []
    strengths = []

    if length >= 8: score += 10; strengths.append("Longueur ≥ 8")
    else: issues.append("Trop court (< 8 caractères)")
    if length >= 12: score += 10; strengths.append("Longueur ≥ 12")
    if length >= 16: score += 15; strengths.append("Longueur ≥ 16")
    if length >= 20: score += 10; strengths.append("Longueur ≥ 20")

    if re.search(r"[a-z]", pwd): score += 10; strengths.append("Minuscules")
    else: issues.append("Pas de minuscules")
    if re.search(r"[A-Z]", pwd): score += 10; strengths.append("Majuscules")
    else: issues.append("Pas de majuscules")
    if re.search(r"\d", pwd): score += 10; strengths.append("Chiffres")
    else: issues.append("Pas de chiffres")
    if re.search(r"[^a-zA-Z0-9]", pwd): score += 15; strengths.append("Caractères spéciaux")
    else: issues.append("Pas de caractères spéciaux")

    common = ["password","123456","admin","qwerty","azerty","letmein","welcome","test"]
    if any(c in pwd.lower() for c in common):
        score -= 30; issues.append("Contient un mot commun !")

    # Entropie
    charset = sum([26 if re.search(p, pwd) else 0 for p in [r"[a-z]",r"[A-Z]"]])
    charset += 10 if re.search(r"\d", pwd) else 0
    charset += 32 if re.search(r"[^a-zA-Z0-9]", pwd) else 0
    charset = max(charset, 1)
    entropy = round(length * math.log2(charset), 1)
    if entropy > 60: score += 20; strengths.append(f"Entropie élevée (~{entropy} bits)")

    score = max(0, min(100, score))
    grade_map = [(80,"EXCELLENT","green"),(60,"BON","yellow"),(40,"MOYEN","orange3"),(0,"FAIBLE","red")]
    grade, color = next((g,c) for threshold,g,c in grade_map if score >= threshold), ""
    grade_str, grade_color = grade[0], grade[1]

    console.print()
    kv_table = Table(show_header=False, box=box.SIMPLE, expand=False)
    kv_table.add_column(style="dim cyan", width=24)
    kv_table.add_column(style="white")
    kv_table.add_row("Score", f"[bold {grade_color}]{score}/100 — {grade_str}[/bold {grade_color}]")
    kv_table.add_row("Longueur", str(length))
    kv_table.add_row("Entropie", f"~{entropy} bits")
    kv_table.add_row("Forces", ", ".join(strengths) or "Aucune")
    kv_table.add_row("Problèmes", ", ".join(issues) or "Aucun")
    console.print(Panel(kv_table, border_style="#7b2fff"))

    # Hashes
    md5h = hashlib.md5(pwd.encode()).hexdigest()
    sha256h = hashlib.sha256(pwd.encode()).hexdigest()
    kv_table.add_row("MD5", md5h)
    kv_table.add_row("SHA256", sha256h)
    press_enter()

# ── Module 296 : Wordlist Generator ──────────────────────────
def mod_wordlist():
    clear(); console.print()
    console.print(Panel(rainbow_text("// GÉNÉRATEUR DE WORDLIST //"),
                        border_style="#7b2fff", padding=(0,4)))
    console.print()
    name    = Prompt.ask("  [cyan]Nom / pseudo[/cyan]").strip()
    year    = Prompt.ask("  [cyan]Année naissance[/cyan]", default="1990").strip()
    keyword = Prompt.ask("  [cyan]Mot clé (entreprise/animal)[/cyan]", default="").strip()
    outfile = Prompt.ask("  [cyan]Fichier de sortie[/cyan]", default="wordlist.txt").strip()

    words: set = set()
    for n in [name.lower(), name.capitalize(), name.upper()]:
        for kw in ([keyword.lower(), keyword.capitalize()] if keyword else [""]):
            for sfx in ["","!","@","#","123","1234","12345","2024","2025","01","007"]:
                words.add(n + sfx)
                words.add(n + year + sfx)
                if kw: words.add(n + kw + sfx); words.add(kw + n + sfx)
        # Leet
        leet = n.translate(str.maketrans("aeiots","@3!0+$"))
        words.add(leet); words.add(leet + year)

    out_path = REPORT_DIR / outfile
    out_path.write_text("\n".join(sorted(words)), encoding="utf-8")
    ok(f"Wordlist générée: {out_path}")
    kv_table = Table(show_header=False, box=box.SIMPLE, expand=False)
    kv_table.add_column(style="dim cyan", width=20)
    kv_table.add_column(style="white")
    kv_table.add_row("Mots générés", str(len(words)))
    kv_table.add_row("Fichier", str(out_path))
    console.print(Panel(kv_table, border_style="#7b2fff"))
    console.print()
    for w in sorted(words)[:15]:
        console.print(f"  [dim #7b2fff]▸[/dim #7b2fff]  {w}")
    press_enter()

# ── Module 293 : Hash Cracker ─────────────────────────────────
def mod_crack_hash():
    clear(); console.print()
    console.print(Panel(rainbow_text("// CRACK HASH (WORDLIST) //"),
                        border_style="#7b2fff", padding=(0,4)))
    warn("Usage éducatif uniquement — vos propres hashes")
    console.print()
    hash_val = Prompt.ask("  [cyan]Hash à cracker[/cyan]").strip().lower()
    if not hash_val: return

    length = len(hash_val)
    algo_map = {32:"md5",40:"sha1",64:"sha256",128:"sha512"}
    algo = algo_map.get(length, "md5")
    info(f"Algorithme détecté: {algo} (longueur {length})")

    builtin = ["password","123456","admin","root","test","qwerty","azerty","letmein",
               "passw0rd","P@ssw0rd","welcome","login","guest","default","changeme",
               "toor","1234","12345","123456789","111111","abc123","iloveyou",
               "sunshine","monkey","dragon","master","batman","superman","trustno1"]

    ext_wl = Path("/usr/share/wordlists/rockyou.txt")
    use_ext = False
    if not IS_WINDOWS and ext_wl.exists():
        r = Prompt.ask("  [cyan]rockyou.txt détecté. Utiliser? (y/N)[/cyan]", default="n")
        use_ext = r.lower() == "y"

    wordlist_iter = (w for w in builtin)
    found = None

    with Progress(SpinnerColumn(), TextColumn("[cyan]Attaque dictionnaire"),
                  console=console, transient=True) as p:
        p.add_task("", total=None)
        for word in builtin:
            try:
                computed = hashlib.new(algo, word.encode()).hexdigest()
                if computed == hash_val:
                    found = word
                    break
            except Exception:
                pass

    if not found and use_ext:
        with Progress(SpinnerColumn(), TextColumn("[cyan]rockyou.txt"),
                      BarColumn(bar_width=28), console=console, transient=True) as p:
            p.add_task("", total=None)
            try:
                with open(ext_wl, "r", encoding="utf-8", errors="replace") as f:
                    for word in f:
                        word = word.strip()
                        try:
                            if hashlib.new(algo, word.encode()).hexdigest() == hash_val:
                                found = word; break
                        except Exception:
                            pass
            except Exception as e:
                err(str(e))

    console.print()
    if found:
        find(f"MOT DE PASSE TROUVÉ: [bold white]{found}[/bold white]")
    else:
        ok("Hash non cracké avec les dictionnaires disponibles")
    press_enter()

# ── Module 671 : IP/CIDR ──────────────────────────────────────
def mod_cidr():
    clear(); console.print()
    console.print(Panel(rainbow_text("// CONVERTISSEUR IP / CIDR //"),
                        border_style="#aaaaaa", padding=(0,4)))
    console.print()
    cidr = Prompt.ask("  [cyan]CIDR (ex: 192.168.1.0/24)[/cyan]").strip()
    if not cidr: return
    try:
        net = ipaddress.ip_network(cidr, strict=False)
        t2 = Table(show_header=False, box=box.SIMPLE, expand=False)
        t2.add_column(style="dim cyan", width=22)
        t2.add_column(style="white")
        rows = [
            ("Réseau", str(net.network_address)),
            ("Broadcast", str(net.broadcast_address)),
            ("Masque", str(net.netmask)),
            ("Masque wildcard", str(net.hostmask)),
            ("Hôtes disponibles", f"{net.num_addresses - 2:,}"),
            ("Plage", f"{net[0]} — {net[-1]}"),
            ("Version IP", f"IPv{net.version}"),
            ("Supernet /", str(net.supernet().with_prefixlen)),
        ]
        for k, v in rows:
            t2.add_row(k, v)
        console.print(Panel(t2, border_style="#aaaaaa", title="[white]CIDR Info[/white]"))
    except ValueError as e:
        err(str(e))
    press_enter()

# ── Module 688 : Vérif dépendances ───────────────────────────
def mod_check_deps():
    clear(); console.print()
    console.print(Panel(rainbow_text("// VÉRIFICATION DES DÉPENDANCES //"),
                        border_style="#aaaaaa", padding=(0,4)))
    console.print()

    info(f"Système: {OS_NAME} {platform.release()}")
    info(f"Python: {sys.version.split()[0]}")
    console.print()

    deps = [
        ("rich",        "TUI",         HAS_REQUESTS or True),
        ("requests",    "HTTP",        HAS_REQUESTS),
        ("Pillow/PIL",  "Stéganographie", False),
    ]

    # Tester les commandes système
    cmds_linux = ["nmap","dig","whois","curl","openssl","strings","file","xxd","traceroute","netstat","ss"]
    cmds_win   = ["nmap","openssl","tracert","ipconfig","netstat","nslookup","curl"]
    cmds = cmds_win if IS_WINDOWS else cmds_linux

    t2 = Table("Dépendance","Type","État",
               box=box.SIMPLE_HEAVY, expand=True, header_style="bold #aaaaaa")
    t2.columns[0].style = "white"
    t2.columns[1].style = "dim"
    t2.columns[2].width = 14

    for cmd in cmds:
        _, _, rc = run_cmd(["where" if IS_WINDOWS else "which", cmd])
        present = rc == 0
        t2.add_row(cmd, "system cmd",
                   "[green]Installé[/green]" if present else "[red]Manquant[/red]")

    for pkg, ptype, _ in [
        ("rich", "Python pkg", True),
        ("requests", "Python pkg", HAS_REQUESTS),
        ("PIL", "Python pkg (stego)", False),
    ]:
        try:
            if pkg == "PIL":
                __import__("PIL")
            else:
                __import__(pkg)
            t2.add_row(pkg, ptype, "[green]Installe[/green]")
        except ImportError:
            t2.add_row(pkg, ptype, "[red]Manquant[/red]")

    console.print(Panel(t2, border_style="#aaaaaa"))

    console.print()
    console.print(Rule(style="#aaaaaa"))
    console.print()
    console.print("  [bold white]Commandes d'installation:[/bold white]\n")

    if IS_WINDOWS:
        lines = [
            ("Python (winget):", "winget install Python.Python.3.12"),
            ("Python packages:", "pip install rich requests pillow"),
            ("nmap:",            "winget install Insecure.Nmap"),
            ("OpenSSL:",         "winget install ShiningLight.OpenSSL"),
            ("Git:",             "winget install Git.Git"),
        ]
    else:
        pkg_mgr = "apt" if Path("/usr/bin/apt").exists() else ("dnf" if Path("/usr/bin/dnf").exists() else "brew")
        if pkg_mgr == "apt":
            sys_install = "sudo apt update && sudo apt install -y nmap dnsutils whois curl openssl netcat-openbsd traceroute binutils file xxd"
        elif pkg_mgr == "dnf":
            sys_install = "sudo dnf install -y nmap bind-utils whois curl openssl netcat traceroute binutils file"
        else:
            sys_install = "brew install nmap bind whois curl openssl netcat"
        lines = [
            ("Python packages:", "pip3 install rich requests pillow"),
            ("Outils système:", sys_install),
        ]

    for label, cmd in lines:
        console.print(f"  [bold cyan]{label}[/bold cyan]")
        console.print(f"    [dim green]{escape(cmd)}[/dim green]\n")

    press_enter()

# ── Module 683 : Rapport Global ───────────────────────────────
def mod_full_report():
    clear(); console.print()
    console.print(Panel(rainbow_text("// RAPPORT GLOBAL (TOUT EN UN) //"),
                        border_style="#00ff41", padding=(0,4)))
    console.print()
    target = Prompt.ask("  [cyan]Cible principale (IP ou domaine)[/cyan]").strip()
    if not target: return

    report = HTMLReport(f"full_{target}")

    with Progress(SpinnerColumn(), TextColumn("[cyan]{task.description}"),
                  BarColumn(bar_width=28), TextColumn("{task.percentage:.0f}%"),
                  console=console) as p:
        task = p.add_task("Rapport complet", total=5)

        # 1. GeoIP
        p.update(task, description="GeoIP & DNS"); time.sleep(0.2)
        ip = target
        try: ip = socket.gethostbyname(target)
        except Exception: pass
        geo = http_get_json(f"http://ip-api.com/json/{ip}", timeout=5) or {}
        html = '<table class="kv">'
        html += f"<tr><td class='k'>IP</td><td class='v hi'>{ip}</td></tr>"
        for k in ["country","regionName","city","isp","org","timezone"]:
            if geo.get(k): html += f"<tr><td class='k'>{k}</td><td class='v'>{escape(str(geo[k]))}</td></tr>"
        html += "</table>"
        report.add("🌐","GeoIP & DNS","IP · Localisation · ISP", html)
        p.advance(task)

        # 2. WHOIS
        p.update(task, description="WHOIS"); time.sleep(0.2)
        raw_w = whois_cmd(target)[:1000]
        report.add("🗂️","WHOIS","Registrar · Dates", f'<pre class="code">{escape(raw_w)}</pre>')
        p.advance(task)

        # 3. DNS
        p.update(task, description="DNS Records"); time.sleep(0.2)
        dns_html = '<table class="kv">'
        for rtype in ["A","AAAA","MX","NS","TXT","SOA"]:
            val = dns_query(rtype, target)
            if val and len(val) > 2:
                dns_html += f"<tr><td class='k'>{rtype}</td><td class='v'>{escape(val[:150])}</td></tr>"
        dns_html += "</table>"
        report.add("🕸️","DNS Records","A · MX · NS · TXT", dns_html)
        p.advance(task)

        # 4. Sous-domaines
        p.update(task, description="crt.sh Subdomains"); time.sleep(0.2)
        data = http_get_json(f"https://crt.sh/?q=%.{target}&output=json", timeout=10) or []
        subs = list(set(e.get("name_value","").replace("*.","") for e in data if target in e.get("name_value","")))[:20]
        sub_html = '<div style="padding:12px">' + "".join(
            f'<div style="padding:5px 10px;border-left:2px solid #00aaff;margin:3px;font-size:12px">{escape(s)}</div>'
            for s in subs
        ) + "</div>"
        report.add("🔗","Sous-domaines",f"{len(subs)} trouvés via crt.sh", sub_html)
        p.advance(task)

        # 5. SSL
        p.update(task, description="SSL/TLS"); time.sleep(0.2)
        out, err2, _ = run_cmd(["openssl","s_client","-connect",f"{target}:443","-servername",target], timeout=8)
        raw_ssl = (out + err2)[:500]
        report.add("🔒","SSL/TLS","Certificat · Expiration", f'<pre class="code">{escape(raw_ssl)}</pre>')
        p.advance(task)

    path = report.save()
    console.print()
    ok(f"Rapport complet généré: {path}")
    find(f"Ouvrir dans le navigateur: file://{path.resolve()}")
    press_enter()

# ── Module 326 : Stéganographie — analyse image ───────────────
def mod_steg_analyse():
    clear(); console.print()
    console.print(Panel(rainbow_text("// STEGANOGRAPHIE — ANALYSE IMAGE //"),
                        border_style="#00d4ff", padding=(0,4)))
    console.print()
    path_str = Prompt.ask("  [cyan]Chemin vers l'image[/cyan]").strip().strip('"')
    path = Path(path_str)
    if not path.is_file():
        err(f"Fichier introuvable: {path}"); press_enter(); return

    report = HTMLReport(f"steg_{path.name}")
    html = '<table class="kv">'

    # Infos de base
    size = path.stat().st_size
    out, _, _ = run_cmd(["file", str(path)])
    ftype = out.strip() or path.suffix

    kv_t = Table(show_header=False, box=box.SIMPLE, expand=False)
    kv_t.add_column(style="dim cyan", width=20)
    kv_t.add_column(style="white")
    kv_t.add_row("Fichier", str(path))
    kv_t.add_row("Type", ftype)
    html += f"<tr><td class='k'>Fichier</td><td class='v hi'>{escape(str(path))}</td></tr>"
    html += f"<tr><td class='k'>Taille</td><td class='v'>{size:,} octets</td></tr>"

    # Hashes
    for algo in ("md5","sha1","sha256"):
        h = hashlib.new(algo)
        with open(path,"rb") as f:
            for chunk in iter(lambda: f.read(8192), b""): h.update(chunk)
        digest = h.hexdigest()
        kv_t.add_row(algo.upper(), digest)
        html += f"<tr><td class='k'>{algo.upper()}</td><td class='v' style='font-size:11px'>{digest}</td></tr>"

    console.print(Panel(kv_t, border_style="#00d4ff", title="[cyan]Info fichier[/cyan]"))

    # Strings suspects
    console.print()
    info("Recherche de chaînes cachées...")
    suspicious = []
    try:
        with open(path,"rb") as f:
            content = f.read().decode("utf-8","replace")
        for pat, label in [
            (r"https?://\S+","URL"),
            (r"flag\{[^}]+\}","Flag CTF"),
            (r"(?i)(password|passwd|secret|token)[=:]\S+","Credential"),
            (r"-----BEGIN [A-Z ]+-----","Clé PEM"),
            (r"[A-Za-z0-9+/]{24,}={0,2}","Base64 potentiel"),
        ]:
            for match in re.findall(pat, content):
                suspicious.append((label, str(match)[:80]))

    except Exception:
        pass

    # Fallback: commande strings
    if not suspicious:
        out2, _, _ = run_cmd(["strings","-n","6",str(path)])
        for line in out2.splitlines():
            for pat, label in [(r"https?://","URL"),(r"flag\{","Flag CTF"),(r"password","Credential")]:
                if re.search(pat, line, re.I):
                    suspicious.append((label, line[:80]))
                    break

    if suspicious:
        warn(f"{len(suspicious)} chaîne(s) suspecte(s):")
        for label, s in suspicious[:10]:
            console.print(f"  [yellow]⚑[/yellow]  [yellow]{label}[/yellow]: {escape(s)}")
        susp_html = '<pre class="code">' + "\n".join(f"[{l}] {escape(v)}" for l,v in suspicious) + '</pre>'
        html += f"</table>{susp_html}<table class='kv'>"
    else:
        ok("Aucune chaîne suspecte évidente")

    # Entropie LSB
    byte_counts = [0] * 256
    try:
        with open(path,"rb") as f:
            data = f.read()
        for b in data: byte_counts[b] += 1
        total = len(data)
        if total > 0:
            entropy = -sum((c/total)*math.log2(c/total) for c in byte_counts if c > 0)
            kv_t.add_row("Entropie Shannon", f"{entropy:.4f} bits/octet")
            html += f"<tr><td class='k'>Entropie</td><td class='v {'ok' if entropy < 7.5 else 'warn'}'>{entropy:.4f}</td></tr>"
            if entropy > 7.5:
                warn(f"Entropie élevée ({entropy:.2f}) — données possiblement cachées")
            else:
                ok(f"Entropie normale ({entropy:.2f})")
    except Exception:
        pass

    html += "</table>"
    console.print()
    info("Commandes suggérées: steghide extract -sf <image>  |  binwalk -e <image>  |  zsteg <image>")
    html += '<pre class="code">steghide extract -sf IMAGE\nzsteg IMAGE\nbinwalk -e IMAGE</pre>'

    report.add("🖼️","Stéganographie — Analyse","EXIF · Hashes · Strings · Entropie LSB", html)
    path_r = report.save()
    ok(f"Rapport: {path_r}")
    press_enter()

# ── Module 328 : LSB Encode ───────────────────────────────────
def mod_steg_encode():
    clear(); console.print()
    console.print(Panel(rainbow_text("// STEGANOGRAPHIE — LSB ENCODE //"),
                        border_style="#00d4ff", padding=(0,4)))
    console.print()
    try:
        from PIL import Image
    except ImportError:
        err("Pillow requis: pip install pillow"); press_enter(); return

    src_str = Prompt.ask("  [cyan]Image source (PNG/BMP)[/cyan]").strip().strip('"')
    src = Path(src_str)
    if not src.is_file(): err(f"Introuvable: {src}"); press_enter(); return

    message = Prompt.ask("  [cyan]Message à cacher[/cyan]").strip()
    if not message: return

    out_str = Prompt.ask("  [cyan]Fichier sortie[/cyan]",
                          default=str(REPORT_DIR / f"steg_{src.stem}_encoded.png")).strip().strip('"')

    try:
        img = Image.open(src).convert("RGB")
        pixels = list(img.getdata())
        w, h = img.size

        msg_bin = "".join(format(ord(c),"08b") for c in message) + "1111111111111110"
        if len(msg_bin) > len(pixels) * 3:
            err(f"Message trop long ({len(msg_bin)} bits requis, {len(pixels)*3} disponibles)")
            press_enter(); return

        idx = 0
        new_pixels = []
        for pixel in pixels:
            np2 = list(pixel)
            for ch in range(3):
                if idx < len(msg_bin):
                    np2[ch] = (np2[ch] & ~1) | int(msg_bin[idx])
                    idx += 1
            new_pixels.append(tuple(np2))

        out_img = Image.new("RGB", (w, h))
        out_img.putdata(new_pixels)
        out_img.save(out_str, "PNG")
        ok(f"Message encodé dans: {out_str}")
        info(f"{idx} bits utilisés sur {len(pixels)*3} disponibles")
    except Exception as e:
        err(str(e))
    press_enter()

# ── Module 329 : LSB Decode ───────────────────────────────────
def mod_steg_decode():
    clear(); console.print()
    console.print(Panel(rainbow_text("// STEGANOGRAPHIE — LSB DECODE //"),
                        border_style="#00d4ff", padding=(0,4)))
    console.print()
    try:
        from PIL import Image
    except ImportError:
        err("Pillow requis: pip install pillow"); press_enter(); return

    src_str = Prompt.ask("  [cyan]Image à décoder[/cyan]").strip().strip('"')
    src = Path(src_str)
    if not src.is_file(): err(f"Introuvable: {src}"); press_enter(); return

    spin("Décodage LSB", 0.8)
    try:
        img = Image.open(src).convert("RGB")
        pixels = list(img.getdata())
        bits = [str(pixel[ch] & 1) for pixel in pixels for ch in range(3)]

        message = ""
        for i in range(0, len(bits)-7, 8):
            byte = "".join(bits[i:i+8])
            if byte == "11111111" and "".join(bits[i+8:i+16]) == "11111110":
                break
            char_val = int(byte, 2)
            if 32 <= char_val <= 126 or char_val in (9, 10, 13):
                message += chr(char_val)
            elif char_val == 0 and message:
                break

        if message.strip():
            ok(f"Message décodé ({len(message)} caractères):")
            console.print()
            console.print(Panel(Text(message[:500], style="white"),
                                border_style="green", title="[green]Message caché[/green]"))
        else:
            warn("Aucun message LSB détecté")
    except Exception as e:
        err(str(e))
    press_enter()

# ── Module 9 : HTTP Headers ────────────────────────────────────
def mod_http_headers():
    clear(); console.print()
    console.print(Panel(rainbow_text("// HTTP HEADERS + AUDIT //"),
                        border_style="#ffd700", padding=(0,4)))
    console.print()
    url = Prompt.ask("  [cyan]URL (avec https://)[/cyan]").strip()
    if not url: return

    spin("HTTP Request", 0.8)

    headers = {}
    if HAS_REQUESTS:
        import requests as _req
        import urllib3
        urllib3.disable_warnings()
        try:
            r = _req.head(url, timeout=8, allow_redirects=True, verify=False,
                           headers={"User-Agent":f"Pantheon/{VERSION}"})
            headers = dict(r.headers)
        except Exception as e:
            err(str(e)); press_enter(); return
    else:
        # Fallback curl
        out, _, rc = run_cmd(["curl","-sI","--max-time","8","-L",url])
        if rc == 127:
            err("requests et curl indisponibles"); press_enter(); return
        for line in out.splitlines():
            if ":" in line and not line.startswith("HTTP"):
                k, _, v = line.partition(":")
                headers[k.strip()] = v.strip()

    SEC_HDRS = ["Strict-Transport-Security","Content-Security-Policy",
                "X-Frame-Options","X-Content-Type-Options","X-XSS-Protection",
                "Referrer-Policy","Permissions-Policy","Cross-Origin-Opener-Policy"]

    t2 = Table("Header","Valeur", box=box.SIMPLE, expand=True,
               header_style="bold #ffd700", show_header=True)
    t2.columns[0].style = "dim #ffd700"; t2.columns[0].width = 34
    t2.columns[1].style = "white"

    report = HTMLReport(url[:60])
    html = '<table class="kv">'
    for k, v in list(headers.items())[:25]:
        is_sec = any(sh.lower() == k.lower() for sh in SEC_HDRS)
        style = "green" if is_sec else "dim"
        t2.add_row(f"[{style}]{escape(k)}[/{style}]", escape(str(v)[:100]))
        html += f"<tr><td class='k'>{escape(k)}</td><td class='v'>{escape(str(v)[:120])}</td></tr>"
    html += "</table><div style='padding:14px'>"

    console.print(Panel(t2, border_style="#ffd700", title="[yellow]Headers[/yellow]"))
    console.print()
    console.print("  [bold white]Audit sécurité:[/bold white]\n")

    for sh in SEC_HDRS:
        present = any(sh.lower() == k.lower() for k in headers)
        (ok if present else err)(sh)
        cls = "ok" if present else "bad"
        html += f'<div style="padding:5px 0"><span class="v {cls}">{"✔" if present else "✘"}</span> {sh}</div>'

    html += "</div>"
    report.add("📸","HTTP Headers","Security Headers · CSP · HSTS · X-Frame", html)
    path = report.save()
    ok(f"Rapport: {path}")
    press_enter()

# ── Module 241 : ROT13 / Caesar ───────────────────────────────
def mod_rot():
    clear(); console.print()
    console.print(Panel(rainbow_text("// ROT13 / CHIFFREMENT CAESAR //"),
                        border_style="#ff00cc", padding=(0,4)))
    console.print()
    text = Prompt.ask("  [cyan]Texte[/cyan]").strip()
    shift_str = Prompt.ask("  [cyan]Décalage (13 pour ROT13)[/cyan]", default="13").strip()
    try: shift = int(shift_str) % 26
    except Exception: shift = 13

    def caesar(s, n):
        result = []
        for c in s:
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                result.append(chr((ord(c) - base + n) % 26 + base))
            else:
                result.append(c)
        return "".join(result)

    result = caesar(text, shift)
    console.print()
    console.print(Panel(Text(result, style="bold green"),
                        border_style="#ff00cc", title=f"[magenta]Caesar +{shift}[/magenta]"))
    press_enter()

# ── Module 121 : Audit OS ────────────────────────────────────
def mod_audit_os():
    clear(); console.print()
    console.print(Panel(rainbow_text("// AUDIT OS & KERNEL //"),
                        border_style="#ff6a00", padding=(0,4)))
    console.print()

    t2 = Table(show_header=False, box=box.SIMPLE, expand=False)
    t2.add_column(style="dim #ff6a00", width=26)
    t2.add_column(style="white")

    rows = [
        ("Système", OS_NAME),
        ("Version", platform.version()),
        ("Release", platform.release()),
        ("Machine", platform.machine()),
        ("Processeur", platform.processor() or "N/A"),
        ("Python", sys.version.split()[0]),
        ("Hostname", socket.gethostname()),
    ]

    if IS_WINDOWS:
        out, _, _ = run_cmd(["systeminfo"])
        for line in out.splitlines()[:20]:
            if any(k in line for k in ["OS","System","Memory","Processor"]):
                rows.append(("→", line.strip()))
    else:
        uname_out, _, _ = run_cmd(["uname", "-a"])
        rows.append(("uname", uname_out.strip()))
        # Kernel version
        kern_out, _, _ = run_cmd(["cat", "/proc/version"])
        if kern_out:
            rows.append(("Kernel full", kern_out[:100]))

    for k, v in rows:
        t2.add_row(k, escape(str(v)[:80]))

    console.print(Panel(t2, border_style="#ff6a00", title="[bold #ff6a00]Audit OS[/bold #ff6a00]"))
    press_enter()

# ══════════════════════════════════════════════════════════════
#  ANIMATION BOOT
# ══════════════════════════════════════════════════════════════
def boot():
    clear()
    console.print()

    # Hex rain
    hex_chars = "0123456789ABCDEF"
    for _ in range(4):
        t = Text("  ")
        for i in range(72):
            col = random.choice(MULTI)
            t.append(random.choice(hex_chars), style=f"bold {col}")
            if i % 8 == 7: t.append(" ")
        console.print(t)
        time.sleep(0.03)

    time.sleep(0.05); clear(); console.print()

    logo_lines = [
        ("██████╗  █████╗ ███╗   ██╗████████╗██╗  ██╗███████╗ ██████╗ ███╗   ██╗", "#00ff41"),
        ("██╔══██╗██╔══██╗████╗  ██║╚══██╔══╝██║  ██║██╔════╝██╔═══██╗████╗  ██║", "#00dd33"),
        ("██████╔╝███████║██╔██╗ ██║   ██║   ███████║█████╗  ██║   ██║██╔██╗ ██║", "#00bb22"),
        ("██╔═══╝ ██╔══██║██║╚██╗██║   ██║   ██╔══██║██╔══╝  ██║   ██║██║╚██╗██║", "#009911"),
        ("██║     ██║  ██║██║ ╚████║   ██║   ██║  ██║███████╗╚██████╔╝██║ ╚████║", "#007700"),
        ("╚═╝     ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝", "#005500"),
    ]
    for line, col in logo_lines:
        console.print(f"  {line}", style=col)
        time.sleep(0.06)

    console.print()
    console.print(multicolor_bar(70))
    console.print()

    info_lines = [
        (f"Version:  {VERSION}", "#00ff41"),
        (f"Auteur:   {AUTHOR}",  "#00aaff"),
        (f"GitHub:   {GITHUB}",  "#ffd700"),
        (f"OS:       {OS_NAME} {platform.release()}", "#ff6a00"),
        (f"Python:   {sys.version.split()[0]}", "#ff00cc"),
        (f"Session:  {SESSION_ID}", "#aaaaaa"),
    ]
    for line, col in info_lines:
        console.print(f"  {line}", style=col)
        time.sleep(0.06)

    console.print()
    console.print(multicolor_bar(70))
    console.print()

    boot_msgs = [
        ("[bold green][  SYS  ][/bold green]",  "Noyau Pantheon initialisé"),
        ("[bold green][  SYS  ][/bold green]",  f"OS détecté: {OS_NAME}"),
        ("[bold green][  SYS  ][/bold green]",  "Modules cross-platform chargés"),
        ("[bold cyan][ OSINT ][/bold cyan]",    "Module OSINT prêt"),
        ("[bold #00ff9f][ RÉSEAU][/bold #00ff9f]","Module réseau prêt"),
        ("[bold #ff00cc][ CRYPTO][/bold #ff00cc]","Module cryptographie prêt"),
        ("[bold #00d4ff][ STEGO ][/bold #00d4ff]","Module stéganographie prêt"),
        ("[bold #ffd700][  WEB  ][/bold #ffd700]","Module web prêt"),
        ("[bold #ff6a00][  SYS  ][/bold #ff6a00]","Module audit système prêt"),
        ("[bold green][ READY ][/bold green]",  f"[bold white]Pantheon v{VERSION} opérationnel — {sum(len(c['tools']) for c in CATEGORIES)} outils[/bold white]"),
    ]
    for tag, msg in boot_msgs:
        console.print(f"  {tag}  {msg}")
        time.sleep(0.09)

    console.print()
    time.sleep(0.3)

# ══════════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ══════════════════════════════════════════════════════════════
def main_menu():
    clear(); console.print()

    # Header
    console.print(Panel(
        rainbow_text(f"// PANTHEON v{VERSION} — {AUTHOR} //"),
        border_style="#00ff41", padding=(0,2)
    ))
    console.print()

    # Barre de navigation rapide
    nav = Text("  ")
    for cat in CATEGORIES:
        nav.append(f"[{cat['id'][:3].upper()}] ", style=f"bold {cat['color']}")
    nav.append("[/] search  ", style="dim")
    nav.append("[q] quit  ", style="dim")
    nav.append(f"[OS: {OS_NAME}]", style="dim #888888")
    console.print(nav)
    console.print()

    # Grille de catégories (groupées par 3)
    cols = []
    for cat in CATEGORIES:
        col = cat["color"]
        tbl = Table(show_header=False, box=None, padding=(0,1), expand=False)
        tbl.add_column(style=f"bold {col}", width=5, no_wrap=True)
        tbl.add_column(style="dim white", max_width=26)
        for num, label in cat["tools"][:10]:
            tbl.add_row(f"[{num}]", label[:26])
        if len(cat["tools"]) > 10:
            remain = len(cat["tools"]) - 10
            t = Text(); t.append(f"  + {remain} outils...", style=f"dim {col}")
            tbl.add_row("", t)
        title_txt = f"[bold {col}]{cat['name']}[/bold {col}] [dim]({len(cat['tools'])})[/dim]"
        cols.append(Panel(tbl, title=title_txt, border_style=col, expand=True, padding=(0,1)))

    for i in range(0, len(cols), 3):
        console.print(Columns(cols[i:i+3], equal=True, expand=True))

    console.print()
    total = sum(len(c["tools"]) for c in CATEGORIES)
    bottom = Text("  ")
    bottom.append(f"Total: {total} outils  ", style="dim")
    bottom.append(f"Rapports: {REPORT_DIR}/  ", style="green")
    bottom.append(f"Session: {SESSION_ID}", style="dim")
    console.print(bottom)
    console.print()

# ══════════════════════════════════════════════════════════════
#  RECHERCHE
# ══════════════════════════════════════════════════════════════
def search_tools(query: str) -> list:
    q = query.strip().lower()
    results = []
    for cat in CATEGORIES:
        for num, label in cat["tools"]:
            if q in label.lower() or q in str(num):
                results.append((str(num), label, cat["name"], cat["color"]))
    return results

def search_menu():
    clear(); console.print()
    console.print(Panel(rainbow_text("// RECHERCHE INTERACTIVE — 1000+ OUTILS //"),
                        border_style="#00ff41", padding=(0,4)))
    console.print()
    info("Tapez un mot-clé ou un numéro — 'q' pour revenir")
    console.print()

    while True:
        query = Prompt.ask("  [bold #00ff41]//[/bold #00ff41] [green]recherche[/green]").strip()
        if query.lower() in ("q","quit","exit","back",""):
            return

        results = search_tools(query)
        clear(); console.print()

        if not results:
            console.print(Panel(Text(f"  Aucun résultat pour: '{query}'", style="bold red"), border_style="red"))
        else:
            tbl = Table("NUM","OUTIL","CATÉGORIE", box=box.SIMPLE_HEAVY, expand=True,
                        show_header=True, header_style="bold #00ff41")
            tbl.columns[0].style = "bold #00aaff"; tbl.columns[0].width = 6
            tbl.columns[2].style = "dim"; tbl.columns[2].width = 28
            for num, label, catname, col in results[:25]:
                label_t = Text()
                ll = label.lower()
                idx = ll.find(query.lower())
                if idx >= 0:
                    label_t.append(label[:idx])
                    label_t.append(label[idx:idx+len(query)], style="bold #ffff00 on #333300")
                    label_t.append(label[idx+len(query):])
                else:
                    label_t.append(label)
                tbl.add_row(num, label_t, Text(catname[:26], style=f"dim {col}"))
            console.print(Panel(tbl,
                title=f"[bold #00ff41]{len(results)} résultat(s) pour «{query}»[/bold #00ff41]",
                border_style="#00ff41"))

        press_enter()
        return

def _show_all_tools():
    clear(); console.print()
    total = sum(len(c["tools"]) for c in CATEGORIES)
    console.print(Panel(rainbow_text(f"// TOUS LES OUTILS — {total} MODULES //"),
                        border_style="#00ff41", padding=(0,4)))
    console.print()
    for cat in CATEGORIES:
        col = cat["color"]
        console.print(Rule(Text(f"  {cat['name']}  ({len(cat['tools'])} outils)  ",
                                style=f"bold {col}"), style=col))
        tbl = Table(show_header=False, box=None, padding=(0,1), expand=True)
        for _ in range(3):
            tbl.add_column(style=f"bold {col}", width=6, no_wrap=True)
            tbl.add_column(style="white")
        tools = cat["tools"]
        for i in range(0, len(tools), 3):
            row = []
            for j in range(3):
                if i+j < len(tools):
                    row.extend([f"[{tools[i+j][0]}]", tools[i+j][1][:24]])
                else:
                    row.extend(["",""])
            tbl.add_row(*row)
        console.print(tbl)
        console.print()

def category_view(cat_id: str):
    cat = next((c for c in CATEGORIES if c["id"] == cat_id), None)
    if not cat: return
    clear(); console.print()
    col = cat["color"]
    console.print(Panel(Text(f"  {cat['name']}  —  {len(cat['tools'])} outils  ", style=f"bold {col}"),
                        border_style=col, padding=(0,2)))
    console.print()
    tbl = Table(show_header=False, box=box.SIMPLE, padding=(0,2), expand=True)
    for _ in range(4): tbl.add_column()
    tbl.columns[0].style = f"bold {col}"; tbl.columns[0].width = 6
    tbl.columns[2].style = f"bold {col}"; tbl.columns[2].width = 6
    tools = cat["tools"]
    for i in range(0, len(tools), 2):
        if i+1 < len(tools):
            tbl.add_row(f"[{tools[i][0]}]", tools[i][1], f"[{tools[i+1][0]}]", tools[i+1][1])
        else:
            tbl.add_row(f"[{tools[i][0]}]", tools[i][1], "", "")
    console.print(tbl)
    press_enter()

def bye():
    clear(); console.print()
    console.print(Panel(rainbow_text("// PANTHEON — SESSION TERMINÉE //"),
                        border_style="#00ff41", padding=(1,4)))
    console.print()
    t = Text("  ")
    t.append(GITHUB, style=f"bold #00ff41")
    t.append(f"  |  Session: {SESSION_ID}", style="dim")
    t.append(f"  |  {OS_NAME}", style="dim")
    console.print(t)
    console.print()
    ok(f"{sum(len(c['tools']) for c in CATEGORIES)} outils disponibles")
    ok(f"Rapports: {REPORT_DIR}/")
    console.print()
    sys.exit(0)

# ══════════════════════════════════════════════════════════════
#  DISPATCH TABLE
# ══════════════════════════════════════════════════════════════
from pantheon_recipes import build_extra_modules, make_smart_handler, PANTHEON_LINKS

# Modules fonctionnels (cross-platform)
FUNCTIONAL = {
    "1":   mod_ip_recon,
    "3":   mod_dns,
    "4":   mod_whois,
    "5":   mod_subdomains,
    "9":   mod_http_headers,
    "10":  mod_ssl,
    "61":  mod_portscan,
    "64":  mod_traceroute,
    "67":  mod_interfaces,
    "68":  mod_connections,
    "121": mod_audit_os,
    "231": mod_hash,
    "235": mod_base64,
    "241": mod_rot,
    "291": mod_password_strength,
    "293": mod_crack_hash,
    "294": mod_crack_hash,
    "295": mod_crack_hash,
    "296": mod_wordlist,
    "326": mod_steg_analyse,
    "328": mod_steg_encode,
    "329": mod_steg_decode,
    "671": mod_cidr,
    "683": mod_full_report,
    "688": mod_check_deps,
}

DISPATCH: Dict[str, callable] = {}
DISPATCH.update(FUNCTIONAL)

_ctx = {
    "console": console, "clear": clear, "ok": ok, "err": err, "info": info,
    "warn": warn, "press_enter": press_enter, "Prompt": Prompt, "Panel": Panel,
    "Text": Text, "box": box, "escape": escape, "REPORT_DIR": REPORT_DIR,
    "run_cmd": run_cmd, "IS_LINUX": IS_LINUX, "IS_WINDOWS": IS_WINDOWS,
    "VERSION": VERSION,
}
DISPATCH.update(build_extra_modules(_ctx))

# Handlers intelligents pour tous les autres outils (aide + commandes + lien)
for cat in CATEGORIES:
    for num, label in cat["tools"]:
        key = str(num)
        if key not in DISPATCH:
            DISPATCH[key] = make_smart_handler(
                num, label, cat["id"], cat["name"], cat["color"],
                DISPATCH, console, press_enter, clear, info, ok, warn,
            )

# Navigation catégories
DISPATCH["/"]      = search_menu
DISPATCH["search"] = search_menu
DISPATCH["all"]    = lambda: (_show_all_tools(), press_enter())
for cat in CATEGORIES:
    DISPATCH[cat["id"]]                    = lambda c=cat: category_view(c["id"])
    DISPATCH[cat["id"][:3].upper()]        = lambda c=cat: category_view(c["id"])

# Quitter
DISPATCH["q"] = bye; DISPATCH["Q"] = bye
DISPATCH["quit"] = bye; DISPATCH["exit"] = bye; DISPATCH["0"] = bye

# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════
def main():
    boot()
    while True:
        try:
            main_menu()
            choice = Prompt.ask("  [bold #00ff41]>[/bold #00ff41]").strip()
            if not choice:
                continue
            if choice in DISPATCH:
                DISPATCH[choice]()
            else:
                # Recherche automatique
                results = search_tools(choice)
                if results:
                    clear(); console.print()
                    tbl = Table("NUM","OUTIL","CATÉGORIE", box=box.SIMPLE_HEAVY, expand=True,
                                header_style="bold #00ff41")
                    tbl.columns[0].style = "bold #00aaff"; tbl.columns[0].width = 6
                    tbl.columns[2].style = "dim"; tbl.columns[2].width = 28
                    for num, label, catname, col in results[:20]:
                        tbl.add_row(num, label, Text(catname[:24], style=f"dim {col}"))
                    console.print(Panel(tbl,
                        title=f"[bold #00ff41]Résultats pour «{choice}»[/bold #00ff41]",
                        border_style="#00ff41"))
                    press_enter()
                else:
                    warn(f"Commande inconnue: {choice}")
                    info("Tapez [bold]/[/bold] pour rechercher, [bold]all[/bold] pour tout afficher, [bold]q[/bold] pour quitter")
                    time.sleep(1)
        except KeyboardInterrupt:
            console.print()
            bye()
        except Exception as e:
            err(f"Erreur: {e}")
            log(f"ERROR: {e}", "ERROR")
            import traceback
            log(traceback.format_exc(), "TRACE")
            time.sleep(1)

if __name__ == "__main__":
    main()
