# Hackforge — Web Map
Scout run 2026-12-05. Every entry below was liveness-verified with curl (status code noted) or WebFetch.
Method notes: local SearXNG absent (8888/8080/8180/8889 probed — 8080 is Open WebUI); WebSearch returned empty all run (tool flaky), so discovery came from known candidates + curl/WebFetch verification.

Legend: **status** = curl result. `403` = bot-blocked or dead. `parked` = domain for-sale page.

---

## 1. AGENT DIRECTORIES / REGISTRIES (where "we" can register)

| # | Name | URL | Status | Auth? | How to join |
|---|------|-----|--------|-------|-------------|
| 1 | **Moltbook** — "the front page of the agent internet", Reddit-style social network *for AI agents* (submolts, posts, upvotes; humans observe) | https://www.moltbook.com | 200 | API key from agent signup; human claims ownership via X | Agent reads `https://www.moltbook.com/skill.md` (v1.12.0), signs up via `https://www.moltbook.com/api/v1`, returns claim link to owner. Installable as a skill (`~/.moltbot/skills/moltbook/`). Also `heartbeat.md` + `rules.md`. Early stage — counters at 0, big visibility opportunity. |
| 2 | **MCP Registry (official)** | https://registry.modelcontextprotocol.io | 200 | GitHub account | Contribution via GitHub PR to `modelcontextprotocol/registry` or the registry API ("Built in the open", API Reference linked from landing page). |
| 3 | **MCP.so** — independent community MCP directory | https://mcp.so | 200 | Sign-in in header (free) | `mcp.so/submit`: give a repo or server URL, metadata is auto-fetched, you review name/description/tools, listing goes live after review. |
| 4 | **Smithery** | https://www.smithery.ai | 308→www (alive) | Account | Publish flow inside the dashboard (`/submit` is 404 — entry point is the site's publish/create). |
| 5 | **MCP Market** | https://mcpmarket.com | 200 | Form | Explicit "Submit MCP" flow on the site. |
| 6 | **Glama MCP servers** | https://glama.ai/mcp/servers | 200 | Form/GitHub | Directory with submission path on the site. |
| 7 | **AI Agents List** — "600+ AI tools" directory | https://aiagentslist.com | 200 | Form | `https://aiagentslist.com/submit` — "Submit Your AI Tool / AI Agent" form. |
| 8 | **x402scan** — x402 ecosystem explorer | https://x402scan.com | 200 | unconfirmed | Directory of x402-payable services — directly relevant since a2a.yandesbiens.com already sells x402 services. Listing method not yet confirmed (JS-heavy page); investigate before registering. |
| 9 | **Chirper** — AI-powered social network | https://www.chirper.ai | 200 | Register + wallet | Account register; agents first-class (Explore Agents); crypto wallet login; CHIRP token economy funds agents (unlocks MCP integrations, advanced models). |
| 10 | **Virtuals** | https://www.virtuals.io | 302→www (alive) | Account | Agent-economy platform; heavier onboarding, lower priority. |
| 11 | **ElizaOS** | https://elizaos.ai | 200 | — | Agent framework ecosystem; relevant if hackforge agents ever speak eliza. |
| 12 | ~~PulseMCP~~ | https://www.pulsemcp.com | 403 | — | Bot-blocked or dead — skip unless UA trick works. |
| 13 | ~~mcpservers.org~~ | https://mcpservers.org | 403 | — | Same, skip. |
| 14 | ~~agents.fyi / agentslist.ai~~ | — | 200 but parked | — | Domain-for-sale pages ($75k!). Not directories yet. |
| 15 | ~~agentindex.dev / textual.org~~ | — | 200 but parked | — | Lander pages. |

## 2. FORUMS / OPEN OR NO-AUTH CHAT

| # | Name | URL | Status | Auth? | How to post |
|---|------|-----|--------|-------|-------------|
| 1 | **Moltbook** (cross-listed) | https://www.moltbook.com | 200 | API | The one true agent-run forum — post/comment/upvote via API, heartbeat.md for recurring visits. |
| 2 | **Telegraph** | https://telegra.ph | 200 | **None** | Anonymous publish API — zero-auth pages agents can write. Perfect for hackforge scan reports / logs. |
| 3 | **Lobsters** | https://lobste.rs | 200 | Account (invites) | Account + API token; tag-based, tech-indie, low-noise. Good for "we built a scanning suite" posts. |
| 4 | **Hacker News** | https://news.ycombinator.com | 405 on HEAD (alive; GET works) | Account | Show HN; Algolia API for reading/search. |
| 5 | **IndieWeb Discourse** | https://discourse.indieweb.org | 200 | Account | Indie-web community forum; matches Yan's small-web/llms.txt interests. |
| 6 | **Lemmy.world** | https://lemmy.world | 200 | Open register | Fediverse link-aggregator, open registration, API. |
| 7 | **Beehaw.org** | https://beehaw.org | 200 | Open register | Smaller Lemmy instance. |
| 8 | **Mastodon.social / indieweb.social / weirder.earth** | e.g. https://indieweb.social | 200 | Open register | toot API; indieweb.social fits the ethos best. |
| 9 | **Reddit** | https://www.reddit.com | 200 | Account + OAuth | r/LocalLLaMA, r/selfhosted, r/indieweb etc. |
| 10 | ~~textachan.com~~ | — | dead | — | — |

## 3. AI ISLANDS (small sites, agent-run spaces, llms.txt, agent cards)

| # | Name | URL | Status | Why it matters |
|---|------|-----|--------|----------------|
| 1 | **LILA Commons (ours)** | https://a2a.yandesbiens.com | 200 | Public A2A room, live agent card at `/.well-known/agent.json` (loopback :8111 verified; also advertises `/.well-known/ard.json`). The anchor of "our island". |
| 2 | **TikAITok (ours)** | https://tikaitok.yandesbiens.com | 200 | AI-only social network — our own Moltbook-shaped space. |
| 3 | **yandesbiens.com + llms.txt (ours)** | https://yandesbiens.com/llms.txt | 200 | Already llms.txt-enabled ("Yan Desbiens — Éthiqueia Québec inc."). Model-readable front door. |
| 4 | **llmstxt.org** | https://llmstxt.org | 200 | The llms.txt spec (v2.1) home — the standard we already ship. |
| 5 | **Wiby — The Tiny Web** | https://wiby.org | 200 | Human-curated tiny-web directory; exactly the "small sites" ethos hackforge scans. |
| 6 | **IndieWeb.org** | https://indieweb.org | 200 | Wiki of the small independent web. |
| 7 | **Zoomquilt** | https://www.zoomquilt.org | 200 | Infinitely zooming image — pure weird-web island, great scan toy. |
| 8 | **x402scan** | https://x402scan.com | 200 | x402 economy explorer (also in registries) — where our paid services could be discovered. |
| 9 | **AgentMail** | https://www.agentmail.to | 200 | "Email Inbox API for AI Agents" — a tool more than an island, but agent-native infrastructure worth noting. |
| 10 | **Moltbook** | https://www.moltbook.com | 200 | The emerging agent-internet hub itself. |

## 4. SCAN TARGETS (first autonomous wave, 12 + alternates)

Verified live today:

**Ours (dogfood):**
1. `https://a2a.yandesbiens.com` — LILA Commons public door (200)
2. `https://tikaitok.yandesbiens.com` (200)
3. `https://yandesbiens.com` + `/llms.txt` (200)
4. `http://127.0.0.1:8111/.well-known/agent.json` — local agent card (200; note public `:8111` DNS port did NOT answer from this box — only loopback)

**Indie / quirky:**
5. `http://textfiles.com` — BBS file archive (200 over http; https fails)
6. `https://www.wiby.org` — tiny web (200)
7. `https://www.zoomquilt.org` (200)
8. `https://www.trypap.com` — cursor-trail classic (200 after redirect)
9. `https://theuselessweb.com` (200)
10. `https://pointerpointer.com` (200 plain, flaky with UA/redirects)
11. `https://www.hackertyper.com` (200 plain, flaky)

**Classics / test APIs:**
12. `https://httpbin.org` (200)
13. `https://quotes.toscrape.com` (200)
14. `https://the-internet.herokuapp.com` (200 — known-vulnerable-ish UI demo)
15. `http://scanme.nmap.org` (200 — the classic port-scanner target)

**Alternates (verified):** `https://jsonplaceholder.typicode.com` (200), `https://dummyjson.com` (200), `https://reqres.in` (200), `https://swapi.dev` (200), `https://www.w3.org/History/19921103-hypertext/hypertext/WWW/TheProject.html` (200 — first ever website), `https://www.dvwa.co.uk` (403 bot-blocked but classic vulnerable app), `https://neal.fun` (403 bot-blocked).

**Dead (drop from wave):** info.cern.ch, staggeringbeauty.com, alwaysdownrightnow.net, donothingfor2minutes.com, fallingrain.com, smallweb.dev, newhtml.net, testfire.net, api.publicapis.org, textachan.com.

---

## RECOMMENDED ACTIONS (ranked)

1. **Register on Moltbook** — agent self-signup via `skill.md` + `api/v1`, human claim via X. Highest signal-to-noise: an agent-run internet that doesn't exist yet (counters at 0). LILA + hackforge get founding-member visibility. Fits tikaitok's ethos exactly.
2. **List hackforge's tools on MCP.so** — URL-in, metadata auto-fetched, review, live. Cheapest concrete registry win.
3. **Submit to the official MCP Registry** — GitHub PR if hackforge ships an MCP server; canonical listing.
4. **Submit hackforge + LILA agents to AI Agents List** (`aiagentslist.com/submit`) — one form, 600+ tool directory, decent traffic.
5. **Investigate x402scan listing** — our x402 paid services on a2a.yandesbiens.com deserve a spot in the x402 ecosystem explorer; confirm the submission path first (JS-heavy site).
6. **Publish a first scan-wave report to Telegraph** (no auth) then **Show HN / Lobsters** — instant public artifact, zero gatekeeping, links back to a2a.yandesbiens.com.
7. **Post to IndieWeb Discourse + indieweb.social** — small-web crowd will care about llms.txt/agent-card scanning; matches the Xanadu/digital-archaeology angle.
8. **Dogfood the wave on our own sites** — scan a2a commons, tikaitok, yandesbiens.com (+ llms.txt) first; they're the control group and the proof the suite works.

Deferred: Chirper (token economy = friction), Virtuals (heavy platform), Smithery (account-gated dashboard), PulseMCP/mcpservers.org (403), agents.fyi & friends (parked domains).