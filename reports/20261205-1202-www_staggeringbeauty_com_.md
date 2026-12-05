# forge report — http://www.staggeringbeauty.com/

*2026-12-05 12:02 · forge score **71/100** · 307 ms · status 200*

**Title:** Staggering Beauty · **Server:** Apache · **Tech:** —


## Probe findings

- 🟠 **[MEDIUM] CSP missing**  
  headers: header 'content-security-policy' absent  
  → fix: add Content-Security-Policy header

- 🟠 **[MEDIUM] HSTS missing**  
  headers: header 'strict-transport-security' absent  
  → fix: add Strict-Transport-Security: max-age=31536000; includeSubDomains

- 🟠 **[MEDIUM] No HTTPS**  
  tls: https:// probe failed  
  → fix: put TLS in front (caddy/tailscale serve/CF)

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

- ✅ **directory-listing-open** — REPRODUCED (value: medium)  
  hypothesis: Apache will expose directory listings on subdirectories or asset paths that lack an index file, leaking internal structure.  
  verdict: /assets/ returns 200 with an 'Index of' directory listing, confirming Apache exposes directory structure on subdirectories lacking an index file.  

  ```
  EV: /assets/ -> 200 listing=True len=569
  EV: /js/ -> 404 listing=False len=315
  EV: /css/ -> 404 listing=False len=315
  EV: /images/ -> 404 listing=False len=315
  EV: /fonts/ -> 404 listing=False len=315
  EV: /img/ -> 404 listing=False len=315
  EV: /static/ -> 404 listing=False len=315
  EV: /media/ -> 404 listing=False len=315
  ```

- ❌ **apache-info-vhosts** — NOT_REPRODUCED (value: low)  
  hypothesis: Apache server-info and server-status mod_* endpoints are accessible without auth, leaking virtual host names, module list, and request internals.  
  verdict: All five Apache mod_* endpoints returned 404, indicating the modules are either not loaded or the server is not Apache (or paths are restricted/rewritten).  

  ```
  EV: /server-info -> 404 len=315
  EV: /server-status -> 404 len=315
  EV: /balancer_manager/ -> 404 len=315
  EV: /manual/ -> 404 len=315
  EV: /icons/ -> 404 len=315
  ```

- ✅ **http-method-verb-disclosure** — REPRODUCED (value: low)  
  hypothesis: The server responds to unusual HTTP methods (PUT, DELETE, PATCH, OPTIONS, TRACE) with informative status codes or bodies rather than blanket 405, potentially allowing content modification or revealing allowed methods.  
  verdict: Server returns informative 405s with Allow headers listing GET,POST,OPTIONS,HEAD; OPTIONS returns 200 with Allow header; TRACE returns 405 with body — all methods give useful metadata rather than blan  

  ```
  EV: OPTIONS -> 200 allow='GET,POST,OPTIONS,HEAD' len=0
  EV: TRACE -> 405 allow='' len=222
  EV: PUT -> 405 allow='GET,POST,OPTIONS,HEAD' len=220
  EV: DELETE -> 405 allow='GET,POST,OPTIONS,HEAD' len=223
  EV: PATCH -> 405 allow='GET,POST,OPTIONS,HEAD' len=222
  EV: HEAD -> 200 allow='' len=0
  ```

- ❌ **verbose-error-leak** — NOT_REPRODUCED (value: low)  
  hypothesis: Apache will emit a verbose 404 or 500 page exposing the server version string, document root path, or PHP/CGI handler details in the error body.  
  verdict: No Apache version string or filesystem path leaked in any error body; 404 and 500 pages are minimal/empty, and the null-byte path was rejected client-side by httpx.  

  ```
  EV: '/nonexistent/deep/path/that/does/not/exist' -> 404 apache_ver=None path_leak=False
  EV: '/\x00' -> error Invalid non-printable ASCII character in URL, '\x00' at position 28.
  EV: '/index.php' -> 404 apache_ver=None path_leak=False
  EV: '/?%00' -> 500 apache_ver=None path_leak=False
  EV: '/..;/<script>' -> 500 apache_ver=None path_leak=False
  EV: '/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A/A' -> 404 apache_ver=None path_leak=False
  ```

- ✅ **open-redirect-param** — REPRODUCED (value: low)  
  hypothesis: The page accepts a query parameter (e.g., ?url=, ?next=, ?redirect=) that is reflected without sanitization, enabling an open-redirect or reflected-XSS vector.  
  verdict: All 10 parameter names are reflected unencoded in the 301 Location header, confirming unsanitized query-parameter reflection; however the redirect target is always the same host (www.staggeringbeauty.  

  ```
  EV: ?url= -> 301 reflected=True location='http://www.staggeringbeauty.com/?url=FORGE_CANARY_9001'
  EV: ?next= -> 301 reflected=True location='http://www.staggeringbeauty.com/?next=FORGE_CANARY_9001'
  EV: ?redirect= -> 301 reflected=True location='http://www.staggeringbeauty.com/?redirect=FORGE_CANARY_9001'
  EV: ?goto= -> 301 reflected=True location='http://www.staggeringbeauty.com/?goto=FORGE_CANARY_9001'
  EV: ?return= -> 301 reflected=True location='http://www.staggeringbeauty.com/?return=FORGE_CANARY_9001'
  EV: ?returnUrl= -> 301 reflected=True location='http://www.staggeringbeauty.com/?returnUrl=FORGE_CANARY_9001'
  EV: ?dest= -> 301 reflected=True location='http://www.staggeringbeauty.com/?dest=FORGE_CANARY_9001'
  EV: ?target= -> 301 reflected=True location='http://www.staggeringbeauty.com/?target=FORGE_CANARY_9001'
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. put TLS in front (caddy/tailscale serve/CF)

4. add Referrer-Policy: strict-origin-when-cross-origin

5. add X-Content-Type-Options: nosniff

6. add robots.txt (point at sitemap)

7. add sitemap.xml
