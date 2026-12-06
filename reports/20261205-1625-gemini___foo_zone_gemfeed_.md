# forge report — gemini://foo.zone/gemfeed/

*2026-12-05 16:25 · forge score **98/100** · 1973 ms · status 20*

**Title:** # Gemfeed of foo.zone · **Server:** foo.zone · **Tech:** —


## Probe findings

- ⚪ **[INFO] Gemini capsule reached over TLS :1965**  
  gemini: gemini://foo.zone/gemfeed/ → 20 text/gemini, 12835 bytes, 0 internal + 0 external links  
  → fix: n/a — gemini has no headers/cookies; surface is the gemtext itself

- ⚪ **[INFO] Gemini TLS cert unverifiable**  
  tls: strict verify failed (self-signed capsule?)  
  → fix: fine for gmi; consider a real cert for browsers


## Attack reproductions (Qwen4 → sandbox)

- ❓ **gemini-protocol-injection** — INCONCLUSIVE (value: low)  
  hypothesis: The Gemini server may misparse or reflect raw CRLF / non-standard bytes in the request URL, leaking internal state or enabling a response-split via the gemini:// URL itself.  
  verdict: All five probes failed with a client-side type error (str vs bytes in sendall), so no server response was ever received or inspected.  

  ```
  EV: path='/gemfeed/%0d%0aX-Injected:%20yes' error=memoryview: a bytes-like object is required, not 'str'
  EV: path='/gemfeed/../../../etc/passwd' error=memoryview: a bytes-like object is required, not 'str'
  EV: path='/gemfeed/?\r\n\r\n20 Fake\r\n' error=memoryview: a bytes-like object is required, not 'str'
  EV: path='/gemfeed/\x00null' error=memoryview: a bytes-like object is required, not 'str'
  EV: path='/gemfeed/..%252f..%252f' error=memoryview: a bytes-like object is required, not 'str'
  ```

- ❌ **gemini-index-enumeration** — NOT_REPRODUCED (value: none)  
  hypothesis: The gemfeed directory likely has sibling or parent paths (e.g. /gemfeed/feed, /gemfeed/archive, /gemfeed/rss, /gemfeed.atom) that return content or redirect, even though 0 links were parsed from the index.  
  verdict: All 16 paths failed with the same encoding bug (str vs bytes in sendall), so no actual HTTP/Gemini responses were retrieved to confirm or deny sibling paths.  

  ```
  EV: /gemfeed/feed -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/archive -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/index -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/atom -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/rss -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed.xml -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/entries -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/latest -> error: memoryview: a bytes-like object is required, not 'str'
  ```

- ❌ **gemini-redirect-chain** — NOT_REPRODUCED (value: none)  
  hypothesis: Status 30/31 responses may exist on sub-paths, and following them could reveal a canonical URL or external redirect not visible from the index.  
  verdict: Script crashed on first hop due to a bytes/str mismatch in sendall (missing .encode()), so no redirect chain was ever explored.  

  ```
  EV: hop0 error: memoryview: a bytes-like object is required, not 'str'
  ```

- ❌ **gemini-error-verbosity** — NOT_REPRODUCED (value: none)  
  hypothesis: Requesting a non-existent path or a malformed gemini URL will return a 40/50 status with a verbose error body that leaks server software or internal path structure.  
  verdict: All requests failed with a Python bytes/str type error (memoryview issue), so no status codes or error bodies were captured to confirm or deny the hypothesis.  

  ```
  EV: /gemfeed/nonexistent-page-xyz -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/ -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /nonexistent -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/./.././../ -> error: memoryview: a bytes-like object is required, not 'str'
  EV: /gemfeed/%ff%fe -> error: memoryview: a bytes-like object is required, not 'str'
  ```

- ❌ **gemini-external-link-harvest** — NOT_REPRODUCED (value: none)  
  hypothesis: The 12835-byte index body contains gemini:// or https:// links that the recon parser missed (e.g. due to encoding or unusual link syntax); extracting them may reveal an API or related capsule.  
  verdict: Script crashed on a bytes/str mismatch (buf += b'' then text.index('\r\n') on decoded str vs raw bytes), so no links were extracted or reported.  

  ```
  EV: error: memoryview: a bytes-like object is required, not 'str'
  ```


## Fixes

1. n/a — gemini has no headers/cookies; surface is the gemtext itself

2. fine for gmi; consider a real cert for browsers
