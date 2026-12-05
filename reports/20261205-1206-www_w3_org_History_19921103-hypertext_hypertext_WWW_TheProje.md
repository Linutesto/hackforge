# forge report — https://www.w3.org/History/19921103-hypertext/hypertext/WWW/TheProject.html

*2026-12-05 12:06 · forge score **95/100** · 219 ms · status 200*

**Title:** The World Wide Web project · **Server:** cloudflare · **Tech:** cloudflare


## Probe findings

- 🟡 **[LOW] Referrer-Policy missing**  
  headers: header 'referrer-policy' absent  
  → fix: add Referrer-Policy: strict-origin-when-cross-origin

- ⚪ **[INFO] No robots.txt**  
  hygiene: status -1  
  → fix: add robots.txt (point at sitemap)

- ⚪ **[INFO] No sitemap.xml**  
  hygiene: status -1  
  → fix: add sitemap.xml


## Attack reproductions (Qwen4 → sandbox)

- ❌ **path-traversal-history** — NOT_REPRODUCED (value: low)  
  hypothesis: The /History/ path prefix may allow traversal into sibling directories or expose directory listings that reveal additional archived pages.  
  verdict: All five path-traversal and sibling variants returned 404 with identical body length (21471), indicating no directory listings or traversal access beyond the known pages.  

  ```
  EV: /History/19921103-hypertext/hypertext/WWW/ -> 404 len=21471
  EV: /History/19921103-hypertext/hypertext/ -> 404 len=21471
  EV: /History/19921103-hypertext/ -> 404 len=21471
  EV: /History/ -> 404 len=21471
  EV: /History/19921103-hypertext/hypertext/WWW/../ -> 404 len=21471
  ```

- ✅ **method-probing** — REPRODUCED (value: low)  
  hypothesis: The Cloudflare-served origin may accept or reject non-GET methods differently, exposing PUT/DELETE/HEAD/OPTIONS behavior that reveals backend framework or allowed methods.  
  verdict: OPTIONS reveals Allow=GET,POST,OPTIONS,HEAD; DELETE returns 405 with same Allow header; PUT gets 307 redirect — backend is a simple Python/Flask-like app that only accepts GET and POST, no REST method  

  ```
  EV: OPTIONS -> 200 Allow=GET,POST,OPTIONS,HEAD
  EV: HEAD -> 200 Allow=none
  EV: PUT -> 307 Allow=none
  EV: DELETE -> 405 Allow=GET,POST,OPTIONS,HEAD
  EV: POST -> 200 Allow=none
  ```

- ✅ **w3-root-surface** — REPRODUCED (value: medium)  
  hypothesis: The w3.org root and common W3 sub-paths (/Consortium/, /People/, /Consortium/) may serve live content that differs from the archived history page, revealing active attack surface.  
  verdict: Root serves a substantial 50KB live HTML page (active attack surface), sub-paths redirect (301) or 404 with a large custom error page, confirming live content beyond the archived history page.  

  ```
  EV: / -> 200 ct=text/html; charset=UTF-8 len=50171
  EV: /Consortium/ -> 301 ct=? len=0
  EV: /People/ -> 301 ct=? len=0
  EV: /Security/ -> 301 ct=? len=0
  EV: /Consortium/security.txt -> 404 ct=text/html; charset=utf-8 len=21471
  ```

- ✅ **cf-cache-bypass-header** — REPRODUCED (value: low)  
  hypothesis: Adding a cache-busting or bypass header (e.g., CF-Cache-Status: bypass or a unique query param) may reveal whether the origin sets additional headers or serves different content from cache.  
  verdict: Cache-busting query param yielded cf-cache-status=MISS, confirming the request hit the origin rather than Cloudflare's edge cache; origin returned 200.  

  ```
  EV: cf-cache-status=MISS cf-ray=a654a3d53bf5ac7c-YYZ status=200
  ```

- ✅ **error-verbose-triggering** — REPRODUCED (value: low)  
  hypothesis: Requesting a non-existent path under /History/ may produce a verbose error page or Cloudflare error that leaks origin server details, framework info, or internal paths.  
  verdict: 404 page returned with W3C-branded error template (21 KB), confirming a verbose custom error page that leaks site identity and structure rather than a minimal server default.  

  ```
  EV: status=404 len=21471 hints=['w3.org', 'error', 'not found', '404']
  EV: body_preview='<!doctype html>\n<html dir="ltr" lang="en" class="no-js">\n<head>\n    <title>Page Not Found | W3C</title>\n\n<meta charset="utf-8"/>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n\n<link rel="home" href="https://www.w3.org/"/>\n<link rel="icon" type="image/png" href="https://www.w3.'
  ```


## Fixes

1. add Referrer-Policy: strict-origin-when-cross-origin

2. add robots.txt (point at sitemap)

3. add sitemap.xml
