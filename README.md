# ⚒ hackforge — H4CK1NG suite on local models

Autonomous web scanner that **scans → discovers → reproduces attacks in a sandbox →
reports with fixes**. The brain is Qwen4 (35B-A3B) on the local llama.cpp unit (:8093);
deterministic probes do the heavy lifting so the LLM only spends tokens on hypotheses
and verdicts. Built for claude/codex/local agents to drive via CLI (all JSON out).

```
forge.py            CLI entry (also: forge tool <name> for agents)
forge/llm.py        Qwen4 client (:8093, OpenAI-compatible, think off)
forge/recon.py      fetch + fingerprint + well-known surface (llms.txt, agent.json, .env, .git…)
forge/probes.py     12 deterministic probe families → findings w/ severity+fix
forge/attack.py     LLM attack planner → hypotheses as python snippets
forge/sandbox.py    isolated subprocess execution, EV: evidence lines
forge/report.py     markdown reports + findings.jsonl + LATEST.md aggregate
forge/runner.py     scan_target / patrol (seed list + link discovery)
forge/server.py     dashboard + JSON API on :8900
targets/seed.txt    seed list (edit me)
reports/            generated reports, findings.jsonl, last-patrol.json
research/           WEB_MAP.md from the web scourage
```

## Usage

```bash
python3 ~/hackforge/forge.py scan https://yandesbiens.com     # one target
python3 ~/hackforge/forge.py patrol --limit 8                  # autonomous wave
python3 ~/hackforge/forge.py serve --port 8900                 # dashboard+API
python3 ~/hackforge/forge.py tool list                         # agent tools
python3 ~/hackforge/forge.py tool scan --json '{"url":"https://x.tld","no_attack":true}'
```

Env: `FORGE_LLM` (default http://127.0.0.1:8093/v1/chat/completions),
`FORGE_MODEL` (default qwen4).

## Score

100 − (high×15 + medium×7 + low×3 + info×1), floored at 0. Findings carry
`severity / evidence / fix`; attacks carry `REPRODUCED / NOT_REPRODUCED / INCONCLUSIVE`
verdicts judged by the local model from sandbox evidence.