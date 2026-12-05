#!/usr/bin/env python3
"""hackforge MCP server — stdio JSON-RPC 2.0.

Exposes the 7 forge tools as MCP tools so Claude Code (and any MCP client)
can drive the H4CK1NG suite natively:

  forge_recon    forge_probes    forge_attacks   forge_scan
  forge_patrol   forge_findings  forge_targets

NAMING CHOICE: tools are prefixed `forge_` (not the bare tool names) so
several MCP servers can coexist in one client without collisions — the same
reason the official MCP registry namespaces servers by owner. Bare names
(`recon`, `probes`, ...) are also accepted in tools/call for convenience.

DEPENDENCIES: the official `mcp` package is NOT installed on this box, so the
protocol is hand-rolled: newline-delimited JSON-RPC 2.0 over stdio
(initialize / notifications/initialized / tools/list / tools/call / ping).
Stdlib + httpx only, matching the rest of the suite.

Dispatch is in-process via the forge package (same pattern as forge/bridge.py).
`forge_attacks` / `forge_scan` / `forge_patrol` run SYNCHRONOUSLY and can take
1-10 minutes (LLM plan + sandbox) — clients should use a generous timeout.

Run:  python3 ~/hackforge/forge/mcp_server.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # ~/hackforge
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from forge import __version__, attack, probes, runner  # noqa: E402
from forge.recon import recon  # noqa: E402
from forge.report import load_findings  # noqa: E402

SERVER_INFO = {"name": "hackforge", "version": __version__}
# Protocol versions we can speak; echo the client's if known, else default.
KNOWN_PROTOCOLS = {"2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"}
DEFAULT_PROTOCOL = "2025-06-18"

_URL = {"type": "string", "description": "Target URL (scheme optional; https:// assumed)"}
_NO_ATTACK = {"type": "boolean", "description": "Skip the LLM attack phase", "default": False}

# mcp name -> (description, inputSchema)
TOOLS = {
    "forge_recon": (
        "Fetch + fingerprint a URL: status, server, tech, title, links, forms, "
        "cookies, well-known surface (llms.txt, agent.json, .env, .git...).",
        {"type": "object", "properties": {"url": _URL}, "required": ["url"]}),
    "forge_probes": (
        "Deterministic probe suite (headers, cookies, forms, well-known) "
        "→ findings with severity + evidence + fix, plus a 0-100 score.",
        {"type": "object", "properties": {"url": _URL}, "required": ["url"]}),
    "forge_attacks": (
        "Qwen4 attack hypotheses from recon+probes, executed in the sandbox "
        "→ REPRODUCED / NOT_REPRODUCED / INCONCLUSIVE verdicts. "
        "Long: up to ~2-5 min (LLM plan + sandbox).",
        {"type": "object",
         "properties": {"url": _URL,
                        "n": {"type": "integer",
                              "description": "Max hypotheses (default 5)", "default": 5}},
         "required": ["url"]}),
    "forge_scan": (
        "Full end-to-end scan of one target: recon → probes → attacks → "
        "markdown report file + findings.jsonl. Long: up to ~5 min.",
        {"type": "object", "properties": {"url": _URL, "no_attack": _NO_ATTACK},
         "required": ["url"]}),
    "forge_patrol": (
        "Autonomous wave over targets/seed.txt with link discovery; "
        "writes reports/last-patrol.json + LATEST.md. Longest: minutes per target.",
        {"type": "object",
         "properties": {"limit": {"type": "integer",
                                  "description": "Max targets (default 8)", "default": 8},
                        "no_attack": _NO_ATTACK}}),
    "forge_findings": (
        "Recent rows from reports/findings.jsonl (probe + attack findings).",
        {"type": "object",
         "properties": {"n": {"type": "integer",
                              "description": "Row limit (default 50)", "default": 50}}}),
    "forge_targets": (
        "The seed target list (targets/seed.txt).",
        {"type": "object", "properties": {}}),
}


def dispatch(name: str, arguments: dict):
    """Run one forge tool in-process; returns a JSON-serialisable result."""
    args = arguments or {}
    if name in ("recon", "probes", "attacks", "scan") and not args.get("url"):
        raise ValueError(f"tool {name!r} needs argument 'url'")
    if name == "recon":
        return recon(args["url"]).summary()
    if name == "probes":
        rec = recon(args["url"])
        f = probes.run_probes(rec)
        return {"score": probes.score(f), "findings": f}
    if name == "attacks":
        rec = recon(args["url"])
        f = probes.run_probes(rec)
        return attack.run_attacks(rec, f, n=int(args.get("n", 5)))
    if name == "scan":
        return runner.scan_target(args["url"],
                                  do_attack=not args.get("no_attack", False)).to_dict()
    if name == "patrol":
        return runner.patrol(limit_targets=int(args.get("limit", 8)),
                             do_attack=not args.get("no_attack", False))
    if name == "findings":
        return load_findings(int(args.get("n", 50)))
    if name == "targets":
        return runner.load_seeds()
    raise KeyError(f"unknown tool {name!r}")


def _resolve(name: str):
    """Map an MCP tool name (or bare forge name) to (mcp_name, forge_name)."""
    if name in TOOLS:
        return name, name[len("forge_"):]
    if ("forge_" + name) in TOOLS:  # bare name accepted too
        return "forge_" + name, name
    return None, None


# ---------------------------------------------------------------- json-rpc

def _send(msg: dict):
    sys.stdout.write(json.dumps(msg, default=str) + "\n")
    sys.stdout.flush()


def _result(msg_id, result):
    _send({"jsonrpc": "2.0", "id": msg_id, "result": result})


def _error(msg_id, code, message):
    _send({"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}})


def handle(msg: dict) -> bool:
    """Handle one JSON-RPC message; True to keep the loop running."""
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        version = params.get("protocolVersion")
        if version not in KNOWN_PROTOCOLS:
            version = DEFAULT_PROTOCOL
        _result(msg_id, {"protocolVersion": version,
                         "capabilities": {"tools": {"listChanged": False}},
                         "serverInfo": SERVER_INFO,
                         "instructions":
                             "hackforge — H4CK1NG suite on local models (Qwen4). "
                             "Scan targets: forge_scan for one end-to-end run, "
                             "forge_patrol for a wave over targets/seed.txt, "
                             "forge_probes/forge_recon for quick checks, "
                             "forge_findings for recent history. "
                             "forge_attacks/forge_scan/forge_patrol are synchronous "
                             "and can take minutes."})
        return True
    if msg_id is None:  # notification (initialized / cancelled / ...) — no reply
        return True

    if method == "ping":
        _result(msg_id, {})
    elif method == "tools/list":
        _result(msg_id, {"tools": [
            {"name": n, "description": d, "inputSchema": s}
            for n, (d, s) in TOOLS.items()]})
    elif method == "tools/call":
        name = params.get("name", "")
        mcp_name, forge_name = _resolve(name)
        if mcp_name is None:
            _error(msg_id, -32602, f"unknown tool {name!r}; "
                                   f"try one of {sorted(TOOLS)}")
        else:
            try:
                result = dispatch(forge_name, params.get("arguments") or {})
                _result(msg_id, {"content": [
                    {"type": "text",
                     "text": json.dumps(result, default=str, indent=1)}],
                    "isError": False})
            except Exception as e:  # noqa: BLE001 — tool errors are content, not protocol errors
                _result(msg_id, {"content": [
                    {"type": "text", "text": f"error: {str(e)[:500]}"}],
                    "isError": True})
    else:
        _error(msg_id, -32601, f"method not found: {method!r}")
    return True


def main():
    sys.stderr.write(f"[hackforge-mcp] {SERVER_INFO['name']} v{SERVER_INFO['version']} "
                     f"— stdio MCP server, {len(TOOLS)} tools\n")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as e:
            _error(None, -32700, f"parse error: {e}")
            continue
        if not handle(msg):
            break


if __name__ == "__main__":
    main()