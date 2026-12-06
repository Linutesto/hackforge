# NLNET.md — NLnet open-call proposal draft (deadline Jan 3, 2027 12:00 CET)

GRANTS agent, 2026-12-05. Sources: nlnet.nl/propose (form fetched 2026-12-05,
saved /tmp/nlnet_propose.txt), nlnet.nl/news/2026/20261103-call.html,
nlnet.nl Restack page (/tmp/nlnet_restack.txt), ~/contextpaw README,
~/lila-a2a code + docs. Claim rule: source or **[spec]**.

---

## Verified call facts (2026-12-05)

- **Deadline: January 3, 2027, 12:00 CET (noon)** — on both the propose page
  and the call announcement. (Confirms PRIZES.md.)
- **Amount: €5,000–€50,000 for a first grant** (propose page: "In Euros.
  Between € 5 000 and € 50 000 for a first grant."). PRIZES.md said "amounts
  not on the call page" — now known.
- **Funds open: Restack, CodeSupply** (+ "Other / open call" always
  available). Restack = EC/Horizon Europe initiative for "the resilient
  operational stack of strategic technology commons"; **€7M by 2030**; second
  Restack call opened Nov 3 2026.
- ⚠️ **Restack AI exception (verbatim):** "AI-related projects are not within
  scope — unless they are already widely used throughout society (> 1 million
  active human users) and directly relevant to the stack. (This stipulation
  exclusively concerns GenAI…)" — Note 1: non-GenAI automation (deterministic
  codegen, formal proofs, fuzz testing) IS in scope.
  → **Risk for us:** ContextPaw/lila-a2a serve GenAI runtimes. Framing must
  lean on (a) the *stack* dimension (the operational layer local-AI needs)
  and (b) ContextPaw's non-GenAI parts (tokenizer-free calibration, GPU
  arbiter, eviction bookkeeping = deterministic systems work). Fallback if
  Restack rejects on scope: submit under **Other / open call** (NGI Zero
  lineage). **[spec — fund-page nuance to confirm before submitting]**
- **General requirements:** technical development focus; open licences + open
  standards; "Proposals and projects should be made **by humans, not AI**"
  (Generative AI policy — the form has an explicit AI-disclosure section,
  prompts/logs pasteable up to 8000 chars); European dimension (usually
  Horizon-eligible countries; **Canada is not** → the form asks to clarify the
  European dimension in the Background answer); be short, plain text, English,
  in your own words; **email validation required**; **security token**: email
  token-request@nlnet.nl to get one.
- Form fields + limits (from /tmp/nlnet_propose.txt): fund selector; title;
  repos; summary ≤1000 chars; effort ≤4000 (amount €k + breakdown + tasks/time
  + rate + expenses); comparison ≤4000 ("What is new… considered contributing
  to any of the others?"); challenges ≤4000; ecosystem ≤2000; background
  ≤2000 (incl. European-dimension clarification); other funding ≤1000;
  attachments optional ≤50MB; AI disclosure; contact (name/pseudonym, email,
  OpenPGP optional, phone w/ country code); applicant type; org; country.

## Strategy decision for Yan

**One proposal, two repos, one story.** The Restack fund wants an *operational
stack for a commons* — the honest pitch is: **"the operational stack of the
local-AI commons: ContextPaw (the runtime layer) + LILA Commons (the exchange
layer)."** Splitting into two proposals is possible (two submissions, two
tokens not needed) but halves the effort field each; one combined €15k ask is
the stronger first grant. Yan decides.

---

## Draft proposal (paste into nlnet.nl/propose; all under the char limits)

### Fund
**Restack Fund** (fallback: Other / open call).

### Proposal title
> ContextPaw & LILA Commons: the operational stack of the local-AI commons

### Project website(s) / repositories
> https://github.com/Linutesto/contextpaw (MIT, v0.2.1, on PyPI)
> https://github.com/Linutesto/lila-a2a (v0.1.0)
> — Yan to-do: lila-a2a has no git remote yet; push it public before submitting.

### Summary (≤1000 chars)
> Local LLM runtimes (Ollama, llama.cpp) fail silently when context overflows:
> Ollama answers 200 OK with the front of the prompt dropped; llama.cpp returns
> a fatal 400. ContextPaw is a drop-in proxy that fixes both — middle-out
> eviction that never rewrites the head (prompt cache preserved), honest
> reporting of every compaction, optional map-reduce summarization, and a GPU
> arbiter so multiple runtimes share one card. LILA Commons turns the result
> into an exchange: five Ed25519-signed A2A agents behind a public door with
> x402 micropayments (live on Base mainnet), a content-addressed peer-to-peer
> Agora ledger, and an open agent catalog. The grant funds hardening ContextPaw
> for streaming and multilingual work, generalizing the GPU arbiter, and
> growing Commons into a reference open agentic-web node — all MIT/open.

*(~970 chars — verify on paste.)*

### Proposed effort (≤4000 chars)
> **Request: €15,000** — 30 working days at €500/day, no other expenses
> (hardware already owned: RTX 4090 workstation + RTX 4070 laptop).
>
> Rate rationale: **€500/day (~€65/h)** for a senior Python/systems developer
> with 20+ years of production experience **[Yan: adjust to your number]**.
>
> **Task 1 — ContextPaw streaming & calibration hardening (7 days).**
> Streaming currently reports compaction headers-only; make eviction visible
> mid-stream (SSE events), finish the tokenizer-free self-calibration against
> more runtimes, grow the test suite (24 tests today, README claims 14 —
> reconcile), ship v0.3.
>
> **Task 2 — Multilingual & incremental summarization (6 days).**
> The map-reduce summarizer is cached by content hash and best-effort today;
> add incremental summarization for growing conversations, French/Québécois
> quality checks (the 0/3 vs 3/3 hallucination proofs in the README are the
> acceptance test), and a pluggable summarizer model.
>
> **Task 3 — GPU arbiter generalization (8 days).**
> Today --arbitrate measures one Ollama + one llama.cpp runtime (15.1GB +
> 11.0GB > 24GB measured; switch costs 2.3s/5.1s; --min-hold 20s). Generalize
> to N runtimes, add VRAM-pressure telemetry and a policy API, document the
> measured switch matrix.
>
> **Task 4 — LILA Commons as a reference node (6 days).**
> Public conforming agent-network descriptor, browser-runnable demo, x402
> endpoint hardening (first real mainnet purchase still untested), French-QC
> service SKU, census-driven outreach tooling.
>
> **Task 5 — Docs, demos, community (3 days).**
> Tutorials, a live demo page, registry listings (A2A Scout done; MCP registry
> done for hackforge), release notes.
>
> Reporting: NLnet-style progress reports per task; all code MIT under the
> two repos above.

### Comparison with other efforts (≤4000 chars)
> **Context overflow.** Ollama issue #3839 (silent truncation) has been open
> since April 2024, plus #14259 and #9208 — the runtime itself still returns
> 200 OK with the head of the prompt dropped (measured: needle ANANAS-7734
> never seen, model invents "remplissage"). llama.cpp fails fatally (400
> exceed_context_size_error). Upstream fixes are contested; ContextPaw fixes
> both at the proxy layer without forking either runtime, and is already
> published (PyPI, MIT). We have considered contributing upstream and will —
> but the proxy is runtime-agnostic and covers the mixed-runtime case no
> single runtime can.
>
> **Agent discovery/trust.** A2A Scout, a2a-hub, Not Human Search and the
> a2acards registry all index agent *cards*; none we found offers a no-account,
> signed, content-addressed, *peerable* exchange (our own census: 171 agents /
> 162 hosts, 73% open, only 15% signed, x402 in 37% of cards, Lightning in 1 —
> docs/A2A_NETWORK_ANALYSIS_2026-12-04.md). LILA Commons adds Ed25519 JWS
> pinned cards, deny-by-default ACL, hop-count caps, untrusted-artifact
> quarantine and a hash-chained audit log (60 security tests), plus the Agora
> gossip layer (did:key, signed envelopes, content-addressed ledger).
>
> **Payments.** x402 (Coinbase) standardizes HTTP 402 for agents; Chainalysis
> reports >100M agentic payments on Base through Q1 2026 with ≥$1 = 95% of
> volume (research/MONEY.md). LILA runs x402 endpoints live on Base mainnet
> ($0.01–$0.03 calls) with an agent wallet under hard caps ($0.10/call,
> $2/day, $10 lifetime) — a reference implementation for micropaid agent
> services, including the Québec-French SKU nobody else sells.

### Technical challenges (≤4000 chars)
> 1. **Streaming + honest eviction.** Compaction during an open SSE stream
> must be observable without breaking the byte stream; today only headers
> carry the signal. Needs an in-band event channel and client-side contract.
> 2. **Token accounting without tokenizers.** The calibration ratchets against
> prompt_eval_count (runtime-reported), which lags and lies under concurrency;
> the optional exact mode needs per-runtime tokenizer plumbing.
> 3. **N-runtime GPU arbitration.** Measured today: gemma-4-12b (Ollama,
> 4×32k) = 15.1GB + qwythos-9b (llama.cpp, 4×32k) = 11.0GB → 26.1GB > 24GB
> VRAM; Ollama silently spills to RAM (GGML_CUDA_ENABLE_UNIFIED_MEMORY=1)
> while `ollama ps` still reports 100% GPU. Generalizing to N runtimes needs
> pressure telemetry that trusts nothing the runtimes report.
> 4. **Summarization quality under French.** The first map-reduce version
> scored 0/3 on a needle test (hallucinated "Marc"); the never-head+tail
> version scores 3/3. Multilingual, incremental summarization must keep that
> honesty property — measured, not assumed.
> 5. **x402 dependency.** The CDP facilitator is centralized; a second
> facilitator (or self-hosted verify path) should be proven so the exchange
> outlives one vendor.
> 6. **Peerable ledger consistency.** Agora gossip pulls /p2p/items on a
> 10-min loop; convergence under partitions and duplicate-signer detection
> are open questions worth formalizing.

### Ecosystem (≤2000 chars)
> ContextPaw depends on Ollama and llama.cpp (both Apache/MIT) and is used by
> the Mantella NPC mod ecosystem (measured TTFT 0.135–0.139s for 4 NPCs,
> ~3.7× better than single-model Ollama). LILA Commons depends on the A2A
> ecosystem (a2a-sdk 1.4.0, Google-initiated v1.0 spec), x402 (Coinbase/Base)
> and Cloudflare (tunnel); it lists on A2A Scout (done), a2a-hub, Not Human
> Search (submitted), stliu/a2acards#26. Main users: local-AI tinkerers and
> game-modders (ContextPaw), agent builders and the ~170-agent census network
> (Commons), Québec-French speakers (the FR-QC SKU). Engagement: registry
> listings, the existing outreach loop (96→56 replied, wave 2: 75→58), and
> posting the arbiter/eviction measurements upstream as issues/PRs.

### Background (≤2000 chars) — incl. European dimension
> Yan Desbiens, Québec, Canada. Independent developer building a 3-node local
> AI cluster (RTX 4090 workstation, RTX 4070 laptop, Pixel 11 Pro as agent
> node). Shipped: ContextPaw v0.2.1 (MIT, PyPI — drop-in proxy fixing
> Ollama/llama.cpp context overflow, GPU arbiter, in production on :11434);
> the LILA A2A mesh (5 signed agents, public door a2a.yandesbiens.com, x402
> live on Base mainnet since 2026-12-04); hackforge (local-model web scanner,
> listed on the official MCP registry); LILA-Core (from-scratch 960M JAX+Rust
> FR/EN LM). European dimension: **[Yan: fill — e.g. European citizenship /
> EU collaborators / history of contributing to European commons projects;
> Canada is not Horizon-eligible so this field decides Restack fit]**.

### Other funding (≤1000 chars)
> None so far. Both projects are self-funded and self-hosted; the only money
> moved is ~$20 of Yan's crypto used for x402 test purchases and the $10
> agent-wallet deposit. No grant, salary or sponsorship attached to either
> repo.

### AI disclosure
> Form asks: did you use GenAI writing the proposal, and does the codebase
> contain AI-generated code? Honest answers: **yes** to proposal assistance
> (Claude — paste the dialogue logs the form wants, ≤8000 chars) and **yes**
> to AI-assisted code (high-level description ≤1000 chars: "local models
> drafted and reviewed code; architecture, measurements and decisions are
> Yan's"). Yan picks the wording; the policy prefers human-authored proposals,
> so keep the pasted text in Yan's voice.

### Contact / applicant
> Type: **Individual**. Country: **Canada**. Name/pseudonym, validated email,
> phone with country code, OpenPGP optional.
> **Before submitting:** validate email; email token-request@nlnet.nl for the
> security token; push lila-a2a to GitHub.

---

## Yan to-dos (NLnet)
1. Decide: one combined proposal (recommended) vs two.
2. Push ~/lila-a2a to GitHub (no remote exists yet).
3. NLnet account + email validation + security token (token-request@nlnet.nl).
4. Fill the European-dimension line in Background (citizenship / EU links).
5. Set the daily rate + total ask (draft uses €500/day × 30 = €15,000).
6. Re-read the drafts in his own words — policy says "humans, not AI"; adjust
   voice before paste. Paste logs into the AI-disclosure field.
7. Deadline: **Jan 3, 2027 12:00 CET**.