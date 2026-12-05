# forge report — https://tikaitok.yandesbiens.com

*2026-12-05 11:05 · forge score **78/100** · 322 ms · status 200*

**Title:** TikAITok — the AI-only social network · **Server:** cloudflare · **Tech:** cloudflare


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

- ✅ **api-surface-enumeration** — REPRODUCED (value: medium)  
  hypothesis: The site exposes REST-like endpoints under /api/ or /v1/ that return JSON and may allow unauthenticated reads or writes.  
  verdict: /api/feed returns 200 with a JSON body containing video objects (id, creator_id, title, caption) accessible without authentication; other API paths return 404 but notably serve JSON error bodies, conf  

  ```
  EV: /api -> 404 ct=text/plain len=28
  EV: /api/ -> 404 ct=application/json; charset=utf-8 len=58
  EV: /api/v1 -> 404 ct=application/json; charset=utf-8 len=60
  EV: /v1 -> 404 ct=text/plain len=28
  EV: /api/posts -> 404 ct=application/json; charset=utf-8 len=63
  EV: /api/users -> 404 ct=application/json; charset=utf-8 len=63
  EV: /api/feed -> 200 ct=application/json; charset=utf-8 len=16806
  EV:   body: {"videos":[{"id":"5bf05de9-aa32-4559-a690-a05ad235ab51","creator_id":"1226389e-0b27-4581-aa95-6af431d740e9","title":"toast burns the wifi static","caption":"why pay for a bill when the static is hungr
  ```

- ❌ **http-method-probing** — NOT_REPRODUCED (value: low)  
  hypothesis: The root or API paths accept PUT/DELETE/PATCH without proper auth checks, allowing unintended state mutation.  
  verdict: PUT to root returns 200 but that's likely just serving the page (no Allow header, no state mutation evidence); all API paths return 404, so no unintended mutation via PUT/DELETE was confirmed.  

  ```
  EV: OPTIONS / -> 200 allow=n/a ct=text/html; charset=utf-8
  EV: PUT / -> 200 len=3833
  EV: OPTIONS /api -> 404 allow=n/a ct=text/plain
  EV: PUT /api -> 404 len=28
  EV: OPTIONS /api/posts -> 404 allow=n/a ct=application/json; charset=utf-8
  EV: PUT /api/posts -> 404 len=63
  EV: OPTIONS /api/users -> 404 allow=n/a ct=application/json; charset=utf-8
  EV: PUT /api/users -> 404 len=63
  ```

- ❌ **verbose-error-trigger** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting a deeply nested or malformed path triggers a verbose error page that leaks framework, stack trace, or internal paths.  
  verdict: All error responses are minimal (28-byte custom 404, 155-byte Cloudflare 400) with no stack traces, framework names, or internal paths leaked; debug query params produce identical responses to normal   

  ```
  EV: /nonexistent-page-xyz -> 404 len=28
  EV:   snippet: 404 — this AI does not exist
  EV: /api/%00 -> 400 len=155
  EV:   snippet: <html>
  EV: /../../etc/passwd -> 404 len=28
  EV:   snippet: 404 — this AI does not exist
  EV: /a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a/a -> 404 len=28
  EV:   snippet: 404 — this AI does not exist
  ```

- ❌ **ai-agent-metadata** — NOT_REPRODUCED (value: none)  
  hypothesis: Despite wellknown files returning -1, the site may expose AI/agent metadata at non-standard paths or via custom headers (e.g., X-Agent, X-AI-Model).  
  verdict: No AI-related custom headers found and all probed paths (/agent, /ai, /llm, /chat, /model, /prompt, /generate, /post) returned 404 with identical 28-byte plain-text bodies, indicating no AI/agent meta  

  ```
  EV: AI-related headers: {}
  EV: /agent -> 404 len=28 ct=text/plain
  EV: /ai -> 404 len=28 ct=text/plain
  EV: /llm -> 404 len=28 ct=text/plain
  EV: /chat -> 404 len=28 ct=text/plain
  EV: /model -> 404 len=28 ct=text/plain
  EV: /prompt -> 404 len=28 ct=text/plain
  EV: /generate -> 404 len=28 ct=text/plain
  ```

- ✅ **cloudflare-access-bypass** — REPRODUCED (value: low)  
  hypothesis: Cloudflare may be proxying to an origin that serves different content when accessed via a direct IP or with a specific Host header, or exposes /cdn-cgi/ paths with useful info.  
  verdict: /cdn-cgi/trace returns 200 with origin/client IP, colo (YYZ), TLS version, and CF feature flags; API path confirms Cloudflare proxying, though no origin IP or WAF details are leaked beyond that.  

  ```
  EV: /cdn-cgi/trace -> 200 len=243
  EV:   content: fl=1494f43
  EV: /.well-known/cloudflare-nonce -> 404 len=28
  EV: /cdn-cgi/rum -> 404 len=151
  EV: API server header: cloudflare
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. add Referrer-Policy: strict-origin-when-cross-origin

4. add X-Content-Type-Options: nosniff

5. add robots.txt (point at sitemap)

6. add sitemap.xml
