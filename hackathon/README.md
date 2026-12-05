# hackforge-factory — Dark Factory Hackathon entry

A self-checking dark factory built on BAND: a Foreman plans, Builder seats
implement, an Inspector proves (hackforge probes + sandboxed attacks), and an
Archivist records. Every seat runs an open-weight model locally (Qwen4 on an
RTX 4090 via an OpenAI-compatible endpoint).

Status: starter kit (2026-12-05). Plan of record: ~/hackforge/research/HACKATHON.md.

## Layout

- `FACTORY.md` — the factory description (fill in per run; required in repo)
- `mandates/foreman.md` — planner seat mandate
- `mandates/builder.md` — implementer seat mandate
- `mandates/inspector.md` — verifier seat mandate (hackforge-backed)
- `mandates/archivist.md` — run-memory / handover seat mandate
- `NOTES.md` — open questions to close in the Dec 11–13 spike

Mandates are **generic by rule**: no task detail, no endpoint paths, no field
names. The task goes in the job text pasted into the room.

## Run (once BAND Desktop is wired)

1. Free account at app.band.ai; install BAND Desktop (Linux supported).
2. One room; add the seats, each pointing at its mandate file.
3. Paste the job (from the task reveal) to @Foreman.
4. Watch: every message, tool call, and verdict lands in the room log.
   Record the room — the video needs it.
5. On ACCEPT from @Foreman: export the room, commit repo + room export +
   FACTORY.md + report, record the ≤5-min video, submit.

## Service gate

The finished service must build and start from a clean container with **no
outbound network** — the Inspector runs this check before hand-off.

## Reused

- hackforge forge_* tools (recon / probes / attacks / scan) — github.com/Linutesto/hackforge
- hackforge-bridge (:8901): OpenAI-compatible proxy to Qwen4 with in-process tool execution
- lila-a2a patterns: hash-checked artifacts, zero-trust gates, untrusted quarantine, append-only memory