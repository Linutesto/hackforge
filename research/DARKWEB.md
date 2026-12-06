# DARKWEB — hidden-internet sweep (2026-12-05)

Mission: the "darkweb + hidden internet" sweep for money-relevant discovery, filtered through
Yan's assets (local Qwen4 on the 4090 at $0 marginal cost, x402 paid endpoints on Base,
hackforge scanner, MCP server). Method: local SearXNG :8082 (google-cse engine — noisy, so most
claims below come from direct fetches), curl checks, live tor probe. Every claim carries a source
URL or is marked [spec]. Companion files: SECRETS.md (62 verified hidden-web entries),
MONEY.md (money paths), ACTIONS.md (registration status), GEMINI_TARGETS.md (gemlog feeds).
Context: wave 4 just landed — 20 targets, 81 findings, 29 reproduced, avg 88.8
(reports/patrol-wave4.log). Geminispace is heavily scanned already; the NEW territory is onion.

**Verdict in one line: the hidden internet is reachable from this box (tor exit live, gemini
direct TLS live, smolnet portal live), and the money move is not "browse onion" — it is
(a) list our x402 endpoints in the three live directories and (b) put hackforge itself on onion
so the scanner can scan what only tor can reach.**

---

## 1. Findings table

### (a) Onion surface

| Finding | Evidence | Reachable from here? |
|---|---|---|
| **Tor SOCKS exit works from this box** — `curl -x socks5h://127.0.0.1:9050 https://check.torproject.org/api/ip` → `{"IsTor":true,"IP":"185.181.61.203"}` (2026-12-05). Unit: `hermes-tor-proxy.service` (active, `~/.config/systemd/user/hermes-tor-proxy.service`, its own torrc at `~/.hermes/tor/torrc`) | live probe | **YES** |
| **No hidden service yet** — system `/etc/tor/torrc` has all `HiddenServiceDir` lines commented out; repo grep for "onion" finds nothing but web3 `middleware_onion` noise | /etc/tor/torrc + grep, 2026-12-05 | n/a (gap, not blocker) |
| **Ahmia** (onion search engine) alive; JS-only landing but has an **"Add Service"** directory flow and a documented onion address (`juhanurmihxlp77…4csyd.onion`) | https://ahmia.fi/ (fetched 2026-12-05) | YES via SOCKS (JS page — browser or tor2web needed to actually use) |
| **Link collections alive**: darkwebwiki.org (v3 onion links, "Dark Web Links 2021"), thehiddenwiki.org (OnionLinks v3, Pug's Guide, Hidden Wiki) | https://darkwebwiki.org/ , https://thehiddenwiki.org/ (fetched) | YES (plain https) |
| **onion.services** domain for sale $4,999 (Spaceship) — cute, not a buy [spec] | https://onion.services/ (fetched) | YES |
| **Ahmia's own warning is a finding**: "a man-in-the-middle fake clone detected" — onion directories are link-rotten; verify addresses before seeding | https://ahmia.fi/ | — |

### (b) Gemini directories beyond circumlunar

| Finding | Evidence | Verdict |
|---|---|---|
| **CAPCOM** remains the best discovery engine for geminispace (~100 feeds/month, self-updating) | SECRETS.md §1 #1; GEMINI_TARGETS.md | Already mined — wave 4 covered it |
| **⚠️ geminispace.info DEGRADED** — fetch 2026-12-05 returns a "Launching Soon" reCAPTCHA page, not the search portal SECRETS.md entry 10 recorded | https://geminispace.info/ (fetched) | Correction to SECRETS.md; don't rely on it |
| **portal.mozz.us ("SmolNet Portal")** alive and richer than expected: gemini + gopher + finger + spartan + text + nex + scroll protocols behind one https door; has a bot-ban link (agents get punished — pace requests) [spec on the ban policy] | https://portal.mozz.us/ (fetched) | YES — the https door into the whole smolnet |
| Kennedy search + Delorean archive still the gemini wayback | SECRETS.md §1 #4 | Already listed |

### (c) Gopher / old-web revival

| Finding | Evidence | Verdict |
|---|---|---|
| **Floodgap gopherspace alive** — uppsala server, hosts "Floodgap Gopherspace", the Overbite Project (gopher-in-http), and a **Gopher Public Proxy** (so gopher:// is reachable from non-tor boxes too) | https://gopher.floodgap.com/ (fetched) | YES |
| No gopher client in forge yet — httpx can't speak gopher (same story gemini hit before forge/gemini.py existed) [spec] | FINAL_REPORT.md §4 | Small win available |
| Gopher revival is real but thin: smolnet portal lists gopher under floodgap/quux.org/bongusta only | https://portal.mozz.us/ | Niche — seed value, not directory value |

### (d) x402 merchant directories (task d: verify x402scan + what listing requires)

| Finding | Evidence | Verdict |
|---|---|---|
| **x402scan exists** — "x402 Ecosystem Explorer" (github.com/Merit-Systems/x402scan). Listing = submit URL at https://www.x402scan.com/resources/register; auto-added if the URL serves a valid x402 schema. Discovery precedence: OpenAPI → `/.well-known/x402` fan-out → 402-challenge fallback | ACTIONS.md §3 (path confirmed); github.com/Merit-Systems/x402scan | **Our `/.well-known/x402` fan-out is already live** (a2a.yandesbiens.com → 3 resources: card-audit $0.03, fr-qc $0.03, space-boost $0.01 — FINAL_REPORT.md §5) |
| **NEW: searchx402.com/tools** — "x402 Tools Directory: pay-per-use AI tools, all accept USDC on Base"; verified listings priced $0.02–$0.10 with latency + uptime badges; **has a Security category** — direct competitor shelf for card-audit | https://searchx402.com/tools (fetched) | YES — second directory, same submission effort |
| **NEW: a2alist.ai** — "A2A Agent Directory — 122 x402 & A2A Protocol Agents", live-updated Dec 5 2026 15:01 UTC, x402(66) ecosystem section, **Submit link present**; x402scan itself is listed there (★405) | https://a2alist.ai/ (fetched) | YES — free submit, live index |

### (e) Agent marketplaces taking new listings this week

| Directory | Cost | Status for hackforge | Source |
|---|---|---|---|
| a2alist.ai | free | Submit open, index updated today | https://a2alist.ai/ (fetched) |
| x402scan | free | Register form confirmed, fan-out ready | ACTIONS.md §3 |
| searchx402.com | free [spec — no fee page fetched] | Security category fits card-audit | https://searchx402.com/tools |
| Moltbook | free | Registered as `hackforge`, **claim pending Yan's tweet** (`antenna-K9XL`) | ACTIONS.md §1; FINAL_REPORT.md §7 |
| official MCP Registry | free | Staged — server.json validated, mcp-publisher installed, device-auth code lapsed, PyPI-vs-remote decision pending | ACTIONS.md; FINAL_REPORT.md §7 |
| mcp.so | $39 instant / free review | Needs browser sign-in | WEB_MAP.md; ACTIONS.md |
| mcpmarket.com | $29 optional | Needs browser sign-in | WEB_MAP.md; ACTIONS.md |

---

## 2. Reachable-from-here verdicts (the whole hidden internet, one box)

| Surface | Reachable? | How |
|---|---|---|
| Onion (browse) | **YES** | tor SOCKS 127.0.0.1:9050, exit verified live (IsTor:true) |
| Onion (publish hackforge) | **YES, 1 config line** | add `HiddenServiceDir` + `HiddenServicePort 8900 127.0.0.1:8900` to a torrc, restart tor |
| Gemini | **YES** | direct TLS :1965 (forge/gemini.py) — proven, wave 3+4 |
| Gopher | **YES** | via floodgap public proxy or smolnet portal; needs a small forge/gopher.py [spec on effort] |
| Smolnet (finger/spartan/text/nex/scroll) | **YES** | portal.mozz.us https proxy |
| Ahmia as search | **PARTIAL** | landing is JS-only; Add-Service flow needs browser; index queries via SOCKS from a non-JS client are untested [spec] |

---

## 3. Three quick wins (today / this week)

1. **Register the x402 endpoints in all three live directories — ~15 min, free.**
   x402scan: https://www.x402scan.com/resources/register with `https://a2a.yandesbiens.com`
   (fan-out auto-adds all 3 endpoints). a2alist.ai: Submit. searchx402.com: submit into the
   Security category. This is MONEY.md P1 (x402 agent-as-a-service) distribution — the endpoints
   earn nothing until they're discoverable. Chainalysis evidence already says sub-dollar x402
   calls are volume, not revenue (MONEY.md), so the directory listings ARE the product surface.

2. **Put hackforge on onion — ~30 min.** Add one `HiddenServiceDir` + `HiddenServicePort` block
   to the hermes torrc (or system tor), restart, get a `.onion` address for the :8900 dashboard,
   then submit it via Ahmia's "Add Service". Two payoffs: (i) a hidden-internet presence that
   matches the brand (the scanner that scans everywhere), (ii) **onion targets become scannable**
   through the live SOCKS proxy — wave 4's avg 88.8 on small-web targets says the tiny web scores
   well; onion services are the next frontier no commercial scanner covers [spec on demand].

3. **Wave 5 seeds from smolnet — ~10 min + one patrol.** Feed floodgap gopherspace entries and
   portal.mozz.us protocol corners into `patrol --seeds`. If gopher targets misbehave, the fix is
   a ~30-line forge/gopher.py mirroring forge/gemini.py (stdlib socket, same probe/reproduce
   pipeline) [spec]. Cheap differentiation: nobody else's agent scanner speaks gopher.

Already pending, zero new work: the Moltbook claim tweet (`antenna-K9XL`) unblocks first post —
it's #1 on Yan's manual to-do (FINAL_REPORT.md §7); listed here so the sweep doesn't lose it.

---

## 4. Not worth doing (anti-hype, per the standing rule)

- **Buying onion.services ($4,999)** — directory-cute, zero money-path fit.
- **Building a tor-only crawler for the deep web** — Ahmia's clone warning + link-rot say the
  onion web is small and unstable; publish-onion + scan-via-SOCKS beats crawling it.
- **geminispace.info** — degraded to a "Launching Soon" page (2026-12-05 fetch); CAPCOM +
  Kennedy remain the gemini directories. Correct SECRETS.md entry 10 when convenient.
- **Paying for listings yet** — mcp.so $39 / mcpmarket $29 wait until the free directories
  (a2alist, x402scan, searchx402) prove referral value. [spec]