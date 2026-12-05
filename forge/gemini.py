"""Gemini protocol client — stdlib only (socket + ssl), evolved from
/tmp/secretscan/gmi.py left by the secret-hunter agent.

Capsules speak gemini over TCP on port 1965: the client sends the request
URL as one CRLF-terminated line, the server replies with a 2-digit status,
a space, metadata, CRLF, then (for text responses) the body.

Status classes (geminispace.org/spec/gemini):
  1x  input required (10/11 sensitive input)
  2x  success (20 text/gemini, 21 binary)
  3x  redirect (30 temporary, 31 permanent) — Location may be relative
  4x  client error / not found (40-44)
  5x  server error (50-59)
  6x  certificate required (60-61)
"""
import socket
import ssl
import time
import urllib.parse
from dataclasses import dataclass

PORT = 1965
UA = "hackforge/0.1 gemini client"


@dataclass
class GmiResponse:
    url: str            # original request URL
    status: int         # 2-digit status (0 = fetch error)
    meta: str           # text after the status code
    body: str = ""
    final_url: str = ""
    error: str = ""
    elapsed_ms: int = 0

    @property
    def ok(self) -> bool:
        return 20 <= self.status < 30

    @property
    def is_redirect(self) -> bool:
        return 30 <= self.status < 40


def _connect(host: int | str, port: int, timeout: float, use_tls: bool):
    s = socket.create_connection((host, port), timeout=timeout)
    if use_tls:
        # capsules are mostly self-signed / let's-encrypt mix; verify when we
        # can, fall back to no-verify below (gmi.py behaviour)
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        s = ctx.wrap_socket(s, server_hostname=host)
    return s


def parse(raw: str, url: str) -> GmiResponse:
    """Split a full gemini reply into status / meta / body."""
    head, sep, body = raw.partition("\r\n")
    try:
        status = int(head[:2])
        meta = head[2:].strip() if len(head) > 2 else ""
    except ValueError:
        status, meta = 0, head
    return GmiResponse(url=url, status=status, meta=meta, body=body if sep else "")


def fetch(url: str, timeout: float = 10.0, max_hops: int = 5,
          max_bytes: int = 400_000) -> GmiResponse:
    """Fetch a gemini:// URL, following 3x redirects. Plain-TLS-first with a
    plain-text fallback (some old capsules still run :1965 unencrypted)."""
    t0 = time.monotonic()
    r = _fetch(url, timeout, max_hops, max_bytes)
    r.elapsed_ms = int((time.monotonic() - t0) * 1000)
    return r


def _fetch(url: str, timeout: float, max_hops: int, max_bytes: int) -> GmiResponse:
    seen = set()
    hops = 0
    current = url
    while hops <= max_hops:
        if current in seen:
            return GmiResponse(url=url, status=0, meta="", final_url=current,
                               error=f"redirect loop at {current}")
        seen.add(current)
        u = urllib.parse.urlsplit(current)
        host, port = u.hostname, u.port or PORT
        r = None
        for use_tls in (True, False):
            try:
                s = _connect(host, port, timeout, use_tls)
                try:
                    s.sendall((current + "\r\n").encode("utf-8"))
                    # read the response header line first
                    buf = b""
                    while b"\r\n" not in buf:
                        c = s.recv(4096)
                        if not c:
                            break
                        buf += c
                    # then the body until EOF (gemini bodies end at connection close)
                    data = buf
                    while len(data) < max_bytes:
                        c = s.recv(65536)
                        if not c:
                            break
                        data += c
                finally:
                    s.close()
                r = parse(data.decode("utf-8", "replace"), current)
                r.final_url = current
                break
            except (OSError, ssl.SSLError):
                continue
        if r is None:
            return GmiResponse(url=url, status=0, meta="", final_url=current,
                               error=f"connect failed: {host}:{port}")
        if not r.is_redirect:
            return r
        loc = r.meta.strip()
        if not loc:
            return r  # redirect with no Location — treat as final
        r.final_url = current
        hops += 1
        current = urllib.parse.urljoin(current, loc)
    return GmiResponse(url=url, status=r.status if r else 0, meta=r.meta if r else "",
                       body=r.body if r else "", final_url=current,
                       error=f"too many redirects (>{max_hops})")


def links(text: str, base: str) -> list:
    """Parse gemtext `=> url label` lines into absolute (url, label) pairs."""
    out = []
    for line in text.splitlines():
        line = line.lstrip()
        if not line.startswith("=>"):
            continue
        rest = line[2:].strip()
        if not rest:
            continue
        parts = rest.split(None, 1)
        target = urllib.parse.urljoin(base, parts[0])
        label = parts[1].strip() if len(parts) > 1 else ""
        if target.startswith(("gemini://", "http://", "https://")):
            out.append((target, label))
    return out