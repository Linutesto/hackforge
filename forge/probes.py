"""Deterministic probes — no LLM needed. Each returns Finding dicts."""
import re
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse, urlunparse

import httpx

from .recon import UA, recon as _recon

SEV_ORDER = {"info": 0, "low": 1, "medium": 2, "high": 3}


def F(pid, probe, severity, title, evidence, fix):
    return {"id": pid, "probe": probe, "severity": severity, "title": title,
            "evidence": evidence, "fix": fix}


def _get(url, client, allow_redirects=False, timeout=12.0):
    try:
        return client.get(url, allow_redirects=allow_redirects, timeout=timeout,
                          headers={"User-Agent": UA})
    except Exception as e:  # noqa: BLE001
        return None


LEAK_PATHS = {
    ".env": ("high", "Environment file exposed", "fix: deny .env in webroot / add to deny rules"),
    ".git/config": ("high", "Git repo exposed", "fix: block /.git or run git config --bool core.bare + remove"),
    ".git/HEAD": ("high", "Git repo exposed", "fix: block /.git"),
    "backup.zip": ("medium", "Backup archive exposed", "fix: move backups out of webroot"),
    "db.sql": ("high", "SQL dump exposed", "fix: move dump out of webroot"),
    ".htaccess": ("low", ".htaccess reachable", "fix: deny hidden files"),
    ".DS_Store": ("info", "macOS droppings exposed", "fix: deny dotfiles"),
    "phpinfo.php": ("medium", "phpinfo exposed", "fix: remove phpinfo or restrict by IP"),
    "server-status": ("low", "server-status reachable", "fix: restrict to localhost"),
    "debug": ("low", "/debug reachable", "fix: disable debug route in prod"),
    "trace": ("low", "/trace reachable", "fix: disable trace route in prod"),
    ".npmrc": ("medium", ".npmrc may hold registry token", "fix: deny dotfiles"),
    "composer.json": ("info", "composer.json exposed", "fix: fine, but check for secrets"),
    "web.config": ("low", "web.config exposed", "fix: deny it"),
}

REDIRECT_PARAMS = ["next", "url", "redirect", "redirect_uri", "return", "returnTo",
                   "return_to", "dest", "destination", "goto", "target", "r", "u"]


def _gemini_probes(rec) -> list:
    """Probes for gemini:// capsules. HTTP-specific checks (headers, cookies,
    forms, redirects, query XSS) don't apply — gemtext is static; instead we
    probe the capsule surface: size, links, TLS cert, gemtext quality."""
    out = [F("gmi-surface", "gemini", "info", "Gemini capsule reached over TLS :1965",
             f"{rec.final_url or rec.url} → {rec.status} text/gemini, "
             f"{rec.body_len} bytes, {len(rec.links_internal)} internal + "
             f"{len(rec.links_external)} external links",
             "fix: n/a — gemini has no headers/cookies; surface is the gemtext itself")]
    if rec.body_len == 0:
        out.append(F("gmi-empty", "gemini", "medium", "Empty gemtext body",
                     "status 20-ish but zero body bytes", "fix: check capsule index"))
    if rec.body_len > 200_000:
        out.append(F("gmi-huge", "gemini", "low", "Very large gemtext document",
                     f"{rec.body_len} bytes — slow for gmi clients",
                     "fix: split into index + subcapsules"))
    if not rec.title:
        out.append(F("gmi-title", "gemini", "low", "No titleable first line",
                     "first `=>` link / first non-empty line missing",
                     "fix: start the page with a heading line"))
    # gemtext hygiene: raw HTML lines leak through some clients
    html_lines = [l.strip() for l in rec.body.splitlines()
                  if re.match(r"^\s*</?(?:div|span|p|br|a|img|script|style)\b", l, re.I)]
    if html_lines:
        out.append(F("gmi-html", "gemini", "low", "Raw HTML inside gemtext",
                     f"{len(html_lines)} html-ish lines, e.g. {html_lines[0][:80]!r}",
                     "fix: keep it pure gemtext"))
    # TLS cert on the capsule host
    p = urlparse(rec.final_url or rec.url)
    host = p.hostname
    if host:
        try:
            import ssl as _ssl
            ctx = _ssl.create_default_context()
            with socket.create_connection((host, 1965), timeout=8) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ss:
                    notafter = ss.getpeercert()["notAfter"]
                    n = datetime.strptime(nothafter, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                    days = (n - datetime.now(timezone.utc)).days
                    if days < 21:
                        out.append(F("tls-expiry", "tls", "high" if days < 8 else "medium",
                                     f"gemini TLS cert expires in {days} days",
                                     f"notAfter {notafter}", "fix: renew cert now"))
                    elif days < 45:
                        out.append(F("tls-expiry", "tls", "info",
                                     f"gemini TLS cert expires in {days} days",
                                     f"notAfter {notafter}", "fix: renewal window approaching"))
        except Exception:  # noqa: BLE001, S110
            out.append(F("gmi-tls", "tls", "info", "Gemini TLS cert unverifiable",
                         "strict verify failed (self-signed capsule?)",
                         "fix: fine for gmi; consider a real cert for browsers"))
    return out


def run_probes(rec) -> list:
    """rec: Recon object. Returns list of findings."""
    if rec.content_type == "text/gemini":
        return _gemini_probes(rec)
    out = []
    client = httpx.Client(follow_redirects=True, timeout=12.0, headers={"User-Agent": UA})
    base = rec.origin()

    # --- P1: leaks via well-known probes already in recon ---
    for path, info in rec.wellknown.items():
        if path in LEAK_PATHS and info["status"] == 200 and info["len"] > 0:
            sev, title, fix = LEAK_PATHS[path]
            out.append(F(f"leak-{path.replace('/', '-')}", "leaks", sev, title,
                         f"{base}/{path} → 200 ({info['len']} bytes): {info['snippet'][:120]!r}", fix))
        elif path in ("llms.txt", ".well-known/agent.json", ".well-known/agent-card.json",
                      "ai.txt", "security.txt") and info["status"] == 200:
            out.append(F(f"ai-{path.split('/')[-1]}", "ai-surface", "info",
                         f"AI-facing file present: {path}",
                         f"{base}/{path} → 200", "fix: keep it updated — agents read this"))

    # --- P2: security headers ---
    h = {k.lower(): v for k, v in rec.headers.items()}
    header_checks = [
        ("content-security-policy", "CSP missing", "medium",
         "fix: add Content-Security-Policy header"),
        ("strict-transport-security", "HSTS missing", "medium",
         "fix: add Strict-Transport-Security: max-age=31536000; includeSubDomains"),
        ("x-content-type-options", "X-Content-Type-Options missing", "low",
         "fix: add X-Content-Type-Options: nosniff"),
        ("referrer-policy", "Referrer-Policy missing", "low",
         "fix: add Referrer-Policy: strict-origin-when-cross-origin"),
    ]
    for hk, title, sev, fix in header_checks:
        if hk not in h:
            out.append(F(f"hdr-{hk}", "headers", sev, title, f"header {hk!r} absent", fix))
    if "x-frame-options" not in h and "content-security-policy" in h and "frame-ancestors" not in h["content-security-policy"].lower():
        out.append(F("hdr-xfo", "headers", "low", "X-Frame-Options missing (and no CSP frame-ancestors)",
                     "clickjacking surface", "fix: add X-Frame-Options: SAMEORIGIN"))

    # --- P3: CORS wide open ---
    acao = h.get("access-control-allow-origin", "")
    if acao == "*":
        creds = "access-control-allow-credentials: true" in h
        out.append(F("cors-star", "cors", "medium" if creds else "low",
                     "CORS allows any origin", f"Access-Control-Allow-Origin: * (credentials: {creds})",
                     "fix: restrict to known origins" if not creds else "fix: wildcard + credentials is dangerous"))

    # --- P4: version disclosure ---
    for hk in ("server", "x-powered-by"):
        v = h.get(hk, "")
        if re.search(r"\d+\.\d+", v):
            out.append(F(f"disclose-{hk}", "disclosure", "low", f"Version disclosed via {hk}",
                         f"{hk}: {v}", "fix: strip version (server-tokens / powered-by off)"))

    # --- P5: reflected XSS (query probe) ---
    probe_url = rec.final_url or rec.url
    token = "f0rgeX7"
    xss = f"{token}<svg/onload=alert(1)>"
    sep = "&" if "?" in probe_url else "?"
    r = _get(probe_url + sep + "forge=" + xss, client)
    if r is not None and r.status_code == 200 and "<svg/onload=alert(1)>" in r.text:
        out.append(F("xss-reflect", "injection", "high", "Reflected unescaped HTML in query param",
                     f"?forge={token}<svg/onload=alert(1)> echoed raw into the page",
                     "fix: escape output (or set CSP)"))
    elif r is not None and r.status_code == 200 and f"{token}<" in r.text:
        out.append(F("xss-reflect-partial", "injection", "medium", "Query param reflected (partially escaped?)",
                     f"marker {token} echoed; svg tag not raw",
                     "fix: verify escaping covers all sinks"))

    # --- P6: open redirect ---
    evil = "https://evil.example.forge/"
    for p in REDIRECT_PARAMS:
        sep = "&" if "?" in probe_url else "?"
        r = _get(probe_url + sep + p + "=" + evil, client)
        if r is not None and r.status_code in (301, 302, 303, 307, 308):
            loc = r.headers.get("location", "")
            if loc.startswith(evil) or urlparse(loc).netloc == "evil.example.forge":
                out.append(F(f"redirect-{p}", "redirect", "medium", f"Open redirect via ?{p}=",
                             f"?{p}={evil} → {r.status_code} Location: {loc[:80]}",
                             "fix: validate redirect targets against an allowlist"))
                break

    # --- P7: cookie flags ---
    for c in rec.cookies:
        missing = [k for k, v in c["flags"].items() if k != "samesite" and not v]
        if missing and c["flags"].get("samesite") is None:
            out.append(F(f"cookie-{c['name']}", "cookies", "low",
                         f"Cookie {c['name']!r} missing flags", f"missing: {', '.join(missing + ['samesite'])}",
                         "fix: set HttpOnly/Secure/SameSite=Lax"))
        elif missing:
            out.append(F(f"cookie-{c['name']}", "cookies", "info",
                         f"Cookie {c['name']!r} missing flags", f"missing: {', '.join(missing)}",
                         "fix: set HttpOnly/Secure"))

    # --- P8: directory listing ---
    if rec.body and re.search(r"<title>\s*Index of /", rec.body, re.I):
        out.append(F("dirlist", "info-leak", "low", "Directory listing enabled",
                     "Index of / page served", "fix: Indexes off, add index.html"))

    # --- P9: robots / sitemap ---
    rob = rec.wellknown.get("robots.txt", {})
    sm = rec.wellknown.get("sitemap.xml", {})
    if rob.get("status") != 200:
        out.append(F("robots-missing", "hygiene", "info", "No robots.txt",
                     f"status {rob.get('status')}", "fix: add robots.txt (point at sitemap)"))
    if sm.get("status") != 200:
        out.append(F("sitemap-missing", "hygiene", "info", "No sitemap.xml",
                     f"status {sm.get('status')}", "fix: add sitemap.xml"))
    else:
        dis = re.findall(r"Disallow:\s*(\S+)", rob.get("snippet", "") or "")
        secrets = [d for d in dis if re.search(r"(admin|private|internal|staging|tmp|backup|\.env)", d, re.I)]
        if secrets:
            out.append(F("robots-secrets", "hygiene", "low", "robots.txt Disallow hints at hidden areas",
                         f"disallowed paths: {secrets[:6]}", "fix: fine — just remember they exist"))

    # --- P10: TLS cert expiry ---
    p = urlparse(rec.final_url or rec.url)
    if p.scheme == "https":
        try:
            import ssl
            import socket
            ctx = ssl.create_default_context()
            with socket.create_connection((p.hostname, 443), timeout=8) as sock:
                with ctx.wrap_socket(sock, server_hostname=p.hostname) as ss:
                    cert = ss.getpeercert()
                    notafter = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                    days = (notafter - datetime.now(timezone.utc)).days
                    if days < 21:
                        out.append(F("tls-expiry", "tls", "high" if days < 8 else "medium",
                                     f"TLS cert expires in {days} days", f"notAfter {cert['notAfter']}",
                                     "fix: renew cert now"))
                    elif days < 45:
                        out.append(F("tls-expiry", "tls", "info", f"TLS cert expires in {days} days",
                                     f"notAfter {cert['notAfter']}", "fix: renewal window approaching"))
        except Exception:  # noqa: BLE001, S110
            pass

    # --- P11: http only / no https ---
    if p.scheme == "http" and p.hostname not in ("127.0.0.1", "localhost", "ts.net"):
        r = _get(urlunparse(p._replace(scheme="https")), client)
        if r is None:
            out.append(F("no-tls", "tls", "medium", "No HTTPS", "https:// probe failed",
                         "fix: put TLS in front (caddy/tailscale serve/CF)"))

    # --- P12: forms without CSRF-ish signals ---
    for f in rec.forms:
        if f["method"] == "POST" and not any(i["name"].lower() in
                                             ("csrf", "csrfmiddlewaretoken", "authenticity_token", "_token", "token")
                                             for i in f["inputs"]):
            out.append(F(f"form-{f['action'][:40] or 'anon'}", "forms", "low",
                         "POST form without visible CSRF token",
                         f"action={f['action']!r} inputs={[i['name'] for i in f['inputs']][:8]}",
                         "fix: add CSRF token (or verify SameSite cookie protects it)"))
            break  # one is enough

    client.close()
    out.sort(key=lambda f: (-SEV_ORDER[f["severity"]], f["id"]))
    return out


def score(findings: list) -> int:
    pen = {"high": 15, "medium": 7, "low": 3, "info": 1}
    s = 100 - sum(pen[f["severity"]] for f in findings)
    return max(0, min(100, s))