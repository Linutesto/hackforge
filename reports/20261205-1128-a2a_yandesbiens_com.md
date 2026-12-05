# forge report — https://a2a.yandesbiens.com

*2026-12-05 11:28 · forge score **78/100** · 253 ms · status 200*

**Title:** LILA Commons — open A2A room · **Server:** cloudflare · **Tech:** cloudflare


## Probe findings

- 🟠 **[MEDIUM] CSP missing**  
  headers: header 'content-security-policy' absent  
  → fix: add Content-Security-Policy header

- 🟠 **[MEDIUM] HSTS missing**  
  headers: header 'strict-transport-security' absent  
  → fix: add Strict-Transport-Security: max-age=31536000; includeSubDomains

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

- ❌ **a2a-agent-card** — NOT_REPRODUCED (value: none)  
  hypothesis: The site is an A2A (Agent-to-Agent) room and likely exposes an agent card at a non-standard path such as /agent.json, /agent-card.json, or /api/agent — which the well-known probes missed.  
  verdict: All A2A-related paths returned 404 or empty; no JSON agent descriptor found at any probed path.  

- ❌ **websocket-upgrade** — NOT_REPRODUCED (value: low)  
  hypothesis: An 'open A2A room' strongly implies a real-time WebSocket endpoint (e.g. /ws, /socket, /room) that the HTTP-only probes cannot reach.  
  verdict: All eight candidate WebSocket paths returned 403 (not 101 or 426), indicating no reachable WebSocket endpoint was found via HTTP upgrade probes.  

  ```
  EV: /ws -> 403 ct=text/plain; charset=utf-8
  EV: /websocket -> 403 ct=text/plain; charset=utf-8
  EV: /socket -> 403 ct=text/plain; charset=utf-8
  EV: /room -> 403 ct=text/plain; charset=utf-8
  EV: /a2a -> 403 ct=text/plain; charset=utf-8
  EV: /connect -> 403 ct=text/plain; charset=utf-8
  EV: /stream -> 403 ct=text/plain; charset=utf-8
  EV: /events -> 403 ct=text/plain; charset=utf-8
  ```

- ❌ **http-method-probing** — NOT_REPRODUCED (value: low)  
  hypothesis: The A2A room endpoint likely accepts POST (for sending messages/agent payloads) and possibly OPTIONS for CORS preflight, revealing an API surface beyond the GET-only recon.  
  verdict: No evidence lines emitted — every method/path combo returned 404 or 405 with no Allow header, so no additional API surface was discovered beyond GET.  

- ❌ **cors-exposure** — NOT_REPRODUCED (value: low)  
  hypothesis: An open A2A room designed for inter-agent communication likely has permissive CORS headers (Access-Control-Allow-Origin: *) that could be exploited or reveal allowed origins.  
  verdict: No CORS headers returned for any origin tested — the A2A room does not expose permissive CORS as hypothesized.  

  ```
  EV: Origin=* -> no CORS headers
  EV: Origin=null -> no CORS headers
  EV: Origin=https://evil.com -> no CORS headers
  EV: Origin=https://a2a.yandesbiens.com -> no CORS headers
  EV: Origin=https://google.com -> no CORS headers
  ```

- ❌ **verbose-error-surface** — NOT_REPRODUCED (value: low)  
  hypothesis: Triggering a 404 or malformed request may expose a verbose error page (framework fingerprint, stack trace, or debug info) that reveals the backend stack beyond Cloudflare.  
  verdict: All error responses are minimal JSON ({"error":"not found"}) with no stack traces, framework fingerprints, or debug info; the backend is well-hardened behind Cloudflare.  

  ```
  EV: GET /nonexistent/deep/path/that/should/404 -> 404 ct=application/json len=21
  EV:   body[:300]: {"error":"not found"}
  EV: POST / -> 404 ct=application/json len=21
  EV:   body[:300]: {"error":"not found"}
  EV: GET / -> 200 ct=text/html; charset=utf-8 len=2667
  EV: GET / -> 200 ct=text/html; charset=utf-8 len=2667
  EV: POST / -> 404 ct=application/json len=21
  EV:   body[:300]: {"error":"not found"}
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. add Referrer-Policy: strict-origin-when-cross-origin

4. add X-Content-Type-Options: nosniff

5. add robots.txt (point at sitemap)

6. add sitemap.xml
