# forge report — http://motherfuckingwebsite.com

*2026-12-05 16:26 · forge score **71/100** · 799 ms · status 200*

**Title:** Motherfucking Website · **Server:** LiteSpeed · **Tech:** wordpress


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

- ❌ **wordpress-rest-api-enumeration** — NOT_REPRODUCED (value: none)  
  hypothesis: The WordPress install exposes /wp-json/ or /wp/v2/pages and /wp/v2/users endpoints that leak content and usernames even though the site looks minimal.  
  verdict: All five WordPress endpoints (/wp-json/, /wp/v2/pages, /wp/v2/users, /xmlrpc.php, /wp-login.php) returned 404 with identical HTML bodies — the site is either not WordPress or has permalinks/routes str  

  ```
  EV: /wp-json/ -> 404 ct=text/html len=1251
  EV: /wp-json/wp/v2/pages -> 404 ct=text/html len=1251
  EV: /wp-json/wp/v2/users -> 404 ct=text/html len=1251
  EV: /xmlrpc.php -> 404 ct=text/html len=1251
  EV: /wp-login.php -> 404 ct=text/html len=1251
  ```

- ❌ **xmlrpc-methods-list** — NOT_REPRODUCED (value: low)  
  hypothesis: xmlrpc.php is reachable and responds to system.listMethods, exposing the full RPC surface (pingbacks, metaWeblog, etc.) for further abuse.  
  verdict: xmlrpc.php returned 404, so the RPC endpoint is not present or not exposed on this server.  

  ```
  EV: status=404 len=1251
  EV: <!DOCTYPE html>
  ```

- ❌ **wp-login-brute-force-surface** — NOT_REPRODUCED (value: low)  
  hypothesis: /wp-login.php returns 200 (not 302/403) meaning the login form is publicly accessible and potentially rate-limit free.  
  verdict: wp-login.php returned 404 with no password field, meaning the login page is either removed, renamed, or the site isn't standard WordPress — login is not publicly accessible at the default path.  

  ```
  EV: status=404 has_pw_field=False len=1251
  ```

- ❌ **directory-listing-litespeed** — NOT_REPRODUCED (value: none)  
  hypothesis: LiteSpeed may expose auto-index on /wp-content/, /wp-includes/, or the root if no index file is found at a sub-path, leaking file listings.  
  verdict: All four paths returned 404 with no directory listing, indicating auto-index is disabled or these paths don't exist on this server.  

  ```
  EV: /wp-content/ -> 404 listing=False len=1251
  EV: /wp-content/uploads/ -> 404 listing=False len=1251
  EV: /wp-includes/ -> 404 listing=False len=1251
  EV: /wp-admin/ -> 404 listing=False len=1251
  ```

- ❌ **verbose-error-disclosure** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting a non-existent path or sending a malformed POST triggers a verbose WordPress/LiteSpeed error page that leaks paths or PHP version.  
  verdict: The 404 page is a minimal LiteSpeed default error page (1251 bytes) with zero disclosure hits — no PHP version, no absolute paths, no WordPress internals leaked.  

  ```
  EV: 404 status=404 len=1251
  EV: disclosure hits: []
  EV: <!DOCTYPE html>
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. put TLS in front (caddy/tailscale serve/CF)

4. add Referrer-Policy: strict-origin-when-cross-origin

5. add X-Content-Type-Options: nosniff

6. add robots.txt (point at sitemap)

7. add sitemap.xml
