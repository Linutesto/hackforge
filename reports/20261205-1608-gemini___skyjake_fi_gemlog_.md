# forge report — gemini://skyjake.fi/gemlog/

*2026-12-05 16:08 · forge score **98/100** · 8741 ms · status 20*

**Title:** # skyjake · **Server:** skyjake.fi · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://skyjake.fi/gemlog/ → 20 text/gemini, 875 bytes, 0 internal + 0 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ❓ **gemini-root-and-wellknown** — INCONCLUSIVE (value: low)  
  hypothesis: The capsule root (gemini://skyjake.fi/) and well-known paths like /gemini/.well-known/ or /.well-known/ may expose additional content or redirect to the gemlog.  
  verdict: verdict failed: Server disconnected without sending a response.  

  ```
  EV: / -> error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  EV: /.well-known/ -> error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  EV: /gemini/.well-known/ -> error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  ```

- ❌ **gemini-redirect-follow** — NOT_REPRODUCED (value: low)  
  hypothesis: gemini://skyjake.fi/gemlog/ with status 20 may have sibling paths (e.g., /gemlog/index or /gemlog/rss) that return 30 redirect or 59/60 permanent-redirect, revealing a canonical or alternate entry point.  
  verdict: All five paths failed at the TLS handshake (SNI mismatch / timeout), so no status codes or redirect behavior were observed for any sibling path.  

  ```
  EV: /gemlog -> error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  EV: /gemlog/index -> error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  EV: /gemlog/index.gmi -> error: _ssl.c:1067: The handshake operation timed out
  EV: /gemlog.atom -> error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  EV: /gemlog.rss -> error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  ```

- ❌ **tls-cert-details** — NOT_REPRODUCED (value: low)  
  hypothesis: The self-signed or unverifiable certificate may reveal issuer, expiry, and SANs that hint at the hosting setup (e.g., Let's Encrypt vs custom CA vs self-signed with a specific CN).  
  verdict: TLS handshake failed with TLSV1_UNRECOGNIZED_NAME (SNI mismatch on port 1965), so no certificate was retrieved to inspect.  

  ```
  EV: TLS cert error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  ```

- ❌ **gemini-body-link-extraction** — NOT_REPRODUCED (value: none)  
  hypothesis: The 875-byte body has 0 internal links detected by recon, but may contain gemini:// links or => directives that recon's parser missed (e.g., relative links, links with spaces, or non-standard syntax).  
  verdict: SSL handshake failed (TLSV1_UNRECOGNIZED_NAME) so no body was fetched and no links could be extracted or compared against recon's findings.  

  ```
  EV: error: [SSL: TLSV1_UNRECOGNIZED_NAME] tlsv1 unrecognized name (_ssl.c:1085)
  ```

- ✅ **http-port-80-443-fallback** — REPRODUCED (value: medium)  
  hypothesis: skyjake.fi may also serve HTTP on port 80 or 443 with a different response (e.g., a web version, redirect, or info page), which would reveal a dual-protocol setup.  
  verdict: HTTP 80 returns 301 redirect to HTTPS (Apache/2.4.52 Ubuntu), HTTPS 443 serves Mastodon (200, 38KB HTML) — dual-protocol setup confirmed with distinct server identities per port.  

  ```
  EV: http://skyjake.fi/ -> 301 server=Apache/2.4.52 (Ubuntu) location=https://skyjake.fi/ ct=text/html; charset=iso-8859-1 len=303
  EV: https://skyjake.fi/ -> 200 server=Mastodon location=? ct=text/html; charset=utf-8 len=38951
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
