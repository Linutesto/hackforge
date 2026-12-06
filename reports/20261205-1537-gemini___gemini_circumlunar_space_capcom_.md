# forge report — gemini://gemini.circumlunar.space/capcom/

*2026-12-05 15:37 · forge score **98/100** · 2653 ms · status 20*

**Title:** # CAPCOM Geminispace aggregator · **Server:** gemini.circumlunar.space · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://gemini.circumlunar.space/capcom/ → 20 text/gemini, 18795 bytes, 0 internal + 25 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ✅ **malformed-url-handling** — REPRODUCED (value: medium)  
  hypothesis: The Gemini server returns a 5x or 6x error status (or a verbose error page) when given a malformed or oddly-encoded URL rather than a clean 20/30/4x.  
  verdict: All six malformed inputs returned 5x status codes (51, 53, 59) with descriptive error messages instead of clean 20/30/4x responses, confirming the server uses 5xx for request-level errors.  

  ```
  EV: empty => status=53 body_len=39 snippet=' No proxying to other hosts or ports!\r\n'
  EV: no-scheme => status=53 body_len=39 snippet=' No proxying to other hosts or ports!\r\n'
  EV: bad-scheme => status=53 body_len=37 snippet=' No proxying to non-Gemini content!\r\n'
  EV: crlf-inject => status=51 body_len=13 snippet=' Not found!\r\n'
  EV: unicode => status=51 body_len=13 snippet=' Not found!\r\n'
  EV: very-long => status=59 body_len=20 snippet=' Request too long!\r\n'
  ```

- ✅ **path-traversal-capcom** — REPRODUCED (value: medium)  
  hypothesis: The server resolves relative path segments (e.g. ../) and either serves content from a parent directory or returns a distinct 4x/5x status, revealing filesystem layout.  
  verdict: Server returns a custom 50 status with a witty 'traversal defeated' message for ../ and %2e%2e/ paths, while ./ is normalized and serves content normally — confirming distinct handling of traversal se  

  ```
  EV: traversal-up1 => status=50 len=56 snippet=' Your directory traversal technique has been defeated!\r\n'
  EV: traversal-up2 => status=50 len=56 snippet=' Your directory traversal technique has been defeated!\r\n'
  EV: dot-segment => status=20 len=18809 snippet=' text/gemini\r\n# CAPCOM Geminispace aggregator\n\nCAPCOM is a public aggregator of subscribable Gemini '
  EV: encoded-slash => status=50 len=56 snippet=' Your directory traversal technique has been defeated!\r\n'
  ```

- ❌ **redirect-following** — NOT_REPRODUCED (value: low)  
  hypothesis: Some external gemini:// links (especially gemini://post/ which has no host) trigger a 3x redirect that the server resolves, potentially leaking internal hostnames or paths.  
  verdict: No 3x redirects observed; gemini://post/ failed DNS resolution and the other two URLs returned 20 (success) with no redirect headers.  

  ```
  EV: no-host-post => EXCEPTION [Errno -2] Name or service not known
  EV: root => status=20 len=828 snippet=' text/gemini\r\n# Circumlunar Gemini Outpost\n\n## Project Gemini has moved!!!\n\nThis server, gemini.circumlunar.space, is no'
  EV: capcom-index => status=20 len=18809 snippet=' text/gemini\r\n# CAPCOM Geminispace aggregator\n\nCAPCOM is a public aggregator of subscribable Gemini pages and Gemini Ato'
  ```

- ❌ **cert-details** — NOT_REPRODUCED (value: low)  
  hypothesis: The TLS certificate is self-signed or issued for a different hostname; extracting CN/SAN fields reveals the real identity and whether a hostname mismatch exists.  
  verdict: With CERT_NONE the dict is empty and the strict-context retry failed due to a missing server_hostname argument, so no CN/SAN/issuer info was extracted; only a 396-byte DER blob was obtained.  

  ```
  EV: cert_dict={}
  EV: cert_bin_len=396
  EV: strict_exception=check_hostname requires server_hostname
  ```

- ✅ **large-request-body** — REPRODUCED (value: medium)  
  hypothesis: The Gemini server accepts or rejects a request URL longer than ~1024 bytes; a very long URL may trigger a 59/61 (client error) or silently truncate.  
  verdict: URLs ≥1025 bytes consistently return status 59 (client error); the threshold is sharp between 297 (40) and 1065 (59), confirming a ~1024-byte limit with no silent truncation.  

  ```
  EV: url_len=41 => status=20 body_len=18811
  EV: url_len=297 => status=40 body_len=23
  EV: url_len=1065 => status=59 body_len=22
  EV: url_len=2089 => status=59 body_len=22
  EV: url_len=4137 => status=59 body_len=22
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
