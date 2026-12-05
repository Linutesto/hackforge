# forge report — https://yandesbiens.com

*2026-12-05 11:26 · forge score **92/100** · 266 ms · status 200*

**Title:** yan desbiens — AI systems builder · **Server:** cloudflare · **Tech:** astro, cloudflare


Forms: 2 — `POST /api/subscribe` (email, website); `POST /api/subscribe` (email, website)


## Probe findings

- 🟡 **[LOW] CORS allows any origin**  
  cors: Access-Control-Allow-Origin: * (credentials: False)  
  → fix: restrict to known origins

- 🟡 **[LOW] POST form without visible CSRF token**  
  forms: action='/api/subscribe' inputs=['email', 'website']  
  → fix: add CSRF token (or verify SameSite cookie protects it)

- ⚪ **[INFO] No robots.txt**  
  hygiene: status -1  
  → fix: add robots.txt (point at sitemap)

- ⚪ **[INFO] No sitemap.xml**  
  hygiene: status -1  
  → fix: add sitemap.xml


## Attack reproductions (Qwen4 → sandbox)

- ✅ **subscribe-api-open-relay** — REPRODUCED (value: medium)  
  hypothesis: The /api/subscribe endpoint accepts arbitrary POST bodies without validation, potentially allowing injection or open relay behavior with unexpected content types.  
  verdict: All four variants (JSON, form, empty body, no content-type) return 200 with identical `{"ok":true}`, confirming zero input validation — even an empty POST is accepted as a successful subscription.  

  ```
  EV: json: status=200 len=11 body_start='{"ok":true}'
  EV: form: status=200 len=11 body_start='{"ok":true}'
  EV: empty: status=200 len=11 body_start='{"ok":true}'
  EV: no-ct: status=200 len=11 body_start='{"ok":true}'
  ```

- ❌ **astro-island-ssr-hydration** — NOT_REPRODUCED (value: none)  
  hypothesis: Astro islands with client-side hydration may expose component props or data via inline JSON scripts that leak internal state or API keys.  
  verdict: No astro-island elements or application/json script tags were found in the homepage HTML, so no embedded props or API keys to inspect.  

  ```
  EV: no astro-island or json scripts found
  ```

- ❌ **cf-insights-telemetry-leak** — NOT_REPRODUCED (value: none)  
  hypothesis: Cloudflare Insights script may be loaded without a beacon token, exposing analytics data or allowing request interception via a predictable endpoint.  
  verdict: No Cloudflare Insights script tag was found on the page, so the hypothesis about token exposure or endpoint interception could not be tested.  

  ```
  EV: no cloudflareinsights script found
  ```

- ❌ **verbose-404-error-body** — NOT_REPRODUCED (value: low)  
  hypothesis: A non-existent path triggers an Astro/Cloudflare error page that may reveal framework version, stack trace, or internal route structure.  
  verdict: All 404-triggering paths return HTTP 200 with the same HTML page (likely a catch-all/SPA fallback), so no distinct error page, stack trace, or framework version leak is exposed.  

  ```
  EV: /api/nonexistent: status=200 ct=text/html; charset=utf-8 body_start='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: /_astro/missing.js: status=200 ct=text/html; charset=utf-8 body_start='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: /deep/nested/missing/page: status=200 ct=text/html; charset=utf-8 body_start='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: /?q=test: status=200 ct=text/html; charset=utf-8 body_start='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  ```

- ❌ **internal-link-enumeration** — NOT_REPRODUCED (value: low)  
  hypothesis: The 32 internal links include undocumented or draft routes (e.g., /drafts, /preview, /api/*) that are accessible but not linked in navigation.  
  verdict: No /drafts, /preview, or /api/* routes found; all 27 unique internal links are standard pages, RSS feeds, assets, or anchor fragments — no hidden or undocumented endpoints discovered.  

  ```
  EV: /rss.xml: status=200 ct=application/xml
  EV: /rss/benchmarks.xml: status=200 ct=application/xml
  EV: /rss/research.xml: status=200 ct=application/xml
  EV: /rss/newsletter.xml: status=200 ct=application/xml
  EV: /sitemap-index.xml: status=200 ct=application/xml
  EV: /favicon.svg: status=200 ct=image/svg+xml
  EV: /_astro/_slug_.BzjtrXTX.css: status=200 ct=text/css; charset=utf-8
  EV: /_astro/index.BACXILpZ.css: status=200 ct=text/css; charset=utf-8
  ```


## Fixes

1. restrict to known origins

2. add CSRF token (or verify SameSite cookie protects it)

3. add robots.txt (point at sitemap)

4. add sitemap.xml
