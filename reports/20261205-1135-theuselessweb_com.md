# forge report — https://theuselessweb.com

*2026-12-05 11:35 · forge score **85/100** · 872 ms · status 200*

**Title:** The Useless Web · **Server:** Netlify · **Tech:** —


## Probe findings

- 🟠 **[MEDIUM] CSP missing**  
  headers: header 'content-security-policy' absent  
  → fix: add Content-Security-Policy header

- 🟡 **[LOW] Referrer-Policy missing**  
  headers: header 'referrer-policy' absent  
  → fix: add Referrer-Policy: strict-origin-when-cross-origin

- 🟡 **[LOW] X-Content-Type-Options missing**  
  headers: header 'x-content-type-options' absent  
  → fix: add X-Content-Type-Options: nosniff

- ⚪ **[INFO] No robots.txt**  
  hygiene: status -1  
  → fix: add robots.txt (point at sitemap)

- ⚪ **[INFO] No sitemap.xml**  
  hygiene: status -1  
  → fix: add sitemap.xml


## Attack reproductions (Qwen4 → sandbox)

- ❌ **netlify-open-redirects** — NOT_REPRODUCED (value: low)  
  hypothesis: Netlify may expose open-redirect or path-normalization quirks via query parameters or trailing-slash tricks that leak internal routing.  
  verdict: No open-redirect or path-normalization quirks found; all probes returned plain 200/404 with no Location headers or unexpected bodies.  

  ```
  EV: / -> 200 loc=- len=6220
  EV: // -> 200 loc=- len=6220
  EV: /.netlify/ -> 404 loc=- len=3437
  EV: /?redirect=https://evil.com -> 200 loc=- len=6220
  EV: /index.html -> 200 loc=- len=6220
  EV: /%2e/ -> 404 loc=- len=0
  EV: /_redirects -> 404 loc=- len=3437
  ```

- ❌ **netlify-functions-api** — NOT_REPRODUCED (value: low)  
  hypothesis: Netlify Functions or edge middleware may be reachable at /.netlify/functions/* or /api/* even though recon found no forms or API links.  
  verdict: All six Netlify function/API paths returned 404 with identical SPA fallback HTML (3437 bytes), indicating no active functions or API routes are deployed.  

  ```
  EV: /api/ -> 404 ct=text/html; charset=utf-8 len=3437
  EV: /api/v1/ -> 404 ct=text/html; charset=utf-8 len=3437
  EV: /.netlify/functions/ -> 404 ct=text/html; charset=utf-8 len=3437
  EV: /.netlify/identity/ -> 404 ct=text/html; charset=utf-8 len=3437
  EV: /.netlify/edge-functions/ -> 404 ct=text/html; charset=utf-8 len=3437
  EV: /.netlify/builds/ -> 404 ct=text/html; charset=utf-8 len=3437
  ```

- ❓ **verbose-error-body** — INCONCLUSIVE (value: none)  
  hypothesis: Requesting a deeply nested or malformed path may return a Netlify-specific error page (not the SPA index) that leaks stack or build info.  
  verdict: Script failed with a SyntaxError (missing except/finally block) so no HTTP requests were actually made; no evidence to confirm or deny the hypothesis.  

- ❌ **x-xss-protection-and-headers** — NOT_REPRODUCED (value: medium)  
  hypothesis: Netlify may set additional security headers (X-Frame-Options, Permissions-Policy, X-XSS-Protection) that were not in the initial recon snapshot.  
  verdict: All seven security headers are missing — Netlify is not setting any of the hypothesized additional headers, confirming a sparse security-header posture.  

  ```
  EV: x-frame-options: <missing>
  EV: permissions-policy: <missing>
  EV: x-xss-protection: <missing>
  EV: access-control-allow-origin: <missing>
  EV: content-security-policy: <missing>
  EV: cross-origin-opener-policy: <missing>
  EV: cross-origin-embedder-policy: <missing>
  ```

- ❓ **netlify-identity-exposed** — INCONCLUSIVE (value: none)  
  hypothesis: Netlify Identity widget endpoints may be live at /.netlify/identity/* even without a visible login form, returning JSON user/session data.  
  verdict: Script failed with a SyntaxError (missing except/finally block), so no endpoints were actually probed.  


## Fixes

1. add Content-Security-Policy header

2. add Referrer-Policy: strict-origin-when-cross-origin

3. add X-Content-Type-Options: nosniff

4. add robots.txt (point at sitemap)

5. add sitemap.xml
