# FACTORY.md

> Skeleton — fill every `[bracket]` during the Dec 12–13 dry run, then update
> per submitted run. This file ships in the repo (submission requirement #3).

## What this factory is

A dark factory: a team of coding agents in one BAND room that takes a job,
plans it, builds it, checks its own results against posted evidence, and hands
over a finished app. Humans paste the job and accept the hand-over; nothing
else.

## Seats

| Seat | Mandate | Runtime / model |
|---|---|---|
| Foreman | `mandates/foreman.md` | [Claude Code seat or SDK agent] / [Qwen4 local :8093 — or chosen model] |
| Builder | `mandates/builder.md` | [Claude Code / Codex seat] / [model] |
| Inspector | `mandates/inspector.md` | SDK seat wrapping hackforge-bridge / Qwen4 local |
| Archivist | `mandates/archivist.md` | SDK seat (append-only memory) / Qwen4 local |

## The loop

1. Job is pasted into the room; @Foreman decomposes it into stages and tasks
   with acceptance criteria.
2. @Builder takes one task, implements it in the room workspace, runs the
   stage's tests, posts result **plus evidence** to the room.
3. @Inspector checks: runs its probe/scan/attack tools against the artifact,
   compares every claim to findings posted in the room, and replies ACCEPT or
   BLOCKED naming the missing evidence.
4. BLOCKED → task returns to @Builder with the named gap. ACCEPT → next task.
5. A stage passes when its tests pass. @Foreman tracks stage state and decides
   the factory is done only when every stage passes and the clean-container
   start check succeeds.
6. @Archivist writes the handover report and the room is exported.

## Checks (what "done" means)

- Task stage tests (the task's own, shared by all teams).
- Inspector verdicts backed by findings posted in the room — a claim with no
  posted evidence is BLOCKED.
- Service builds and starts from a clean container with no outbound network.

## Trust machinery (reused from lila-a2a)

- Artifacts are hash-stamped; the Inspector verifies what it was handed.
- Anything a seat posts is treated as untrusted input to the next seat.
- Every run appends to an audit log; the Archivist keeps it append-only.

## Run log

| Run | Date | Stages passed | Notes |
|---|---|---|---|
| [dry-run 1] | [date] | [n/m] | [what broke] |
| [submitted] | [date] | [n/m] | [final state] |

## Cost

All seats run [open-weight models locally / API — fill in]. Local inference:
[Qwen4 on RTX 4090, ~$0 per run]. [State the number a judge can verify.]