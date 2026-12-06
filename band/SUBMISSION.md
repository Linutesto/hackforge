# SUBMISSION.md — submission-form draft (fill brackets, paste into the form)

Form fields (verified on the event page): team name, project name, project
description, PDF presentation, demo video (YouTube link or upload), public
GitHub repo. Submissions editable until **Dec 21 17:00 UTC**.

---

**Team name:** `[Dark Forge — or pick]` — Yan Desbiens (solo)
*(team finder / Discord if a teammate joins; 1–6 allowed)*

**Project name:** **The Dark Forge — a self-checking dark factory**

**Project description:**

> A four-seat agent band that plans, builds, and *proves* an app before
> handing it over: a Foreman decomposes the job, Builder seats implement it
> task by task, and an Inspector — wired to the hackforge H4CK1NG suite —
> reproduces every claim with live probes and sandboxed attacks before
> anything is accepted; an Archivist keeps append-only run memory and writes
> the hand-over. Every seat runs an open-weight model (Qwen4, local llama.cpp
> on a single RTX 4090), so the whole factory costs nothing per run — no API
> keys, no per-token bill, and the finished service starts from a clean
> container with no network. Built on BAND Desktop; mandates, FACTORY.md,
> room export and tools are in the repo. Reused: hackforge (scan/probe/attack
> tools + Qwen4 tool-exec bridge) and the lila-a2a agent-mesh patterns
> (hash-checked artifacts, zero-trust gates, append-only memory).

**PDF presentation** (outline — build from the run's actual numbers):

1. Title: The Dark Forge — a self-checking dark factory (hackathon, Dec 2026)
2. The problem: agent bands *claim* done; nobody reproduces the claim
3. Factory diagram: job → Foreman → Builder → Inspector (hackforge
   probes/attacks) → Archivist; BLOCKED loop back to Builder
4. The three check layers: stage tests / sandbox-reproduced attacks /
   clean-container-no-network gate
5. Stage results table from the submitted run (fill from FACTORY.md run log)
6. Cost table: Qwen4 on one RTX 4090 — $0 API, [tok/s + tokens/run measured]
7. Trust machinery: hash-stamped artifacts, untrusted quarantine, append-only
   log — visible in the room replay
8. What we reused: hackforge + lila-a2a patterns + BAND SDK
9. Demo stills + video link

**Demo video (≤5 min):** `[YouTube link — record during the run]`
Mandatory: **recording of the BAND Desktop room** (no room recording =
disqualification). Free-plan replays last 2 weeks — record Dec 14–20, cut
Dec 21. Skeleton: 0:00 hook (claim → BLOCKED → re-prove), 0:30 room
recording of a real task cycle, 2:30 Inspector running probes/attacks live,
3:30 clean-container gate output, 4:15 cost story + hand-over.

**Repo:** `https://github.com/Linutesto/hackforge-factory` `[create + push]`
— cloneable without a BAND account: mandates + FACTORY.md + room export +
Containerfile. No committed secrets, env vars only.

---

## Yan to-dos (as of 2026-12-05)

- [ ] **Register** on the event page (starfieldlabs.ai, Google/GitHub
      sign-in, ~1 min) — before Dec 14.
- [ ] **Install BAND Desktop** — *not installed on this machine yet*
      (checked: no flatpak, no .desktop, no /opt/snap/AppImage hit). Get the
      Linux build from app.band.ai / band.ai and run its readiness checks;
      this box must host the actual Dec 14 room (Fedora 43 — R1 spike).
- [ ] **Free BAND account** at app.band.ai (no card).
- [ ] **Dec 11 spike — the one real unknown (R2):** wire a seat to Qwen4
      :8093. Path A: OpenCode/ACP seat with a custom OpenAI provider (keeps
      the zero-cost small-model story). Path B: Claude Code/Codex Builder
      seats + SDK seats on Qwen4. Decide and freeze before Dec 12.
- [ ] **Create the public repo** `Linutesto/hackforge-factory`; copy this
      `band/` dir in (mandates + FACTORY.md + Containerfile), add NOTES.
- [ ] **Dec 12 (task reveal):** map task stages onto the band; dry-run the
      full chain with room recording ON; re-check mandates stay generic.
- [ ] **Dec 13:** second dry-run; verify `podman run --rm --network=none
      hackforge-forge check` passes for the *task's* artifact (the gate
      currently proves the pattern on the bundled fixture); record video
      skeleton.
- [ ] **Dec 14 17:00 UTC:** join stream, paste the job, start the submitted
      run, record the room.

## Status of this skeleton

- Mandates: written, generic (mandate test passed on cold read 2026-12-05).
- FACTORY.md: operating doc filled per research/HACKATHON.md §2; run-log
  table + cost number await the dry runs.
- Container gate: `Containerfile` + `entrypoint.py` — build/run verification
  recorded in the commit message / band/README.md.