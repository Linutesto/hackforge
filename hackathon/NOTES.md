# NOTES — open questions to close in the Dec 11–13 spike

1. **BAND Desktop on Fedora** — install + readiness checks pass? Any Linux
   quirks? (Docs say macOS/Windows/Linux supported; untested on this box.)
2. **Seat model wiring** — can a seat run Qwen4 (:8093, OpenAI-compatible)?
   - Path A: OpenCode/ACP seat with custom OpenAI provider → keeps zero-cost +
     small-model-track story. Verify provider config.
   - Path B: Claude Code/Codex seats for Builder (quota cost) + SDK seats on
     Qwen4 for Inspector/Archivist. Decide after testing A.
3. **SDK seat skeleton** — write the Inspector seat as a small Python agent on
   the BAND SDK exposing the hackforge-bridge :8901 tools; confirm tool-call
   events land in the room log (events on by default — do not mute).
4. **Mandate test** — read all four mandates cold: does any line name task
   detail, a path, or a field name? (They should not; re-check after task
   reveal — the temptation is to bake the task in.)
5. **Room export format** — what does the BAND Desktop room export actually
   contain; does it satisfy "a judge can clone the repo without a BAND
   account"? Test by reading the export fresh.
6. **Clean-container gate** — decide now what the factory's *artifact* needs
   at runtime when the task is revealed (~Dec 12): if it wants an LLM, bundle
   or degrade gracefully (no network in the test container).
7. **Video** — screen-record the room during the submitted run (replays live
   2 weeks on free plan); ≤5 min total, room recording mandatory.
8. **Repo** — create `Linutesto/hackforge-factory` (public) or fold into
   hackforge; copy this `hackathon/` dir in. Remember: no secrets committed,
   env vars only (FORGE_LLM, FORGE_MODEL already follow that pattern).
9. **Registration** — do it now (1 min): starfieldlabs.ai event page,
   Google/GitHub sign-in. Registration + submissions close Dec 21 17:00 UTC.