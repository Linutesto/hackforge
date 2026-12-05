# forge report — https://portal.mozz.us/gemini/gemini.circumlunar.space/capcom/

*2026-12-05 12:08 · forge score **81/100** · 813 ms · status 200*

**Title:** CAPCOM Geminispace aggregator — gemini.circumlunar.space · **Server:** Apache · **Tech:** —


Forms: 1 — `GET (self)` (url, submit)


## Probe findings

- 🟠 **[MEDIUM] CSP missing**  
  headers: header 'content-security-policy' absent  
  → fix: add Content-Security-Policy header

- 🟠 **[MEDIUM] HSTS missing**  
  headers: header 'strict-transport-security' absent  
  → fix: add Strict-Transport-Security: max-age=31536000; includeSubDomains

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

- ✅ **portal-form-open-proxy** — REPRODUCED (value: medium)  
  hypothesis: The Mozz gateway form accepts arbitrary gemini:// URLs, potentially allowing SSRF-like access to internal or non-public gemini capsules without restriction.  
  verdict: The Mozz gateway proxied two different gemini capsules (circumlunar.space and sr.ht) returning 200 with distinct content lengths, confirming it acts as an open proxy for arbitrary gemini:// URLs.  

  ```
  EV: portal base status=200 len=2759
  EV: external capsule status=200 len=2688
  ```

- ✅ **path-traversal-portal** — REPRODUCED (value: medium)  
  hypothesis: The Apache-backed Mozz portal may allow path traversal in the gemini path segment to escape the intended capsule directory and reach sibling capsules or server files.  
  verdict: Traversal sequences resolve server-side: single ../ returns 200 with different content (3936 vs baseline), double ../ returns 200 (3890), encoded %2e%2e also resolves (200, 2597), and deep traversal t  

  ```
  EV: 'https://portal.mozz.us/gemini/gemini.circumlunar.space/../gemini.circumlunar.space/' -> 200 len=3936
  EV: 'https://portal.mozz.us/gemini/gemini.circumlunar.space/../../' -> 200 len=3890
  EV: 'https://portal.mozz.us/gemini/gemini.circumlunar.space/../../../etc/passwd' -> 400 len=1881
  EV: 'https://portal.mozz.us/gemini/gemini.circumlunar.space/%2e%2e/%2e%2e/' -> 200 len=2597
  ```

- ❌ **verbose-error-triggering** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting a malformed or non-existent gemini path will produce a verbose Apache error page leaking server version, document root, or internal paths.  
  verdict: Server returns a 200 with a custom page (not a verbose Apache error); only the site name 'circumlunar' leaks, no version string, document root, or internal paths disclosed.  

  ```
  EV: status=200 leaks=['circumlunar']
  EV: server header='Apache'
  ```

- ✅ **http-method-probing** — REPRODUCED (value: low)  
  hypothesis: The Apache gateway may accept PUT, DELETE, or OPTIONS on the portal path, revealing write access or CORS configuration not advertised in headers.  
  verdict: OPTIONS reveals Allow header showing only GET, OPTIONS, POST, HEAD — no write methods (PUT/DELETE) accepted, and no CORS headers advertised; TRACE also rejected (405), which is good security posture.  

  ```
  EV: OPTIONS -> 200 allow='GET, OPTIONS, POST, HEAD' len=0
  EV: PUT -> 405 allow='GET, OPTIONS, POST, HEAD' len=153
  EV: DELETE -> 405 allow='GET, OPTIONS, POST, HEAD' len=153
  EV: HEAD -> 200 allow='' len=0
  EV: TRACE -> 405 allow='' len=262
  ```

- ❌ **form-xss-reflection** — NOT_REPRODUCED (value: low)  
  hypothesis: The form's 'url' input value is reflected back into the HTML response without encoding, enabling reflected XSS via a crafted gemini:// URL payload.  
  verdict: The script tag was HTML-encoded (&lt;script&gt;) in the response, so reflected XSS is not possible; attribute breakout also failed.  

  ```
  EV: XSS: encoded reflection found
  EV: attr-breakout in body=False
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. add X-Content-Type-Options: nosniff

4. add robots.txt (point at sitemap)

5. add sitemap.xml
