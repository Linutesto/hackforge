# forge report — https://the-internet.herokuapp.com

*2026-12-05 11:52 · forge score **78/100** · 304 ms · status 200*

**Title:** The Internet · **Server:** Heroku · **Tech:** —


## Probe findings

- 🟠 **[MEDIUM] CSP missing**  
  headers: header 'content-security-policy' absent  
  → fix: add Content-Security-Policy header

- 🟠 **[MEDIUM] HSTS missing**  
  headers: header 'strict-transport-security' absent  
  → fix: add Strict-Transport-Security: max-age=31536000; includeSubDomains

- 🟡 **[LOW] Cookie 'rack.session' missing flags**  
  cookies: missing: secure, samesite  
  → fix: set HttpOnly/Secure/SameSite=Lax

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

- ✅ **basic-auth-credential-bruteforce** — REPRODUCED (value: medium)  
  hypothesis: The /basic_auth page uses HTTP Basic Auth and accepts well-known default credentials (admin:password or tom:supersecret), granting access without a 401.  
  verdict: admin:admin returns 200 with 1999 bytes of content while admin:password and tom:supersecret return 401, confirming Basic Auth accepts the default admin:admin pair.  

  ```
  EV: admin:password -> 401 len=15
  EV: tom:supersecret -> 401 len=15
  EV: admin:admin -> 200 len=1999
  EV: FOUND valid creds: admin:admin
  ```

- ✅ **digest-auth-header-leak** — REPRODUCED (value: low)  
  hypothesis: The /digest_auth page uses Digest Auth and the server response leaks the realm or nonce in a way that allows replay or reveals backend details.  
  verdict: Digest Auth confirmed with realm="Protected Area", nonce, opaque, and qop="auth" all leaked in WWW-Authenticate; replay returned 400 (likely missing nc/cnonce for qop=auth), confirming the header stru  

  ```
  EV: Status: 401
  EV: WWW-Authenticate: Digest realm="Protected Area", nonce="MTc5NjQ4OTM4NyAyNzdkNGE4ZWQxZmQ5MzlkZDBjMTJkYjczYjFjODg1OA==", opaque="610a2ee688cda9e724885e23cd2cfdee", qop="auth"
  EV: Realm: Protected Area
  EV: Nonce: MTc5NjQ4OTM4NyAyNzdkNGE4ZWQxZmQ5MzlkZDBjMTJkYjczYjFjODg1OA==
  EV: Digest replay status: 400
  ```

- ❌ **status-code-pages-info-disclosure** — NOT_REPRODUCED (value: low)  
  hypothesis: Pages /status_codes/301, /status_codes/404, /status_codes/500 return verbose error bodies that leak stack traces, framework version, or internal paths.  
  verdict: All status code pages return identical 2094-byte HTML bodies with no stack-trace, framework, or internal-path indicators detected; no INFO DISCLOSURE lines emitted.  

  ```
  EV: /200 -> 200 len=2094 snippet='<!DOCTYPE html>\n<!--[if IE 8]>         <html class="no-js lt-ie9" lang="en" > <![endif]-->\n<!--[if gt IE 8]><!--> <html '
  EV: /301 -> 301 len=2094 snippet='<!DOCTYPE html>\n<!--[if IE 8]>         <html class="no-js lt-ie9" lang="en" > <![endif]-->\n<!--[if gt IE 8]><!--> <html '
  EV: /302 -> 302 len=2094 snippet='<!DOCTYPE html>\n<!--[if IE 8]>         <html class="no-js lt-ie9" lang="en" > <![endif]-->\n<!--[if gt IE 8]><!--> <html '
  EV: /404 -> 404 len=2094 snippet='<!DOCTYPE html>\n<!--[if IE 8]>         <html class="no-js lt-ie9" lang="en" > <![endif]-->\n<!--[if gt IE 8]><!--> <html '
  EV: /500 -> 500 len=2094 snippet='<!DOCTYPE html>\n<!--[if IE 8]>         <html class="no-js lt-ie9" lang="en" > <![endif]-->\n<!--[if gt IE 8]><!--> <html '
  EV: /503 -> 503 len=2094 snippet='<!DOCTYPE html>\n<!--[if IE 8]>         <html class="no-js lt-ie9" lang="en" > <![endif]-->\n<!--[if gt IE 8]><!--> <html '
  ```

- ❌ **tinymce-editor-xss-stored** — NOT_REPRODUCED (value: none)  
  hypothesis: The /tinymce page has a rich-text editor that stores content server-side; injecting a script tag without sanitization results in stored XSS on reload.  
  verdict: All three POST/PUT attempts to /tinymce returned 404, so the endpoint or form path does not exist as hypothesized.  

  ```
  EV: POST /tinymce -> 404 len=18
  EV: POST /tinymce -> 404 len=18
  EV: PUT /tinymce -> 404 len=18
  ```

- ❌ **secure-file-path-traversal** — NOT_REPRODUCED (value: none)  
  hypothesis: The /secure page or file download endpoints accept a filename parameter that is vulnerable to path traversal (e.g., ../etc/passwd) leaking files outside the intended directory.  
  verdict: No traversal hit detected — none of the payloads on /secure, /download, or other base paths returned content containing 'root:' or 'daemon:', so no path-traversal file leak was confirmed.  

  ```
  EV: /secure -> 200 len=2937
  EV: /secure_download -> 404 len=18
  EV: /download -> 200 len=5021
  EV: /files -> 404 len=18
  EV: /secure/file -> 404 len=18
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. set HttpOnly/Secure/SameSite=Lax

4. add Referrer-Policy: strict-origin-when-cross-origin

5. add robots.txt (point at sitemap)

6. add sitemap.xml
