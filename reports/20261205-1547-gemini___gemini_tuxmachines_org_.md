# forge report — gemini://gemini.tuxmachines.org/

*2026-12-05 15:47 · forge score **98/100** · 1136 ms · status 20*

**Title:** # Tux Machines · **Server:** gemini.tuxmachines.org · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://gemini.tuxmachines.org/ → 20 text/gemini, 2632 bytes, 0 internal + 0 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ❌ **cert-details** — NOT_REPRODUCED (value: none)  
  hypothesis: The self-signed certificate has a short expiry or missing SAN, making it a weak trust anchor worth flagging.  
  verdict: The probe failed due to a Python API error (create_connection not available on SSLContext), so no certificate data was retrieved to evaluate expiry or SAN.  

  ```
  EV: cert probe error: 'SSLContext' object has no attribute 'create_connection'
  ```

- ❌ **root-body-parse** — NOT_REPRODUCED (value: none)  
  hypothesis: The 2632-byte root page contains links or structure the recon parser missed (e.g., non-standard link syntax or missing trailing newline).  
  verdict: Script failed due to API misuse (SSLContext has no create_connection); no page content was fetched or inspected.  

  ```
  EV: body parse error: 'SSLContext' object has no attribute 'create_connection'
  ```

- ❌ **robots-txt** — NOT_REPRODUCED (value: none)  
  hypothesis: A /robots.txt exists and may expose crawl policy or hidden paths.  
  verdict: The probe failed due to a Python API error (SSLContext has no create_connection; should use socket.create_connection then wrap_socket), so no robots.txt response was ever received.  

  ```
  EV: robots probe error: 'SSLContext' object has no attribute 'create_connection'
  ```

- ❌ **path-traversal-404** — NOT_REPRODUCED (value: none)  
  hypothesis: Requesting a non-existent path returns a descriptive 40/5x Gemini error rather than a generic one, leaking server or software info.  
  verdict: Code bug: `create_connection` is a method of `socket`, not `ssl.SSLContext`; the probe never reached the server so no 404 response was observed.  

  ```
  EV: 404 probe error: 'SSLContext' object has no attribute 'create_connection'
  ```

- ❌ **tls-version-cipher** — NOT_REPRODUCED (value: none)  
  hypothesis: The capsule negotiates an outdated TLS version or weak cipher suite (e.g., TLS 1.1 or CBC-mode), which is a hardening opportunity.  
  verdict: The probe failed due to a Python API error (SSLContext lacks create_connection in this runtime), so no TLS version or cipher data was obtained.  

  ```
  EV: tls probe error: 'SSLContext' object has no attribute 'create_connection'
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
