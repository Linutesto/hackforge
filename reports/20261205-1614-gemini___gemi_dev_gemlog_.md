# forge report — gemini://gemi.dev/gemlog/

*2026-12-05 16:14 · forge score **98/100** · 2647 ms · status 20*

**Title:** # 🤨 Curiouser and Curiouser · **Server:** gemi.dev · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://gemi.dev/gemlog/ → 20 text/gemini, 7134 bytes, 0 internal + 0 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ❓ **gemini-root-index** — INCONCLUSIVE (value: low)  
  hypothesis: The capsule root gemini://gemi.dev/ serves a navigable index with links, while /gemlog/ is a dead-end with zero internal links.  
  verdict: verdict failed: timed out  

- ❓ **gemlog-pagination-guess** — INCONCLUSIVE (value: none)  
  hypothesis: The gemlog likely has older entries at predictable paths like /gemlog/2/, /gemlog/archive/, or /gemlog/page/2/ even though no links were found.  
  verdict: All probes failed with a bytes/str type error in the recv loop, so no candidate paths were actually tested.  

  ```
  EV: /gemlog/2/ error=memoryview: a bytes-like object is required, not 'str'
  EV: /gemlog/archive/ error=memoryview: a bytes-like object is required, not 'str'
  EV: /gemlog/page/2/ error=memoryview: a bytes-like object is required, not 'str'
  EV: /gemlog/old/ error=memoryview: a bytes-like object is required, not 'str'
  EV: /gemlog/index/ error=memoryview: a bytes-like object is required, not 'str'
  EV: /gemlog/1/ error=memoryview: a bytes-like object is required, not 'str'
  ```

- ❓ **tls-cert-details** — INCONCLUSIVE (value: low)  
  hypothesis: The self-signed cert has a specific CN/SAN and expiry that reveals whether it's Let's Encrypt, a custom CA, or a fully self-signed capsule identity key.  
  verdict: verdict failed: Server disconnected without sending a response.  

  ```
  EV: no parsed cert, DER len=484
  EV: pem_head=-----BEGIN CERTIFICATE-----
  ```

- ❓ **gemini-wellknown-services** — INCONCLUSIVE (value: low)  
  hypothesis: The capsule may expose /.well-known/gemini-service or /.well-known/change-password (Gemini extension) even though HTTP well-known probes returned nothing.  
  verdict: All four probes failed with a memoryview/bytes error (likely a TLS or socket-level issue with the Gemini connection), so no actual well-known responses were observed.  

  ```
  EV: /.well-known/gemini-service error=memoryview: a bytes-like object is required, not 'str'
  EV: /.well-known/host-meta error=memoryview: a bytes-like object is required, not 'str'
  EV: /.well-known/nodeinfo error=memoryview: a bytes-like object is required, not 'str'
  EV: /.well-known/ error=memoryview: a bytes-like object is required, not 'str'
  ```

- ❌ **gemlog-feed-rss** — NOT_REPRODUCED (value: low)  
  hypothesis: A companion RSS/Atom feed exists at /gemlog/feed.xml or /gemlog/feed/ served over the same host (possibly on port 443 via HTTP), bridging the Gemini capsule to the web.  
  verdict: All six feed paths returned connection refused on port 443, indicating no HTTP/HTTPS listener exists on gemi.dev — the capsule is Gemini-only (port 1965) with no web bridge.  

  ```
  EV: /gemlog/feed.xml error=[Errno 111] Connection refused
  EV: /gemlog/atom.xml error=[Errno 111] Connection refused
  EV: /gemlog/feed/ error=[Errno 111] Connection refused
  EV: /feed/ error=[Errno 111] Connection refused
  EV: /rss/ error=[Errno 111] Connection refused
  EV: /gemlog/rss/ error=[Errno 111] Connection refused
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
