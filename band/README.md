# band/ — Dark Factory Hackathon entry skeleton

The submission skeleton for the **Dark Factory Hackathon** (Dec 14–21 2026,
$3,500 pool, $2,000 small-model track). Plan of record:
`~/hackforge/research/HACKATHON.md`; the earlier text-only starter kit lives in
`~/hackforge/hackathon/` — this `band/` dir is the deliverable skeleton that
becomes the public repo `Linutesto/hackforge-factory`.

## Layout

- `FACTORY.md` — the factory's operating doc (required in the repo)
- `mandates/{foreman,builder,inspector,archivist}.md` — 4 seat mandates,
  **generic by rule** (mandate test: another team could use them as-is —
  no endpoint paths, no task detail; the task goes in the job text pasted
  into the BAND room)
- `Containerfile` + `entrypoint.py` + `fixture/` — the clean-container check:
  the forge service that builds and starts with **no outbound network**
- `SUBMISSION.md` — drafted submission-form fields + Yan to-dos

## Container: build & verify

The build context is the **repo root** (the Containerfile needs `forge/` and
`bridge.py` from above `band/`):

```sh
cd ~/hackforge
podman build -t hackforge-forge -f band/Containerfile .

# the start gate — must print PASS with no network:
podman run --rm --network=none hackforge-forge check

# as a service (bridge :8901 + bundled fixture site :8080):
podman run -d --name hackforge-forge --network=none -p 8901:8901 hackforge-forge
```

What the check does: starts the forge bridge + a bundled fixture site inside
the container, verifies `/health`, then runs the deterministic probe suite
(`POST /call {"name":"probes"}`) against the fixture — end to end, zero
outbound network, zero LLM. With `-e FORGE_LLM=...` pointed at a live Qwen4
the `attacks`/chat tools light up too; without it the bridge degrades
gracefully (probes/recon/findings need no LLM).

## Run (once BAND Desktop is wired)

1. BAND Desktop installed + free account at app.band.ai (see SUBMISSION.md
   to-dos — not yet installed on this machine as of 2026-12-05).
2. One room; add 4 seats, each pointing at its mandate file. Seats may share
   the Qwen4 runtime (:8093, OpenAI-compatible) — the small-model story.
3. Paste the job (from the ~Dec 12 task reveal) to @Foreman. Record the room.
4. No human steering during the submitted run: Foreman → Builder → Inspector
   → Archivist, all via room @mentions. See FACTORY.md for the flow.
5. On hand-over: export the room, commit repo + mandates + FACTORY.md + room
   export, cut the ≤5-min video (room recording mandatory), submit.