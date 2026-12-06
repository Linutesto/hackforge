#!/usr/bin/env python3
"""Offline entrypoint for the hackforge forge service (Dark Factory entry).

Starts, inside ONE clean container with no outbound network:

  * a fixture site (fixture/index.html) on FORGE_FIXTURE_PORT — a bundled
    target so the service always has something to probe
  * the forge bridge (bridge.py) on FORGE_BRIDGE_PORT — the Inspector seat's
    tool surface (recon / probes / attacks / scan / findings)

Then runs the clean-container start check:
  1. GET  /health                → bridge is up
  2. GET  the fixture site       → bundled target reachable
  3. POST /call {"name":"probes"} against the fixture → the deterministic
     probe suite runs end to end with zero outbound network and zero LLM

Usage (container layout: everything flat under WORKDIR /app):
  entrypoint.py serve   — run the check, then keep serving (default CMD)
  entrypoint.py check   — run the check, print PASS/FAIL, exit 0/1
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BRIDGE_PORT = int(os.environ.get("FORGE_BRIDGE_PORT", "8901"))
FIXTURE_PORT = int(os.environ.get("FORGE_FIXTURE_PORT", "8080"))
BRIDGE_URL = f"http://127.0.0.1:{BRIDGE_PORT}"
FIXTURE_URL = f"http://127.0.0.1:{FIXTURE_PORT}"


def _get(url, timeout=8):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return r.status, r.read()


def _post_json(url, obj, timeout=90):
    req = urllib.request.Request(
        url, data=json.dumps(obj).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.loads(r.read())


def start_services():
    """Fixture web server + forge bridge, both local-only."""
    fixture = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(FIXTURE_PORT),
         "--bind", "127.0.0.1", "--directory", os.path.join(HERE, "fixture")],
        stdout=sys.stdout, stderr=sys.stderr)
    env = dict(os.environ, FORGE_BRIDGE_PORT=str(BRIDGE_PORT))
    bridge = subprocess.Popen(
        [sys.executable, os.path.join(HERE, "bridge.py")],
        stdout=sys.stdout, stderr=sys.stderr, env=env)
    return [fixture, bridge]


def wait_for(url, deadline_s=25):
    end = time.time() + deadline_s
    while time.time() < end:
        try:
            _get(url)
            return True
        except Exception:  # noqa: BLE001 — still booting
            time.sleep(0.5)
    return False


def start_check():
    """The clean-container gate: services up + probes run offline."""
    ok = True
    try:
        status, body = _get(f"{BRIDGE_URL}/health")
        print(f"[check] bridge /health      → {status} {body.decode()[:100]}")
        ok &= status == 200
    except Exception as e:  # noqa: BLE001
        print(f"[check] bridge /health      → FAIL: {e}")
        ok = False
    try:
        status, _ = _get(FIXTURE_URL)
        print(f"[check] fixture site        → {status} (bundled target, no outbound network)")
        ok &= status == 200
    except Exception as e:  # noqa: BLE001
        print(f"[check] fixture site        → FAIL: {e}")
        ok = False
    try:
        status, body = _post_json(
            f"{BRIDGE_URL}/call",
            {"name": "probes", "arguments": {"url": FIXTURE_URL}})
        res = body.get("result") or {}
        findings = res.get("findings") or []
        print(f"[check] probes (offline)    → score {res.get('score')}, "
              f"{len(findings)} findings")
        for f in findings[:5]:
            print(f"        - [{f.get('severity')}] {f.get('title')}")
        ok &= body.get("ok") is True and isinstance(res.get("score"), int)
    except Exception as e:  # noqa: BLE001
        print(f"[check] probes (offline)    → FAIL: {e}")
        ok = False
    return ok


def main():
    mode = (sys.argv[1] if len(sys.argv) > 1 else "serve").lower()
    if mode not in ("serve", "check"):
        print(f"usage: entrypoint.py [serve|check] (got {mode!r})")
        sys.exit(2)
    procs = start_services()
    print(f"[forge] fixture site :{FIXTURE_PORT} + bridge :{BRIDGE_PORT} starting "
          f"— network=none; Qwen4 calls degrade gracefully when unreachable")
    if not wait_for(f"{BRIDGE_URL}/health"):
        print("[forge] FAIL: bridge never became healthy")
        for p in procs:
            p.terminate()
        sys.exit(1)
    ok = start_check()
    print("[forge] " + ("PASS — service starts from a clean container, "
                        "no outbound network." if ok else "FAIL — see checks above."))
    if mode == "check":
        for p in procs:
            p.terminate()
        sys.exit(0 if ok else 1)
    try:  # serve: stay up until killed
        for p in procs:
            p.wait()
    except KeyboardInterrupt:
        for p in procs:
            p.terminate()


if __name__ == "__main__":
    main()