# forge report — https://pointerpointer.com

*2026-12-05 11:38 · forge score **80/100** · 619 ms · status 200*

**Title:** Pointer Pointer · **Server:** cloudflare · **Tech:** cloudflare


## Probe findings

- 🟠 **[MEDIUM] CSP missing**  
  headers: header 'content-security-policy' absent  
  → fix: add Content-Security-Policy header

- 🟠 **[MEDIUM] HSTS missing**  
  headers: header 'strict-transport-security' absent  
  → fix: add Strict-Transport-Security: max-age=31536000; includeSubDomains

- 🟡 **[LOW] CORS allows any origin**  
  cors: Access-Control-Allow-Origin: * (credentials: False)  
  → fix: restrict to known origins

- ⚪ **[INFO] No robots.txt**  
  hygiene: status -1  
  → fix: add robots.txt (point at sitemap)

- ⚪ **[INFO] No sitemap.xml**  
  hygiene: status -1  
  → fix: add sitemap.xml

- ⚪ **[INFO] TLS cert expires in 37 days**  
  tls: notAfter Jan 12 06:59:37 2027 GMT  
  → fix: renewal window approaching


## Attack reproductions (Qwen4 → sandbox)

- ❌ **api-image-endpoint-enumeration** — NOT_REPRODUCED (value: low)  
  hypothesis: The site likely serves pointer images via an API path like /api/ or /image/ that returns JSON or raw image data, potentially enumerable without auth.  
  verdict: All 11 paths return identical 200 with text/html and the same 3224-byte body, indicating a catch-all SPA route rather than distinct API/image endpoints serving JSON or raw image data.  

  ```
  EV: /api/ -> 200 ct=text/html; charset=utf-8 len=3224
  EV: /api/pointer -> 200 ct=text/html; charset=utf-8 len=3224
  EV: /image/ -> 200 ct=text/html; charset=utf-8 len=3224
  EV: /images/ -> 200 ct=text/html; charset=utf-8 len=3224
  EV: /pointers/ -> 200 ct=text/html; charset=utf-8 len=3224
  EV: /v1/ -> 200 ct=text/html; charset=utf-8 len=3224
  EV: /v1/pointer -> 200 ct=text/html; charset=utf-8 len=3224
  EV: /random -> 200 ct=text/html; charset=utf-8 len=3224
  ```

- ❌ **open-cors-json-data-leak** — NOT_REPRODUCED (value: low)  
  hypothesis: With Access-Control-Allow-Origin: * and no auth, any JSON endpoint may expose internal data (coordinates, image URLs, metadata) readable cross-origin.  
  verdict: CORS wildcard confirmed but root returns HTML (not JSON); no JSON endpoints with structured data (coordinates, image URLs, metadata) were discovered in this run.  

  ```
  EV: CORS ACAO=* status=200
  EV: content-type=text/html; charset=utf-8
  EV: script_snippet=
  EV: script_snippet=var _gaq=_gaq||[];_gaq.push(["_setAccount","UA-32525606-1"]),_gaq.push(["_trackPageview"]),function(){var t=document.createElement("script");t.type="text/javascript",t.async=!0,t.src=("https:"==docume
  EV: script_snippet=!function(l){function e(e){for(var r,t,n=e[0],o=e[1],u=e[2],i=0,p=[];i<n.length;i++)t=n[i],Object.prototype.hasOwnProperty.call(a,t)&&a[t]&&p.push(a[t][0]),a[t]=0;for(r in o)Object.prototype.hasOwnPro
  ```

- ❌ **verbose-error-disclosure** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting unusual paths or methods may trigger a verbose error page (stack trace, framework name, debug info) since CSP and HSTS are absent suggesting a minimal/legacy setup.  
  verdict: No verbose error pages or stack traces observed; 404 returns the SPA catch-all (200) and 405 responses have empty bodies, indicating a modern SPA framework rather than a minimal/legacy setup.  

  ```
  EV: GET /nonexistent-page-xyz -> 200 allow= body=<!doctype html><html lang="en"><head><meta charset="utf-8"/><link rel="icon" href="/favicon.ico"/><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/><meta name="the
  EV: POST / -> 405 allow= body=
  EV: DELETE / -> 405 allow= body=
  EV: OPTIONS / -> 405 allow= body=
  EV: GET / -> 200 allow= body=<!doctype html><html lang="en"><head><meta charset="utf-8"/><link rel="icon" href="/favicon.ico"/><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/><meta name="the
  ```

- ❌ **click-coordinate-param-injection** — NOT_REPRODUCED (value: low)  
  hypothesis: The site likely accepts x/y or click coordinates as query parameters; injecting unexpected values may cause server-side errors or reflected output.  
  verdict: All responses are identical (len=3224) regardless of payload; the 'reflected=True' flag is a false positive since 'abc' or '9999' likely appear in the static page content, not from parameter reflectio  

  ```
  EV: ?x=0&y=0 -> 200 len=3224 reflected=True
  EV: ?x=9999&y=9999 -> 200 len=3224 reflected=True
  EV: ?x=-1&y=-1 -> 200 len=3224 reflected=True
  EV: ?x=<script>alert(1)</script>&y=0 -> 200 len=3224 reflected=True
  EV: ?x=&y= -> 200 len=3224 reflected=True
  EV: ?x=abc&y=def -> 200 len=3224 reflected=True
  EV: ?click_x=100&click_y=200 -> 200 len=3224 reflected=True
  EV: ?coords=1,2 -> 200 len=3224 reflected=True
  ```

- ❌ **cloudflare-cache-bypass-header** — NOT_REPRODUCED (value: low)  
  hypothesis: Since the site is behind Cloudflare, a cache-bypass header (CF-Cache-Status: MISS/DYNAMIC) or custom header like X-Cache may reveal origin server details or cache behavior exploitable for cache poisoning.  
  verdict: No CF-Cache-Status, X-Cache, or origin-server headers present; cache-control is fully no-store so Cloudflare doesn't cache, eliminating cache-poisoning surface and origin leaks.  

  ```
  EV: headers={"transfer-encoding": "chunked", "connection": "keep-alive", "cache-control": "private, max-age=0, no-store, no-cache, must-revalidate, post-check=0, pre-check=0", "expires": "Thu, 01 Jan 1970 00:00:01 GMT", "referrer-policy": "same-origin", "x-frame-options": "SAMEORIGIN", "report-to": "{\"group\":\"cf-nel\",\"max_age\":604800,\"endpoints\":[{\"url\":\"https://a.nel.cloudflare.com/report/v4?s=AaysTE7uoraPripc5PmBMUUDFI%2FQdvrViGZT6QRM7ah2Eu9l1mhi%2FRj3qIUYn3sDk2%2B6IvF%2FYlesf2q6p9pDPDVig1FUeQpwNF9dU3Onry4r6AIYIRhFxJtT8YbHUE%2FAFqoysBlvz7yYB6PUsSczxec%3D\"}]}", "nel": "{\"report_to\":\"cf-nel\",\"success_fraction\":0.0,\"max_age\":604800}", "content-encoding": "gzip", "server": "cloudflare", "alt-svc": "h3=\":443\"; ma=86400"}
  EV: x-frame-options: SAMEORIGIN
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. restrict to known origins

4. add robots.txt (point at sitemap)

5. add sitemap.xml

6. renewal window approaching
