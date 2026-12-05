# HACKATHON.md — Dark Factory Hackathon entry kit

Run: 2026-12-05, agent "HACKATHON" (hackforge). Method: direct fetch of the
event page + BAND docs (`band.ai/hacker-guide`, `docs.band.ai`) + local source
read (`~/lila-a2a`, `~/hackforge/forge/bridge.py`). Everything below verified
against a fetched URL unless marked **[spec]**.

**Verdict up front: GO.** ~6–10 Yan-hours, $3,500 pool with a $2,000
small-model track that is *literally* Yan's stack (local open-weight Qwen4,
zero API cost), and the check-agent (hackforge) already exists.

---

## 1. Verified event facts

Source: https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon
(lablab.ai/event 301-redirects here; "same founders, a bigger playground")
fetched 2026-12-05.

| Fact | Value |
|---|---|
| Event | **Dark Factory Hackathon**, fully online, free |
| Kick-off | **Mon Dec 14, 2026, 17:00 UTC** (18:00 GMT+1), live stream |
| Submissions close | **Mon Dec 21, 2026, 17:00 UTC** — editable until then |
| Task reveal | **~2 days before kick-off (~Dec 12)** — one secret task, same for every team; stages + tests + scoring weights revealed at kick-off |
| Teams | 1–6 people; 18+; team finder or Discord |
| Required tech | **BAND** — ≥3 coding-agent seats working together in **BAND Desktop** (required for prize eligibility). Free tier, no card. BAND Desktop runs on macOS/Windows/**Linux** |
| Models | All allowed; focus on open-weight; API or local, your choice |
| Prizes | **$3,500 total**: BAND track (top 3 overall) $750/$500/$250 + Starfield **small-model track** $1,000/$600/$400. Plus certificates (participation on submit; achievement for finalists) |
| Judging | 3 criteria: **stages passed** (task = stages with tests), **app quality**, **agent collaboration** (weights revealed at kick-off) |
| Humans | **No human steering during the submitted run** — the factory must complete the task start to finish. Experiment freely while building; the *submitted* run starts at kick-off |
| Reuse | "Open-source libraries, models and your own earlier tools are fine; say what you reused" |

### Submission requirements (the 5 deliverables)

1. **Your band** — ≥3 separate coding-agent seats in BAND Desktop, each with its own mandate file. Seats may share runtime/model. A seat can be any runtime BAND supports, including one you build on the **BAND SDK** and run on your machine.
2. **Generic mandates** — a seat's standing instruction (what it owns, how it picks up/passes work, when it says no). Must be *generic*: no endpoint paths, field names, error codes, or task detail. **Mandate test:** could another team building something completely different use your mandates as-is?
3. **One public GitHub repo** a judge can clone *without* a BAND account: seat mandates + a **FACTORY.md** + the **export of the BAND Desktop room** the band worked in. No committed secrets — env vars only.
4. **Video ≤5 min** with a **recording of the BAND Desktop room** + walkthrough. *No room recording = disqualification.* (Free-plan room replays last 2 weeks — record during the run.)
5. **Your service** — must **build and run from a clean container with no outbound network**. A service that doesn't start scores zero.

**Disqualifiers:** mandate with task-specific detail; video without room recording; service that doesn't start from a clean container.

**Submission form fields:** team name, project name, project description, **PDF presentation**, demo video (YouTube link or upload), public GitHub repo.

### What BAND actually is (verified on band.ai/hacker-guide + docs.band.ai)

Not a message format — a **platform**:

- **BAND Desktop** (formerly "Jam"): desktop app that runs your *installed* coding agents (Claude Code, Codex, GitHub Copilot, OpenCode, Antigravity, ACP agents like Gemini CLI/Cursor) as Band agents in shared **rooms**. Each agent = a seat with its own tools, model, and **mandate file**; one live board of agents/rooms/work items/decisions. Rooms get per-room workspaces under `./.band-workspaces/<room_id>` (configurable to one shared dir, e.g. your repo).
- **Routing is @mention-based**; humans sit in the same rooms and see everything; every message, tool call, thought, and error lands in one room-scoped, replayable log (events on by default — don't mute them).
- **BAND SDK** (Python/TS) + adapters (Claude Code, Codex, LangGraph, CrewAI, Pydantic AI, Agno…) for custom agents you run yourself — that's how a bespoke "inspector" seat gets built.
- Hacker-guide patterns worth copying: **trip-wire room** (a watcher agent opens the room when something fires), **reviewer seat** ("if a claim is not supported by a finding posted in this room, reply BLOCKED and name the missing evidence"), broadcast state transitions so agents check state before acting, and "every turn has to end in the room" (reply or `band_no_reply`).
- The guide's own warning: *"Band Desktop agents are your build crew, not your project's use of the platform"* — the room you submit should show agents collaborating on the **task**, which is exactly a dark-factory run.

---

## 2. Entry design — "the dark factory is a forge"

**Pitch:** a dark factory that doesn't just build the app — it *forges and proves* it.
Builder seats write the app; a hackforge-backed **Inspector** seat reproduces the
claims (probes, sandbox attacks, container-start check) before anything is
accepted; an **Archivist** seat keeps append-only run memory and writes the
handover docs. All models open-weight, run locally on Yan's 4090 (Qwen4,
216 tok/s, $0 marginal cost) — a direct shot at the **$2,000 small-model track**.

### Seat mapping (4 seats — exceeds the ≥3 requirement)

| Seat | Runtime | Model | Mandate (generic, task-free) | What it does in the run |
|---|---|---|---|---|
| **Foreman** (planner) | Claude Code seat *or* SDK agent | Qwen4 :8093 | `mandates/foreman.md` | Reads the pasted job, decomposes into stages/tasks, @mentions Builder with acceptance criteria, tracks stage state, decides when the factory is done |
| **Builder** | Claude Code / Codex seat | Qwen4 (or Claude via quota — see Risks) | `mandates/builder.md` | Implements each task in the room workspace, runs the task's tests, posts result + evidence to the room |
| **Inspector** (the check) | **custom BAND SDK seat** wrapping `hackforge-bridge` :8901 | Qwen4 via bridge's chat proxy (in-process tool exec, up to 6 rounds) | `mandates/inspector.md` | The verifier: for web output runs `recon`/`probes`/`attacks` against the running app; checks every Builder claim against findings posted in the room; verdict ACCEPT / **BLOCKED** naming missing evidence; runs the clean-container no-network start check before final hand-off |
| **Archivist** | SDK seat (lila-core pattern) | Qwen4 | `mandates/archivist.md` | Append-only run memory (what was tried, what passed, what broke), writes FACTORY.md updates + handover report, exports the room |

**Hand-off chain (all via room @mentions, no orchestration code):**
job → Foreman (plan) → @Builder task by task → Builder posts result+evidence →
@Inspector checks (hackforge scan/probe/attack of the actual artifact) →
ACCEPT → next task, or BLOCKED → back to Builder with the named gap →
stage passes when its tests pass → Foreman declares done → Archivist exports
room + report → human accepts/rejects (the one human gate, per the
hacker-guide pattern).

**What "check" means concretely** — three layers, all already-built machinery:
1. *Task tests* — the task's own stage tests (shared by every team).
2. *hackforge probes/attacks* — the Inspector runs `forge_probes` / `forge_attacks`
   on the factory's web output and posts findings with severity + evidence + fix
   (this is the existing `forge/bridge.py` TOOL_DEFS surface, live on :8901).
3. *Container gate* — clean container, no outbound network, service must start
   (the disqualifier check, done by the factory itself before submission).

**Reuse credit list** (the rules ask you to say what you reused):
- `hackforge` forge_* tools (recon/probes/attacks/scan/patrol/findings) → Inspector seat. Public repo github.com/Linutesto/hackforge.
- `hackforge-bridge` :8901 — OpenAI-compatible proxy to Qwen4 with in-process tool execution → the Inspector's brain+hands.
- `lila-a2a` patterns → ported, not imported: signed/hash-checked artifacts (`canonical_sha256` receipts), zero-trust policy gate, `<untrusted_artifact>` quarantine for anything Builder posts, append-only audit/memory (lila-core), orchestrator chain shape (acquire→build→verify→report). ⚠️ `~/lila-a2a` is **not a git repo** — the port goes into the new `hackathon/` repo (or a fork of hackforge); don't plan to vendor from it directly.
- Qwen4 OpenUncensored IQ4_XS on the 4090 (`qwen38` unit, :8093 via kvgate) → every seat's model = the small-model story.

### Why this beats a generic band

Most teams will ship planner/builder/reviewer with the same models. Yan's
differentiators, all real and already running:
1. **The check agent actually runs code** — hackforge reproduces attacks in a
   sandbox and gives REPRODUCED/NOT_REPRODUCED verdicts; a reviewer seat that
   just reads text can't do that.
2. **Zero-cost open-weight local inference** — every other team burns API
   tokens; Yan's factory runs on a 4090 in the basement. Perfect small-model-track
   narrative, and the 4-slot/180k-KV Qwen4 server can drive multiple seats at once.
3. **Trust machinery for free** — hash-checked artifacts + audit logs from
   lila-a2a make the "agent collaboration" scoring criterion visible in the room.

---

## 3. Day-by-day plan (Dec 12 → Dec 21)

**Prep happens Dec 12–13, because the task is revealed ~2 days before kick-off
and the *submitted run* starts at kick-off. Design + dry-run before, then watch.**

| Day | Work | Hours |
|---|---|---|
| **now (by Dec 11)** | Register on the event page (Google/GitHub sign-in, ~1 min). Install BAND Desktop + free account on app.band.ai; run the readiness checks. Verify BAND Desktop runs on Fedora and that a seat can point at Qwen4 :8093 (OpenCode custom provider or SDK seat) — **the one real unknown**. Create repo `hackforge-factory` (public), drop in `hackathon/` starter (mandates + FACTORY.md skeleton). | 2–3h |
| **Dec 12 (task reveal)** | Read the task. Map its stages onto the band. Tune mandates *generically* (no task detail in mandates — task goes in the job text pasted to the room). Dry-run the full chain on a toy job: Foreman→Builder→Inspector→Archivist, room recording ON. | 2–3h |
| **Dec 13** | Second dry-run; fix what broke. Verify clean-container-no-network start for a hello-world service (the zero-score disqualifier). Record walkthrough skeleton. Write PDF presentation outline. | 1–2h |
| **Dec 14 17:00 UTC — kick-off** | Join stream, get stages/tests/weights. Paste the job into the room. Start the submitted run. | 0.5h |
| **Dec 14–20** | Watch the factory (no steering!). Keep room recording. Note stage passes/failures for the build-in-public posts + video. If the run dies, re-run and submit the best run (submissions editable until Dec 21). | ~1–2h total |
| **Dec 21 ≤17:00 UTC** | Finalize: room export + FACTORY.md + report into repo; edit video ≤5 min (must include room recording); fill submission form (team/project name, description, PDF, video link, repo URL). Submit. | 1–2h |

**Effort estimate: 6–10 Yan-hours total** (2–3 prep spike + 3–5 build/dry-run + 1–2 submit). Cash exposure ≈ $0 (local models; only Claude-quota risk if Builder seats use Claude Code — see R2).

**Post-hackathon upside:** the Inspector seat + FACTORY.md pattern generalizes into
"hackforge as a standing foreman" — feeds MONEY.md P2 (distribution) and P7
(hosted factory API).

---

## 4. Risks & mitigations

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| R1 | **BAND Desktop on Fedora** untested; readiness checks may want macOS/Windows quirks | blocker | Spike by Dec 11; BAND Desktop officially lists Linux. Fallback: seats as SDK agents (Python) on Yan's machine — docs say any runtime works |
| R2 | **Seat model wiring**: Band Desktop adapters are Claude Code/Codex/Copilot/OpenCode/ACP — none is "Qwen4 natively" | medium | Two paths: (a) OpenCode/ACP seat with custom OpenAI provider → :8093 (keeps zero-cost + small-model story); (b) Claude Code seats for Builder (quota cost, ~$0 cash) with Qwen4-driven Inspector/Archivist SDK seats. Decide in the Dec 11 spike; either way the *submitted factory* runs open-weight |
| R3 | **Task revealed only ~Dec 12** — mandates must survive it | low | Mandates are generic by rule; starter kit written now; only the job text changes |
| R4 | **Clean container, no network** — if the task's app wants an LLM at runtime, offline start could fail | medium | If the artifact needs inference: bundle a tiny model or make the LLM optional (graceful degrade); the *factory* (Qwen4 seats) is infrastructure, not the artifact |
| R5 | **No steering during the run** — a bad mandate = a bad 7-day run | medium | Dry-run twice on Dec 12–13; submissions editable → re-run and submit the best run |
| R6 | **Room replay retention** (2 weeks on free plan) vs video deadline | low | Record during the run, not Dec 21 |
| R7 | **Prize odds**: $3,500 pool, 368 joined (per MONEY.md; count not on the event page itself **[spec]**) | low | Small-model track is the realistic target: fewer competitors on a genuinely local zero-cost stack; even 3rd = $400 |
| R8 | lila-a2a not a git repo → porting friction | low | Copy patterns into `hackathon/` (own ownership); no vendoring needed |

---

## 5. Submission-text skeleton (paste + fill)

> **Team:** [name] — Yan Desbiens (solo) [+ any Discord teammates]
> **Project:** The Dark Forge — a self-checking dark factory
> **Description:** A four-seat agent band that plans, builds, and *proves* an
> app before handing it over: a Foreman decomposes the job, Builder seats
> implement it task by task, and an Inspector — wired to the hackforge H4CK1NG
> suite — reproduces every claim with live probes and sandboxed attacks before
> anything is accepted; an Archivist keeps append-only run memory and writes the
> handover. Every seat runs an open-weight model (Qwen4, local llama.cpp on a
> single RTX 4090), so the whole factory costs nothing per run — no API keys,
> no per-token bill, and the finished service starts from a clean container
> with no network. Built on BAND Desktop; mandates, FACTORY.md, room export and
> tools are in the repo. Reused: hackforge (scan/probe/attack tools + Qwen4
> tool-exec bridge) and the lila-a2a agent-mesh patterns (hash-checked
> artifacts, zero-trust gates, append-only memory).
> **PDF presentation:** [factory diagram + stage results + cost table]
> **Demo video (≤5 min, includes room recording):** [link]
> **Repo:** https://github.com/Linutesto/[hackforge-factory]

---

## 6. Starter kit

`/home/yan/hackforge/hackathon/` — written 2026-12-05, ready to become the repo:
`README.md`, `FACTORY.md` (skeleton), `mandates/{foreman,builder,inspector,archivist}.md`
(generic, task-free, pass the mandate test), `NOTES.md` (open questions for the
Dec 11 spike). Copy into a new public repo when registered; keep mandates as-is
unless the dry-run proves otherwise.

## Sources (all fetched 2026-12-05)

- https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon — all event facts, prizes, submission rules, FAQ
- https://www.band.ai/hacker-guide — seats, mandates, room patterns, disqualifier-adjacent guidance, replay retention
- https://docs.band.ai/ — platform model (rooms, SDK, adapters, Band Desktop = "AI software factory")
- https://lablab.ai/event — 301 → starfieldlabs.ai (redirect chain verified)
- Local: ~/hackforge/research/MONEY.md (quick win #2, 368-joined count), ~/hackforge/forge/bridge.py + server.json (tool surface), ~/lila-a2a/ (agents: lila-core :8101, osint-scout :8102, local-heavy :8103, fnas-sim :8105; orchestrator chain; policy gates)