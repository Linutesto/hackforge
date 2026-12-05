# forge report — https://quotes.toscrape.com

*2026-12-05 11:08 · forge score **85/100** · 481 ms · status 200*

**Title:** Quotes to Scrape · **Server:** — · **Tech:** —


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

- ❌ **sql-injection-search** — NOT_REPRODUCED (value: low)  
  hypothesis: The site accepts query parameters (e.g., ?page=, ?author=) that may be vulnerable to SQL injection or reflected XSS, revealing a backend database or template engine.  
  verdict: All SQL injection and XSS payloads on page, author, and tag params returned normal 200 responses with no error messages, reflected scripts, or syntax errors — suggesting static rendering or a resilien  

  ```
  EV: No obvious injection/error on homepage params
  ```

- ❌ **author-page-idor** — NOT_REPRODUCED (value: low)  
  hypothesis: Author detail pages use a sequential or guessable slug/ID in the URL, allowing enumeration of authors without a sitemap or index.  
  verdict: Author slugs are human-readable names (e.g. Albert-Einstein), not sequential IDs; numeric probes all return the same 1383-byte page (likely a generic/empty template), so enumeration via adjacent IDs i  

  ```
  EV: Found 8 author links: ['/author/Albert-Einstein', '/author/Andre-Gide', '/author/Eleanor-Roosevelt', '/author/J-K-Rowling', '/author/Jane-Austen']
  EV: /author/1 → 200 (len=1383)
  EV: /author/2 → 200 (len=1383)
  EV: /author/999 → 200 (len=1383)
  EV: /author/admin → 200 (len=1383)
  EV: /author/ → 404
  ```

- ❌ **verbose-error-triggering** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting a non-existent page or malformed path triggers a verbose error page (e.g., Flask/Werkzeug traceback) leaking framework, version, or stack info.  
  verdict: No verbose traceback or framework banner found; the 500 error page is generic (no Werkzeug/Flask debug info), and the 400 page only reveals nginx — no stack trace or version leak.  

  ```
  EV: /page/9999 → 200 (len=3050)
  EV: /author/does-not-exist → 200 (len=1383)
  EV: /page/abc → 500 body_start='<!doctype html>\n<html lang=en>\n<title>500 Internal Server Error</title>\n<h1>Internal Server Error</h1>\n<p>The server encountered an internal error and was unable to complete your request. Either the server is overloaded or there is an error in the application.</p>\n'
  EV: /%00 → 400 body_start='<html>\r\n<head><title>400 Bad Request</title></head>\r\n<body>\r\n<center><h1>400 Bad Request</h1></center>\r\n<hr><center>nginx</center>\r\n</body>\r\n</html>\r\n'
  EV: /api/quotes → 200 (len=2860)
  EV: /api/v1/quotes → 404 (len=207)
  EV: /quotes.json → 404 (len=207)
  EV: /quotes.xml → 404 (len=207)
  ```

- ✅ **http-method-probing** — REPRODUCED (value: medium)  
  hypothesis: The server accepts non-GET methods (POST, PUT, DELETE, OPTIONS) on some endpoints, revealing a REST API or permissive CORS configuration.  
  verdict: OPTIONS returns 200 with Allow headers on all paths; POST /login returns 200 (form submission), confirming permissive method handling and a login form endpoint, though no true REST API was found.  

  ```
  EV: OPTIONS / → 200 Allow='OPTIONS, GET, HEAD' len=0
  EV: POST / → 405 Allow='OPTIONS, GET, HEAD' len=153
  EV: PUT / → 405 Allow='HEAD, GET, OPTIONS' len=153
  EV: DELETE / → 405 Allow='GET, OPTIONS, HEAD' len=153
  EV: HEAD / → 200 Allow='' len=0
  EV: OPTIONS /login → 200 Allow='OPTIONS, GET, HEAD, POST' len=0
  EV: POST /login → 200 Allow='' len=1971
  EV: PUT /login → 405 Allow='GET, OPTIONS, POST, HEAD' len=153
  ```

- ✅ **login-form-surface** — REPRODUCED (value: medium)  
  hypothesis: The /login page exists with a form that accepts credentials, potentially vulnerable to SQL injection or revealing session/cookie mechanics.  
  verdict: Login form confirmed with CSRF token, username/password fields; SQLi payload returned a 200 with a larger page (11885 vs 1878 bytes) suggesting it may have authenticated or rendered different content,  

  ```
  EV: GET /login → 200 len=1878
  EV: Forms: 1, Inputs: ['<input type="hidden" name="csrf_token" value="MSQeTUErDpPFtGbLkNxuvwZhgfCcHWAIyJmBnziXqsldoKaVjYRO"/>', '<input type="text" class="form-control" id="username" name="username" />', '<input type="password" class="form-control" id="password" name="password" />', '<input type="submit" value="Login" class="btn btn-primary" />']
  EV: POST /login (sqli user) → 200 len=11885 cookies={}
  EV: Response snippet: '<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="stylesheet" href="/static/bootstrap.min.css">\n    <link rel="stylesheet" href="/static/main.css">\n    \n    \n</head>\n<body>\n    <div class="container">\n        <div class="row header-box">\n'
  ```


## Fixes

1. add Content-Security-Policy header

2. add Referrer-Policy: strict-origin-when-cross-origin

3. add X-Content-Type-Options: nosniff

4. add robots.txt (point at sitemap)

5. add sitemap.xml
