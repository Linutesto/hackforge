# forge report — https://smith.langchain.com

*2026-12-05 11:09 · forge score **92/100** · 536 ms · status 200*

**Title:** LangSmith · **Server:** nginx · **Tech:** —


## Probe findings

- 🟡 **[LOW] Cookie 'GCLB' missing flags**  
  cookies: missing: secure, samesite  
  → fix: set HttpOnly/Secure/SameSite=Lax

- 🟡 **[LOW] Referrer-Policy missing**  
  headers: header 'referrer-policy' absent  
  → fix: add Referrer-Policy: strict-origin-when-cross-origin

- ⚪ **[INFO] No robots.txt**  
  hygiene: status -1  
  → fix: add robots.txt (point at sitemap)

- ⚪ **[INFO] No sitemap.xml**  
  hygiene: status -1  
  → fix: add sitemap.xml


## Attack reproductions (Qwen4 → sandbox)

- ❌ **api-v1-enumeration** — NOT_REPRODUCED (value: low)  
  hypothesis: LangSmith exposes a REST API under /api/v1/ that returns structured JSON (possibly requiring auth), revealing public endpoints for runs, projects, or datasets.  
  verdict: All paths return 200 with identical text/html (610336 bytes), indicating a catch-all SPA route rather than distinct JSON API endpoints; no structured JSON responses observed.  

  ```
  EV: /api/v1/ => 200 ct=text/html len=610336
  EV: /api/ => 200 ct=text/html len=610336
  EV: /v1/ => 200 ct=text/html len=610336
  EV: /api/v1/runs => 200 ct=text/html len=610336
  EV: /api/v1/projects => 200 ct=text/html len=610336
  EV: /api/v1/datasets => 200 ct=text/html len=610336
  EV: /api/v1/sessions => 200 ct=text/html len=610336
  ```

- ❌ **auth-surface-401-probe** — NOT_REPRODUCED (value: low)  
  hypothesis: Several application routes (e.g., /projects, /settings, /datasets) return 401 or redirect to login rather than 200, revealing the authenticated surface area.  
  verdict: All 11 routes returned 200 with identical body length (610336), indicating a catch-all SPA that serves the same HTML shell regardless of path—no server-side gating or 401/302 differentiation was obser  

  ```
  EV: /projects => 200 loc= len=610336
  EV: /settings => 200 loc= len=610336
  EV: /datasets => 200 loc= len=610336
  EV: /runs => 200 loc= len=610336
  EV: /traces => 200 loc= len=610336
  EV: /dashboard => 200 loc= len=610336
  EV: /account => 200 loc= len=610336
  EV: /login => 200 loc= len=610336
  ```

- ❌ **verbose-error-trigger** — NOT_REPRODUCED (value: low)  
  hypothesis: Requesting a malformed or non-existent API path with a JSON accept header triggers a verbose error body (stack trace, debug info) rather than a plain HTML 404.  
  verdict: All API paths return 200 with the full SPA HTML shell (Vite frontend), not JSON error bodies or stack traces — the server has no distinct API layer or JSON error handling for these routes.  

  ```
  EV: /api/v1/nonexistent => 200 body='<!DOCTYPE html>\n<html lang="en" translate="no">\n  <!-- When changing any inline script contents, make sure to update the CSP in vite.config.mts and frontend-config-map-*.yaml files in deployments repo -->\n  <head>\n    <script type="module" crossorigin onerror="onMainBundleError(event)" src="/assets/'
  EV: /api/v1/runs/invalid-id => 200 body='<!DOCTYPE html>\n<html lang="en" translate="no">\n  <!-- When changing any inline script contents, make sure to update the CSP in vite.config.mts and frontend-config-map-*.yaml files in deployments repo -->\n  <head>\n    <script type="module" crossorigin onerror="onMainBundleError(event)" src="/assets/'
  EV: /api/v1/projects/../../etc/passwd => 200 body='<!DOCTYPE html>\n<html lang="en" translate="no">\n  <!-- When changing any inline script contents, make sure to update the CSP in vite.config.mts and frontend-config-map-*.yaml files in deployments repo -->\n  <head>\n    <script type="module" crossorigin onerror="onMainBundleError(event)" src="/assets/'
  EV: /api/v1/?format=json => 200 body='<!DOCTYPE html>\n<html lang="en" translate="no">\n  <!-- When changing any inline script contents, make sure to update the CSP in vite.config.mts and frontend-config-map-*.yaml files in deployments repo -->\n  <head>\n    <script type="module" crossorigin onerror="onMainBundleError(event)" src="/assets/'
  ```

- ❌ **method-probing-api** — NOT_REPRODUCED (value: low)  
  hypothesis: The API accepts OPTIONS responses advertising allowed methods (PUT, DELETE, PATCH) on resource endpoints, revealing write surfaces even without auth.  
  verdict: All OPTIONS requests returned 405 Method Not Allowed with no Allow or CORS headers, so the API does not advertise write surfaces via OPTIONS.  

  ```
  EV: OPTIONS /api/v1/ => 405 allow= acao=
  EV: OPTIONS /api/v1/runs => 405 allow= acao=
  EV: OPTIONS /api/v1/projects => 405 allow= acao=
  EV: OPTIONS /api/v1/datasets => 405 allow= acao=
  EV: OPTIONS /api/v1/sessions => 405 allow= acao=
  ```

- ❌ **cors-origin-reflection** — NOT_REPRODUCED (value: low)  
  hypothesis: The server reflects arbitrary Origin headers in Access-Control-Allow-Origin (or uses a wildcard), enabling cross-origin reads from any domain — a potential data-leak vector if the API returns sensitive JSON.  
  verdict: No ACAO header is present in any response (empty for all origins), so the server does not reflect or wildcard the Origin — cross-origin reads are not enabled.  

  ```
  EV: Origin=https://evil.com => 200 ACAO= ACAC=
  EV: Origin=https://smith.langchain.com => 200 ACAO= ACAC=
  EV: Origin=null => 200 ACAO= ACAC=
  EV: Origin=https://langchain.com => 200 ACAO= ACAC=
  ```


## Fixes

1. set HttpOnly/Secure/SameSite=Lax

2. add Referrer-Policy: strict-origin-when-cross-origin

3. add robots.txt (point at sitemap)

4. add sitemap.xml
