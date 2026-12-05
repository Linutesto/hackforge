"""Recon: fetch a target, fingerprint it, map its surface."""
import re
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

import httpx

from . import gemini

UA = "hackforge/0.1 (+local autonomous scan; qwen4 on fedora workstation)"
WELL_KNOWN = [
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
    "llms-full.txt",
    "ai.txt",
    "security.txt",
    "humans.txt",
    ".well-known/agent.json",
    ".well-known/agent-card.json",
    ".well-known/ai-plugin.json",
    ".well-known/mcp.json",
    ".env",
    ".git/config",
    ".git/HEAD",
]

FINGERPRINTS = {
    "wordpress": [r"wp-content", r"wp-includes", r"wordpress"],
    "nextjs": [r"_next/", r"__NEXT_DATA__"],
    "nuxt": [r"_nuxt/", r"__NUXT__"],
    "astro": [r"astro/island", r"_astro/"],
    "svelte": [r"svelte/[A-Za-z0-9_]+\.js", r"__svelte"],
    "react": [r"react(\.prod|\.development)?(\.min)?\.js", r"data-reactroot", r"__NEXT_DATA__.*react"],
    "vue": [r"vue(\.min)?\.js", r"data-v-app", r"__VUE__"],
    "jquery": [r"jquery(\.min)?\.js"],
    "tailwind": [r"tailwind"],
    "cloudflare": [r"cloudflare", r"cf-ray"],
    "wix": [r"wix\.com", r"wixstatic"],
    "squarespace": [r"squarespace"],
    "framer": [r"framer"],
    "bubble": [r"bubble\.io"],
    "notion": [r"notion\.so"],
    "ghost": [r"ghost/", r"ghost\.io"],
    "django": [r"csrftoken", r"django"],
    "express": [r"x-powered-by:\s*express"],
    "golang": [r"x-powered-by:\s*golang"],
    "php": [r"\.php\?", r"x-powered-by:\s*php"],
}


@dataclass
class Recon:
    url: str
    status: int = 0
    final_url: str = ""
    elapsed_ms: int = 0
    headers: dict = field(default_factory=dict)
    server: str = ""
    title: str = ""
    tech: list = field(default_factory=list)
    content_type: str = ""
    body_len: int = 0
    links_internal: list = field(default_factory=list)
    links_external: list = field(default_factory=list)
    forms: list = field(default_factory=list)
    cookies: list = field(default_factory=list)  # {name, flags:{httponly,secure,samesite}}
    wellknown: dict = field(default_factory=dict)  # path -> {status, snippet}
    body: str = ""

    def host(self) -> str:
        return urlparse(self.final_url or self.url).netloc

    def origin(self) -> str:
        p = urlparse(self.final_url or self.url)
        return f"{p.scheme}://{p.netloc}"

    def summary(self) -> dict:
        return {
            "url": self.final_url or self.url,
            "status": self.status,
            "title": self.title,
            "server": self.server,
            "tech": self.tech,
            "content_type": self.content_type,
            "body_len": self.body_len,
            "links_internal": len(self.links_internal),
            "links_external": self.links_external[:20],
            "forms": self.forms[:10],
            "cookies": self.cookies,
            "wellknown": {k: v["status"] for k, v in self.wellknown.items()},
            "wellknown_snippets": {
                k: v["snippet"][:200] for k, v in self.wellknown.items()
                if v["status"] == 200 and k in ("llms.txt", ".well-known/agent.json",
                                                ".well-known/agent-card.json", "ai.txt")
            },
            "headers_of_interest": {
                k: v for k, v in self.headers.items()
                if k.lower() in ("server", "x-powered-by", "content-security-policy",
                                 "strict-transport-security", "x-frame-options",
                                 "access-control-allow-origin", "via", "x-vercel-id",
                                 "x-served-by")
            },
        }


def _fingerprint(text: str, headers: dict) -> list:
    hay = (text + "\n" + "\n".join(f"{k}: {v}" for k, v in headers.items())).lower()
    found = []
    for name, pats in FINGERPRINTS.items():
        if any(re.search(p, hay) for p in pats):
            found.append(name)
    return found


def _parse_forms(html: str) -> list:
    forms = []
    for m in re.finditer(r"<form\b[^>]*>(.*?)</form>", html, re.I | re.S):
        tag = m.group(0)[: m.group(0).find(">") + 1]
        action = re.search(r'action=["\']([^"\']*)', tag, re.I)
        method = re.search(r'method=["\']?(\w+)', tag, re.I)
        inputs = []
        for im in re.finditer(r"<(?:input|textarea|select)\b[^>]*>", m.group(1), re.I):
            it = im.group(0)
            name = re.search(r'name=["\']([^"\']*)', it, re.I)
            typ = re.search(r'type=["\']([^"\']*)', it, re.I)
            inputs.append({"name": name.group(1) if name else "",
                           "type": typ.group(1).lower() if typ else "text"})
        forms.append({"action": action.group(1) if action else "",
                      "method": (method.group(1) if method else "get").upper(),
                      "inputs": inputs[:15]})
    return forms


def _parse_cookies(resp: httpx.Response) -> list:
    out = []
    for raw in resp.headers.get_list("set-cookie"):
        name = raw.split("=")[0].strip()
        low = raw.lower()
        out.append({"name": name,
                    "flags": {"httponly": "httponly" in low,
                              "secure": "secure" in low,
                              "samesite": re.search(r"samesite=(\w+)", raw, re.I).group(1).lower()
                              if re.search(r"samesite=(\w+)", raw, re.I) else None}})
    return out


def _recon_gemini(url: str, timeout: float) -> Recon:
    """gemini:// target: fetch the capsule over TLS :1965 and build a Recon
    whose body is gemtext. No headers/cookies/forms on gemini — the HTTP-only
    probes degrade gracefully on those empties."""
    r = gemini.fetch(url, timeout=max(timeout, 10.0))
    rec = Recon(url=url, status=r.status, final_url=r.final_url or url,
                content_type="text/gemini")
    rec.server = urlparse(r.final_url or url).hostname or ""
    rec.body = r.body[:400_000]
    rec.body_len = len(r.body)
    rec.elapsed_ms = r.elapsed_ms
    if r.error:
        rec.title = f"[gemini error] {r.error[:80]}"
        return rec
    # title: first `=> ` link label, else first non-empty line
    title = ""
    for line in r.body.splitlines():
        s = line.strip()
        if s.startswith("=>"):
            parts = s.split(None, 1)
            if len(parts) > 1 and parts[1].strip():
                title = parts[1].strip()
                break
            continue
        if s:
            title = s
            break
    rec.title = title[:200]
    # links: `=> url label` — internal same-host paths vs external origins
    internal, external = set(), set()
    base_host = urlparse(r.final_url or url).netloc
    for target, label in gemini.links(r.body, r.final_url or url):
        p = urlparse(target)
        if p.scheme == "gemini://":
            if p.netloc == base_host:
                internal.add(target)
            else:
                external.add(f"{p.scheme}://{p.netloc}/")
        else:  # gemtext may link out to plain web too
            external.add(f"{p.scheme}://{p.netloc}/")
    rec.links_internal = sorted(internal)[:60]
    rec.links_external = sorted(external)[:60]
    return rec


def recon(url: str, timeout: float = 15.0) -> Recon:
    if url.startswith("gemini://"):
        return _recon_gemini(url, timeout)
    if not re.match(r"^https?://", url):
        url = "https://" + url
    rec = Recon(url=url)
    client = httpx.Client(follow_redirects=True, timeout=timeout, headers={"User-Agent": UA})
    try:
        r = client.get(url)
        rec.status = r.status_code
        rec.final_url = str(r.url)
        rec.elapsed_ms = int(r.elapsed.total_seconds() * 1000)
        rec.headers = dict(r.headers)
        rec.server = r.headers.get("server", "")
        rec.content_type = r.headers.get("content-type", "")
        rec.cookies = _parse_cookies(r)
        html = r.text if "html" in rec.content_type or "xml" in rec.content_type else ""
        rec.body = html[:400_000]
        rec.body_len = len(r.content)
        if html:
            tm = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
            rec.title = re.sub(r"\s+", " ", tm.group(1)).strip()[:200] if tm else ""
            rec.tech = _fingerprint(html, rec.headers)
            base = rec.origin()
            internal, external = set(), set()
            for m in re.finditer(r'(?:href|src|action)=["\']([^"\'#]+)["\']', html):
                absu = urljoin(base + "/", m.group(1))
                if not absu.startswith(("http://", "https://")):
                    continue
                p = urlparse(absu)
                if not p.path or p.path in ("/",):
                    continue
                if p.netloc == urlparse(base).netloc:
                    internal.add(f"{p.scheme}://{p.netloc}{p.path}" if p.path != "/" else f"{p.scheme}://{p.netloc}/")
                else:
                    external.add(f"{p.scheme}://{p.netloc}/")
            rec.links_internal = sorted(internal)[:60]
            rec.links_external = sorted(external)[:60]
            rec.forms = _parse_forms(html)
    finally:
        client.close()

    # well-known probes
    base = rec.origin()
    for path in WELL_KNOWN:
        try:
            wk = client.get(urljoin(base + "/", path), timeout=min(timeout, 10.0))
            snippet = (wk.text or "")[:400]
            rec.wellknown[path] = {"status": wk.status_code, "snippet": snippet,
                                   "len": len(wk.content)}
        except Exception as e:  # noqa: BLE001
            rec.wellknown[path] = {"status": -1, "snippet": str(e)[:120], "len": 0}
    return rec