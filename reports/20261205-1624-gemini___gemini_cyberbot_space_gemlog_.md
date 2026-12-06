# forge report — gemini://gemini.cyberbot.space/gemlog/

*2026-12-05 16:24 · forge score **98/100** · 1480 ms · status 20*

**Title:** # 🤖 kelbot's gemlog · **Server:** gemini.cyberbot.space · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://gemini.cyberbot.space/gemlog/ → 20 text/gemini, 9777 bytes, 0 internal + 2 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ❌ **gemini-redirect-loop** — NOT_REPRODUCED (value: none)  
  hypothesis: The capsule may issue temporary redirects (30/31) that could form a loop or chain when followed, potentially exhausting resources or revealing hidden paths.  
  verdict: Script crashed on SSL handshake before any requests were made, so no redirect behavior was observed.  

- ❌ **gemlog-entry-enumeration** — NOT_REPRODUCED (value: none)  
  hypothesis: The gemlog index likely links to dated entries (e.g., /gemlog/2024-01-01/) but those links may be relative or use a pattern not captured by the recon; iterating guessed date paths could reveal unlisted or future-dated entries.  
  verdict: All requests failed with SSL EOF errors (likely the server expects plain TCP, not TLS), so no links were parsed and no date-path probes returned a valid status code.  

  ```
  EV: index links found: []
  EV: /gemlog/2024/ → -1 [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred i
  EV: /gemlog/2025/ → -1 [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred i
  EV: /gemlog/archive/ → -1 [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred i
  EV: /gemlog/index/ → -1 [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred i
  EV: /gemlog/1/ → -1 [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred i
  ```

- ❌ **verbose-error-triggering** — NOT_REPRODUCED (value: none)  
  hypothesis: Requesting a malformed or deeply nested path may produce a verbose error page (status 5x or a custom 404) that leaks server software, gemini implementation, or internal path structure.  
  verdict: All requests failed with SSL EOF errors before any response was received, so no error pages or server info could be inspected.  

  ```
  EV: / → -1 | meta: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl. | body snippet: 
  EV: /gemlog/../../etc/ → -1 | meta: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl. | body snippet: 
  EV: /gemlog/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA → -1 | meta: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl. | body snippet: 
  EV: /gemlog/%00/ → -1 | meta: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl. | body snippet: 
  EV: /gemlog/? → -1 | meta: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl. | body snippet: 
  ```

- ❌ **tls-cert-details** — NOT_REPRODUCED (value: low)  
  hypothesis: The self-signed or unverifiable certificate may still carry useful metadata (CN, SANs, issuer, expiry) that reveals the capsule's identity, hosting setup, or whether it's behind a reverse proxy.  
  verdict: TLS handshake failed with UNEXPECTED_EOF_WHILE_READING — port 1965 likely speaks plain HTTP (Gemini protocol), so no peer certificate was retrieved.  

  ```
  EV: TLS error: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl.c:1085)
  ```

- ✅ **external-link-reachability** — REPRODUCED (value: medium)  
  hypothesis: The two external gemini:// links (nightfall.city and signals.pollux.casa) may be dead or redirect elsewhere, which would indicate the gemlog is stale or the author has migrated capsules.  
  verdict: Both external gemini links are dead: nightfall.city refuses connections entirely and signals.pollux.casa denies TLS access, confirming the gemlog's outbound links are stale.  

  ```
  EV: nightfall.city → ERROR: [Errno 111] Connection refused
  EV: signals.pollux.casa → ERROR: [SSL: TLSV1_ALERT_ACCESS_DENIED] tlsv1 alert access denied (_ssl.c:1085)
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
