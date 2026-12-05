# forge report — https://yandesbiens.com

*2026-12-05 10:42 · forge score **92/100** · 210 ms · status 200*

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

- ❌ **honeypot-bypass-subscribe** — NOT_REPRODUCED (value: low)  
  hypothesis: The 'website' hidden field is a honeypot; submitting it non-empty silently drops the subscription or returns a success-like response without actually storing the entry.  
  verdict: All three payloads returned identical 400 responses, so no divergence was observed to confirm or deny the honeypot behavior—likely the endpoint expects JSON or a different content-type rather than for  

  ```
  EV: payload={'email': 'test1@example.com', 'website': ''} -> 400 body='{"ok":false,"error":"bad request"}'
  EV: payload={'email': 'test2@example.com', 'website': 'https://spam.com'} -> 400 body='{"ok":false,"error":"bad request"}'
  EV: payload={'email': 'not-an-email', 'website': ''} -> 400 body='{"ok":false,"error":"bad request"}'
  ```

- ❌ **api-enumeration** — NOT_REPRODUCED (value: low)  
  hypothesis: Beyond /api/subscribe there are other /api/* routes (e.g. /api/contact, /api/health, /api/newsletter) that return JSON or 405 rather than 404, exposing a broader API surface.  
  verdict: All /api/* paths return 200 with the same HTML page (likely a catch-all SPA route), not distinct JSON or 405 responses, so no broader API surface is actually exposed.  

  ```
  EV: GET /api/subscribe -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  EV: GET /api/contact -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  EV: GET /api/health -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  EV: GET /api/newsletter -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  EV: GET /api/ping -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  EV: GET /api/status -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  EV: GET /api/users -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  EV: GET /api/posts -> 200 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-s'
  ```

- ✅ **method-probing-subscribe** — REPRODUCED (value: low)  
  hypothesis: The /api/subscribe endpoint accepts GET, PUT, or DELETE (returning 405 or a different response) rather than only POST, revealing permissive routing.  
  verdict: GET and HEAD return 200 (serving the full HTML page) while OPTIONS/PUT/DELETE/PATCH return 405, confirming permissive routing beyond POST-only; the GET fallback to the HTML page is a minor routing qui  

  ```
  EV: OPTIONS https://yandesbiens.com/api/subscribe -> 405 Allow='' body=''
  EV: GET https://yandesbiens.com/api/subscribe -> 200 Allow='' body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=dev'
  EV: PUT https://yandesbiens.com/api/subscribe -> 405 Allow='' body=''
  EV: DELETE https://yandesbiens.com/api/subscribe -> 405 Allow='' body=''
  EV: PATCH https://yandesbiens.com/api/subscribe -> 405 Allow='' body=''
  EV: HEAD https://yandesbiens.com/api/subscribe -> 200 Allow='' body=''
  ```

- ❌ **verbose-error-trigger** — NOT_REPRODUCED (value: low)  
  hypothesis: Sending a malformed Content-Type or oversized body to /api/subscribe triggers a verbose error (stack trace, framework error page) rather than a generic 400/500.  
  verdict: All error responses return clean JSON ({"ok":false,"error":"bad request"}) with no stack traces or framework error pages; the API handles malformed/oversized input gracefully.  

  ```
  EV: JSON post -> 200 body='{"ok":true}'
  EV: Empty body -> 400 body='{"ok":false,"error":"bad request"}'
  EV: Oversized email -> 400 body='{"ok":false,"error":"bad request"}'
  ```

- ✅ **path-traversal-astro** — REPRODUCED (value: medium)  
  hypothesis: Astro/Cloudflare Pages serves static files and may expose directory-listing or fallback routes on unexpected paths (e.g. /_astro/, /_server-islands/, or a 404 page that leaks internal paths).  
  verdict: All unknown paths (/_astro/, /_server-islands/, /_image/, /404, /nonexistent-deep/path/) return 200 with the same 29974-byte HTML body (SPA fallback / catch-all 404 page) instead of a proper 404; /rss  

  ```
  EV: GET /_astro/ -> 200 len=29974 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: GET /_server-islands/ -> 200 len=29974 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: GET /_image/ -> 200 len=29974 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: GET /404 -> 200 len=29974 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: GET /nonexistent-deep/path/ -> 200 len=29974 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: GET /index.html -> 308 len=0 body=''
  EV: GET /feed.xml -> 200 len=29974 body='<!DOCTYPE html><html lang="en"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"'
  EV: GET /rss.xml -> 200 len=7430 body='<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Yan Desbiens — Éthiqueia</title><description>Reproducible local-first AI rese'
  ```


## Fixes

1. restrict to known origins

2. add CSRF token (or verify SameSite cookie protects it)

3. add robots.txt (point at sitemap)

4. add sitemap.xml
