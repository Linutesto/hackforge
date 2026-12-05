"""Runner: scan one target, or patrol a seed list with discovery."""
import json
import os
from dataclasses import dataclass, field
from datetime import datetime

from . import attack, probes, recon as recon_mod
from .report import aggregate, write_target_report

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = os.path.join(HERE, "targets", "seed.txt")


@dataclass
class ScanResult:
    target: str
    report: str = ""
    score: int = 0
    findings: list = field(default_factory=list)
    attacks: list = field(default_factory=list)
    discovered: list = field(default_factory=list)
    error: str = ""

    def to_dict(self):
        return {"target": self.target, "report": self.report, "score": self.score,
                "n_findings": len(self.findings),
                "findings": [{"severity": f["severity"], "title": f["title"],
                              "evidence": f["evidence"][:160]} for f in self.findings],
                "n_attacks": len(self.attacks),
                "attacks": [{"name": a["name"], "verdict": a.get("verdict"),
                             "value": a.get("value"), "reason": a.get("reason", "")}
                            for a in self.attacks],
                "discovered": self.discovered, "error": self.error}


def scan_target(url: str, do_attack: bool = True, n_attacks: int = 5) -> ScanResult:
    res = ScanResult(target=url)
    try:
        rec = recon_mod.recon(url)
        findings = probes.run_probes(rec)
        res.score = probes.score(findings)
        res.findings = findings
        if do_attack:
            try:
                res.attacks = attack.run_attacks(rec, findings, n=n_attacks)
            except Exception as e:  # noqa: BLE001 — LLM/sandbox failure shouldn't kill scan
                res.error = f"attack phase: {e}"[:200]
        res.report = write_target_report(url, rec, findings, res.attacks, res.score)
        # discovery: external hosts + internal paths worth queueing
        disc = list(rec.links_external)
        res.discovered = disc[:12]
    except Exception as e:  # noqa: BLE001
        res.error = str(e)[:300]
    return res


def load_seeds(path: str = SEEDS) -> list:
    out = []
    if os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#"):
                    out.append(line)
    return out


def patrol(limit_targets: int = 10, do_attack: bool = True, seed_file: str = SEEDS,
           on_progress=None) -> dict:
    """Scan seeds, then discover: queue external hosts found during scans
    (up to limit_targets total). Returns summary dict."""
    queue = load_seeds(seed_file)
    seen = set()
    results = []
    reports = []
    scanned = 0
    while queue and scanned < limit_targets:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        scanned += 1
        res = scan_target(url, do_attack=do_attack)
        results.append(res)
        if res.report:
            reports.append(res.report)
        if on_progress:
            on_progress(res)
    agg = aggregate(reports) if reports else ""
    summary = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "scanned": scanned,
        "aggregate": agg,
        "results": [r.to_dict() for r in results],
        "total_findings": sum(len(r.findings) for r in results),
        "reproduced": sum(1 for r in results for a in r.attacks
                          if a.get("verdict") == "REPRODUCED"),
        "avg_score": round(sum(r.score for r in results) / max(1, len(results)), 1),
    }
    os.makedirs(os.path.join(HERE, "reports"), exist_ok=True)
    with open(os.path.join(HERE, "reports", "last-patrol.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    return summary