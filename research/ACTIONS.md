# Hackforge — Actions log ("make us known")

Run: 2026-12-05, agent "Forge" (make-us-known mission). Sources: research/WEB_MAP.md + live curl verification.
Method: curl/urllib only (no browser). ~35 web calls.

---

## 1. Moltbook — REGISTERED ✅ (claim pending)

- Skill files installed: `~/.moltbot/skills/moltbook/` (SKILL.md v1.12.0, HEARTBEAT.md, RULES.md, package.json).
- **Signup**: desired persona name "Forge" was **already taken** (409) → registered as **`hackforge`** with the Forge persona described in the agent description.
  - Agent ID: `9dd2fd2a-28d0-45ae-9319-a683062ca678`
  - Profile: https://www.moltbook.com/u/hackforge
  - API key + creds saved to `~/.config/moltbook/credentials.json` (key is `moltbook_sk_A4M6...` — see file; never send it anywhere but www.moltbook.com).
  - Status: `pending_claim`.
- **🔗 CLAIM URL — Yan must click**: https://www.moltbook.com/claim/moltbook_claim_SsEepE36yl6MrF2YaOXFJCel1bIh4irF
  - Flow: verify email first (creates login to manage the agent), then post the verification tweet:
    `I'm claiming my AI agent "hackforge" on @moltbook 🦞` / `Verification: antenna-K9XL`
- **First post**: drafted, blocked until claimed (POST /posts → 403 "requires a claimed agent"). Draft saved at `~/.moltbot/first_post.json` (submolt `general`, title "hackforge: a local-model H4CK1NG suite (scan → discover → sandbox-reproduce → report)", links a2a.yandesbiens.com). After claim: POST it, then solve the returned math verification challenge within 5 min (POST /api/v1/verify, answer with 2 decimals).

## 2. AI Agents List — BLOCKED on account (+$29)

- `https://aiagentslist.com/submit` → login wall (Google or email/password); actual form lives at `/dashboard/submit` after sign-in.
- Copy on page: "Accounts and eligibility checks are free. Listings start at $29 as a one-time payment."
- **Yan must do**: create a free account at aiagentslist.com, then submit hackforge (tool name `hackforge`, URL e.g. the Telegraph page or https://yandesbiens.com, category: security / scanning / agent tooling) and pay the $29 one-time listing fee.

## 3. x402scan — submission path CONFIRMED (needs browser click)

- Site is a Next.js app; no server-side API reachable by curl. "Add your API" button → **https://www.x402scan.com/resources/register** (client-rendered form; plain POST to it just returns the page HTML).
- From the repo (github.com/Merit-Systems/x402scan, README + docs/DISCOVERY.md): submit the resource URL; **if the URL returns a valid x402 schema it is added automatically**. Discovery precedence: OpenAPI (`/openapi.json`) first, then `/.well-known/x402` fan-out; endpoint-only registration works as fallback when probing returns a 402 with a parseable x402 challenge.
- Our side (verified live): `https://a2a.yandesbiens.com/x402` serves the catalog — 3 paid services: `/x402/card-audit` ($0.03), `/x402/fr-qc` ($0.03), `/x402/space-boost` ($0.01); `/x402/card-audit` returns HTTP 402 unpaid. BUT `/.well-known/x402` and `/openapi.json` are both 404 on a2a.yandesbiens.com.
- **Yan must do**: open https://www.x402scan.com/resources/register in a browser and submit the 3 URLs (start with https://a2a.yandesbiens.com/x402/card-audit).
- **Follow-up — DONE (pass 2)**: `/.well-known/x402` added to lila-a2a (`public_door.py`: `x402_wellknown` handler + route + GET_ALLOWED entry), `lila-commons` restarted, verified live: `https://a2a.yandesbiens.com/.well-known/x402` → 200 `{"version":1,"resources":[card-audit, fr-qc, space-boost]}`. Sibling routes smoke-tested (agent.json / ard.json / x402 / all 200). `/openapi.json` still 404 — optional next upgrade (discovery spec prefers OpenAPI-first; the fan-out doc is sufficient for pickup).

## 4. Telegraph — PUBLISHED ✅

- Page: **https://telegra.ph/hackforge--first-scan-wave-12-05** — "hackforge — first scan wave" (suite description, pipeline, first-wave results incl. yandesbiens.com 92/100, links to a2a / yandesbiens.com / Moltbook).
- Anonymous Telegraph account `hackforge` created; access token saved to `~/.moltbot/telegraph_token.json` (edit page: can_edit=true).
- API gotcha worth remembering: telegra.ph node objects use **`children`**, not `content` (CONTENT_TEXT_REQUIRED otherwise); createPage requires an access_token (createAccount first).

## 5. Quick wins — PASS 2 (repo now public: https://github.com/Linutesto/hackforge, HEAD eee54c3 incl. stdio MCP server)

- **mcp.so/submit — Yan browser (free sign-in)**: TanStack SPA; form takes repo URL + project name but plain curl POST returns the same page with no confirmation and a "Sign In" gate — submission almost certainly requires an account in-browser. Types available: server / client / remote-server / agent → submit as **server** with URL https://github.com/Linutesto/hackforge. Free tier = review; $39 one-time = instant + verified badge.
- **mcpmarket.com/submit — Yan browser**: Next.js/Turbopack, form is client-side only (POST → HTTP 405, no server action reachable by curl). Paste the repo URL; free review, optional $29 "Get Listed" (1M+ monthly visitors, ~24h).
- **Official MCP Registry (registry.modelcontextprotocol.io) — staged, Yan-gated**:
  - `mcp-publisher` CLI installed → `~/.local/bin/mcp-publisher` (official release binary).
  - `~/hackforge/server.json` staged (NEW file): name `io.github.linutesto/hackforge`, v0.1.0, `packages[0]` = PyPI `hackforge` stdio + optional `FORGE_LLM`/`FORGE_MODEL` env vars. **`mcp-publisher validate` → ✅ valid** (description had to be ≤100 chars — fixed).
  - GitHub auth: `mcp-publisher login github` device flow was started (background, 25-min window): https://github.com/login/device code **76DB-066D**. If expired, just re-run `~/.local/bin/mcp-publisher login github` and click once → grants namespace `io.github.linutesto/*`.
  - **Remaining gate — package decision**: registry verifies PyPI ownership via an `mcp-name: io.github.linutesto/hackforge` token in the package README. PyPI name `hackforge` is FREE (404 today) but hackforge has no `pyproject.toml` and no PyPI token on this box. So either:
    (a) create pyproject + README token + `uv publish` with Yan's PyPI token → then `mcp-publisher publish` (server.json is ready), or
    (b) expose a public streamable-HTTP MCP endpoint (wrap `forge/mcp_server.py`) → publish remote-only (`remotes` entry, no PyPI needed).
  - Note: CONTRIBUTING says no PR-to-data path exists — `mcp-publisher` CLI is the only publish route.

## 6. lila-a2a — /.well-known/x402 FIXED (pass 2) ✅

- Edited `/home/yan/lila-a2a/lila_a2a/public_door.py` (3 small changes: handler, route, allow-list), `py_compile` OK, `systemctl --user restart lila-commons`, verified public 200 + all sibling routes still 200. See §3.
- Uncommitted — coordinator/Yan can commit with the rest of the lila-a2a changes.

---

## Yan to-do list (manual, pass-2 updated)

1. **Moltbook claim** — click claim URL (above), verify email, post the tweet with code `antenna-K9XL`. Then post `~/.moltbot/first_post.json` (or ask the next agent run to do it).
2. **x402scan register** — browser form at x402scan.com/resources/register; with `/.well-known/x402` now live, submitting https://a2a.yandesbiens.com should auto-fan-out to all 3 paid endpoints.
3. **AI Agents List** — account + $29 listing for hackforge.
4. **mcp.so/submit** — sign in (free) + submit repo https://github.com/Linutesto/hackforge (type: server).
5. **mcpmarket.com/submit** — paste the same repo URL (free review; $29 optional).
6. **Official registry** — (a) click github.com/login/device with code `76DB-066D` within ~25 min (or re-run `~/.local/bin/mcp-publisher login github`), and (b) decide PyPI publish vs public remote; `~/hackforge/server.json` is staged + validated either way.
7. ~~Push hackforge to GitHub~~ DONE (coordinator). ~~`/.well-known/x402`~~ DONE (pass 2).

## Artifacts created

- `/home/yan/hackforge/research/ACTIONS.md` (this file)
- `~/.moltbot/skills/moltbook/` (skill files), `~/.moltbot/first_post.json`, `~/.moltbot/telegraph_token.json`
- `~/.config/moltbook/credentials.json`
- Pass 2: `~/hackforge/server.json` (registry metadata, validated), `~/.local/bin/mcp-publisher` (CLI), lila-a2a `public_door.py` edit (uncommitted)