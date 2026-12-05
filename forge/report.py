"""Reports: per-target markdown + findings.jsonl store + aggregate."""
import json
import os
from datetime import datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS = os.path.join(HERE, "reports")
FINDINGS_JL = os.path.join(REPORTS, "findings.jsonl")

SEV_ICON = {"high": "🔴", "medium": "🟠", "low": "🟡", "info": "⚪"}
VERDICT_ICON = {"REPRODUCED": "✅", "NOT_REPRODUCED": "❌", "INCONCLUSIVE": "❓"}


def _slug(url: str) -> str:
    return (url.replace("https://", "").replace("http://", "")
            .replace("/", "_").replace(":", "_").replace(".", "_")[:60])


def append_findings(target: str, findings: list, attacks: list):
    os.makedirs(REPORTS, exist_ok=True)
    with open(FINDINGS_JL, "a") as fh:
        for f in findings:
            fh.write(json.dumps({"ts": datetime.now().isoformat(timespec="seconds"),
                                 "target": target, "kind": "probe", **f}) + "\n")
        for a in attacks:
            fh.write(json.dumps({"ts": datetime.now().isoformat(timespec="seconds"),
                                 "target": target, "kind": "attack",
                                 "id": a["name"], "probe": "attack",
                                 "severity": {"high": "medium", "medium": "low",
                                              "low": "info", "none": "info"}.get(a.get("value"), "info"),
                                 "title": f"attack:{a['name']} → {a.get('verdict')}",
                                 "evidence": a.get("reason", ""), "fix": ""}) + "\n")


def write_target_report(target: str, rec, findings: list, attacks: list, score: int) -> str:
    os.makedirs(REPORTS, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    path = os.path.join(REPORTS, f"{stamp}-{_slug(rec.final_url or target)}.md")
    L = []
    L.append(f"# forge report — {rec.final_url or target}\n")
    L.append(f"*{datetime.now().strftime('%Y-%m-%d %H:%M')} · forge score **{score}/100** · "
             f"{rec.elapsed_ms} ms · status {rec.status}*\n")
    L.append(f"**Title:** {rec.title or '—'} · **Server:** {rec.server or '—'} · "
             f"**Tech:** {', '.join(rec.tech) or '—'}\n")

    wk = {k: v["status"] for k, v in rec.wellknown.items()}
    interesting = {k: v for k, v in wk.items() if v == 200}
    if interesting:
        L.append(f"\n## Surface\nwell-known 200s: `{interesting}`\n")
    if rec.forms:
        L.append(f"\nForms: {len(rec.forms)} — " +
                 "; ".join(f"`{f['method']} {f['action'][:40] or '(self)'}` "
                           f"({', '.join(i['name'] or i['type'] for i in f['inputs'])[:60]})"
                           for f in rec.forms[:5]) + "\n")

    L.append("\n## Probe findings\n")
    if not findings:
        L.append("_none — clean surface._\n")
    for f in findings:
        L.append(f"- {SEV_ICON[f['severity']]} **[{f['severity'].upper()}] {f['title']}**  \n"
                 f"  {f['probe']}: {f['evidence']}  \n  → {f['fix']}\n")

    if attacks:
        L.append("\n## Attack reproductions (Qwen4 → sandbox)\n")
        for a in attacks:
            v = a.get("verdict", "?")
            L.append(f"- {VERDICT_ICON.get(v, '❓')} **{a['name']}** — {v} "
                     f"(value: {a.get('value', '?')})  \n"
                     f"  hypothesis: {a['hypothesis']}  \n"
                     f"  verdict: {a.get('reason', '')}  \n")
            ev = [l for l in a.get("sandbox", {}).get("stdout", "").splitlines()
                  if l.startswith("EV:")]
            if ev:
                L.append("  ```\n" + "\n".join("  " + e for e in ev[:8]) + "\n  ```\n")

    L.append("\n## Fixes\n")
    fixes = [f["fix"].removeprefix("fix: ") for f in findings if f["fix"]]
    for i, fx in enumerate(dict.fromkeys(fixes), 1):
        L.append(f"{i}. {fx}\n")

    with open(path, "w") as fh:
        fh.write("\n".join(L))
    append_findings(rec.final_url or target, findings, attacks)
    return path


def aggregate(paths: list) -> str:
    """Write reports/LATEST.md index from report paths."""
    os.makedirs(REPORTS, exist_ok=True)
    path = os.path.join(REPORTS, "LATEST.md")
    L = ["# forge patrol — latest\n"]
    for p in paths:
        name = os.path.basename(p)
        with open(p) as fh:
            head = fh.read(1200)
        score = ""
        for line in head.splitlines():
            if "forge score" in line:
                score = line.split("**")[1] if "**" in line else ""
                break
        L.append(f"- [{name}]({name}) — score {score}")
    with open(path, "w") as fh:
        fh.write("\n".join(L) + "\n")
    return path


def load_findings(limit: int = 200) -> list:
    if not os.path.exists(FINDINGS_JL):
        return []
    rows = []
    with open(FINDINGS_JL) as fh:
        for line in fh:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows[-limit:]