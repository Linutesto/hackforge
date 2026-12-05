#!/usr/bin/env python3
"""hackforge agent bridge — OpenAPI shim on :8901.

Makes the H4CK1NG suite drivable as tools by claude/codex/local agents and
Open WebUI, following the agent0-tools bridge pattern (:8899):

  GET  /openapi.json          full spec (paths + x-forge-tools parameters)
  GET  /tools                 simple tool list
  GET  /health                liveness
  POST /call                  {"name": "probes", "arguments": {"url": "..."}}
  POST /v1/chat/completions   OpenAI-compatible proxy to Qwen4 (:8093) with
                              in-process tool execution (legacy function_calling
                              style is fine; tool_calls too). Degrades to a
                              synthetic assistant message if Qwen4 is down.

Long jobs (scan / patrol / attacks) run SYNCHRONOUSLY inside /call — the spec
carries timeout notes. Stdlib + httpx only.
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # ~/hackforge
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import httpx  # noqa: E402
from forge import attack, probes, runner  # noqa: E402
from forge.recon import recon  # noqa: E402
from forge.report import load_findings  # noqa: E402

PORT = int(os.environ.get("FORGE_BRIDGE_PORT", "8901"))
LLM_URL = os.environ.get("FORGE_LLM", "http://127.0.0.1:8093/v1/chat/completions")
MODEL = os.environ.get("FORGE_MODEL", "qwen4")

_URL = {"type": "string", "description": "Target URL (scheme optional; https:// assumed)"}
_NO_ATTACK = {"type": "boolean", "description": "Skip the LLM attack phase", "default": False}

# name -> (description, argument schemas, required list)
TOOL_DEFS = {
    "recon": ("Fetch + fingerprint a URL: status, server, tech, title, links, "
              "forms, cookies, well-known surface (llms.txt, agent.json, .env, .git...).",
              {"url": _URL}, ["url"]),
    "probes": ("Deterministic probe suite (headers, cookies, forms, well-known) "
               "→ findings with severity + evidence + fix, plus a 0-100 score.",
               {"url": _URL}, ["url"]),
    "attacks": ("Qwen4 attack hypotheses from recon+probes, executed in the sandbox "
                "→ REPRODUCED / NOT_REPRODUCED / INCONCLUSIVE verdicts. "
                "Long: up to ~2-5 min (LLM plan + sandbox).",
                {"url": _URL,
                 "n": {"type": "integer", "description": "Max hypotheses (default 5)", "default": 5}},
                ["url"]),
    "scan": ("Full end-to-end scan of one target: recon → probes → attacks → "
             "markdown report file + findings.jsonl. Long: up to ~5 min.",
             {"url": _URL, "no_attack": _NO_ATTACK}, ["url"]),
    "patrol": ("Autonomous wave over targets/seed.txt with link discovery; "
               "writes reports/last-patrol.json + LATEST.md. Longest: minutes per target.",
               {"limit": {"type": "integer", "description": "Max targets (default 8)", "default": 8},
                "no_attack": _NO_ATTACK}, []),
    "findings": ("Recent rows from reports/findings.jsonl (probe + attack findings).",
                 {"n": {"type": "integer", "description": "Row limit (default 50)", "default": 50}}, []),
    "targets": ("The seed target list (targets/seed.txt).", {}, []),
}
_LONG = {"attacks", "scan", "patrol"}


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


# ---------------------------------------------------------------- chat proxy

def _tool_calls_of(msg: dict):
    """Normalise new-style tool_calls and legacy function_call to a list."""
    tcs = msg.get("tool_calls")
    if tcs:
        return tcs, msg
    fc = msg.get("function_call")
    if fc:
        merged = dict(msg)
        merged["tool_calls"] = [{"id": fc.get("id") or "call_legacy",
                                 "type": "function", "function": fc}]
        return merged["tool_calls"], merged
    return [], msg


def _norm_tools(tools):
    """Accept legacy [{name,...}] or OpenAI [{type:function,function:{...}}]."""
    out = []
    for t in tools or []:
        if "function" in t:
            out.append(t)
        elif "name" in t:
            out.append({"type": "function", "function": t})
    return out or None


def chat_completions(body: dict) -> dict:
    """Proxy to Qwen4; execute tool calls in-process, up to 6 rounds."""
    messages = list(body.get("messages") or [])
    tools = _norm_tools(body.get("tools"))
    model = body.get("model") or MODEL
    max_tokens = body.get("max_tokens") or 2048
    temperature = body.get("temperature", 0.4)
    data = {}
    for _ in range(6):
        payload = {"model": model, "messages": messages, "stream": False,
                   "max_tokens": max_tokens, "temperature": temperature,
                   "chat_template_kwargs": {"enable_thinking": False}}
        if tools:
            payload["tools"] = tools
            if body.get("tool_choice"):
                payload["tool_choice"] = body["tool_choice"]
        try:
            r = httpx.post(LLM_URL, json=payload, timeout=300)
            r.raise_for_status()
            data = r.json()
        except Exception as e:  # noqa: BLE001 — degrade gracefully if Qwen4 is down
            return {"id": f"chatcmpl-bridge-{os.getpid()}", "object": "chat.completion",
                    "model": model, "degraded": True,
                    "choices": [{"index": 0, "finish_reason": "error",
                                 "message": {"role": "assistant", "content":
                                             f"[hackforge bridge] qwen4 unreachable at {LLM_URL}: {e}"}}]}
        msg = data["choices"][0].get("message") or {}
        tcs, msg = _tool_calls_of(msg)
        if not tcs:
            return data
        messages.append(msg)
        for tc in tcs:
            fn = tc.get("function") or {}
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {}
            try:
                result, ok = dispatch(fn.get("name", ""), args), True
            except Exception as e:  # noqa: BLE001
                result, ok = {"error": str(e)[:300]}, False
            messages.append({"role": "tool", "tool_call_id": tc.get("id") or "call_0",
                             "name": fn.get("name", ""),
                             "content": json.dumps({"ok": ok, "result": result},
                                                   default=str)[:12000]})
    return data


# ---------------------------------------------------------------- openapi

def openapi_spec() -> dict:
    tool_params = {
        n: {"type": "object", "properties": p, "required": r}
        for n, (_, p, r) in TOOL_DEFS.items()
    }
    return {
        "openapi": "3.0.3",
        "info": {"title": "hackforge bridge", "version": "0.1.0",
                 "description":
                     "Agent tooling shim for the hackforge H4CK1NG suite "
                     "(recon → probes → Qwen4 attacks → sandbox → reports). "
                     "POST /call runs tools in-process. scan/patrol/attacks are "
                     "SYNCHRONOUS and can take 1-10 minutes — use a generous "
                     "client timeout (300s+). POST /v1/chat/completions proxies "
                     "to Qwen4 (:8093) and executes tool calls itself."},
        "servers": [{"url": f"http://127.0.0.1:{PORT}"}],
        "paths": {
            "/openapi.json": {"get": {"summary": "This spec", "responses": {"200": {"description": "spec"}}}},
            "/tools": {"get": {"summary": "List forge tools",
                               "responses": {"200": {"description": "tool list"}}}},
            "/health": {"get": {"summary": "Liveness", "responses": {"200": {"description": "ok"}}}},
            "/call": {"post": {"summary": "Run a forge tool in-process",
                               "requestBody": {"required": True, "content": {"application/json": {
                                   "schema": {"type": "object",
                                              "required": ["name"],
                                              "properties": {
                                                  "name": {"type": "string",
                                                           "enum": sorted(TOOL_DEFS)},
                                                  "arguments": {"type": "object"}}}}}},
                               "responses": {"200": {"description": "{\"ok\": true, \"tool\", \"result\"}"},
                                             "400": {"description": "bad arguments"},
                                             "500": {"description": "tool error"}}}},
            "/v1/chat/completions": {"post": {"summary": "OpenAI-compatible chat proxy to Qwen4 with tool execution",
                                              "requestBody": {"content": {"application/json": {
                                                  "schema": {"type": "object"}}}},
                                              "responses": {"200": {"description": "chat completion (degraded:true if LLM down)"}}}},
        },
        "x-forge-tools": {n: {"description": d, "parameters": tool_params[n],
                              "long_running": n in _LONG}
                          for n, (d, _, _) in TOOL_DEFS.items()},
    }


# ---------------------------------------------------------------- http

class Bridge(BaseHTTPRequestHandler):
    server_version = "hackforge-bridge/0.1"

    def _json(self, obj, code=200):
        raw = json.dumps(obj, indent=1, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/openapi.json", "/openapi"):
            self._json(openapi_spec())
        elif path == "/tools":
            self._json([{"name": n, "description": d, "arguments": p,
                         "required": r, "long_running": n in _LONG}
                        for n, (d, p, r) in TOOL_DEFS.items()])
        elif path == "/health":
            self._json({"ok": True, "service": "hackforge-bridge", "port": PORT})
        elif path == "/":
            self._json({"service": "hackforge bridge",
                        "routes": ["/openapi.json", "/tools", "/health",
                                   "POST /call", "POST /v1/chat/completions"]})
        else:
            self._json({"error": "not found", "try": ["/openapi.json", "/tools"]}, 404)

    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._json({"error": "invalid JSON body"}, 400)
        if path == "/call":
            name = body.get("name", "")
            if name not in TOOL_DEFS:
                return self._json({"ok": False, "error": f"unknown tool {name!r}",
                                   "tools": sorted(TOOL_DEFS)}, 404)
            try:
                return self._json({"ok": True, "tool": name,
                                   "result": dispatch(name, body.get("arguments") or {})})
            except ValueError as e:
                return self._json({"ok": False, "error": str(e)}, 400)
            except Exception as e:  # noqa: BLE001
                return self._json({"ok": False, "tool": name, "error": str(e)[:400]}, 500)
        if path == "/v1/chat/completions":
            return self._json(chat_completions(body))
        self._json({"error": "not found", "try": ["/call", "/v1/chat/completions"]}, 404)

    def log_message(self, fmt, *a):
        sys.stderr.write("[bridge] %s\n" % (fmt % a))


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Bridge)
    print(f"[hackforge-bridge] listening on 127.0.0.1:{PORT} — "
          f"GET /openapi.json, GET /tools, POST /call", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()