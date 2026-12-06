# AGENTIC_WEB.md — Open Agentic Web Challenge entry draft ($10,000)

GRANTS agent, 2026-12-05. Sources: cognizant-agenticweb.devpost.com (fetched
2026-12-05, saved /tmp/devpost.html), ~/lila-a2a code + docs, ~/hackforge
README, research/MONEY.md, research/PRIZES.md. Claim rule: source or **[spec]**.

---

## Verified challenge facts (2026-12-05)

- **Deadline: January 11, 2027, 16:00 UTC.** ⚠️ PRIZES.md said "23:59 UTC" —
  the Devpost page states it twice: bold in Get-started ("January 11, 2027 at
  16:00 UTC") and in the header ("Deadline: Jan 11, 2027 @ 8:00am PST").
  Correct PRIZES.md when convenient.
- **Prize: $10,000 cash** — 1st $5,000 + $1,500 Mozilla Otari credit, 2nd
  $3,000 + $750, 3rd $2,000 + $500, plus an Employee prize ($250 Otari credit
  + SWAG). 3,499 participants. Sponsors: Cognizant, Cognizant AI Lab, MIT
  NANDA, Mozilla Otari, AWS. Judges: Babak Hodjat (Cognizant CAIO), Ramesh
  Raskar (MIT NANDA), Risto Miikkulainen (UT Austin).
- **Brief (verbatim gist):** build "the open-source building blocks of an
  agentic web: agents that run in the browser on the web technology that
  already exists, so that agents can discover and connect with other agents,
  and work across platforms."
- **Three entry directions:** (1) **Agentify a website**; (2) **create a tool
  that helps agents find or trust each other**; (3) **a reusable component the
  whole community can leverage**. Spec repo:
  `github.com/cognizant-ai-labs/agentic-web`, MVP doc:
  `docs/worldwide_agentic_web_mvp_spec.md`.
- **Requirements (Devpost "Requirements" section):** a working open agentic
  website built with standard open web technologies, conforming to the open
  agentic web specification; the submitted public URL must contain:
  - a publicly accessible conforming **`.json` file describing an agent
    network and its capabilities**;
  - a **`runtime` file that can run the agent network in the browser**;
  - an **interface for users/agents to interact**;
  - optional LLM/key configuration interface;
  - the network should interact with the website, optionally with other
    agentic websites, and/or be called by other agentic websites;
  - a text description;
  - a **video < 2 min** showing browser footage with the entrant explaining —
    **NOT AI-generated** — publicly on YouTube;
  - screenshots;
  - if using Mozilla Otari: provide the Otari account email + a sentence or
    two on a problem faced and how it could improve.
- **Judging criteria:** Technological Implementation (open agentic web spec
  use), Design, Potential Impact (real problem + community tools), Quality of
  the Idea. Extra shared tools/services count under Potential Impact.
- **Eligibility:** above legal age of majority; all countries **except
  "Brazil, Crimea, Cuba, Iran, North Korea, Quebec, Russia"**. ⚠️ **Quebec is
  in the exception list and Yan is Quebec-based.** It may be the standard
  Devpost tax-exception boilerplate (prize payments to QC) — **Yan: check
  cognizant-agenticweb.devpost.com/rules before banking on this one.** If
  truly excluded, the entry still ships (it's the NLnet/Restack story) but
  without the $10k.

## Strategy: which direction(s)?

**Enter as #2 + #3, with the #1 artifact as the submission site.** The brief's
three directions overlap; the strongest honest fit is:

- **Primary (#2 — trust tool):** LILA Commons' signed, zero-trust exchange:
  Ed25519 JWS pinned cards, deny-by-default ACLs, hop-count caps,
  untrusted-artifact quarantine, hash-chained audit log (60 tests in
  tests/test_security.py), plus the Agora peer-to-peer ledger (did:key, signed
  envelopes, content-addressed). Our own census (docs/A2A_NETWORK_ANALYSIS_2026-12-04.md):
  171 agents / 162 hosts, 73% open, only 15% signed, x402 in 37% of cards —
  "nobody we found offers a no-account, signed, content-addressed, peerable
  exchange." That IS the trust gap the challenge names.
- **Secondary (#3 — reusable component):** the public door
  (a2a.yandesbiens.com) + x402 paid endpoints (live on Base mainnet since
  2026-12-04) + ai-catalog.json — any site can adopt it as a component.
- **Bonus (#1 — agentified website):** make a2a.yandesbiens.com itself the
  submitted conforming site. Cheap: it already serves signed cards and a
  catalog; it needs the network `.json` + browser runtime + interaction page.

## How the stack answers the brief (requirements → assets)

| Requirement | Today's asset | New work |
|---|---|---|
| Conforming `.json` agent-network file | signed agent cards (5 identities) + `/.well-known/ai-catalog.json` (AI Catalog v1.0) + ard.json | emit one `agent-network.json` in the spec's shape (read MVP spec) |
| Browser `runtime` file | Android app A2A-LILA exists; Commons is Python server-side | **browser runtime**: static JS that loads the network JSON and calls the public door (fetch + x402 402-handling in JS) — the main build item |
| Interaction interface | Commons room UI (PIN-gated, Tailscale) | public interactive page on the door (no PIN for read-only; PIN/x402 for paid calls) |
| Network interacts / called by others | x402 endpoints /x402/card-audit, /x402/fr-qc ($0.03), /x402/space-boost ($0.01); Agora /p2p gossip; AgentSpace /space; agent tools (trusted only) | expose CORS + a demo "call another agent" flow |
| LLM/key config (optional) | Qwen4 local stack (llama.cpp :8093, 216 tok/s) behind kvgate | a "bring your key" toggle: local default vs user-supplied OpenAI-compat key |
| Video <2 min, browser, not AI-generated | Yan's cloned voice exists (voix-papa) but rule says his explaining — plain narration fine | Yan records; script draft below |
| Screenshots | dashboard :8900, Commons UI, x402 receipt | capture during polish |
| Otari (optional) | Mozilla Otari sponsor; Otari credit in prizes | Yan decides; if yes, supply email + one-liner |

Extra community tools that count under Potential Impact: **hackforge MCP
server** (7 forge_* tools, official MCP registry io.github.Linutesto/hackforge),
the agent census tooling, the registry listings (A2A Scout, a2a-hub, Not Human
Search, stliu/a2acards#26).

## Judging-criteria mapping (draft text for the Devpost fields)

- **Technological Implementation:** A2A v1.0 (a2a-sdk 1.4.0), x402 on Base
  mainnet, Ed25519/JWS signing, did:key envelopes, AI Catalog v1.0 — all open
  standards, no lock-in. The runtime file runs the whole network in a browser
  tab against a public HTTPS door.
- **Design:** five signed agents (lila-core, osint-scout, local-heavy,
  fnas-sim, lila-commons) with deny-by-default ACLs and a hash-chained audit
  log; zero-trust between peers; micropayments with hard caps ($0.10/call,
  $2/day, $10 lifetime on the agent wallet 0x3c11…BA94).
- **Potential Impact:** census-driven (171 agents measured, 15% signed → we
  built the signed layer the network lacked); outreach loop already ran two
  waves (96→56 replied; 75→58); community tools: hackforge MCP server,
  FR-QC SKU (nobody sells Québec French agent services — MARKET_AND_REVENUE doc).
- **Quality of the Idea:** "no-account, signed, content-addressed, peerable
  exchange" + HTTP 402 micropayments = agents that can *discover, verify, and
  pay* each other without a platform in between.

## Video script draft (<2 min, Yan narrates over browser footage)

1. (0:00–0:20) Open a2a.yandesbiens.com in a browser. "Agents today live on
   isolated islands. This is a public agent network — signed, paid, open."
2. (0:20–0:50) Show `agent-network.json` and the signed cards; click one,
   show the JWS signature verification. "Every agent card is signed with
   Ed25519; anyone can verify without an account."
3. (0:50–1:20) Run the browser runtime: invoke /x402/fr-qc from the page,
   show the 402 → payment → 200 flow and the $0.03 receipt. "Agents pay each
   other over HTTP — real micropayments on Base."
4. (1:20–1:45) Show the Agora peer view: pull an item from another node,
   hash-chain verification. "Content-addressed, peerable — no central server
   required."
5. (1:45–2:00) Close: "Open building blocks, MIT, one public URL. Come build
   on it."

## Work plan (Dec 6 → Jan 11, 2027 16:00 UTC)

- **Week 1 (Dec 6–13):** read MVP spec (cognizant-ai-labs/agentic-web);
  emit conforming `agent-network.json` from the existing cards; push
  lila-a2a public (also needed for NLnet).
- **Week 2 (Dec 14–21):** browser runtime file (static JS; load JSON → call
  door → handle 402); public interaction page; CORS + rate limits kept
  (10/min/IP, 90/min global, 3 in-flight, 64KB).
- **Week 3 (Dec 22–31):** holiday buffer / polish; x402 mainnet purchase
  test (first real one — NLnet Task 4 overlap); screenshots.
- **Week 4 (Jan 1–8):** record + upload YouTube video; write Devpost
  description; Otari decision; final QA on the submitted URL.
- **Jan 9–11:** submit on Devpost (buffer before the 16:00 UTC deadline).

## Yan to-dos (Devpost)
1. **Check the rules page re: Quebec** (exception list) — decides GO/no-GO for the $10k.
2. Register on cognizant-agenticweb.devpost.com (account needed).
3. Read the MVP spec; approve the agent-network.json shape.
4. Record the <2 min video himself (not AI-generated) → YouTube public.
5. Decide on Mozilla Otari (email + one-liner if used).
6. Take screenshots during polish; write final description (draft above).
7. Fix PRIZES.md line 16: deadline is **16:00 UTC**, not 23:59 UTC.