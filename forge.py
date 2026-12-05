#!/usr/bin/env python3
"""forge — hackforge CLI. The H4CK1NG suite on local models.

  forge scan URL [--no-attack] [--json]     scan one target end-to-end
  forge patrol [--limit N] [--no-attack]    autonomous scan+discover wave
  forge serve [--port 8900]                dashboard + JSON API
  forge report [TARGET]                    latest report path / findings
  forge tool <name> [--json ARGS]          agent tooling (claude/codex/local)

Tool names: recon, probes, attacks, scan, patrol, findings, targets.
Every tool prints JSON so any agent can shell out to it.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from forge import runner  # noqa: E402


def _tool_recon(args):
    from forge.recon import recon
    rec = recon(args.url)
    print(json.dumps(rec.summary(), indent=1))


def _tool_probes(args):
    from forge import probes
    from forge.recon import recon
    rec = recon(args.url)
    f = probes.run_probes(rec)
    print(json.dumps({"score": probes.score(f), "findings": f}, indent=1))


def _tool_attacks(args):
    from forge import attack, probes
    from forge.recon import recon
    rec = recon(args.url)
    f = probes.run_probes(rec)
    att = attack.run_attacks(rec, f, n=args.n)
    print(json.dumps(att, indent=1))


def _tool_scan(args):
    res = runner.scan_target(args.url, do_attack=not args.no_attack)
    print(json.dumps(res.to_dict(), indent=1))


def _tool_patrol(args):
    def prog(r):
        print(f"[forge] {r.target} → score {r.score}, "
              f"{len(r.findings)} findings, "
              f"{sum(1 for a in r.attacks if a.get('verdict') == 'REPRODUCED')} reproduced",
              file=sys.stderr)
    s = runner.patrol(limit_targets=args.limit, do_attack=not args.no_attack,
                      seed_file=getattr(args, "seeds", runner.SEEDS))
    print(json.dumps(s, indent=1))


def _tool_findings(args):
    from forge.report import load_findings
    print(json.dumps(load_findings(args.n), indent=1))


def _tool_targets(args):
    print(json.dumps(runner.load_seeds(), indent=1))


TOOLS = {
    "recon": (_tool_recon, "fetch+fingerprint a URL", {"url": "https://..."}),
    "probes": (_tool_probes, "deterministic probe suite", {"url": "https://..."}),
    "attacks": (_tool_attacks, "LLM attack plan + sandbox", {"url": "https://...", "n": 5}),
    "scan": (_tool_scan, "full scan → report file", {"url": "https://...", "no_attack": False}),
    "patrol": (_tool_patrol, "autonomous wave over seed.txt", {"limit": 8}),
    "findings": (_tool_findings, "recent findings.jsonl", {"n": 50}),
    "targets": (_tool_targets, "seed target list", {}),
}


def _cmd_tool(args):
    if not args.name or args.name == "list":
        for name, (_, desc, schema) in TOOLS.items():
            print(f"{name:10} {desc}  args={json.dumps(schema)}")
        return
    if args.name not in TOOLS:
        sys.exit(f"unknown tool {args.name!r}; try: forge tool list")
    fn, _, _ = TOOLS[args.name]
    a = argparse.Namespace(**json.loads(args.json_args or "{}"))
    # fill defaults from schema
    for k, v in TOOLS[args.name][2].items():
        if not hasattr(a, k):
            setattr(a, k, v)
    if args.name in ("recon", "probes", "attacks", "scan") and not getattr(a, "url", None):
        sys.exit("need --json '{\"url\": \"https://...\"}'")
    if args.name == "attacks" and not hasattr(a, "n"):
        a.n = 5
    if args.name == "findings" and not hasattr(a, "n"):
        a.n = 50
    if args.name == "patrol" and not hasattr(a, "limit"):
        a.limit = 8
    if args.name == "scan" and not hasattr(a, "no_attack"):
        a.no_attack = False
    fn(a)


def _cmd_scan(args):
    res = runner.scan_target(args.url, do_attack=not args.no_attack)
    if args.json:
        print(json.dumps(res.to_dict(), indent=1))
    else:
        print(f"score {res.score}/100 · {len(res.findings)} findings · "
              f"{sum(1 for a in res.attacks if a.get('verdict') == 'REPRODUCED')}/"
              f"{len(res.attacks)} attacks reproduced")
        for f in res.findings[:12]:
            print(f"  [{f['severity']:6}] {f['title']}")
        for a in res.attacks:
            icon = {"REPRODUCED": "✅", "NOT_REPRODUCED": "❌"}.get(a.get("verdict"), "❓")
            print(f"  {icon} {a['name']}: {a.get('reason', '')[:90]}")
        if res.report:
            print(f"report → {res.report}")
        if res.error:
            print(f"warning: {res.error}")


def _cmd_patrol(args):
    def prog(r):
        print(f"[forge] {r.target} → score {r.score} · {len(r.findings)} findings · "
              f"{sum(1 for a in r.attacks if a.get('verdict') == 'REPRODUCED')} reproduced",
              file=sys.stderr)
        if r.report:
            print(f"        → {r.report}", file=sys.stderr)
    s = runner.patrol(limit_targets=args.limit, do_attack=not args.no_attack,
                      seed_file=args.seeds, on_progress=prog)
    print(f"\npatrol done: {s['scanned']} targets, {s['total_findings']} findings, "
          f"{s['reproduced']} reproduced, avg score {s['avg_score']}")
    if s["aggregate"]:
        print(f"aggregate → {s['aggregate']}")


def _cmd_report(args):
    from forge.report import FINDINGS_JL, REPORTS
    if args.target:
        cands = sorted(p for p in os.listdir(REPORTS) if args.target in p and p.endswith(".md"))
        for c in cands[-3:]:
            print(os.path.join(REPORTS, c))
    else:
        latest = os.path.join(REPORTS, "LATEST.md")
        print(latest if os.path.exists(latest) else FINDINGS_JL)


def _cmd_serve(args):
    from forge.server import serve
    serve(port=args.port)


def main():
    p = argparse.ArgumentParser(prog="forge", description="hackforge — H4CK1NG suite on local models")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scan", help="scan one target end-to-end")
    s.add_argument("url")
    s.add_argument("--no-attack", action="store_true")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=_cmd_scan)

    s = sub.add_parser("patrol", help="autonomous scan+discover wave")
    s.add_argument("--limit", type=int, default=8)
    s.add_argument("--seeds", default=runner.SEEDS,
                   help="seed file, one URL per line (default: targets/seed.txt)")
    s.add_argument("--no-attack", action="store_true")
    s.set_defaults(fn=_cmd_patrol)

    s = sub.add_parser("serve", help="dashboard + JSON API")
    s.add_argument("--port", type=int, default=8900)
    s.set_defaults(fn=_cmd_serve)

    s = sub.add_parser("report", help="show latest report path(s)")
    s.add_argument("target", nargs="?")
    s.set_defaults(fn=_cmd_report)

    s = sub.add_parser("tool", help="agent tooling (JSON out)")
    s.add_argument("name", nargs="?", default="list")
    s.add_argument("--json", dest="json_args", default=None)
    s.set_defaults(fn=_cmd_tool)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()