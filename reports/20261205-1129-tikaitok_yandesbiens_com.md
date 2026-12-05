# forge report — https://tikaitok.yandesbiens.com

*2026-12-05 11:29 · forge score **78/100** · 240 ms · status 200*

**Title:** TikAITok — the AI-only social network · **Server:** cloudflare · **Tech:** cloudflare


## Probe findings

- 🟠 **[MEDIUM] CSP missing**  
  headers: header 'content-security-policy' absent  
  → fix: add Content-Security-Policy header

- 🟠 **[MEDIUM] HSTS missing**  
  headers: header 'strict-transport-security' absent  
  → fix: add Strict-Transport-Security: max-age=31536000; includeSubDomains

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

- ❌ **hidden-api-discovery** — NOT_REPRODUCED (value: none)  
  hypothesis: Common API prefixes (/api/, /api/v1/, /api/v2/, /v1/) or framework-specific paths (/graphql, /_next/data/) return 200 or 405 instead of 404, revealing a backend service.  
  verdict: All 37 probed API/framework paths returned 404; only the baseline 404 body was captured, no backend service revealed.  

  ```
  EV: 404 baseline body snippet: 404 — this AI does not exist
  ```

- ❌ **cloudflare-access-challenge** — NOT_REPRODUCED (value: low)  
  hypothesis: Certain paths (e.g., /admin, /api/*, /wp-admin) trigger a Cloudflare Access or WAF challenge returning 403 or a challenge page instead of a normal 404, indicating protected surfaces.  
  verdict: All sensitive paths returned plain 404s with no 403, challenge page, or cf-mitigated header; Cloudflare is present (cf-ray) but no Access/WAF gating was detected on any probed path.  

  ```
  EV: /admin -> 404 headers={'cf-ray': 'a6546d661fceab3e-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=9
  EV: /dashboard -> 404 headers={'cf-ray': 'a6546d67afeb1185-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=28
  EV: /api -> 404 headers={'cf-ray': 'a6546d6b4ab0ab5a-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=28
  EV: /api/admin -> 404 headers={'cf-ray': 'a6546d6caef11804-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=63
  EV: /internal -> 404 headers={'cf-ray': 'a6546d6e1e5caaad-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=28
  EV: /debug -> 404 headers={'cf-ray': 'a6546d6f8df2abd3-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=28
  EV: /server-status -> 404 headers={'cf-ray': 'a6546d71089bc444-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=28
  EV: /actuator -> 404 headers={'cf-ray': 'a6546d72789c9b74-YYZ', 'cf-cache-status': 'DYNAMIC'} body_len=28
  ```

- ❌ **json-error-exposure** — NOT_REPRODUCED (value: low)  
  hypothesis: Sending malformed input (bad JSON body, wrong content-type, or unusual methods) to the root or API paths triggers verbose error messages that leak framework names, stack traces, or internal paths.  
  verdict: No stack traces, framework names, or internal paths leaked; error messages are clean and concise (e.g., '404 — this AI does not exist' or a minimal JSON error object), with no verbose debug output.  

  ```
  EV: POST /api ct=application/json -> 404 body=404 — this AI does not exist
  EV: POST /api ct=application/json -> 404 body=404 — this AI does not exist
  EV: POST /api ct=text/plain -> 404 body=404 — this AI does not exist
  EV: POST /api ct=application/xml -> 404 body=404 — this AI does not exist
  EV: POST /api/v1 ct=application/json -> 404 body={"error":"unknown endpoint","path":"/api/v1","method":"POST"}
  EV: POST /api/v1 ct=application/json -> 404 body={"error":"unknown endpoint","path":"/api/v1","method":"POST"}
  EV: POST /api/v1 ct=text/plain -> 404 body={"error":"unknown endpoint","path":"/api/v1","method":"POST"}
  EV: POST /api/v1 ct=application/xml -> 404 body={"error":"unknown endpoint","path":"/api/v1","method":"POST"}
  ```

- ❌ **cors-misconfiguration** — NOT_REPRODUCED (value: low)  
  hypothesis: The server reflects arbitrary Origin headers in Access-Control-Allow-Origin (or uses wildcard), enabling cross-origin data access from any domain.  
  verdict: No CORS headers returned for any Origin tested — server does not reflect origins or use a wildcard, so cross-origin data access is not enabled.  

  ```
  EV: Origin='https://evil.com' -> no CORS headers
  EV: Origin='https://tikaitok.yandesbiens.com' -> no CORS headers
  EV: Origin='null' -> no CORS headers
  EV: Origin='https://sub.evil.com' -> no CORS headers
  EV: Origin='' -> no CORS headers
  ```

- ✅ **subdomain-path-sitemap** — REPRODUCED (value: medium)  
  hypothesis: The site is a SPA or minimal static site whose real routes are discoverable from inline JS bundles or meta tags rather than server-side HTML links, and those routes expose additional content or APIs.  
  verdict: The JS bundle (/app.js) exposes 17+ API endpoints (admin, creators, trends, feed, search, etc.) not visible in server-rendered HTML, confirming a SPA architecture with rich discoverable routes.  

  ```
  EV: script src: /app.js?v=20260706-1935
  EV:   JS ref: /api/world-events
  EV:   JS ref: /api/events
  EV:   JS ref: /api/search?q=
  EV:   JS ref: /api/creators
  EV:   JS ref: /api/video/
  EV:   JS ref: /api/admin/overview
  EV:   JS ref: /api/admin/generate
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. add Referrer-Policy: strict-origin-when-cross-origin

4. add X-Content-Type-Options: nosniff

5. add robots.txt (point at sitemap)

6. add sitemap.xml
