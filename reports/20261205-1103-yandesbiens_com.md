# forge report — https://yandesbiens.com

*2026-12-05 11:03 · forge score **92/100** · 275 ms · status 200*

**Title:** yan desbiens — AI systems builder · **Server:** cloudflare · **Tech:** astro, cloudflare


Forms: 2 — `POST /api/subscribe` (email, website); `POST /api/subscribe` (email, website)


## Probe findings

- 🟡 **[LOW] CORS allows any origin**  
  cors: Access-Control-Allow-Origin: * (credentials: False)  
  → fix: restrict to known origins

- 🟡 **[LOW] POST form without visible CSRF token**  
  forms: action='/api/subscribe' inputs=['email', 'website']  
  → fix: add CSRF token (or verify SameSite cookie protects it)

- ⚪ **[INFO] No robots.txt**  
  hygiene: status -1  
  → fix: add robots.txt (point at sitemap)

- ⚪ **[INFO] No sitemap.xml**  
  hygiene: status -1  
  → fix: add sitemap.xml


## Attack reproductions (Qwen4 → sandbox)

- ❌ **form-honeypot-bypass** — NOT_REPRODUCED (value: low)  
  hypothesis: The 'website' hidden input is a honeypot; submitting a non-empty value should silently reject or alter the response, revealing bot-filtering logic.  
  verdict: Both requests returned identical 400 responses (len=34), showing no divergence between empty and filled honeypot fields — the honeypot is inert or the endpoint rejects both for the same reason (likely  

  ```
  EV: empty-website: 400 len=34
  EV: honey-website: 400 len=34
  EV: NO DIVERGENCE: honeypot may be inert or server-side only
  ```

- ❌ **api-subscribe-method-probe** — NOT_REPRODUCED (value: low)  
  hypothesis: GET, PUT, DELETE, and OPTIONS on /api/subscribe will return 405 or expose allowed methods via an Allow header, revealing the full API surface.  
  verdict: No Allow header on any 405 response; only GET returns 200 while OPTIONS/PUT/DELETE/PATCH return bare 405s with no method disclosure, so the API surface is not revealed via headers.  

  ```
  EV: OPTIONS: 405 allow=—
  EV: GET: 200 allow=—
  EV: PUT: 405 allow=—
  EV: DELETE: 405 allow=—
  EV: PATCH: 405 allow=—
  ```

- ❌ **verbose-error-triggering** — NOT_REPRODUCED (value: low)  
  hypothesis: Sending a malformed content-type or bad payload to /api/subscribe will trigger a verbose error body (stack trace or debug JSON) rather than a generic 400/500.  
  verdict: All three cases returned terse JSON bodies (generic 400 or plain 200) with no stack traces, debug fields, or verbose error details.  

  ```
  EV: bad-json: 400 | {"ok":false,"error":"bad request"}
  EV: no-ct: 200 | {"ok":true}
  EV: wrong-type: 200 | {"ok":true}
  ```

- ✅ **internal-link-enumeration** — REPRODUCED (value: low)  
  hypothesis: The 32 internal links include paths not in wellknown probes (e.g., /blog, /api, /admin, /projects) that may expose additional API endpoints or auth-gated pages.  
  verdict: 28 unique internal links found; several paths (/research, /blog, /newsletter, /graph, /status, /timeline, /cite) return 308 redirects (likely trailing-slash or canonical redirects), and 9 project page  

  ```
  EV: /rss.xml: 200 len=7430
  EV: /rss/benchmarks.xml: 200 len=2933
  EV: /rss/research.xml: 200 len=6548
  EV: /rss/newsletter.xml: 200 len=1483
  EV: /sitemap-index.xml: 200 len=186
  EV: /favicon.svg: 200 len=325
  EV: /_astro/_slug_.BzjtrXTX.css: 200 len=41417
  EV: /_astro/index.BACXILpZ.css: 200 len=4442
  ```

- ❌ **cors-credentialed-requests** — NOT_REPRODUCED (value: low)  
  hypothesis: Despite ACAO:* the server may still accept or reflect credentials on /api/subscribe, or a preflight with custom headers (X-Requested-With, Authorization) may unlock a different response.  
  verdict: Preflight returns 405 (OPTIONS not allowed), no ACA-Credentials header appears, and ACAO remains wildcard — custom headers and credentials unlock nothing different.  

  ```
  EV: access-control-allow-origin: *
  EV: preflight status: 405
  EV: credentialed GET: 200 ACAO=*
  ```


## Fixes

1. restrict to known origins

2. add CSRF token (or verify SameSite cookie protects it)

3. add robots.txt (point at sitemap)

4. add sitemap.xml
