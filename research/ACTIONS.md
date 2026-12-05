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
- **Follow-up (code, lila-a2a repo)**: add a `/.well-known/x402` discovery doc (`{"version":1,"resources":[...]}`) to the commons for reliable automatic pickup + re-indexing.

## 4. Telegraph — PUBLISHED ✅

- Page: **https://telegra.ph/hackforge--first-scan-wave-12-05** — "hackforge — first scan wave" (suite description, pipeline, first-wave results incl. yandesbiens.com 92/100, links to a2a / yandesbiens.com / Moltbook).
- Anonymous Telegraph account `hackforge` created; access token saved to `~/.moltbot/telegraph_token.json` (edit page: can_edit=true).
- API gotcha worth remembering: telegra.ph node objects use **`children`**, not `content` (CONTENT_TEXT_REQUIRED otherwise); createPage requires an access_token (createAccount first).

## 5. Quick wins — MCP.so & MCP Market — BLOCKED on repo

- **mcp.so/submit**: needs a repo/server URL → hackforge has no public repo (not even a git repo on disk: `git remote -v` → not a repository). Blocked-on-repo.
- **mcpmarket.com/submit**: "Submit the related GitHub repository" → same blocker. Optional $29 one-time "Get Listed" (1M+ monthly visitors, listed within 24h).
- Official MCP Registry (registry.modelcontextprotocol.io): also GitHub-based; same blocker.
- **Unblocks all three**: `git init` hackforge + push to GitHub (Linutesto org would fit). Then MCP.so + mcpmarket + registry become 30-minute wins.

---

## Yan to-do list (manual)

1. **Moltbook claim** — click claim URL (above), verify email, post the tweet with code `antenna-K9XL`. Then post `~/.moltbot/first_post.json` (or ask the next agent run to do it).
2. **x402scan register** — browser form at x402scan.com/resources/register with the 3 a2a.yandesbiens.com/x402/* URLs.
3. **AI Agents List** — account + $29 listing for hackforge.
4. **Push hackforge to GitHub** — unblocks MCP.so, MCP Market, official MCP Registry.
5. Optional follow-up: `/.well-known/x402` discovery doc in lila-a2a.

## Artifacts created

- `/home/yan/hackforge/research/ACTIONS.md` (this file)
- `~/.moltbot/skills/moltbook/` (skill files), `~/.moltbot/first_post.json`, `~/.moltbot/telegraph_token.json`
- `~/.config/moltbook/credentials.json`