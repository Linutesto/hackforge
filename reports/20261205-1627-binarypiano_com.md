# forge report — https://binarypiano.com

*2026-12-05 16:27 · forge score **85/100** · 1650 ms · status 200*

**Title:** Binary Music Player · **Server:** Netlify · **Tech:** —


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

- ❌ **netlify-functions-api** — NOT_REPRODUCED (value: none)  
  hypothesis: Netlify Functions may expose serverless endpoints under /api/ or /.netlify/functions/ that handle requests and return JSON.  
  verdict: All probed paths returned 404 with HTML bodies; no JSON responses or non-404 status codes found, indicating no active Netlify Functions endpoints.  

  ```
  EV: /api/ -> 404 ct=text/html; charset=utf-8 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  EV: /api/health -> 404 ct=text/html; charset=utf-8 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  EV: /api/midi -> 404 ct=text/html; charset=utf-8 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  EV: /api/player -> 404 ct=text/html; charset=utf-8 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  EV: /.netlify/functions/ -> 404 ct=text/html; charset=utf-8 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  EV: /.netlify/functions/hello -> 404 ct=text/html; charset=utf-8 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  EV: /.netlify/functions/midi -> 404 ct=text/html; charset=utf-8 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  ```

- ❌ **netlify-identity-auth** — NOT_REPRODUCED (value: none)  
  hypothesis: Netlify Identity widget may be active, exposing /identity endpoints and a JWT-based auth surface even if the UI is minimal.  
  verdict: No Netlify Identity widget in page source and all /.netlify/identity/* endpoints return 404 with the SPA fallback HTML, indicating Identity is not active.  

  ```
  EV: identity-widget-in-source: False
  EV: /.netlify/identity -> 404 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" con'
  EV: /.netlify/identity/site_key -> 404 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" con'
  EV: /.netlify/identity/invite -> 404 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" con'
  EV: /.netlify/identity/recover -> 404 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" con'
  EV: /.netlify/identity/user -> 404 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" con'
  ```

- ❌ **netlify-forms-post** — NOT_REPRODUCED (value: none)  
  hypothesis: Netlify Forms may be configured (form processing endpoint) even though no visible form was detected in the initial HTML — a POST to a form name might succeed.  
  verdict: No form names found in HTML and POST to / returned 404, indicating no Netlify Forms endpoint is configured on this site.  

  ```
  EV: form-names-found: []
  EV: POST / -> 404 len=3437 body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-w'
  ```

- ✅ **netlify-drag-drop-deploy-exposure** — REPRODUCED (value: low)  
  hypothesis: Netlify deploy-preview or branch-deploy subdomains may leak via X-NF-Request-Id or x-netlify-* headers, and a bad path may return a verbose Netlify 404 with stack trace or deploy info.  
  verdict: x-nf-request-id header confirmed present; 404 body is a custom HTML page (no stack trace or verbose deploy info), and OPTIONS returns 404 with no Allow header.  

  ```
  EV: 404-status: 404 nf-headers: {'x-nf-request-id': '01M941N20P6WX7H87TPCDV2XMY'} body='<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="utf-8" />\n    <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n    <title>Page not found</title>\n    <style>\n      '
  EV: OPTIONS / -> 404 allow=n/a body=''
  ```

- ✅ **open-redirect-or-path-traversal** — REPRODUCED (value: low)  
  hypothesis: Netlify may serve static files from subdirectories or respond to path-traversal-style URLs (e.g. /../etc/passwd) with unexpected content or a redirect.  
  verdict: Netlify serves index.html for /../ (200, same 8398-byte page), rejects encoded traversal with 400, exposes a 301 from /index.htm to /, and returns a custom 404 page — confirming path-handling quirks b  

  ```
  EV: /../ -> 200 loc='' len=8398 ct='text/html; charset=UTF-8'
  EV: /..%2f -> 400 loc='' len=0 ct=''
  EV: /%2e%2e/ -> 400 loc='' len=0 ct=''
  EV: /index.html -> 200 loc='' len=8398 ct='text/html; charset=UTF-8'
  EV: /index.htm -> 301 loc='/' len=98 ct='text/html'
  EV: /404.html -> 404 loc='' len=3437 ct='text/html; charset=utf-8'
  EV: /_redirects -> 404 loc='' len=3437 ct='text/html; charset=utf-8'
  EV: /_headers -> 404 loc='' len=3437 ct='text/html; charset=utf-8'
  ```


## Fixes

1. add Content-Security-Policy header

2. add Referrer-Policy: strict-origin-when-cross-origin

3. add X-Content-Type-Options: nosniff

4. add robots.txt (point at sitemap)

5. add sitemap.xml
