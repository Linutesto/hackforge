# forge report — https://jsonplaceholder.typicode.com

*2026-12-05 12:02 · forge score **78/100** · 252 ms · status 200*

**Title:** JSONPlaceholder - Free Fake REST API · **Server:** cloudflare · **Tech:** cloudflare, express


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

- ✅ **http-method-probing** — REPRODUCED (value: medium)  
  hypothesis: The API likely accepts POST, PUT, PATCH, and DELETE on resource endpoints like /posts/1, returning the mutated resource rather than 405.  
  verdict: PUT, PATCH, and DELETE return 200 with response bodies (PATCH notably 292 bytes), confirming mutation methods work on resource endpoints; POST returns 404 (no body to create into), and OPTIONS returns  

  ```
  EV: OPTIONS /posts/1 status=204 allow=
  EV: POST /posts/1 -> 404 len=2
  EV: PUT /posts/1 -> 200 len=13
  EV: PATCH /posts/1 -> 200 len=292
  EV: DELETE /posts/1 -> 200 len=2
  ```

- ✅ **error-verbose-leak** — REPRODUCED (value: medium)  
  hypothesis: Requesting a non-existent resource (e.g. /posts/9999) or sending malformed JSON will produce a verbose Express/JSON error body that leaks stack traces or internal structure.  
  verdict: 404s return empty bodies (no leak), but malformed JSON triggers a 500 with a full stack trace exposing /app/node_modules paths and internal body-parser structure.  

  ```
  EV: GET /posts/9999 -> 404 body={}
  EV: GET /posts/abc -> 404 body={}
  EV: POST bad JSON -> 500 body=SyntaxError: Unexpected token 'n', "#" is not valid JSON
  ```

- ✅ **api-resource-enumeration** — REPRODUCED (value: medium)  
  hypothesis: JSONPlaceholder exposes multiple REST resources (/posts, /comments, /albums, /users, /todos, /photos) and each returns a full collection by default, potentially leaking large payloads without pagination.  
  verdict: All 6 known resources return 200 with full collections (photos alone is ~1MB); guessed extras (/categories, /tags, /replies, /articles) return 404, confirming the API surface is exactly those 6 and pa  

  ```
  EV: /posts -> 200 len=27520
  EV: /comments -> 200 len=157745
  EV: /albums -> 200 len=9333
  EV: /users -> 200 len=5645
  EV: /todos -> 200 len=24311
  EV: /photos -> 200 len=1039898
  EV: /categories -> 404 len=2
  EV: /tags -> 404 len=2
  ```

- ✅ **query-param-injection** — REPRODUCED (value: medium)  
  hypothesis: The API supports filtering via query parameters (e.g. ?userId=1) and may reflect unescaped values or allow unexpected parameter names without validation.  
  verdict: API silently accepts known filters (userId, _limit), ignores unknown params without error, and _limit=-1 returns all posts (27260 bytes) vs filtered subsets, confirming permissive parameter handling w  

  ```
  EV: ?userId=1 -> 200 len=2726
  EV: ?_limit=2 -> 200 body=[
  EV: ?_limit=-1 -> 200 len=27260
  EV: ?unknown=1 -> 200 len=27520
  ```

- ❌ **content-type-sniffing** — NOT_REPRODUCED (value: low)  
  hypothesis: Without X-Content-Type-Options: nosniff, the browser may MIME-sniff responses; sending a request with an unexpected Accept header or hitting an endpoint that returns HTML instead of JSON could enable content-type confusion.  
  verdict: Server always returns application/json regardless of Accept header, so no content-type confusion is possible even without nosniff.  

  ```
  EV: Accept:text/html -> 200 ct=application/json; charset=utf-8 body_start={
  EV: Accept:application/json -> 200 ct=application/json; charset=utf-8 body_start={
  EV: Accept:*/* -> 200 ct=application/json; charset=utf-8 body_start={
  EV: Accept:text/xml -> 200 ct=application/json; charset=utf-8 body_start={
  ```


## Fixes

1. add Content-Security-Policy header

2. add Strict-Transport-Security: max-age=31536000; includeSubDomains

3. add Referrer-Policy: strict-origin-when-cross-origin

4. add X-Content-Type-Options: nosniff

5. add robots.txt (point at sitemap)

6. add sitemap.xml
