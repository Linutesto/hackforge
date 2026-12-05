"""Sandbox: run LLM-written attack snippets in an isolated subprocess."""
import os
import subprocess
import tempfile

PRELUDE = """\
import httpx, json, re, os, sys
TARGET = {target!r}
FINAL_URL = {final!r}
RECON = json.loads({recon!r})
def ev(line):
    print("EV:", line)
"""


def run_snippet(code: str, target: str, final_url: str, recon_json: str,
                timeout: int = 45) -> dict:
    """Execute attack snippet. Snippet may use TARGET, FINAL_URL, RECON, ev().
    Evidence lines should be printed via ev(...) or plain print(...)."""
    with tempfile.TemporaryDirectory(prefix="forge-sandbox-") as td:
        script = os.path.join(td, "attack.py")
        with open(script, "w") as fh:
            fh.write(PRELUDE.format(target=target, final=final_url, recon=recon_json))
            fh.write("\n" + code + "\n")
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": td,
            "FORGE_TARGET": target,
            "LANG": "C.UTF-8",
        }
        try:
            r = subprocess.run(["python3", "-I", script], cwd=td, env=env,
                               capture_output=True, text=True, timeout=timeout)
            return {"ok": r.returncode == 0, "exit": r.returncode,
                    "timed_out": False,
                    "stdout": r.stdout[-4000:], "stderr": r.stderr[-1500:]}
        except subprocess.TimeoutExpired as e:
            return {"ok": False, "exit": -1, "timed_out": True,
                    "stdout": (e.stdout or b"").decode(errors="replace")[-2000:]
                    if isinstance(e.stdout, bytes) else (e.stdout or "")[-2000:],
                    "stderr": "timeout"}