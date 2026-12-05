"""Attack planner — Qwen4 proposes hypotheses, sandbox reproduces them."""
import json

from . import llm
from .sandbox import run_snippet

PLANNER_SYSTEM = """\
You are Forge, an offensive-security agent running on a local LLM.
You get recon data and deterministic probe findings for one web target.
Propose attack HYPOTHESES the probes could not settle — things worth reproducing.

Reply with ONLY a JSON array (no prose), 3 to 6 items:
[{"name": short-slug,
  "hypothesis": "one sentence: what you expect to find",
  "technique": "how you test it",
  "code": "python snippet",
  "confidence": 0.0-1.0}]

Snippet rules:
- Available prelude: TARGET, FINAL_URL, RECON (dict), httpx, json, re, os, sys, ev()
- If the target is gemini:// (RECON content_type text/gemini): httpx can't speak
  gemini — use `socket` + `ssl` (port 1965, send URL + CRLF, read until EOF,
  parse the 2-digit status yourself).
- ev(line) prints evidence prefixed "EV:". Use ev() for anything conclusive.
- Snippet must not crash on unexpected shapes; wrap risky bits in try/except.
- No external files, no input(), network only to TARGET's origin (plus one control host if needed).
- Prefer: auth surface probing (401/403/200 on interesting paths), API enumeration
  (/api/*, /v1/*), method probing (OPTIONS/PUT/DELETE), header quirks, JSON parsing of
  endpoints, AI-surface checks (agent.json/llms.txt content quality), form fuzzing with
  harmless payloads, path traversal guesses, verbose error triggering (bad type/404 body).
"""

VERDICT_SYSTEM = """\
You are Forge's verdict judge. Given an attack hypothesis, the snippet that ran it,
and its output, reply with ONLY JSON:
{"verdict": "REPRODUCED"|"NOT_REPRODUCED"|"INCONCLUSIVE", "reason": "one line",
 "value": "high"|"medium"|"low"|"none"}
REPRODUCED = output confirms the hypothesis. value = how interesting the finding is
for a small self-hosted site (info leaks and API quirks count!).
"""


def _recon_brief(rec) -> str:
    s = json.dumps(rec.summary(), indent=1)
    return s[:3500]


def plan_attacks(rec, findings: list, n: int = 5) -> list:
    user = (
        f"TARGET: {rec.final_url or rec.url}\n\n"
        f"RECON:\n{_recon_brief(rec)}\n\n"
        f"PROBE FINDINGS ALREADY KNOWN:\n"
        + "\n".join(f"- [{f['severity']}] {f['title']} ({f['evidence'][:100]})"
                    for f in findings[:20])
        + "\n\nPropose up to %d NEW attack hypotheses to reproduce." % n
    )
    data = llm.ask_json(PLANNER_SYSTEM, user, max_tokens=3000, temperature=0.5)
    if isinstance(data, dict):
        data = data.get("attacks", [data])
    attacks = []
    for a in data[:n]:
        if isinstance(a, dict) and a.get("code") and a.get("name"):
            attacks.append({"name": str(a["name"])[:60],
                            "hypothesis": str(a.get("hypothesis", ""))[:300],
                            "technique": str(a.get("technique", ""))[:300],
                            "code": a["code"],
                            "confidence": float(a.get("confidence", 0.5))})
    return attacks


def execute_attack(att: dict, rec, recon_json: str) -> dict:
    res = run_snippet(att["code"], rec.url, rec.final_url or rec.url, recon_json)
    att = dict(att)
    att["sandbox"] = {"ok": res["ok"], "exit": res["exit"], "timed_out": res["timed_out"],
                      "stdout": res["stdout"], "stderr": res["stderr"]}
    # verdict
    try:
        v = llm.ask_json(VERDICT_SYSTEM, (
            f"HYPOTHESIS: {att['hypothesis']}\nTECHNIQUE: {att['technique']}\n\n"
            f"CODE:\n{att['code'][:1500]}\n\n"
            f"OUTPUT (exit={res['exit']}, timed_out={res['timed_out']}, ok={res['ok']}) "
            f"stdout={res['stdout'][:1500]!r} stderr={res['stderr'][:400]!r}\n"
            f"EVIDENCE LINES:\n" + "\n".join(
                l for l in res["stdout"].splitlines() if l.startswith("EV:"))[:800]
        ), max_tokens=200, temperature=0.1, timeout=120)
        att["verdict"] = v.get("verdict", "INCONCLUSIVE")
        att["reason"] = str(v.get("reason", ""))[:200]
        att["value"] = v.get("value", "low")
    except Exception as e:  # noqa: BLE001
        att["verdict"] = "INCONCLUSIVE"
        att["reason"] = f"verdict failed: {e}"[:200]
        att["value"] = "low"
    return att


def run_attacks(rec, findings: list, n: int = 5) -> list:
    recon_json = json.dumps(rec.summary())
    attacks = plan_attacks(rec, findings, n=n)
    results = []
    for att in attacks:
        results.append(execute_attack(att, rec, recon_json))
    return results