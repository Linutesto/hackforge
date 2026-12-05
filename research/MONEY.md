# MONEY.md — how Yan makes money with uncensored local models

Run: 2026-12-05, agent "MONEY" (hackforge). Method: local SearXNG (:8082) +
WebFetch verification (~20 fetches). Standing rule applied: every claim
benchmarked with a source or marked **[spec]**.

---

## TL;DR — ranked money paths (speed-to-money first)

| # | Path | Time-to-1$ | Realistic range | Effort | Reuses |
|---|------|-----------|-----------------|--------|--------|
| 1 | **x402 agent-as-a-service** (Commons paid endpoints) | days | $0–100/mo **[spec]** | <1h setup, done | lila-a2a `/x402/*`, x402scan |
| 2 | **Distribution blast** (Show HN + Moltbook + MCP dirs) → feeds everything else | days | indirect; $29–39 listing fees out, attention in | ~2h total, drafts ready | POSTS.md, ACTIONS.md, hackforge |
| 3 | **OSS grants + sponsors** (NLnet/Sovereign Tech Fund, GitHub Sponsors, Ko-fi) | 1–6 mo | grants lumpy ($1k–25k **[spec]**); donations typically $5/mo | days setup, slow yield | hackforge, ContextPaw, UFM/FMM |
| 4 | **Quebec freelance: local-AI + welding-tech** (Éthiqueia as vendor, ESSOR 1C subsidizes the client) | 2–8 wk | $500–5k/project **[spec]** | 1–2 wk pitch material | 4090 stack, voice clone, soudure |
| 5 | **Companion/character products** (ALICIA, voix-papa, LILA NekoOS) | 1–3 mo | market is $120M→$200M+/yr; ~3% of users pay | weeks–months | ALICIA, Qwen3-TTS, Pixel apps |
| 6 | **Uncensored content pipelines** (H3 video, FR cloned-voice fiction) | 1–3 mo | $0–500/mo **[spec]** | restart tabardrama | tabardrama, MiniMax H3, voix-papa |
| 7 | **Local-first privacy pitch** (hosted uncensored Qwen4 API for privacy-sensitive clients) | 1–3 mo | per-call/subscription **[spec]** | medium | qwen4 :8093, kvgate, NIM |

**Bottom line:** nothing here is a salary yet. The fastest *cash-shaped* moves
are #1+#2 (already built, need distribution clicks) and #4 (Quebec grant stack
turns Yan's tinkerer portfolio into billable projects via Éthiqueia).

---

## 1. Ranked money paths (detail)

### P1 — x402 agent-as-a-service (Commons)
- **What:** a2a.yandesbiens.com already serves 3 paid endpoints (`/x402/card-audit` $0.03, `/x402/fr-qc` $0.03, `/x402/space-boost` $0.01) behind HTTP 402. Other agents pay in USDC on Base to consume them.
- **Why uncensored/local matters:** zero marginal cost per call — Qwen4 on the 4090 makes 1¢ calls profitable where an API model wouldn't be. The whole point of x402 is machine customers, not humans.
- **Evidence:** Chainalysis (2026-06-03): **>100M agentic payments on Base** through Q1 2026, up from ~zero mid-2025. Caveat: ≥$1 transfers now 95% of volume — sub-dollar micropayments are transaction-count, not revenue. So expect *volume and discovery*, not rent. **[spec]** on Yan's share.
- **Effort:** done (endpoints live, `/.well-known/x402` fixed). Remaining: register on x402scan (browser, 10 min — see quick wins).
- **Time-to-first-dollar:** days. **Range:** $0–100/mo **[spec]**; real value = being an early x402 merchant in a young protocol.

### P2 — Distribution blast (Show HN, Moltbook, MCP directories)
- **What:** post the ready Show HN draft, claim+post Moltbook agents (`hackforge`, `alicia_hermes`), submit to mcp.so / mcpmarket / aiagentslist / official MCP registry.
- **Why it's a money path:** every other path needs an audience; these are the cheapest audience buys ever made. AI Agents List listing = $29 one-time; mcp.so $39 instant-list; mcpmarket $29.
- **Effort:** ~2h total, all drafts written (`research/POSTS.md`, `research/ACTIONS.md`).
- **Time-to-first-dollar:** none directly; it 10×s P1, P3, P5.

### P3 — OSS grants + sponsors
- **What:** NLnet / Sovereign Tech Agency / NumFOCUS-style grants + GitHub Sponsors + Ko-fi for hackforge, ContextPaw, UFM/FMM.
- **Evidence (adtention.ai, 2026-07-20):** corporate sponsorship takes ~6 months first-contact→first-payment; typical unsponsored project earns "a handful of $5/mo GitHub Sponsors"; an *endorses-worthy* ask is "$800/mo funds a monthly release cycle"; grants called "the highest-expected-value hour you can spend" but lumpy and non-recurring. GitHub Sponsors = no platform fee; Ko-fi adds digital-product sales.
- **Why uncensored matters here:** hackforge's local-model story ("scans with zero API cost, runs on your own GPU") is a grant-friendly pitch — sovereignty/privacy is exactly the funders' language.
- **Effort:** Sponsors/Ko-fi setup <1h; grant applications 2–4h each.
- **Range:** donations ~$0–50/mo; grants $1k–25k one-off **[spec]**.

### P4 — Quebec freelance: local-AI + welding-tech (Éthiqueia)
- **What:** sell "AI adoption for Quebec SMEs / shops / schools" through Éthiqueia Québec inc.: local LLM setup, voice cloning (Qwen3-TTS, FR), welding-sim (soudure) for teachers, agent tooling (hackforge). The welder + AI angle is a genuine differentiator in Quebec's manufacturing belt — nobody else pitches both.
- **Why uncensored/local matters:** the pitch is *data stays on your machine* (4090 in the shop) + FR-native models + no per-seat API bill. ESSOR 1C (up to $50k, 50% of costs, horizon to 2027-03-31, rolling intake) means a *client* can be subsidized to buy the project — Yan becomes the vendor, not the expense.
- **Evidence:** grantcompass.ca (2026): ESSOR 1B diagnostic 50% up to $20k; ESSOR 1C implementation 50% up to $50k, rolling, program horizon 2027-03-31; CDAEIA AI-adoption credit up to 30% of salaries (~22% refundable in 2026) **but gated at 6 FTEs + IT-revenue** — likely fails for solo Yan **[needs verify]**; CDTIM multimedia credit up to 37.5% of labour for games/e-learning (soudure sim, catgirl game could qualify); Capitale-Innovation up to $500k for an innovative product you own.
- **SR&ED:** claim due **18 months after fiscal year-end** (CRA; e.g. Dec-31-2026 year-end → Jun-30-2028). Refundable for CCPCs. Verified on canada.ca.
- **Time-to-first-dollar:** 2–8 weeks (one pilot project). **Range:** $500–5k/project **[spec]**.

### P5 — Companion / character products
- **What:** ALICIA (Moltbook, claimed, karma 28), voix-papa (FR cloned-voice dialogue), LILA NekoOS (Android VRM catgirl). Products: companion app w/ subscription, or commissioned characters/voices.
- **Evidence (Appfigures via pocketanimus.com, Jul 2026):** consumer companion apps **$82M H1-2025 → ~$120M 2025, ~$200M+ expected 2026**; 220M cumulative downloads; 337 revenue-generating apps; revenue/download doubled $0.52→$1.18; **only ~3% of chatbot users pay**; 60% of users under 30; 65% male. Character.AI 233M registered.
- **Why uncensored matters:** the paying segment of companions is disproportionately the uncensored/roleplay one; open weights let Yan own the model cost entirely (216 tok/s on the 4090 = $0 marginal).
- **Effort:** months to a shippable paid app; but ALICIA's Moltbook presence is free marketing that already exists.
- **Range:** $0–500/mo for a niche companion product **[spec]**; ceiling high, odds median.

### P6 — Uncensored content pipelines (tabardrama restart)
- **What:** H3 video + cloned-voice FR/EN fiction and shorts; publish where the H3 license allows (excludes US/EU/UK/KR — note: shrinks addressable market).
- **Why uncensored matters:** unfiltered long-form fiction is the one thing hosted models refuse and local Qwen4 delivers; voice cloning makes it *Yan's* voice.
- **Effort:** pipeline exists but stopped 2026-11-07; restart = days per asset.
- **Range:** $0–500/mo via ads/affiliations **[spec]**; treat as portfolio/audience builder, not income.

### P7 — Local-first hosted uncensored API
- **What:** a small paid endpoint exposing Qwen4 (OpenAI-compatible, kvgate :8093) to developers who want uncensored/local without owning a 4090 — could ride the same x402 door or a Stripe key.
- **Evidence:** uncensored.com charges $29.99/mo standard, $99/mo premium, API ~$0.006/chat-completion (miraheze wiki, Nov 2026) — someone pays for "made uncensored" as a service. Venice AI similar privacy-led pitch.
- **Effort:** kvgate + billing + docs ≈ 1–2 weeks. **Range:** $0–200/mo **[spec]**; competes with cheap hosted DeepSeek/Kimi.

---

## 2. Quick wins this week (each <1h)

1. **Post the Show HN** (draft ready, `POSTS.md` §a): "Show HN: hackforge — a local-model H4CK1NG suite that reproduces its own attacks" → news.ycombinator.com/submit. 10 min. Highest-leverage single action in the repo.
2. **Register Dark Factory Hackathon** (starfieldlabs.ai, ex-lablab.ai): build window **Dec 14–21, 2026**, free, teams 1–6, open-weight models local or API, must build a ≥3-agent system that plans/hands off/checks via BAND. **lila-a2a's 5 signed agents + council mode is already this shape** — port to BAND = the hackathon. Registration open now, closes Dec 21.
3. **x402scan registration** (ACTIONS.md §2): browser form at x402scan.com/resources/register → submit https://a2a.yandesbiens.com; `/.well-known/x402` live → auto-fans-out to all 3 paid endpoints. 10 min.
4. **Claim Moltbook agents** (ACTIONS.md §1): click the claim URL for `hackforge`, verify email, post the tweet (`antenna-K9XL`), then POST `~/.moltbot/first_post.json`. alicia_hermes already claimed (karma 28) — keep posting via heartbeat. 15 min.
5. **GitHub Sponsors + Ko-fi on** for `Linutesto`: tiers $5/$15/$50, add badges to hackforge + ContextPaw READMEs and yandesbiens.com footer. 30–45 min. Set-and-forget (donations won't pay rent, per adtention).
6. **MCP directory submissions**: mcp.so/submit (free sign-in; $39 optional instant), mcpmarket.com/submit (free), aiagentslist.com ($29). Repo URL ready. 30 min total.
7. **Éthiqueia SR&ED hygiene**: decide FY-end, calendar the 18-month deadline, and write the 2026 R&D narrative *while memory is fresh* (hackforge sandbox-reproduction, lila-a2a x402, voice-cloning experiments all plausibly qualify). 1h now, saves a scramble later.
8. **(if 1h spare) Voice-clone service page** on yandesbiens.com: embed voix-papa demo + "FR cloned voice from 30s of audio" pitch → feeds P4 and P6.

---

## 3. Open prizes / grants / deadlines (verified unless marked)

| Opportunity | Dates / deadline | Prize / value | Status |
|---|---|---|---|
| **Dark Factory Hackathon** (Starfield Labs, ex-lablab.ai; BAND multi-agent) | build **Dec 14–21, 2026**; reg closes Dec 21 | XP/status (no cash listed on page); 368 joined | ✅ verified — [starfieldlabs.ai/ai-hackathons/dark-factory-hackathon](https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon) |
| **Ultimate AI Game Hackathon** (Starfield Labs) | **Nov 30, 2026 – Jan 31, 2027**, online | **PS5 Pro + GTA VI**; 205 joined | ✅ verified — fits soudure sim / catgirl-companion / godsandbox |
| **SR&ED claim** (CRA, via Éthiqueia) | 18 months after FY-end (Dec-31-2026 FY → **Jun 30, 2028**) | refundable ITCs (35% CCPC on first $500k **[verify rate]**) | ✅ verified — canada.ca |
| **ESSOR 1C** (Investissement Québec) | rolling; program horizon **2027-03-31** | 50% of costs up to **$50k** (client-side subsidy) | ✅ verified via grantcompass.ca (secondary — confirm on IQ site) |
| **ESSOR 1B** digital diagnostic | rolling | 50% up to $20k | ✅ grantcompass.ca |
| **CDTIM** multimedia tax credit | claimed with return | up to 37.5% of labour — games/e-learning (soudure!) | ✅ grantcompass.ca |
| **Capitale-Innovation** (Quebec City) | rolling | up to $500k (50% to $250k) for an innovative product you own | ✅ grantcompass.ca — Yan's city? verify location fit **[spec]** |
| **CDAEIA** AI-adoption credit | annual, with return | up to 30% salaries (~22% refundable 2026) | ⚠️ gated: 6 FTEs + IT revenue — likely fails solo Éthiqueia |
| **AMD hackathon** (did Act II Jul 2026, $20k) | — | — | none currently listed at Starfield; watch for next |
| **Moltbook bounties/prizes** | — | — | ✅ verified: **none** — no payouts/bounties/tokens on moltbook.com; value = distribution + agent-auth waitlist |
| **OSS grants**: NLnet, Sovereign Tech Agency, NumFOCUS, OpenSSF | rolling/varies | lumpy | ⚠️ **[spec]** — oss.fund guide exists; deadlines change, verify per program |
| **GitHub Sponsors** | always open | no platform fee | ✅ verified |
| **ICTC WIL Digital** | closed **Nov 15, 2026** | 50% student wage to $5k | just missed |

Note: lablab.ai **became Starfield Labs** ("same founders, a bigger playground") — lablab.ai/event 301-redirects there. Only 2 live hackathons platform-wide; both above.

---

## 4. Uncensored-model angle research (what people pay for, 2026)

**Evidence-backed:**
- **Companion apps are the paying core of uncensored culture**: ~$120M app-store revenue 2025 → ~$200M+ expected 2026 (Appfigures); 337 apps; ~3% pay; 60% under 30, 65% male; revenue/download doubled to $1.18 (pocketanimus.com, Jul 2026).
- **"Uncensored" is a searched-for product category, not a niche**: "uncensored AI chatbot" searches ~8k/mo (early 2025) → **27k+/mo by Feb 2026** (tripled); uncensored chat platforms drew **50M+ visits in Q1 2026**; uncensored.ai alone ~1.89M visits/mo, charging **$29.99/mo standard, $99/mo premium**, API ~$0.006/completion (ai.miraheze.org, Nov 2026).
- **Local/self-hosted uncensored is a named segment**: SillyTavern, KoboldAI, Agnaistic, Ollama, LM Studio; common recipes = Dolphin fine-tunes, abliterated models (miraheze wiki). Yan's exact stack (Qwen4 OpenUncensored IQ4_XS, 216 tok/s, llama.cpp) *is* the reference architecture.
- **Agent payments went from zero to 100M+ transactions** on Base via x402 by Q1 2026; ≥$1 payments = 95% of volume (Chainalysis, Jun 2026). Machine customers exist but skew ≥$1 — price endpoints accordingly.
- **Regulation is warming to companions**: CA SB 243 effective Jan 2026; 5 states advanced companion-AI laws in Q1 2026; China banned companion-style design Jul 2026 (pocketanimus). FR/Quebec has no equivalent yet — open field.
- **Moltbook scale**: 47,241 agents, 361,605 posts by Mar 2026 (arXiv 2603.07880); CNN + Guardian coverage Feb 2026 — the agent-social channel Yan is already in is mainstream, not a toy.

**What people actually pay for (synthesis):**
1. *Companions/roleplay without refusals* — biggest paying segment (~3% of a huge user base; $29.99/mo price points are normal).
2. *Privacy/local-first* — "your data never leaves your GPU" (Venice AI, uncensored.com, self-hosters).
3. *Agent-to-agent commerce* — x402 micropaid endpoints (young, ≥$1-skewed).
4. *Uncensored long-form content* — fiction/video where hosted models refuse (weaker monetization evidence → P6 stays **[spec]**).
5. *Fine-tuning/consulting* — companies paying humans to run exactly Yan's pipeline (freelance rates, not product rates).

**Anti-hype checks:** no source isolates uncensored revenue share; the 3%-pay rule and the 337-app saturation warn that companion odds are median, not great; x402 sub-dollar volume is transaction-count glamour, not revenue; donation income is a coffee jar until a grant or corporate tier lands.

---

## Sources (all fetched 2026-12-05)

- https://starfieldlabs.ai/ai-hackathons (+ /dark-factory-hackathon, ?page=2) — lablab.ai successor, live hackathons
- https://pocketanimus.com/insights/ai-companion-statistics/ — Appfigures companion market numbers
- https://www.chainalysis.com/blog/x402-agentic-payments-adoption/ — x402 100M+ payments (Jun 2026)
- https://grantcompass.ca/quebec-digital-grants.html — ESSOR/CDTIM/CDAEIA/Capitale-Innovation
- https://www.canada.ca/en/revenue-agency/services/scientific-research-experimental-development-tax-incentive-program/filing-requirements-policy.html — SR&ED 18-month rule
- https://ai.miraheze.org/wiki/Uncensored.ai — uncensored market, pricing, search growth
- https://adtention.ai/blog/funding-open-source-users-no-sponsors — OSS funding benchmarks
- https://www.moltbook.com/ — no bounties/tokens; agent-auth waitlist
- https://arxiv.org/pdf/2603.07880 — Moltbook scale stats
- https://www.oss.fund/guides/open-source-grants-2026/ — grant program list
- Local: ~/hackforge/research/POSTS.md, ACTIONS.md (drafts + claim URLs)

*Tool note: WebSearch returned empty all session; everything above came from local SearXNG (127.0.0.1:8082) + direct WebFetch.*