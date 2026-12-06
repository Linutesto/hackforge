# forge report — gemini://tobykurien.com/

*2026-12-05 16:17 · forge score **98/100** · 2019 ms · status 20*

**Title:** ```Toby Kurien in stylized ascii text · **Server:** tobykurien.com · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://tobykurien.com/ → 20 text/gemini, 3857 bytes, 0 internal + 3 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ❌ **http-gateway-redirect** — NOT_REPRODUCED (value: low)  
  hypothesis: Port 80 serves an HTTP→Gemini redirect (301/302) or a full HTML page, revealing a gateway layer with its own surface.  
  verdict: Port 80 is a plain HTTP→HTTPS 301 redirect, not a Gemini redirect; no gateway layer or extra surface revealed.  

  ```
  EV: http → 301 loc=https://tobykurien.com/ ct=-
  EV: https → 200 loc=- ct=text/html
  ```

- ✅ **cert-selfsigned-detail** — REPRODUCED (value: medium)  
  hypothesis: The TLS certificate is self-signed or expired; extracting issuer, CN, and validity dates reveals whether it's Let's Encrypt, a custom CA, or a stale cert.  
  verdict: TLS handshake succeeds but cert is self-signed (not Let's Encrypt); CERT_OPTIONAL still fails verification, confirming a custom/self-signed CA with no parsed subject/issuer details available.  

  ```
  EV: peercert dict keys: empty (CERT_NONE)
  EV: cert probe error: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed certificate (_ssl.c:1085)
  ```

- ❌ **hidden-gemini-paths** — NOT_REPRODUCED (value: low)  
  hypothesis: Common Gemini paths (/index, /blog, /feed, /about, /.well-known/gemini) return 20 or redirect, exposing content not linked from the root.  
  verdict: Only /index.gmi returned 20; all other guessed paths returned 51 Not found, so no hidden content was exposed beyond the root.  

  ```
  EV: /index.gmi → 20 text/gemini; lang=en
  EV: /blog → 51 Not found!
  EV: /feed → 51 Not found!
  EV: /about → 51 Not found!
  EV: /.well-known/gemini → 51 Not found!
  EV: /atom.xml → 51 Not found!
  EV: /rss → 51 Not found!
  EV: /notes → 51 Not found!
  ```

- ❌ **gemini-well-known-resources** — NOT_REPRODUCED (value: low)  
  hypothesis: The capsule serves /.well-known/gemini-host-meta or /.well-known/change-password or similar Gemini-specific well-known files.  
  verdict: All five /.well-known/ paths returned status 51 (Not found), confirming no Gemini-specific well-known files are served.  

  ```
  EV: /.well-known/gemini-host-meta → 51 Not found!
  EV: /.well-known/change-password → 51 Not found!
  EV: /.well-known/nodeinfo → 51 Not found!
  EV: /.well-known/ → 51 Not found!
  EV: /.well-known/gemini → 51 Not found!
  ```

- ✅ **https-html-parity** — REPRODUCED (value: medium)  
  hypothesis: The HTTPS site at tobykurien.com serves a full HTML version of the capsule (possibly Hugo/Jekyll) with additional pages, feeds, or API routes not visible in Gemini.  
  verdict: HTTPS root returns 200 with 20 KB of HTML containing internal nav links (/contact, /cv, /digital-declutter, /war-on-doomscrolling, tag/category pages) not visible in Gemini, confirming a richer web pr  

  ```
  EV: HTTPS root → 200 ct=text/html len=20470
  EV: internal links: ['/digital-declutter', '/contact', '/theme/css/oxygen.css', '/tag/apps', '/tag/startup', '/the-anti-consumerist-lifestyle/', '/category/articles', '/category/microblog', '/theme/css/ubuntu_condensed.css', '/cv', '/war-on-doomscrolling', '/tag/diy', '/tag/photo', '/strap/']
  EV: /sitemap.xml → 404 ct=text/html
  EV: /feed.xml → 404 ct=text/html
  EV: /atom.xml → 404 ct=text/html
  EV: /rss.xml → 404 ct=text/html
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
