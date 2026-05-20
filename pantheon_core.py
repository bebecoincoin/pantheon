#!/usr/bin/env python3
"""Pantheon — logique metier partagee (GUI + CLI)."""

from __future__ import annotations

import base64
import collections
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
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Tuple

IS_WIN = platform.system() == "Windows"
IS_LINUX = platform.system() == "Linux"
OS_NAME = platform.system()
VERSION = "6.2-app"
AUTHOR = "Athena"
REPORT_DIR = Path("./pantheon_reports")
REPORT_DIR.mkdir(exist_ok=True)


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
    _, _, rc = run_cmd(["where", name] if IS_WIN else ["which", name])
    return rc == 0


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


def fmt(rows: List[Tuple[str, str]], title: str = "") -> str:
    if not rows:
        return "(aucun resultat)"
    w = min(28, max(len(k) for k, _ in rows))
    lines = [f"=== {title} ==="] if title else []
    for k, v in rows:
        lines.append(f"{k:<{w}}  {v}")
    return "\n".join(lines)


def fmt_block(title: str, body: str) -> str:
    return f"=== {title} ===\n{body or '(vide)'}"


# ── Executors (retournent texte) ──────────────────────────────

def exec_osint_ip(p: dict) -> str:
    target = p.get("target", "").strip()
    if not target:
        return "Erreur: cible vide"
    ip = resolve(target)
    rows = [("Cible", target), ("IP", ip), ("Ping", "OK" if ping(ip) else "Timeout")]
    try:
        rows.append(("Reverse DNS", socket.gethostbyaddr(ip)[0]))
    except Exception:
        rows.append(("Reverse DNS", "N/A"))
    try:
        with urllib.request.urlopen(
            f"http://ip-api.com/json/{ip}?fields=country,city,isp,org", timeout=8
        ) as r:
            g = json.loads(r.read().decode())
            for k in ("country", "city", "isp", "org"):
                if g.get(k):
                    rows.append((k, str(g[k])))
    except Exception:
        pass
    return fmt(rows, "IP / Domaine recon")


def exec_osint_dns(p: dict) -> str:
    domain = p.get("target", "").strip()
    if IS_WIN:
        out, _, _ = run_cmd(["nslookup", domain])
    else:
        out, _, _ = run_cmd(["dig", "+noall", "+answer", domain])
    return fmt_block("DNS", out or "N/A")


def exec_osint_whois(p: dict) -> str:
    target = p.get("target", "").strip()
    out, err, rc = run_cmd(["whois", target], timeout=20)
    if rc == 127:
        return "Installez whois (dnf install whois)"
    return fmt_block("WHOIS", out or err)


def exec_osint_sub(p: dict) -> str:
    domain = p.get("target", "").strip()
    base = domain if domain.count(".") == 1 else ".".join(domain.split(".")[-2:])
    found = []
    for w in ("www", "mail", "api", "dev", "admin", "ftp", "staging", "test", "cdn"):
        fqdn = f"{w}.{base}"
        try:
            socket.gethostbyname(fqdn)
            found.append(fqdn)
        except Exception:
            pass
    return fmt([("Sous-domaines", ", ".join(found) or "aucun")], "Subdomains")


def exec_osint_crt(p: dict) -> str:
    domain = p.get("target", "").strip()
    url = f"https://crt.sh/?q={urllib.parse.quote(domain)}&output=json"
    with urllib.request.urlopen(url, timeout=12) as r:
        data = json.loads(r.read().decode())[:15]
    rows = [(str(i + 1), d.get("name_value", "")) for i, d in enumerate(data)]
    return fmt(rows, "crt.sh")


def exec_net_scan(p: dict) -> str:
    host = p.get("target", "127.0.0.1").strip()
    ports = [int(x) for x in p.get("extra", "21,22,80,443,8080").split(",") if x.strip().isdigit()]
    open_p = scan_ports(host, ports)
    rows = [(str(a), b) for a, b in open_p] or [("—", "Aucun port ouvert")]
    return fmt(rows, f"Scan {host}")


def exec_net_trace(p: dict) -> str:
    host = p.get("target", "").strip()
    if IS_WIN:
        out, _, _ = run_cmd(["tracert", "-d", host], timeout=45)
    else:
        out, _, _ = run_cmd(["traceroute", "-m", "20", host], timeout=45)
    return fmt_block("Traceroute", out or "N/A")


def exec_net_if(p: dict) -> str:
    if IS_WIN:
        out, _, _ = run_cmd(["ipconfig", "/all"])
    else:
        out, _, _ = run_cmd(["ip", "addr"])
        if not out:
            out, _, _ = run_cmd(["ifconfig"])
    return fmt_block("Interfaces", out)


def exec_net_conn(p: dict) -> str:
    if IS_WIN:
        out, _, _ = run_cmd(["netstat", "-ano"])
    else:
        out, _, _ = run_cmd(["ss", "-tnp"])
        if not out:
            out, _, _ = run_cmd(["netstat", "-tnp"])
    return fmt_block("Connexions", out[:12000])


def exec_net_cidr(p: dict) -> str:
    cidr = p.get("target", "192.168.1.0/24")
    net = ipaddress.ip_network(cidr, strict=False)
    return fmt([
        ("Reseau", str(net)),
        ("Hotes", str(max(net.num_addresses - 2, 0))),
        ("Plage", f"{net[0]} — {net[-1]}"),
    ], "CIDR")


def exec_web_headers(p: dict) -> str:
    url = p.get("target", "https://example.com").strip()
    if not url.startswith("http"):
        url = "https://" + url
    code, headers, _ = http_fetch(url)
    rows = [("Status", str(code))] + [(k, v[:200]) for k, v in headers.items()]
    return fmt(rows, url)


def exec_web_robots(p: dict) -> str:
    url = p.get("target", "https://example.com").strip().rstrip("/")
    if not url.startswith("http"):
        url = "https://" + url
    code, _, body = http_fetch(f"{url}/robots.txt")
    return fmt_block(f"robots.txt ({code})", body)


def exec_web_ssl(p: dict) -> str:
    host = p.get("target", "example.com").strip()
    port = p.get("extra", "443")
    if which("openssl"):
        out, err, _ = run_cmd(["openssl", "s_client", "-connect", f"{host}:{port}",
                               "-servername", host], timeout=12)
        return fmt_block("OpenSSL", (out or err)[:8000])
    ctx = ssl.create_default_context()
    with socket.create_connection((host, int(port)), timeout=8) as s:
        with ctx.wrap_socket(s, server_hostname=host) as ss:
            cert = ss.getpeercert()
            return fmt_block("Certificat", json.dumps(cert, indent=2, default=str)[:8000])


def exec_web_jwt(p: dict) -> str:
    token = p.get("target", "").strip()
    parts = token.split(".")
    if len(parts) != 3:
        return "JWT invalide (3 parties attendues)"
    out = []
    for name, part in (("Header", parts[0]), ("Payload", parts[1])):
        pad = "=" * (-len(part) % 4)
        dec = base64.urlsafe_b64decode(part + pad).decode("utf-8", "replace")
        out.append(fmt_block(name, dec))
    return "\n\n".join(out)


def exec_web_methods(p: dict) -> str:
    url = p.get("target", "https://example.com").strip()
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
    return fmt(rows, "Methodes HTTP")


def exec_cr_hash(p: dict) -> str:
    text = p.get("target", "")
    rows = []
    for algo in ("md5", "sha1", "sha256", "sha512", "blake2b"):
        try:
            rows.append((algo.upper(), hashlib.new(algo, text.encode()).hexdigest()))
        except Exception:
            pass
    return fmt(rows, "Hashes")


def exec_cr_file(p: dict) -> str:
    path = Path(p.get("file", p.get("target", "")).strip().strip('"'))
    if not path.is_file():
        return "Fichier introuvable"
    rows = []
    for algo in ("md5", "sha1", "sha256"):
        h = hashlib.new(algo)
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        rows.append((algo.upper(), h.hexdigest()))
    return fmt(rows, path.name)


def exec_cr_b64(p: dict) -> str:
    text = p.get("target", "")
    mode = p.get("extra", "encode")
    if mode == "encode":
        return base64.b64encode(text.encode()).decode()
    return base64.b64decode(text).decode("utf-8", "replace")


def exec_cr_rot(p: dict) -> str:
    text = p.get("target", "")
    shift = int(p.get("extra", "13") or 13)
    return "".join(
        chr((ord(c) - 97 + shift) % 26 + 97) if c.islower()
        else chr((ord(c) - 65 + shift) % 26 + 65) if c.isupper()
        else c
        for c in text
    )


def exec_cr_pwd(p: dict) -> str:
    if p.get("extra", "generer") == "generer":
        n = int(p.get("target", "20") or 20)
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        return "".join(secrets.choice(chars) for _ in range(n))
    pwd = p.get("target", "")
    score = sum([len(pwd) >= 12, bool(re.search(r"[a-z]", pwd)), bool(re.search(r"[A-Z]", pwd)),
                 bool(re.search(r"\d", pwd)), bool(re.search(r"[^a-zA-Z0-9]", pwd))])
    return fmt([("Score /5", str(score)), ("Longueur", str(len(pwd)))], "Analyse mot de passe")


def exec_st_analyse(p: dict) -> str:
    path = Path(p.get("file", p.get("target", "")).strip().strip('"'))
    if not path.is_file():
        return "Fichier introuvable"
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
    result = fmt(rows, "Analyse stego")
    s_out, _, _ = run_cmd(["strings", "-n", "6", str(path)])
    if s_out:
        result += "\n\n=== Strings ===\n" + "\n".join(s_out.splitlines()[:25])
    return result


def exec_st_enc(p: dict) -> str:
    from PIL import Image
    src = Path(p.get("file", "").strip().strip('"'))
    msg = p.get("target", "")
    out = Path(p.get("extra", str(REPORT_DIR / "steg_out.png")))
    img = Image.open(src).convert("RGB")
    pixels = list(img.getdata())
    bits = "".join(format(ord(c), "08b") for c in msg) + "1111111111111110"
    if len(bits) > len(pixels) * 3:
        return "Message trop long pour l'image"
    idx = 0
    new_px = []
    for px in pixels:
        npix = list(px)
        for c in range(3):
            if idx < len(bits):
                npix[c] = (npix[c] & ~1) | int(bits[idx])
                idx += 1
        new_px.append(tuple(npix))
    oimg = Image.new("RGB", img.size)
    oimg.putdata(new_px)
    oimg.save(out, "PNG")
    return f"Message encode dans:\n{out}"


def exec_st_dec(p: dict) -> str:
    from PIL import Image
    src = Path(p.get("file", p.get("target", "")).strip().strip('"'))
    img = Image.open(src).convert("RGB")
    bits = [str(px[c] & 1) for px in img.getdata() for c in range(3)]
    msg = ""
    for i in range(0, len(bits) - 7, 8):
        byte = "".join(bits[i:i + 8])
        if byte == "11111111" and "".join(bits[i + 8:i + 16]) == "11111110":
            break
        v = int(byte, 2)
        if 32 <= v <= 126 or v in (9, 10, 13):
            msg += chr(v)
    return msg or "(aucun message LSB)"


def exec_st_bw(p: dict) -> str:
    path = p.get("file", p.get("target", "")).strip().strip('"')
    tool = p.get("extra", "binwalk")
    if not which(tool):
        return f"Installez {tool}"
    cmd = ["binwalk", path] if tool == "binwalk" else ["steghide", "info", path]
    out, err, _ = run_cmd(cmd)
    return fmt_block(tool, out or err)


def exec_fo_file(p: dict) -> str:
    path = Path(p.get("file", p.get("target", "")).strip().strip('"'))
    st = path.stat()
    return fmt([
        ("Chemin", str(path)),
        ("Taille", f"{st.st_size:,} o"),
        ("Modifie", datetime.fromtimestamp(st.st_mtime).isoformat()),
        ("Cree", datetime.fromtimestamp(st.st_ctime).isoformat()),
    ], "Metadata")


def exec_fo_str(p: dict) -> str:
    path = p.get("file", p.get("target", "")).strip().strip('"')
    n = p.get("extra", "6")
    out, err, _ = run_cmd(["strings", "-n", n, path])
    return fmt_block("Strings", out[:12000] if out else err or "N/A")


def exec_fo_log(p: dict) -> str:
    if IS_WIN:
        out, _, _ = run_cmd(["wevtutil", "qe", "Security", "/c:20", "/f:text"])
        return fmt_block("Security log", out[:12000] or "N/A")
    if Path("/var/log/auth.log").exists():
        out, _, _ = run_cmd(["tail", "-n", "40", "/var/log/auth.log"])
        return fmt_block("auth.log", out)
    if Path("/var/log/secure").exists():
        out, _, _ = run_cmd(["tail", "-n", "40", "/var/log/secure"])
        return fmt_block("secure", out)
    return "Journal auth non trouve"


def exec_fo_rec(p: dict) -> str:
    folder = Path(p.get("target", str(Path.home())))
    files = sorted(folder.glob("*"), key=lambda x: x.stat().st_mtime if x.is_file() else 0, reverse=True)
    rows = []
    for f in files:
        if f.is_file():
            rows.append((f.name, datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")))
        if len(rows) >= 20:
            break
    return fmt(rows, "Fichiers recents")


def exec_fo_hash(p: dict) -> str:
    folder = Path(p.get("target", "."))
    rows = []
    for f in sorted(folder.iterdir()):
        if f.is_file():
            h = hashlib.sha256()
            with open(f, "rb") as fp:
                h.update(fp.read(65536))
            rows.append((f.name, h.hexdigest()[:20] + "..."))
        if len(rows) >= 15:
            break
    return fmt(rows, "Hash dossier")


def exec_sy_audit(p: dict) -> str:
    rows = [
        ("OS", f"{platform.system()} {platform.release()}"),
        ("Machine", platform.machine()),
        ("Hostname", socket.gethostname()),
        ("User", os.getenv("USER") or os.getenv("USERNAME") or "?"),
    ]
    if IS_LINUX:
        out, _, _ = run_cmd(["uname", "-a"])
        rows.append(("uname", out))
    return fmt(rows, "Audit OS")


def exec_sy_ps(p: dict) -> str:
    if IS_WIN:
        out, _, _ = run_cmd(["tasklist"])
    else:
        out, _, _ = run_cmd(["ps", "aux", "--sort=-%mem"])
    return fmt_block("Processus", out[:12000])


def exec_sy_suid(p: dict) -> str:
    if IS_WIN:
        return "SUID — specifique Linux/Unix"
    out, _, _ = run_cmd(["find", "/usr", "-perm", "-4000", "-type", "f", "2>/dev/null"], timeout=30)
    return fmt_block("SUID", out[:8000] or "N/A")


def exec_sy_ports(p: dict) -> str:
    if IS_WIN:
        out, _, _ = run_cmd(["netstat", "-ano"])
    else:
        out, _, _ = run_cmd(["ss", "-tlnp"])
        if not out:
            out, _, _ = run_cmd(["netstat", "-tlnp"])
    return fmt_block("Ports locaux", out[:12000])


def exec_sy_env(p: dict) -> str:
    sens = ("KEY", "TOKEN", "SECRET", "PASS", "PWD", "API")
    rows = [(k, v[:80]) for k, v in sorted(os.environ.items()) if any(s in k.upper() for s in sens)]
    return fmt(rows or [("—", "aucune")], "Variables sensibles")


def exec_ut_deps(p: dict) -> str:
    rows = []
    for pkg in ("rich", "requests", "PIL", "customtkinter"):
        try:
            __import__("PIL" if pkg == "PIL" else pkg)
            rows.append((pkg, "OK"))
        except ImportError:
            rows.append((pkg, "MANQUANT"))
    cmds = ["curl", "openssl", "whois", "strings"] if not IS_WIN else ["curl", "openssl", "nslookup"]
    for c in cmds:
        rows.append((c, "OK" if which(c) else "MANQUANT"))
    return fmt(rows, f"Dependances ({OS_NAME})")


def exec_ut_report(p: dict) -> str:
    target = p.get("target", "").strip()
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
    html = f"<!DOCTYPE html><html><head><meta charset=utf-8><title>{target}</title></head><body>"
    html += f"<h1>Report {target}</h1><p>IP: {ip}</p><ul>"
    for k in ("country", "city", "isp"):
        if geo.get(k):
            html += f"<li>{k}: {geo[k]}</li>"
    for port, b in ports:
        html += f"<li>Port {port}: {b}</li>"
    html += "</ul></body></html>"
    path.write_text(html, encoding="utf-8")
    return f"Rapport HTML sauve:\n{path}"


EXECUTORS: Dict[str, Callable[[dict], str]] = {
    "osint_ip": exec_osint_ip, "osint_dns": exec_osint_dns, "osint_whois": exec_osint_whois,
    "osint_sub": exec_osint_sub, "osint_crt": exec_osint_crt,
    "net_scan": exec_net_scan, "net_trace": exec_net_trace, "net_if": exec_net_if,
    "net_conn": exec_net_conn, "net_cidr": exec_net_cidr,
    "web_hdr": exec_web_headers, "web_robots": exec_web_robots, "web_ssl": exec_web_ssl,
    "web_jwt": exec_web_jwt, "web_methods": exec_web_methods,
    "cr_hash": exec_cr_hash, "cr_file": exec_cr_file, "cr_b64": exec_cr_b64,
    "cr_rot": exec_cr_rot, "cr_pwd": exec_cr_pwd,
    "st_an": exec_st_analyse, "st_enc": exec_st_enc, "st_dec": exec_st_dec, "st_bw": exec_st_bw,
    "fo_file": exec_fo_file, "fo_str": exec_fo_str, "fo_log": exec_fo_log,
    "fo_rec": exec_fo_rec, "fo_hash": exec_fo_hash,
    "sy_audit": exec_sy_audit, "sy_ps": exec_sy_ps, "sy_suid": exec_sy_suid,
    "sy_ports": exec_sy_ports, "sy_env": exec_sy_env,
    "ut_deps": exec_ut_deps, "ut_report": exec_ut_report,
}

# Input field: (key, label, placeholder, type: entry|file|combo, combo_values?)
ToolDef = dict

CATEGORIES: List[dict] = [
    {"id": "osint", "name": "OSINT", "icon": "🔍", "color": "#00aaff", "tools": [
        {"key": "osint_ip", "label": "IP / Domaine + GeoIP", "fields": [("target", "Cible", "8.8.8.8 ou example.com", "entry", None)]},
        {"key": "osint_dns", "label": "DNS Lookup", "fields": [("target", "Domaine", "example.com", "entry", None)]},
        {"key": "osint_whois", "label": "WHOIS", "fields": [("target", "Domaine / IP", "example.com", "entry", None)]},
        {"key": "osint_sub", "label": "Sous-domaines", "fields": [("target", "Domaine", "example.com", "entry", None)]},
        {"key": "osint_crt", "label": "Certificats crt.sh", "fields": [("target", "Domaine", "example.com", "entry", None)]},
    ]},
    {"id": "network", "name": "Reseau", "icon": "🌐", "color": "#00ff9f", "tools": [
        {"key": "net_scan", "label": "Scan ports TCP", "fields": [
            ("target", "Hote", "127.0.0.1", "entry", None),
            ("extra", "Ports", "21,22,80,443,8080", "entry", None),
        ]},
        {"key": "net_trace", "label": "Traceroute", "fields": [("target", "Cible", "8.8.8.8", "entry", None)]},
        {"key": "net_if", "label": "Interfaces", "fields": []},
        {"key": "net_conn", "label": "Connexions actives", "fields": []},
        {"key": "net_cidr", "label": "Calculateur CIDR", "fields": [("target", "CIDR", "192.168.1.0/24", "entry", None)]},
    ]},
    {"id": "web", "name": "Web", "icon": "🕸", "color": "#ffd700", "tools": [
        {"key": "web_hdr", "label": "Headers HTTP", "fields": [("target", "URL", "https://example.com", "entry", None)]},
        {"key": "web_robots", "label": "robots.txt", "fields": [("target", "URL site", "https://example.com", "entry", None)]},
        {"key": "web_ssl", "label": "SSL / TLS", "fields": [
            ("target", "Hote", "example.com", "entry", None),
            ("extra", "Port", "443", "entry", None),
        ]},
        {"key": "web_jwt", "label": "JWT Decoder", "fields": [("target", "Token JWT", "eyJ...", "entry", None)]},
        {"key": "web_methods", "label": "Methodes HTTP", "fields": [("target", "URL", "https://example.com", "entry", None)]},
    ]},
    {"id": "crypto", "name": "Crypto", "icon": "🔐", "color": "#ff00cc", "tools": [
        {"key": "cr_hash", "label": "Hash texte", "fields": [("target", "Texte", "hello", "entry", None)]},
        {"key": "cr_file", "label": "Hash fichier", "fields": [("file", "Fichier", "", "file", None)]},
        {"key": "cr_b64", "label": "Base64", "fields": [
            ("target", "Texte", "", "entry", None),
            ("extra", "Mode", "encode", "combo", ["encode", "decode"]),
        ]},
        {"key": "cr_rot", "label": "ROT / Caesar", "fields": [
            ("target", "Texte", "Hello", "entry", None),
            ("extra", "Decalage", "13", "entry", None),
        ]},
        {"key": "cr_pwd", "label": "Mot de passe", "fields": [
            ("extra", "Action", "generer", "combo", ["generer", "analyser"]),
            ("target", "Longueur ou mdp", "20", "entry", None),
        ]},
    ]},
    {"id": "stego", "name": "Steganographie", "icon": "🖼", "color": "#00d4ff", "tools": [
        {"key": "st_an", "label": "Analyse fichier", "fields": [("file", "Fichier", "", "file", None)]},
        {"key": "st_enc", "label": "LSB Encode PNG", "fields": [
            ("file", "Image PNG", "", "file", None),
            ("target", "Message secret", "", "entry", None),
        ]},
        {"key": "st_dec", "label": "LSB Decode", "fields": [("file", "Image PNG", "", "file", None)]},
        {"key": "st_bw", "label": "Binwalk / Steghide", "fields": [
            ("file", "Fichier", "", "file", None),
            ("extra", "Outil", "binwalk", "combo", ["binwalk", "steghide"]),
        ]},
    ]},
    {"id": "forensics", "name": "Forensics", "icon": "🔬", "color": "#ffaa00", "tools": [
        {"key": "fo_file", "label": "Metadata fichier", "fields": [("file", "Fichier", "", "file", None)]},
        {"key": "fo_str", "label": "Strings", "fields": [
            ("file", "Fichier", "", "file", None),
            ("extra", "Longueur min", "6", "entry", None),
        ]},
        {"key": "fo_log", "label": "Logs auth", "fields": []},
        {"key": "fo_rec", "label": "Fichiers recents", "fields": [("target", "Dossier", str(Path.home()), "entry", None)]},
        {"key": "fo_hash", "label": "Hash dossier", "fields": [("target", "Dossier", ".", "entry", None)]},
    ]},
    {"id": "system", "name": "Systeme", "icon": "⚙", "color": "#ff6a00", "tools": [
        {"key": "sy_audit", "label": "Audit OS", "fields": []},
        {"key": "sy_ps", "label": "Processus", "fields": []},
        {"key": "sy_suid", "label": "Fichiers SUID", "fields": []},
        {"key": "sy_ports", "label": "Ports locaux", "fields": []},
        {"key": "sy_env", "label": "Variables env", "fields": []},
    ]},
    {"id": "utils", "name": "Utilitaires", "icon": "🛠", "color": "#888888", "tools": [
        {"key": "ut_deps", "label": "Verifier dependances", "fields": []},
        {"key": "ut_report", "label": "Rapport HTML", "fields": [("target", "IP / Domaine", "8.8.8.8", "entry", None)]},
    ]},
]


def run_tool(key: str, params: dict) -> str:
    fn = EXECUTORS.get(key)
    if not fn:
        return f"Outil inconnu: {key}"
    try:
        return fn(params)
    except Exception as e:
        return f"Erreur: {e}"
