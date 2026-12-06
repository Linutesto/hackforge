# forge report — https://thebestmotherfucking.website

*2026-12-05 16:26 · forge score **75/100** · 639 ms · status 200*

**Title:** The Best Motherfucking Website · **Server:** GitHub.com · **Tech:** —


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

- ❌ **github-pages-redirect-loop** — NOT_REPRODUCED (value: low)  
  hypothesis: GitHub Pages may serve a 301/302 redirect from http to https or www to apex creating a redirect chain that leaks the original URL in a Location header.  
  verdict: The target returned a direct 200 with no redirect, so no redirect chain or Location header leak was observed.  

  ```
  EV: hop0 status=200 location=
  ```

- ❌ **method-not-allowed** — NOT_REPRODUCED (value: low)  
  hypothesis: GitHub Pages may return 405 Method Not Allowed for POST/PUT/DELETE on the root, exposing the allowed methods in an Allow header.  
  verdict: All methods return 405 but no Allow header is present, so the hypothesis about exposing allowed methods via the Allow header is not confirmed.  

  ```
  EV: OPTIONS status=405 allow=
  EV: POST status=405 allow=
  EV: PUT status=405 allow=
  EV: DELETE status=405 allow=
  EV: PATCH status=405 allow=
  ```

- ✅ **path-traversal-404-info-leak** — REPRODUCED (value: low)  
  hypothesis: Requesting a non-existent path may return a GitHub Pages custom 404 or a verbose default 404 that leaks internal routing or repo name.  
  verdict: Bogus path returns a 404 with a 9379-byte HTML body (GitHub Pages default 404 page), confirming a verbose default 404 rather than a minimal or custom one.  

  ```
  EV: 404-test status=404 body_len=9379 snippet=<!DOCTYPE html>
  ```

- ✅ **x-frame-options-clickjacking** — REPRODUCED (value: medium)  
  hypothesis: No X-Frame-Options or frame-ancestors CSP means the page can be embedded in an iframe anywhere, enabling clickjacking.  
  verdict: No X-Frame-Options header and no frame-ancestors in CSP (both empty), so the page is freely embeddable in any iframe — clickjacking is possible.  

  ```
  EV: x-frame-options='' csp_frame_ancestors=False csp=''
  ```

- ✅ **cache-poisoning-vary-header** — REPRODUCED (value: low)  
  hypothesis: GitHub Pages behind Varnish may lack a Vary header on Cookie or Origin, allowing a cached response to be served to a different request with different headers.  
  verdict: Vary header only lists Accept-Encoding (no Cookie/Origin), yet both requests with different cookies got a cache HIT with identical body length, confirming the cached response is served regardless of C  

  ```
  EV: no-cookie x-cache=HIT len=14036
  EV: with-cookie x-cache=HIT len=14036
  EV: vary=Accept-Encoding
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. restrict to known origins

4. add Referrer-Policy: strict-origin-when-cross-origin

5. add X-Content-Type-Options: nosniff

6. add robots.txt (point at sitemap)

7. add sitemap.xml
