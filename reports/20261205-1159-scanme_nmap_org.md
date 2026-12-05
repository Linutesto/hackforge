# forge report — http://scanme.nmap.org

*2026-12-05 11:59 · forge score **68/100** · 343 ms · status 200*

**Title:** Go ahead and ScanMe! · **Server:** Apache/2.4.7 (Ubuntu) · **Tech:** —


Forms: 2 — `GET /search/` (q); `GET /search/` (q)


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

- 🟡 **[LOW] Version disclosed via server**  
  disclosure: server: Apache/2.4.7 (Ubuntu)  
  → fix: strip version (server-tokens / powered-by off)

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

- ❌ **search-xss-reflected** — NOT_REPRODUCED (value: low)  
  hypothesis: The /search/ GET form reflects the q parameter without encoding, allowing reflected XSS via unescaped HTML.  
  verdict: All four payloads returned 404 with no reflection — /search/ endpoint does not exist or does not reflect the q parameter.  

  ```
  EV: payload='<script>alert(1)</script>' status=404 reflected=False body_len=285
  EV: payload='" onmouseover="alert(1)' status=404 reflected=False body_len=285
  EV: payload='<img src=x onerror=alert(1)>' status=404 reflected=False body_len=285
  EV: payload="'><svg/onload=alert(1)>" status=404 reflected=False body_len=285
  ```

- ❌ **apache-mod-cgi-shellshock** — NOT_REPRODUCED (value: low)  
  hypothesis: Apache/2.4.7 on Ubuntu likely has mod_cgi enabled, exposing a Shellshock-vulnerable bash CGI endpoint (e.g., /cgi-bin/).  
  verdict: All /cgi-bin/ paths returned 404 and the Shellshock payload produced no VULN marker, indicating mod_cgi is either disabled or no CGI scripts are deployed.  

  ```
  EV: /cgi-bin/ status=404 ct=text/html; charset=iso-8859-1 body_snip='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>404 Not Found</title>\n</head><body>\n<h1>Not Found'
  EV: /cgi-bin/bash status=404 ct=text/html; charset=iso-8859-1 body_snip='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>404 Not Found</title>\n</head><body>\n<h1>Not Found'
  EV: /cgi-bin/test status=404 ct=text/html; charset=iso-8859-1 body_snip='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>404 Not Found</title>\n</head><body>\n<h1>Not Found'
  EV: /cgi-bin/test-cgi status=404 ct=text/html; charset=iso-8859-1 body_snip='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>404 Not Found</title>\n</head><body>\n<h1>Not Found'
  EV: /cgi-bin/printenv status=404 ct=text/html; charset=iso-8859-1 body_snip='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>404 Not Found</title>\n</head><body>\n<h1>Not Found'
  EV: Shellshock / status=200 vuln_marker=False
  EV: Shellshock /cgi-bin/ status=404 vuln_marker=False
  ```

- ❌ **http-method-enum** — NOT_REPRODUCED (value: low)  
  hypothesis: The server accepts unsafe HTTP methods (PUT, DELETE, OPTIONS, TRACE) on the root or /search/ path, potentially allowing content manipulation or XST.  
  verdict: PUT, DELETE, PATCH, and TRACE all return 405; only GET, HEAD, POST, OPTIONS are allowed—no unsafe methods accepted for content manipulation or XST.  

  ```
  EV: OPTIONS / status=200 allow='GET,HEAD,POST,OPTIONS' body_len=0
  EV: PUT / status=405 allow='GET,HEAD,POST,OPTIONS' body_len=311
  EV: DELETE / status=405 allow='GET,HEAD,POST,OPTIONS' body_len=314
  EV: PATCH / status=405 allow='GET,HEAD,POST,OPTIONS' body_len=313
  EV: TRACE / status=405 allow='' body_len=303
  EV: HEAD / status=200 allow='' body_len=0
  EV: OPTIONS /search/ status=200 allow='GET,HEAD,POST,OPTIONS' body_len=0
  EV: PUT /search/ status=405 allow='GET,HEAD,POST,OPTIONS' body_len=308
  ```

- ❌ **directory-listing-open** — NOT_REPRODUCED (value: low)  
  hypothesis: Apache/2.4.7 with default config exposes directory indexes on /icons/, /manual/, or other subdirectories, leaking file listings.  
  verdict: No directory indexes found; /icons/ returns 403 (forbidden, not listing) and all other common Apache paths return 404, indicating a minimal/hardened config.  

  ```
  EV: /icons/ status=403 index_of=False body_len=288
  EV: /manual/ status=404 index_of=False body_len=285
  EV: /manual/index.html status=404 index_of=False body_len=295
  EV: /server-status status=404 index_of=False body_len=291
  EV: /server-info status=404 index_of=False body_len=289
  EV: /doc/ status=404 index_of=False body_len=282
  EV: /usage/ status=404 index_of=False body_len=284
  ```

- ❌ **search-sqli-or-error-disclosure** — NOT_REPRODUCED (value: low)  
  hypothesis: The /search/ endpoint passes q to a backend (possibly a database or filesystem) that leaks verbose errors or SQL syntax on malformed input.  
  verdict: All payloads returned a uniform 404 with identical 285-byte body and zero error keywords, indicating /search/ either doesn't exist or is a static 404 page that never reaches a backend.  

  ```
  EV: payload="'" status=404 err_keywords=[] body_len=285
  EV: payload="'" status=404 err_keywords=[] body_len=285
  EV: payload='" OR 1=1--' status=404 err_keywords=[] body_len=285
  EV: payload='../../../etc/passwd' status=404 err_keywords=[] body_len=285
  EV: payload='\x00' status=404 err_keywords=[] body_len=285
  EV: payload='AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA' status=404 err_keywords=[] body_len=285
  EV: payload='%00' status=404 err_keywords=[] body_len=285
  EV: payload='${jndi:ldap://x}' status=404 err_keywords=[] body_len=285
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. put TLS in front (caddy/tailscale serve/CF)

4. strip version (server-tokens / powered-by off)

5. add Referrer-Policy: strict-origin-when-cross-origin

6. add X-Content-Type-Options: nosniff

7. add robots.txt (point at sitemap)

8. add sitemap.xml
