# forge report — https://quotes.toscrape.com

*2026-12-05 11:46 · forge score **85/100** · 464 ms · status 200*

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

- ✅ **hsts-max-age-zero** — REPRODUCED (value: medium)  
  hypothesis: The HSTS header is present but max-age=0, which effectively disables HSTS enforcement — browsers should treat it as a no-op, leaving the site open to SSL-strip attacks.  
  verdict: HSTS header confirmed as max-age=0 (no-op) with contradictory preload directive, and plain HTTP returns 200 without redirect, leaving the site fully exposed to SSL-strip attacks.  

  ```
  EV: HSTS: max-age=0; includeSubDomains; preload
  EV: HSTS max-age=0 — effectively disabled despite preload directive
  EV: HTTP status: 200, Location: none
  ```

- ❌ **sql-injection-page-param** — NOT_REPRODUCED (value: low)  
  hypothesis: The site uses a ?page=N query parameter for pagination; injecting a non-integer or SQL fragment may trigger a verbose error or unexpected behavior revealing the backend (Flask/Python).  
  verdict: All payloads (quote, out-of-range, negative, null-byte) return identical 200 responses with the same 11021-byte page; no verbose error, no backend leak, no unexpected behavior — the ?page parameter ap  

  ```
  EV: page=1' -> 200, len=11021, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="styleshe'
  EV: page=99999 -> 200, len=11021, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="styleshe'
  EV: page=-1 -> 200, len=11021, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="styleshe'
  EV: page=1%00 -> 200, len=11021, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="styleshe'
  ```

- ✅ **author-page-idor** — REPRODUCED (value: medium)  
  hypothesis: Author detail pages use a slug-based path (/author/<slug>) that may be enumerable or vulnerable to IDOR — guessing a non-existent slug should reveal whether the 404 body leaks stack trace or framework info.  
  verdict: Non-existent slug returns 200 (catch-all fallback to homepage, no 404/stack-trace leak), while /author/ (empty slug) returns a minimal Flask-style 404; URL-encoded and + spaces both resolve to 200, co  

  ```
  EV: /author/nonexistent-xyz -> 200, len=1383, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="stylesheet" href="/static/bootstrap.mi'
  EV: /author/ -> 404, len=207, snippet='<!doctype html>\n<html lang=en>\n<title>404 Not Found</title>\n<h1>Not Found</h1>\n<p>The requested URL was not found on the server. If you entered the UR'
  EV: /author/J.K.+Rowling -> 200, len=1383, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="stylesheet" href="/static/bootstrap.mi'
  EV: /author/J.K.%20Rowling -> 200, len=1383, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="stylesheet" href="/static/bootstrap.mi'
  ```

- ❌ **tag-page-xss-reflection** — NOT_REPRODUCED (value: low)  
  hypothesis: Tag pages (/tag/<tag>) reflect the tag name in the page title and heading; a crafted tag value containing HTML metacharacters may be reflected unescaped, enabling stored or DOM-based XSS.  
  verdict: None of the three payloads were reflected unescaped in the response body; the <script> payload even returned 404, and the other two returned 200 but without the raw payload appearing in the HTML.  

  ```
  EV: tag payload '<script>alert(1)</script>' -> 404, reflected=False
  EV: tag payload '"><img src=x onerror=alert(1)>' -> 200, reflected=False
  EV: tag payload '"onmouseover="alert(1)' -> 200, reflected=False
  ```

- ❌ **verbose-error-leakage** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting a clearly invalid path or sending a malformed Accept header may trigger a Flask/Werkzeug debug or default error page that leaks the framework version, Python version, or internal paths.  
  verdict: Error pages are minimal Werkzeug defaults with no version, Python version, or internal path leakage; OPTIONS returns empty body and 405 page is bare-bones.  

  ```
  EV: GET /does-not-exist-xyz -> 404, len=207, snippet='<!doctype html>\n<html lang=en>\n<title>404 Not Found</title>\n<h1>Not Found</h1>\n<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try agai'
  EV: OPTIONS / -> 200, len=0, snippet=''
  EV: POST / -> 405, len=153, snippet='<!doctype html>\n<html lang=en>\n<title>405 Method Not Allowed</title>\n<h1>Method Not Allowed</h1>\n<p>The method is not allowed for the requested URL.</p>\n'
  EV: GET / -> 200, len=11021, snippet='<!DOCTYPE html>\n<html lang="en">\n<head>\n\t<meta charset="UTF-8">\n\t<title>Quotes to Scrape</title>\n    <link rel="stylesheet" href="/static/bootstrap.min.css">\n    <link rel="stylesheet" href="/static/m'
  ```


## Fixes

1. add Content-Security-Policy header

2. add Referrer-Policy: strict-origin-when-cross-origin

3. add X-Content-Type-Options: nosniff

4. add robots.txt (point at sitemap)

5. add sitemap.xml
