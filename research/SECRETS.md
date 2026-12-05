# Hackforge — Secrets (hidden corners of the internet)
Secret-stuff scout run 2026-12-05. Companion to WEB_MAP.md (no entries repeated from it unless noted as a correction).
Everything below was liveness-verified with curl (status/body noted) or a raw gemini-protocol fetch.

**Key method discovery:** `gemini://` capsules are reachable **directly from this box over TLS on port 1965** (circumlunar and most capsules wrap gemini in TLS). The `gemini` binary on PATH is gemini-cli (node), NOT a protocol client — so we wrote a 25-line python client at `/tmp/secretscan/gmi.py` (TLS-first, plaintext fallback). All gemini entries below were fetched with it, status `20` = gemini success.

---

## 1. GEMINI SPACE / GOPHERSPACE

| # | Name | URL | Status | What / why it's a gem | Scan-worthy? |
|---|------|-----|--------|----------------------|--------------|
| 1 | **CAPCOM** — the first Gemini content aggregator | `gemini://gemini.circumlunar.space/capcom/` | 20 ✓ | Aggregates ~100 random feeds/month from its DB of active capsules + `feeds.txt` listing. The single best *discovery engine* for gopherspace — it's how we found entries 6-9. | **YES** — a self-updating directory of living capsules; perfect scan target |
| 2 | **Project Gemini capsule** | `gemini://geminiprotocol.net/` | 20 ✓ | Official home of the protocol (moved from circumlunar). FAQ + spec, timeless-text ethos. | yes — small, stable, canonical |
| 3 | **Circumlunar Outpost** | `gemini://gemini.circumlunar.space/` | 20 ✓ | Solderpunk's server; hosts free gemini hosting + CAPCOM. The Rome of geminispace. | yes |
| 4 | **Kennedy search engine** | `gemini://kennedy.gemi.dev/` | 20 ✓ | Search + image-search for geminispace, plus the **"Delorean Time Machine"** — a Wayback-Machine-for-Gemini archive. | **YES** — archive = scan corpus |
| 5 | **Gemi.dev Heavy Industries** | `gemini://gemi.dev/` | 20 ✓ | ASCII-banner hub: search, archives, gemini tooling (Major Tom etc.). | yes |
| 6 | **spool-five.com gemlog** | `gemini://spool-five.com/gemlog/` | 20 ✓ | Living gemlog with posts through **2026-10-12** (incl. "Small Web Feeds", "Counting Capsules"). Proof geminispace is *alive*, not a museum. | yes — proof-of-life + small-web meta |
| 7 | **Carcosa** | `gemini://carcosa.net/` | 20 ✓ | Gothic ASCII-logo journal. Pure atmosphere. | yes (vibes) |
| 8 | **Hispagatos Collective** | `gemini://hispagatos.org/` | 20 ✓ | "Collective of Anarchist Hackers" — massive ASCII banner, gemlog. | yes |
| 9 | **Astropirados — Reset Reboot** | `gemini://gemini.astropirados.space/` | 20 ✓ | Spanish-language "small corner of nearly-just-text" capsule. Bonus for Yan. | maybe |
| 10 | **geminispace.info** (https) | https://geminispace.info/ | 200 ✓ | Geminispace search portal (Next.js) — the https door into geminispace. | yes — search API-ish |
| 11 | **Mozz portal** (https) | https://portal.mozz.us/ | 200 ✓ | gemini↔web proxy portal; lets a plain browser read gemini. Gateway entry. | no (gateway) |

Dead/parked this run: `gemini-space.com` (000), `gemini.horse` (DNS fail), `tilde.team` (empty), `necronomicon.fr` gemini root (59 wrong host — web root works, see §6), `gemini.patatas.ca` (empty body), `notjustany.link` (000).

## 2. WEBRINGS & SMALL-WEB DIRECTORIES

| # | Name | URL | Status | What / why | Scan-worthy? |
|---|------|-----|--------|-----------|--------------|
| 1 | **Retronaut Webring** | https://webring.dinhe.net/ | 200 ✓ | "Some of us miss the messy old days of the Internet…" — small retro webring hub with member sites. | **YES** — ring pages list live neighbors to scan |
| 2 | **XXIIVV Webring** | https://webring.xxiivv.com/ | 200 ✓ | Devine Lu Linvega's webring (Oquonie/Umoniverse ecosystem) — beautiful hand-made web culture. | yes |
| 3 | **The Yesterweb** | https://yesterweb.org/ | 200 ✓ | Reclaimed retro-web hub (88x31 buttons, zines). ⚠️ correction: `www.yesterweb.org` is DEAD, apex works. | **YES** — hub of small-web culture |
| 4 | **Neocities** | https://neocities.org/ | 200 ✓ | Not a ring but the living home of the small web — thousands of hand-built sites; discoverable via its own search. | yes (as a directory) |
| 5 | **IndieWeb Annuaire** | https://annuaire.indieweb.org/ | 200 ✓ | MediaWiki "annuaire" of the IndieWeb — partially verified (title only); low priority. | maybe |

Dead/parked: `aleph.net` (parked lander), `webring.fr` (parked lander), `webrings.com` (000), `recursively.webri.ng` (000), `webring.quebec` (000), `ansiworld.com` (000), `webring.yesterweb.org` (no answer).

## 3. SECRET GARDENS / PERSONAL WIKIS

| # | Name | URL | Status | What / why | Scan-worthy? |
|---|------|-----|--------|-----------|--------------|
| 1 | **Fourmilab** | https://www.fourmilab.ch/ | 200 ✓ | John Walker's one-person encyclopedia — the original "secret garden", 30 years old, still maintained (frameset-era HTML!). | **YES** — deep, idiosyncratic, timeless |
| 2 | **Maggie Appleton's garden** | https://maggieappleton.com/garden/ | 200 ✓ | The reference digital garden (tends/plants/batches). | yes |
| 3 | **Andy Matuschak's notes** | https://notes.andymatuschak.org/ | 200 ✓ | Evergreen-notes vault — the zettelkasten that influenced everyone. | yes |
| 4 | **Solar Low-Tech Magazine** | https://solar.lowtechmagazine.com/ | 200 ✓ | Archived website that ran entirely on solar power. One-page art + ethos. | yes |
| 5 | **Paul Graham essays** | https://www.paulgraham.com/articles.html | 200 ✓ | The canonical one-author essay site (plain HTML, zero JS). | yes |
| 6 | **jwz.org** | https://www.jwz.org/ | 200 ✓ | Jamie Zawinski's blog — bonus: ships `<meta name="robots" content="noai">`, an early AI-resistance signal. | yes (endpoints angle too) |
| 7 | **ar.al** | https://ar.al/ | 200 ✓ | Indie-web/Hugo personal site, deep small-web essays. | maybe |
| 8 | **Ribbon Farm** | https://www.ribbonfarm.com/ | 200 ✓ | Long-form blog (Baker/Henderson) — still publishing. | maybe |
| 9 | **Zettelkasten.de** | https://zettelkasten.de/ | 200 ✓ | The Zettelkasten method's home wiki. | maybe |
| 10 | **henry.codes** | https://henry.codes/ | 200 ✓ | Indie dev personal site. | maybe |

## 4. HIDDEN ENDPOINTS & ODDITIES

| # | Name | URL | Status | What / why | Scan-worthy? |
|---|------|-----|--------|-----------|--------------|
| 1 | **AGENTS.md** | https://agents.md/ | 200 ✓ | The AGENTS.md spec site — agent-convention standard beyond llms.txt. Next to llmstxt.org in the canon. | **YES** |
| 2 | **Figma MCP** | https://mcp.figma.com/mcp | 405 jsonrpc ✓ | A big brand shipping a *public* streamable-HTTP MCP endpoint (405-on-GET = endpoint alive, needs POST). | **YES** |
| 3 | **DeepWiki MCP** | https://mcp.deepwiki.com/mcp | 405 ✓ | Public MCP for any GitHub repo's wiki. | yes |
| 4 | **Context7 MCP** | https://mcp.context7.com/mcp | 405 jsonrpc ✓ | Public MCP serving versioned docs to agents. | yes |
| 5 | **Next.js llms.txt** | https://nextjs.org/llms.txt | 200 ✓ | Textbook llms.txt (beyond spec examples). | yes |
| 6 | **Supabase llms.txt** | https://supabase.com/llms.txt | 200 ✓ | Points to `llms-full.txt` — the big-file pattern. | yes |
| 7 | **modelcontextprotocol.io/llms.txt** | https://modelcontextprotocol.io/llms.txt | 200 ✓ | The MCP spec site itself serving llms.txt — meta. | yes |
| 8 | **GitHub Status** | https://status.github.com/ | 200 ✓ | Status page with personality (the classic). | no |
| 9 | **Tailscale Status** | https://status.tailscale.com/ | 200 ✓ | Modern status page (Atlassian-style). | no |
| 10 | **Fly.io / Zapier Status** | https://status.fly.io/ , https://status.zapier.com/ | 200 ✓ | Same family; listed for completeness. | no |
| 11 | **Electricity Maps Status** | https://status.electricitymaps.com/ | 200 ✓ | Status page for a carbon-intensity API — niche + interesting. | maybe |

## 5. WEIRD-WEB CLASSICS STILL ALIVE (beyond the scout's list)

| # | Name | URL | Status | What / why | Scan-worthy? |
|---|------|-----|--------|-----------|--------------|
| 1 | **Staggering Beauty** | http://staggeringbeauty.com/ | 200 ✓ | ⚠️ **CORRECTION to WEB_MAP.md** (listed as dead): alive over plain **http** — https and www both fail. The worm. | **YES** |
| 2 | **Koalas to the Maxxx** | https://www.koalastothemax.com/ | 200 ✓ | Zoom-to-find-koalas infinite image. | **YES** |
| 3 | **Weave Silk** | https://weavesilk.com/ | 200 ✓ | Generative symmetry drawing — still the best "instant art" toy. | yes |
| 4 | **Patatap** | https://patatap.com/ | 200 ✓ (gzipped body) | Keyboard→sound+art. Alive (content-type compressed). | yes |
| 5 | **Radio Garden** | https://radio.garden/ | 200 ✓ | Spin the globe, hear local radio. | yes |
| 6 | **Every Noise at Once** | https://everynoise.com/ | 200 ✓ | Spotify-ecodules scatterplot — generative cartography of music. | yes |
| 7 | **Telehack** | https://telehack.com/ | 200 ✓ | Full multiplayer simulation of ARPANET/USENET circa 1985-1990 — the BBS door of doors (telnet: telehack.com too). | **YES** |
| 8 | **BBS Archive** | https://www.bbsarch.com/ | 200 ✓ | Massive archive of captured BBS messages/files. | yes |
| 9 | **Chris.com ASCII art** | http://www.chris.com/ascii/ | 200 ✓ | The original ASCII-art gallery (still up after 30 yrs). | yes |
| 10 | **ascii.co.uk** | https://ascii.co.uk/art | 200 ✓ | Big ASCII art library. | maybe |
| 11 | **asciiart.eu** | https://asciiart.eu/ | 200 ✓ | ASCII art directory. | maybe |
| 12 | **Patorjk** | https://patorjk.com/ | 200 ✓ | ASCII-text generators (the tool every indie site uses). | maybe |
| 13 | **OpenProcessing** | https://www.openprocessing.org/ | 200 ✓ | Creative-coding community (p5.js sketches) — alive after the Processing era. | yes |
| 14 | **ClassicCMP** | https://www.classiccmp.org/ | 200 ✓ | Vintage-computing museum hub. | maybe |
| 15 | **neal.fun** | https://neal.fun/ | 403/challenge | Cloudflare "Just a moment" with BOTH plain curl UA and browser UA — bot-challenged, not dead. Needs a real browser or CF solver. | via browser only |

## 6. FRENCH / QUÉBÉNOIS SMALL WEB

| # | Name | URL | Status | What / why | Scan-worthy? |
|---|------|-----|--------|-----------|--------------|
| 1 | **Framasoft** | https://framasoft.org/ | 200 ✓ | The French libre-web institution (privacy, decacentrality, FramaSuite). Yan's people. | **YES** |
| 2 | **Ubuntu-fr** | https://ubuntu-fr.org/ | 200 ✓ | Historic French Ubuntu/Linux community, still alive (Hugo site). | yes |
| 3 | **LinuxFr.org** | https://linuxfr.org/ | 200 ✓ | The French Linux journal/community — 20+ years old. | yes |
| 4 | **Mobilizon** | https://mobilizon.org/ | 200 ✓ | French-made fediverse events tool (Framasoft-adjacent). | maybe |
| 5 | **AVRIL (LDN)** | https://www.april.org/ | 200 ✓ | Association des utilisateurs de Linux — old-guard French libre web. | maybe |
| 6 | **Québec Science** | https://quebecscience.qc.ca/ | 200 ✓ | Québécois science magazine — living francophone media. | yes |
| 7 | **Montréal.ai** | https://www.montreal.ai/ | 200 ✓ | Montréal AI community hub. | maybe |
| 8 | **pouët.net** | https://www.pouet.net/ | 200 ✓ | The demoscene archive — Franco-Belgian roots, ASCII/ANSI culture. Bridges §5 and §6. | **YES** |
| 9 | **Necronomicon.fr** | https://necronomicon.fr/ | 200 ✓ | French site with a gemlog listed in CAPCOM (`gemini://necronomicon.fr/gemlog/feed.xml` — note gemini root answers "59 wrong host", use the feed path). | maybe |
| 10 | **Astropirados (ES bonus)** | `gemini://gemini.astropirados.space/` | 20 ✓ | Spanish-language gemini capsule (see §1) — francophone-adjacent treat. | maybe |

Dead fr guesses: `yesterweb.fr`, `webfr.net`, `ring-fr.org`, `webring.ovh`, `ring.bzh`, `annuaire-web.fr`, `dreh.fr`, `flionir.fr`, `pidjins.com`, `2408.ca`, `montreal.indymedia.org`.

---

## TOP 10 GEMS (ranked)

1. **CAPCOM** (`gemini://gemini.circumlunar.space/capcom/`) — the aggregator that maps all living geminispace; a discovery engine for the hidden internet.
2. **Telehack** (https://telehack.com/) — living simulation of 1985 ARPANET/USENET; the best "weird web" still-breathing.
3. **Staggering Beauty** (http://staggeringbeauty.com/) — resurrected from the scout's dead list: alive over plain http.
4. **Fourmilab** (https://www.fourmilab.ch/) — 30-year-old one-person encyclopedia, still maintained; the ur-secret-garden.
5. **Kennedy + Delorean** (`gemini://kennedy.gemi.dev/`) — gemini search + Wayback-for-Gemini archive.
6. **Figma's public MCP** (https://mcp.figma.com/mcp) — proof big brands ship agent endpoints; directly hackforge-relevant.
7. **The Retronaut Webring** (https://webring.dinhe.net/) — a live ring whose members are scan targets.
8. **AGENTS.md** (https://agents.md/) — the agent-convention spec next to llms.txt; hackforge's home turf.
9. **Framasoft** (https://framasoft.org/) — French libre-web institution; delight for Yan.
10. **Yesterweb** (https://yesterweb.org/) — retro small-web hub (apex only, www is dead).

**Wave 2/3 scan picks (5):** CAPCOM (feeds.txt = corpus of living capsules), Telehack (telnet/BBS simulation), Staggering Beauty (http-only quirk = scanner edge case), Fourmilab (deep personal encyclopedia), Figma MCP endpoint (agent-endpoint scanning).

---

### Counts
- Gemini space: **11** (9 capsules + 2 https gateways)
- Webrings/directories: **5** living (+7 dead/parked noted)
- Secret gardens/personal wikis: **10**
- Hidden endpoints/oddities: **11**
- Weird-web classics alive: **15** (14 fully alive + neal.fun bot-challenged)
- French/Québécois: **10** (9 fr + 1 es bonus)
- **Total unique verified entries: 62**