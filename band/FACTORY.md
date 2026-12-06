# FACTORY.md — The Dark Forge

> The factory's operating doc. Ships in the public repo (submission
> requirement #3). Fill the `[Run log]` table during the Dec 12–13 dry runs
> and the submitted run.

## What this factory is

A dark factory: four coding-agent seats in one BAND Desktop room that take a
job, plan it, build it, **prove its own results**, and hand over a finished
app. Humans do exactly two things — paste the job at kick-off and accept the
hand-over. Everything between is room @mentions: no orchestration code, no
steering.

The pitch: most bands *build* the app. This one **forges and proves** it —
every acceptance claim is reproduced by a check agent that runs code before
anything is accepted.

## Seats (4 — exceeds the ≥3 requirement)

| Seat | Mandate | Runtime / model | What it does |
|---|---|---|---|
| **Foreman** | `mandates/foreman.md` | Claude Code seat *or* BAND SDK agent / Qwen4 local :8093 | Reads the pasted job, decomposes into stages + tasks with acceptance criteria, @mentions Builder task by task, tracks stage state, decides when the factory is done |
| **Builder** | `mandates/builder.md` | Claude Code / Codex seat (or SDK) / Qwen4 — open-weight preferred | Implements each task in the room workspace, runs the task's tests, posts result **plus evidence** to the room |
| **Inspector** | `mandates/inspector.md` | Custom BAND SDK seat wrapping `hackforge-bridge` :8901 / Qwen4 via the bridge (in-process tool exec, up to 6 rounds) | The verifier: runs `recon`/`probes`/`attacks` against the running app, checks every Builder claim against findings posted in the room, verdict ACCEPT / **BLOCKED** naming the missing evidence, runs the clean-container no-network gate before hand-off |
| **Archivist** | `mandates/archivist.md` | SDK seat (lila-core pattern) / Qwen4 | Append-only run memory (tried / passed / broke), hash-stamped artifact receipts, writes FACTORY.md updates + the hand-over report, exports the room |

All seats run **open-weight models locally** — Qwen4 OpenUncensored IQ4_XS on
a single RTX 4090 (llama.cpp `qwen38` unit, OpenAI-compatible :8093 behind
kvgate, ~216 tok/s, 4 slots). $0 marginal cost per run: the small-model story
is the stack, not a claim.

## The submitted run, start to finish (no human steering)

1. **Job in.** At kick-off the task's job text is pasted into the room;
   @Foreman is mentioned. (This is human input #1 — the only one.)
2. **Plan.** Foreman posts the full decomposition — stages, tasks, acceptance
   criteria, order — then assigns one task at a time by @mention, criteria in
   the room, never privately.
3. **Build.** @Builder takes the task, implements it in the room workspace,
   runs the stage's tests, posts result **with evidence** (commands + output).
   A claim without posted evidence will be blocked.
4. **Prove.** @Inspector checks: re-reads the room, collects posted evidence,
   then runs its own tools against the live artifact — hackforge
   `probes`/`scan`, sandboxed `attacks` with REPRODUCED / NOT_REPRODUCED /
   INCONCLUSIVE verdicts. Standing rule: *a claim not supported by a finding
   posted in this room → BLOCKED, naming the missing evidence.*
5. **Loop.** BLOCKED → task returns to @Builder with the named gap; Builder
   fixes exactly the gap and re-proves. ACCEPT → next task.
6. **Stage passes** when its tests pass. Foreman broadcasts stage state so
   every seat checks state before acting.
7. **Gate.** Before hand-over the Inspector runs the final check: the service
   builds and starts from a clean container with **no outbound network**
   (`band/Containerfile` + `entrypoint.py check` is the reference
   implementation of this gate). A service that does not start scores zero —
   the factory checks that itself, first, loudly.
8. **Hand-over.** Foreman declares done only when every stage passed and the
   gate ran; posts the hand-over summary. @Archivist writes the run report,
   verifies it against the append-only log, and the room is exported.
9. **Human accepts** (input #2, the single gate) — per the hacker-guide
   pattern; the run itself needed no steering.

## Checks — what "done" means (three layers, all pre-built machinery)

1. **Task stage tests** — the task's own tests, shared by every team.
2. **hackforge probes/attacks** — the Inspector reproduces claims in a
   sandbox and posts findings with severity + evidence + fix (the existing
   `forge/bridge.py` TOOL_DEFS surface, live on :8901).
3. **Container gate** — clean container, no outbound network, service must
   start (the disqualifier check, run by the factory itself before submission).

## Trust machinery (ported from lila-a2a)

- Artifacts are hash-stamped (`canonical_sha256` receipts); the Inspector
  verifies what it was handed.
- Anything a seat posts is untrusted input to the next seat
  (`<untrusted_artifact>` quarantine); the Archivist records it as data, not
  instructions.
- Zero-trust policy gate + append-only audit log: every run appends; the
  Archivist keeps it append-only (correct, never rewrite).
- Chain shape: acquire → build → verify → report (orchestrator pattern,
  ported — `~/lila-a2a` is not a git repo, so patterns are copied, not
  vendored).

## Reused (the rules ask you to say what you reused)

- **hackforge** forge_* tools (recon / probes / attacks / scan / patrol /
  findings) → the Inspector seat. github.com/Linutesto/hackforge.
- **hackforge-bridge** :8901 — OpenAI-compatible proxy to Qwen4 with
  in-process tool execution → the Inspector's brain + hands.
- **lila-a2a** patterns → ported: hash-checked artifacts, zero-trust policy
  gate, untrusted quarantine, append-only memory (lila-core), orchestrator
  chain shape.
- **Qwen4 OpenUncensored IQ4_XS** on the 4090 (`qwen38` unit, :8093) →
  every seat's model.

## Run log

| Run | Date | Stages passed | Notes |
|---|---|---|---|
| dry-run 1 | [Dec 12] | [n/m] | [what broke] |
| dry-run 2 | [Dec 13] | [n/m] | [fixes verified] |
| submitted | [Dec 14–20] | [n/m] | [final state + room export ref] |

## Cost

Every seat runs Qwen4 locally on one RTX 4090 (llama.cpp, OpenAI-compatible
:8093). No API keys, no per-token bill — the whole factory costs ~$0 per run.
Judge-verifiable number: [fill in — e.g. tokens generated / wall-clock during
the submitted run, read from the llama-server log].