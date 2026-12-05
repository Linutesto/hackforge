# forge report — https://a2a.yandesbiens.com

*2026-12-05 11:04 · forge score **78/100** · 313 ms · status 200*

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

- ❌ **a2a-agent-card-existence** — NOT_REPRODUCED (value: none)  
  hypothesis: An A2A room likely exposes an agent card at /agent.json, /agent-card.json, or /api/agent but it wasn't in the standard well-known paths probed.  
  verdict: All 12 curated A2A/agent-related paths returned non-200 or no output was captured, yielding zero evidence lines.  

- ✅ **api-route-enumeration** — REPRODUCED (value: low)  
  hypothesis: The app exposes REST or RPC endpoints under /api/* or /v1/* that return JSON or trigger verbose errors on unknown sub-paths.  
  verdict: All probed paths return 404 with a consistent JSON body {"error":"not found"} and content-type application/json, confirming the app speaks JSON and has a catch-all JSON error handler, though no actual  

  ```
  EV: /api -> 404 ct=application/json len=21
  EV:   body: {"error":"not found"}
  EV: /api/ -> 404 ct=application/json len=21
  EV:   body: {"error":"not found"}
  EV: /api/rooms -> 404 ct=application/json len=21
  EV:   body: {"error":"not found"}
  EV: /api/messages -> 404 ct=application/json len=21
  EV:   body: {"error":"not found"}
  ```

- ❌ **websocket-or-sse-upgrade** — NOT_REPRODUCED (value: low)  
  hypothesis: An open A2A room likely uses WebSocket or Server-Sent Events for real-time messaging; the root or /ws path accepts an upgrade handshake.  
  verdict: All paths returned 403 (not 101), so no WebSocket upgrade handshake succeeded; the server echoes the Upgrade header but rejects the connection, likely requiring auth or a different protocol.  

  ```
  EV: / -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  EV: /ws -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  EV: /websocket -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  EV: /socket -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  EV: /events -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  EV: /sse -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  EV: /stream -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  EV: /room -> 403 ct=text/plain; charset=utf-8 upgrade=websocket
  ```

- ❌ **http-method-probing** — NOT_REPRODUCED (value: low)  
  hypothesis: The root or API paths accept POST/PUT/DELETE that are not advertised, possibly enabling direct message posting without a UI.  
  verdict: All OPTIONS requests returned 404 with no Allow header, so no hidden POST/PUT/DELETE methods were discovered on any tested path.  

  ```
  EV: OPTIONS / -> 404 allow= ct=application/json
  EV: OPTIONS /api -> 404 allow= ct=application/json
  EV: OPTIONS /api/messages -> 404 allow= ct=application/json
  EV: OPTIONS /api/rooms -> 404 allow= ct=application/json
  EV: OPTIONS /v1/messages -> 404 allow= ct=application/json
  ```

- ❌ **cloudflare-worker-error-leak** — NOT_REPRODUCED (value: low)  
  hypothesis: Cloudflare Workers may expose internal error details (stack traces, variable names, binding names) on malformed requests or unusual content-types.  
  verdict: All malformed/unusual requests returned clean 404 or 200 responses with no stack traces, variable names, or binding details leaked.  

  ```
  EV: POST / bad-ct -> 404 body[:300]: {"error":"not found"}
  EV: POST / bad-json -> 404 body[:300]: {"error":"not found"}
  EV: POST / array-body -> 404 body[:300]: {"error":"not found"}
  EV: GET / huge-header -> 200 body[:300]: <!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
  EV: POST / null-body -> 404 body[:300]: {"error":"not found"}
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. add Referrer-Policy: strict-origin-when-cross-origin

4. add X-Content-Type-Options: nosniff

5. add robots.txt (point at sitemap)

6. add sitemap.xml
