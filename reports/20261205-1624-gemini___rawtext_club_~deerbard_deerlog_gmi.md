# forge report — gemini://rawtext.club/~deerbard/deerlog.gmi

*2026-12-05 16:24 · forge score **98/100** · 2036 ms · status 20*

**Title:** # all deerbard's logs · **Server:** rawtext.club · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://rawtext.club/~deerbard/deerlog.gmi → 20 text/gemini, 15089 bytes, 0 internal + 0 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ❓ **parent-directory-listing** — INCONCLUSIVE (value: low)  
  hypothesis: The parent path /~deerbard/ may serve a directory listing or index page revealing other capsules/pages on the server.  
  verdict: verdict failed: timed out  

- ❓ **robots-txt-gemini** — INCONCLUSIVE (value: none)  
  hypothesis: The capsule may expose a robots.txt or similar metadata file at /~deerbard/robots.txt or /.well-known/ paths, revealing crawl policy or additional endpoints.  
  verdict: All three probes failed with a bytes/str type error in the socket read loop, so no status codes were captured to confirm or deny the hypothesis.  

  ```
  EV: /~deerbard/robots.txt -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /.well-known/gemini.txt -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /~deerbard/.well-known/gemini.txt -> error: memoryview: a bytes-like object is required, not 'str'
  ```

- ❌ **self-signed-cert-details** — NOT_REPRODUCED (value: low)  
  hypothesis: The TLS certificate is self-signed or has a non-standard chain; extracting subject/issuer may reveal the server operator identity or CA used, useful for fingerprinting.  
  verdict: CERT_NONE suppresses the peer cert dict; getpeercert() returned None so no subject/issuer/SAN data was extracted.  

  ```
  EV: no cert info returned (verify_mode=CERT_NONE hides dict)
  ```

- ❌ **gemini-form-submission** — NOT_REPRODUCED (value: none)  
  hypothesis: The deerlog page may contain a Gemini form (=> with input fields) that accepts search or query parameters; submitting a harmless payload could reveal dynamic content or a search backend.  
  verdict: Script crashed on SSL send (likely connection timeout or TLS handshake failure to rawtext.club:1965), so no page content was retrieved to check for Gemini forms.  

- ❓ **path-traversal-sibling-capsules** — INCONCLUSIVE (value: none)  
  hypothesis: Common sibling paths like /~deerbard/index.gmi, /~deerbard/log.gmi, or /~deerbard/feed.gmi may exist and return 20 instead of 404, revealing additional capsule content.  
  verdict: All probes failed with a bytes/str encoding bug in the recv loop, so no status codes were captured for any sibling path.  

  ```
  EV: /~deerbard/index.gmi -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /~deerbard/log.gmi -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /~deerbard/feed.gmi -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /~deerbard/blog.gmi -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /~deerbard/notes.gmi -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /~deerbard/about.gmi -> error: memoryview: a bytes-like object is required, not 'str'
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
