# forge report — gemini://idiomdrottning.org/

*2026-12-05 15:59 · forge score **98/100** · 776 ms · status 20*

**Title:** # Idiomdrottning · **Server:** idiomdrottning.org · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://idiomdrottning.org/ → 20 text/gemini, 728 bytes, 0 internal + 1 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ✅ **http-fallback** — REPRODUCED (value: low)  
  hypothesis: The same origin serves a plain HTTP gateway on port 80, potentially revealing different content or a redirect to Gemini.  
  verdict: Port 80 returns a 301 redirect to https://idiomdrottning.org/ served by nginx, confirming a plain HTTP gateway exists but simply redirects to HTTPS rather than serving distinct content or a Gemini gat  

  ```
  EV: Gemini body len=753
  EV: HTTP/80 response first 200 bytes: b'HTTP/1.1 301 Moved Permanently\r\nServer: nginx\r\nDate: Sat, 05 Dec 2026 20:51:12 GMT\r\nContent-Type: text/html\r\nContent-Length: 162\r\nConnection: close\r\nLocation: https://idiomdrottning.org/\r\n\r\n<html>\r\n<h'
  ```

- ❌ **gemini-404-verbose** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting a non-existent path returns a verbose 5x error page that leaks server software or directory structure.  
  verdict: Status is 51 (not found) but the body is just 'Not found!' with no server software, directory structure, or verbose error details leaked.  

  ```
  EV: 404 status=51 body= Not found!
  ```

- ❌ **gemini-input-fuzzing** — NOT_REPRODUCED (value: low)  
  hypothesis: The capsule exposes a Gemini form (input field) on some path that accepts text and returns dynamic content, enabling harmless payload injection.  
  verdict: All four common Gemini form paths returned 51 (Not found), so no input-accepting form was discovered on this capsule.  

  ```
  EV: /search -> status=51 len=15 snippet= Not found!
  EV: /cgi-bin/ -> status=51 len=15 snippet= Not found!
  EV: /form -> status=51 len=15 snippet= Not found!
  EV: /query -> status=51 len=15 snippet= Not found!
  ```

- ❌ **cert-selfsigned-details** — NOT_REPRODUCED (value: low)  
  hypothesis: The TLS certificate is self-signed with a specific CN/SAN that reveals the issuing tool or hostname pattern, useful for fingerprinting the server stack.  
  verdict: getpeercert() returned an empty dict because CERT_NONE suppresses parsed fields; only the DER blob length (1294 bytes) was captured, not subject/issuer/SAN details.  

  ```
  EV: DER cert len=1294
  EV: Parsed cert: {}
  ```

- ❌ **gemini-path-traversal** — NOT_REPRODUCED (value: low)  
  hypothesis: The Gemini server is vulnerable to path traversal via ../ segments, potentially escaping the document root and exposing sibling directories or config files.  
  verdict: Both ../ traversal payloads returned status 50 with an explicit 'directory traversal technique has been defeated' message, showing the server actively blocks escaping the document root.  

  ```
  EV: gemini://idiomdrottning.org/../../etc/passwd -> status=50 snippet= Your directory traversal technique has been defeated!
  EV: gemini://idiomdrottning.org/..%2f..%2f -> status=50 snippet= Your directory traversal technique has been defeated!
  EV: gemini://idiomdrottning.org/./././ -> status=31 snippet= gemini://idiomdrottning.org/././.
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
