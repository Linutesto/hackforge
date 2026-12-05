# forge report — https://yandesbiens.com

*2026-12-05 10:41 · forge score **92/100** · 226 ms · status 200*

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


## Fixes

1. restrict to known origins

2. add CSRF token (or verify SameSite cookie protects it)

3. add robots.txt (point at sitemap)

4. add sitemap.xml
