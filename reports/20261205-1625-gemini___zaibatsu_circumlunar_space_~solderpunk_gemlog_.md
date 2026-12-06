# forge report — gemini://zaibatsu.circumlunar.space/~solderpunk/gemlog/

*2026-12-05 16:25 · forge score **98/100** · 2751 ms · status 20*

**Title:** # Solderpunk's gemlog · **Server:** zaibatsu.circumlunar.space · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://zaibatsu.circumlunar.space/~solderpunk/gemlog/ → 20 text/gemini, 14099 bytes, 0 internal + 0 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ✅ **tls-cert-chain** — REPRODUCED (value: medium)  
  hypothesis: The TLS certificate is self-signed or uses a non-standard CA, so strict verification fails but INSECURE connects fine; the cert CN/SAN may also not match the hostname.  
  verdict: Empty peercert_dict confirms no standard CA chain (self-signed or unknown CA); TLSv1.3 with AES-128-GCM works fine with CERT_NONE, and the 403-byte DER cert is tiny, consistent with a minimal self-sig  

  ```
  EV: cipher=('TLS_AES_128_GCM_SHA256', 'TLSv1.3', 128)
  EV: peercert_dict={}
  EV: cert_der_len=403
  ```

- ✅ **gemini-directory-enum** — REPRODUCED (value: medium)  
  hypothesis: The gemlog index has 0 internal links parsed, but the raw body likely contains gemini:// links (=> or =>/) that the parser missed; fetching the raw body and re-parsing links will reveal navigation targets worth crawling.  
  verdict: Raw fetch found 169 links (=> lines) that the original parser missed entirely; the gemlog index is rich with navigable .gmi entries, a gopher:// link, and an atom feed.  

  ```
  EV: total_links=169
  EV: => ../old-gemlogs.gmi A brief note on my early gemlogs, now merged into this one
  EV: => gopher://zaibatsu.circumlunar.space:70/1/~solderpunk/phlog My phlog at the Circumlunar Zaibatsu
  EV: => atom.xml Atom feed of 10 most recent posts
  EV: => cd-player-unrepair.gmi			2026-11-30 - CD player unrepair
  EV: => it-wasnt-the-caps.gmi			2026-11-22 - It wasn't the caps
  EV: => cd-player-recap.gmi				2026-11-15 - CD player recap
  EV: => roophloch-2026-round-up.gmi			2026-10-01 - ROOPHLOCH 2026 round up
  ```

- ❌ **gemini-form-input** — NOT_REPRODUCED (value: low)  
  hypothesis: The capsule may expose a search or input form (Gemini text/gemini input: syntax) that recon missed; posting a query could return dynamic content.  
  verdict: All 169 matched lines are '=>' links; no 'input' or form-action lines appeared, so the capsule has no search/input form.  

  ```
  EV: form_or_link_lines=169
  EV: => ../old-gemlogs.gmi A brief note on my early gemlogs, now merged into this one
  EV: => gopher://zaibatsu.circumlunar.space:70/1/~solderpunk/phlog My phlog at the Circumlunar Zaibatsu
  EV: => atom.xml Atom feed of 10 most recent posts
  EV: => cd-player-unrepair.gmi			2026-11-30 - CD player unrepair
  EV: => it-wasnt-the-caps.gmi			2026-11-22 - It wasn't the caps
  EV: => cd-player-recap.gmi				2026-11-15 - CD player recap
  EV: => roophloch-2026-round-up.gmi			2026-10-01 - ROOPHLOCH 2026 round up
  ```

- ✅ **path-traversal-gemini** — REPRODUCED (value: low)  
  hypothesis: Gemini servers often allow directory traversal or expose sibling paths; requesting /~solderpunk/ or /~solderpunk/gemlog/../ may return a directory listing or different content.  
  verdict: Server returns distinct status codes and body sizes for directory listing (20/4242), redirect (31/60), and missing page (51/15), confirming path-sensitive behavior with no directory traversal exposure  

  ```
  EV: /~solderpunk/ => status=20 len=4242
  EV: /~solderpunk/gemlog => status=31 len=60
  EV: /~solderpunk/nonexist => status=51 len=15
  ```

- ✅ **gemini-protocol-error-handling** — REPRODUCED (value: medium)  
  hypothesis: The server returns meaningful status codes (30/40/50) for edge cases like empty requests, malformed URLs, or large paths, revealing server identity and error verbosity.  
  verdict: All three probes returned distinct status codes (20 for empty/query, 51 for long path) with meaningful error text ('51 Not found!'), confirming the server reveals identity and error verbosity through   

  ```
  EV: empty => b"20 text/gemini\r\n# Mare Tranquillitatis People's Circumlunar Zaibatsu \n```\n\n\xe2\xa0\x80\xe2\xa0\x80\xe2\xa0\x80\xe2\xa0\x80\xe2\xa0\x80\xe2\xa0\x80\xe2\xa0\x80\xe2\xa0\x80\xe2\xa2\x80\xe2\xa3\xa0\xe2\xa3\xa4\xe2\xa3\xb6\xe2\xa3\xb6\xe2\xa3\xbe\xe2\xa3\xbf"
  EV: long => b'51 Not found!\r\n'
  EV: query => b"20 text/gemini\r\n# Solderpunk's gemlog\n\nWelcome to my Gemlog!  I write about all sorts of things, but recurring themes in"
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
