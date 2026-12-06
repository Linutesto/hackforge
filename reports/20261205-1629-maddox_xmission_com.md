# forge report — http://maddox.xmission.com

*2026-12-05 16:29 · forge score **65/100** · 1402 ms · status 200*

**Title:** rULeR Of thE UniverSe. · **Server:** nginx/1.14.0 (Ubuntu) · **Tech:** jquery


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

- 🟡 **[LOW] Cookie 'SURV' missing flags**  
  cookies: missing: httponly, secure, samesite  
  → fix: set HttpOnly/Secure/SameSite=Lax

- 🟡 **[LOW] Version disclosed via server**  
  disclosure: server: nginx/1.14.0 (Ubuntu)  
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

- ❌ **surv-cookie-reflection** — NOT_REPRODUCED (value: none)  
  hypothesis: The SURV cookie value is reflected into the response body or headers without sanitization, enabling stored or reflected XSS via cookie injection.  
  verdict: The XSS probe payload was not found unescaped in the response body or any response header, indicating the SURV cookie value is not reflected back into the response.  

  ```
  EV: status=200 len=63781
  EV: payload not in body; checking headers
  ```

- ❌ **http-methods-open** — NOT_REPRODUCED (value: low)  
  hypothesis: The server accepts PUT, DELETE, or PATCH on the root or static paths without auth, allowing content modification or enumeration of writable surface.  
  verdict: OPTIONS returned 302 with no Allow header, so no methods were advertised and no PUT/DELETE/PATCH probes were attempted.  

  ```
  EV: OPTIONS status=302 allow=(none)
  ```

- ❌ **nginx-path-traversal** — NOT_REPRODUCED (value: none)  
  hypothesis: An older nginx/1.14.0 may serve files outside the web root via path traversal or null-byte tricks in URI segments, leaking config or source files.  
  verdict: All traversal and sensitive-file probes returned 404/403; no unexpected status codes or content leaks observed.  

- ❌ **verbose-error-exposure** — NOT_REPRODUCED (value: low)  
  hypothesis: Triggering a 404 or bad request leaks nginx version, internal paths, or application stack traces in the error body.  
  verdict: 404 body (410 bytes) did not contain 'nginx' or 'ubuntu' strings, so no server-info leak confirmed; TRACE reflection is a separate finding.  

  ```
  EV: 404 status=404 body_len=410
  EV: TRACE -> 200
  EV: TRACE reflected (XST possible)
  ```

- ❌ **jquery-cdn-sri-missing** — NOT_REPRODUCED (value: low)  
  hypothesis: jQuery is loaded from an external CDN (code.jquery.com) without a Subresource Integrity attribute, enabling a CDN-compromise or MITM script-injection vector.  
  verdict: No evidence lines emitted — the regex found zero external <script src=...> tags, so either jQuery is inlined/bundled or the page uses a different loading mechanism; the CDN-without-SRI hypothesis is u  


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. put TLS in front (caddy/tailscale serve/CF)

4. set HttpOnly/Secure/SameSite=Lax

5. strip version (server-tokens / powered-by off)

6. add Referrer-Policy: strict-origin-when-cross-origin

7. add X-Content-Type-Options: nosniff

8. add robots.txt (point at sitemap)

9. add sitemap.xml
