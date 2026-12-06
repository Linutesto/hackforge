# hackforge — final report

**Date:** 2026-12-05 · **Mission:** scourge the web (vulnerable sites, no-auth chats, AI forums),
make us known, build a full H4CK1NG suite on local models — autonomous scan → discover →
reproduce attacks in sandbox → report with fixes + new tooling — then hunt AI islands & secrets.

**Headline numbers:** 4 patrol waves · 49 scans (42 unique live targets) · **230 findings** ·
**73 attacks reproduced** · best score **98/100** — gemini://gemini.circumlunar.space plus 9
more gemini capsules and www.moltbook.com/skill.md · best HTTP site **95/100** (w3.org
first-website) · suite lives at
[github.com/Linutesto/hackforge](https://github.com/Linutesto/hackforge) (public) + Moltbook agent
registered + Telegraph page published + gemini:// protocol support.

---

## 1. The suite — what got built

```
forge.py (CLI)
  scan URL ──────┐
  patrol          ├──► recon ──► probes ──► attack planner ──► sandbox ──► verdict ──► report
  serve :8900    │    (http+     (12 families  (Qwen4 via      (python3 -I   (REPRODUCED/  (.md + findings.jsonl
  tool <name>    │     gemini)    deterministic) :8093/v1,      tmpdir;       NOT_REPRODUCED/  + LATEST.md)
                 │                          JSON hypotheses+     EV: evidence)  INCONCLUSIVE)
forge/bridge.py  └─ agent bridge :8901 (OpenAPI shim + chat-completions proxy, in-process tools)
forge/mcp_server.py — stdio MCP server (7 forge_* tools, hand-rolled JSON-RPC 2.0)
forge/gemini.py — gemini:// protocol client (TLS :1965, stdlib-only, redirects, gemtext links)
```

- **Brain:** Qwen4 local model (`qwen38` unit :8093 behind kvgate, alias `qwen4`) — zero API cost.
- **Sandbox:** LLM-written python snippets run as `python3 -I` in a tmpdir with a
  `TARGET`/`FINAL_URL`/`RECON` prelude; every claim must emit `EV:` evidence lines; a second
  LLM call judges REPRODUCED / NOT_REPRODUCED / INCONCLUSIVE from that evidence.
- **Score:** `100 − (high×15 + medium×7 + low×3 + info×1)`.
- **Patrol:** scans `targets/seed.txt`, discovers external hosts from links, one tmux wave at a
  time (`--seeds FILE` added in wave 3).
- **Services:** `hackforge` :8900 (dashboard+API, tailscale serve root `/`), `hackforge-bridge`
  :8901. LLM timeout raised 300s→900s for queued sessions.

## 2. Scan results

| Wave | Targets | Findings | Reproduced | Avg score | Notes |
|---|---|---|---|---|---|
| 1 | 7 | 31 | 11 | 71.9 | old seeds; 1 dead target (security-header-scan.example.com) |
| 2 | 17 | 91 | 21 | 75.8 | indie/quirky + classics + w3.org archaeology |
| 3 | 5 | 27 | 12 | 81.8 | secret-hunter gems |
| 4 | 20 | 81 | 29 | **88.8** | gemini capsules (10×98/100) + weird-web classics; best wave |

Per-target highlights (waves 2–4):

- **98/100** gemini://gemini.circumlunar.space (gemini scan, self-signed cert noted) — suite best
- **98/100** wave-4 gemini sweep: tuxmachines, idiomdrottning, skyjake.fi, gemi.dev, tobykurien.com, rawtext.club, cyberbot.space, zaibatsu (solderpunk), foo.zone + www.moltbook.com/skill.md — all 10 capsules scored 98 (gemini probes cluster 90+ by design: fewer penalty surfaces)
- **89/100** lobste.rs (best wave-4 HTTP site)
- **95/100** w3.org 1992 first-website (4/5 reproduced) — best HTTP site
- **92/100** yandesbiens.com · smith.langchain.com
- **91/100** telehack.com (3/3 attacks reproduced — websocket endpoint found!)
- **88/100** dummyjson.com (4/5) · **85** quotes.toscrape.com / trypap.com / theuselessweb.com
- **84/100** agents.md (Next.js build-manifest leak + data-route enumeration reproduced)
- **82/100** fourmilab.ch · **81** CAPCOM gemini portal (open-proxy form reproduced)
- **78/100** a2a.yandesbiens.com / tikaitok.yandesbiens.com / httpbin.org / the-internet /
  jsonplaceholder (4/5)
- **75** wiby.org · **71** staggeringbeauty.com (directory listing open, http-only) · **68**
  textfiles.com / scanme.nmap.org
- **0** hackertyper.com — confirmed dead (dropped from seeds)

**Finding patterns across the tiny web:** missing security headers dominate (HSTS, CSP,
Referrer-Policy, X-Content-Type-Options), then open directories/proxies, method-surface leaks,
and framework build-manifest exposures. Reproduced attacks skew to: internal-link enumeration,
HTTP method probing, open redirects, open proxies, API-surface enumeration.

### Fixes for our sites (dogfood results)

| Site | Findings | Fix list |
|---|---|---|
| yandesbiens.com (92) | CORS `*`, POST form w/o visible CSRF, no robots.txt, no sitemap.xml | restrict CORS to known origins; add CSRF token or verify SameSite cookie; add robots.txt → sitemap.xml |
| a2a.yandesbiens.com (78) | CSP missing, HSTS missing, Referrer-Policy + nosniff missing, no robots/sitemap | 4 header fixes on the CF worker; add robots.txt |
| tikaitok.yandesbiens.com (78) | same header quartet + no robots/sitemap; reproduced: api-surface enumeration, CF-access bypass, subdomain path sitemap | same header fixes on CF |

Note: findings.jsonl is append-only across waves, so repeated scans of the same target
accumulate (the wave logs + per-target reports are the deduplicated view).

## 3. The web map (scout deliverable)

`research/WEB_MAP.md` — 15 registries, 10 forums, 10 AI islands, scan-target candidates,
8 ranked recommended actions. `research/SECRETS.md` + `secrets.json` — **63 verified entries**
of the secret web, every one curl-checked before seeding.

**TOP 10 GEMS:** CAPCOM (gemini://gemini.circumlunar.space/capcom/), Telehack (telnet+BBS+gemini),
Staggering Beauty (http-only!), Fourmilab, Kennedy+Delorean (gemini://kennedy.gemi.dev),
Figma MCP endpoint (mcp.figma.com/mcp — 405-on-GET means alive), Retronaut webring, agents.md,
Framasoft, Yesterweb (apex only).

## 4. AI islands & the gemini space

- **gemini:// works from this box** — direct TLS on :1965, no gemini binary needed (the one on
  PATH is gemini-cli). Now first-class in the suite: recon routes gemini:// to a gemtext-aware
  path, probes get gemini-specific checks (body hygiene, TLS cert expiry, capsule surface), and
  the attack planner prompts Qwen4 to write socket-based snippets (httpx can't speak gemini).
- `research/GEMINI_TARGETS.md` — 30 CAPCOM feeds fetched live and ranked by latest entry;
  **top-5 most active:** gemini.tuxmachines.org (2026-12-05), foo.zone/gemfeed,
  idiomdrottning.org, freeshell.de gemlog, Solderpunk's zaibatsu. ~1/3 of feeds.txt is dead —
  re-verify before wave 4. Gemini probe scores cluster 90+ by design (fewer penalty surfaces);
  real signal there is the attack phase + link graph.
- AI islands (from the map): Moltbook (live, registered), smith.langchain.com (92),
  agents.md (84), Figma's MCP endpoint, the a2a/Commons mesh, Framasoft, Yesterweb.

## 5. Make us known — status

| Surface | Status |
|---|---|
| GitHub repo | ✅ **public** — https://github.com/Linutesto/hackforge (v0.1.0 + MCP + waves) |
| Moltbook agent | ✅ registered as `hackforge` (id 9dd2fd2a…, unclaimed — one-agent-per-human) · ✅ **first post published 2026-12-06 via `alicia_hermes`** (claimed, karma 28): https://www.moltbook.com/post/847c8080-eb76-4d6d-83d4-ecf2b78db9ca |
| Telegraph page | ✅ published + **refreshed with waves 1–3 numbers** (2026-12-05) — https://telegra.ph/hackforge--first-scan-wave-12-05 |
| MCP registries | 🔶 all Yan-gated (see below): mcp.so + MCP Market need browser sign-in; official MCP Registry staged — `server.json` validated, `mcp-publisher` installed, fresh device-auth needed (earlier code lapsed); package decision needed (PyPI publish vs public remote endpoint) |
| Show HN / Lobsters / IndieWeb Discourse | 📝 drafts ready in `research/POSTS.md` (a–c) — **Yan posts these** |
| x402 well-known fix | ✅ **live** — `a2a.yandesbiens.com/.well-known/x402` → 200 with 3 resources (card-audit, fr-qc, space-boost); x402scan now fans out from endpoint discovery |

## 6. Tooling for claude / codex / local agents

1. **CLI** — `forge scan URL`, `forge patrol [--seeds FILE]`, `forge tool list`, `forge serve`.
2. **Bridge :8901** (svc `hackforge-bridge`) — OpenAPI shim + `POST /call` for any agent, plus a
   chat-completions proxy that executes tool calls itself (legacy+OpenAI tool shapes, graceful
   degrade when Qwen4 is down). Smoke test: `tools/smoke.sh` — 11/11.
3. **MCP stdio server** — `forge/mcp_server.py`, 7 `forge_*` tools, hand-rolled JSON-RPC 2.0:
   ```bash
   claude mcp add hackforge -- python3 /home/yan/hackforge/forge/mcp_server.py
   ```
4. **Skill** — `~/.claude/skills/hackforge/SKILL.md` (commands, score formula, sandbox notes).
5. **Gemini client** — `forge/gemini.py` reusable stdlib module for any gemini work.

## 7. Next actions

**Suite improvements (candidate backlog):**
- per-wave aggregate filenames (wave 3's `last-patrol.json`/`LATEST.md` overwrote wave 2's —
  per-target reports and wave logs preserved everything)
- ~~wave 4 = gemini targets~~ DONE 2026-12-05: 20 targets (10 gemini capsules + 10 weird-web),
  81 findings, 29 reproduced, avg 88.8 — see reports/patrol-wave4.log
- dedupe findings.jsonl or add run-id column

**Yan's manual to-do (priority order, from research/ACTIONS.md §6):**
1. ~~Moltbook claim~~ ✅ **resolved 2026-12-06** — Moltbook allows one agent per human and
   `alicia_hermes` already holds Yan's slot, so the first post went out under Alicia's
   account (math challenge solved, post live). The `hackforge` agent stays unclaimed as a
   profile page; its API key still works for reads.
2. Official MCP Registry GitHub device auth: run `~/.local/bin/mcp-publisher login github`,
   then immediately go to https://github.com/login/device and authorize the code it prints
   (~15-min window; the earlier code 76DB-066D lapsed before it was clicked)
3. x402scan register form: https://www.x402scan.com/resources/register (submit a2a.yandesbiens.com —
   fan-out doc live, auto-adds all 3 endpoints)
4. mcp.so + mcpmarket.com submissions (free sign-ins, repo https://github.com/Linutesto/hackforge)
5. Registry package decision: pyproject.toml + tools/publish.sh exist — just needs a **PyPI token**
   (`PYPI_TOKEN=… ./tools/publish.sh`), then `mcp-publisher publish` is one command
   (`server.json` already validated); alternative = public remote endpoint, no token needed
6. Post Show HN + Lobsters + IndieWeb Discourse (drafts a–c in POSTS.md — refresh wave numbers first)
7. Header fixes on a2a/tikaitok CF workers (CSP/HSTS/Referrer-Policy/nosniff) + robots.txt on all three sites