"""Dashboard + JSON API on :8900 (loopback; tailscale serve for phone)."""
import json
import os
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from . import runner
from .report import REPORTS, aggregate, load_findings

JOBS = {}  # id -> {status, result, ts}
JOBS_LOCK = threading.Lock()

PAGE = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>forge — hackforge</title>
<style>
:root{--bg:#0b0e14;--fg:#e6e6e6;--mut:#8a93a6;--pink:#ff5fa2;--card:#131826;--line:#232a3d}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
font:15px/1.5 ui-monospace,'Cascadia Code',Menlo,monospace;padding:16px;max-width:760px;margin:auto}
h1{color:var(--pink);font-size:22px}h1 small{color:var(--mut);font-weight:400}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin:10px 0}
.row{display:flex;gap:8px;flex-wrap:wrap}
input,button{background:#0e1320;color:var(--fg);border:1px solid var(--line);border-radius:8px;
padding:9px 12px;font:inherit}
input{flex:1;min-width:180px}button{color:var(--pink);cursor:pointer;border-color:var(--pink)}
button:active{transform:scale(.97)}
pre{white-space:pre-wrap;word-break:break-word;font-size:13px}
.sev-high{color:#ff6b6b}.sev-medium{color:#ffa94d}.sev-low{color:#ffd43b}.sev-info{color:var(--mut)}
.ok{color:#69db7c}.muted{color:var(--mut);font-size:13px}
a{color:var(--pink)}
table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid var(--line);padding:6px 4px;
text-align:left;font-size:13px}
</style>
<h1>⚒ forge <small>hackforge · autonomous H4CK1NG on local models</small></h1>
<div class=card><div class=row>
<input id=url placeholder="https://target.example" value="https://yandesbiens.com">
<button onclick=go()>SCAN</button>
<button onclick=patrol()>PATROL</button>
</div><pre id=job class=muted>idle</pre></div>
<div class=card><b>targets</b><pre id=targets class=muted>…</pre></div>
<div class=card><b>recent findings</b><div id=findings><span class=muted>…</span></div></div>
<div class=card><b>reports</b><pre id=reports class=muted>…</pre>
<div class=muted>API: <a href=/api/targets>/api/targets</a> · <a href=/api/findings>/api/findings</a> ·
<a href=/api/reports>/api/reports</a> · POST /api/scan {url} · POST /api/patrol {limit} · GET /api/job/&lt;id&gt;</div></div>
<script>
async function j(u,o){const r=await fetch(u,o);return r.json()}
async function refresh(){
 const t=await j('/api/targets');document.getElementById('targets').textContent=t.join('\\n');
 const f=await j('/api/findings?n=30');
 document.getElementById('findings').innerHTML=f.map(x=>
  `<div><span class="sev-${x.severity}">●</span> <b>${x.target}</b> ${x.title}
   <div class=muted>${(x.evidence||'').slice(0,110)}</div></div>`).join('')||'<span class=muted>none yet</span>';
 const r=await j('/api/reports');document.getElementById('reports').textContent=r.join('\\n');
}
function poll(id){const el=document.getElementById('job');
 const t=setInterval(async()=>{const s=await j('/api/job/'+id);
  el.textContent=JSON.stringify(s.result??s,null,1).slice(0,1500);
  if(s.status==='done'){clearInterval(t);refresh()}},2500);}
async function go(){const url=document.getElementById('url').value;
 document.getElementById('job').textContent='scanning…';
 const s=await j('/api/scan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url})});
 poll(s.id);}
async function patrol(){document.getElementById('job').textContent='patrol running…';
 const s=await j('/api/patrol',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({limit:6})});
 poll(s.id);}
refresh();
</script></html>"""


def _run_job(jid: str, fn):
    with JOBS_LOCK:
        JOBS[jid] = {"status": "running", "result": None}
    def worker():
        try:
            res = fn()
            with JOBS_LOCK:
                JOBS[jid] = {"status": "done", "result": res}
        except Exception as e:  # noqa: BLE001
            with JOBS_LOCK:
                JOBS[jid] = {"status": "error", "result": {"error": str(e)[:400]}}
    threading.Thread(target=worker, daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a):  # quiet
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, indent=1)
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/":
            return self._send(200, PAGE, "text/html")
        if u.path == "/api/targets":
            return self._send(200, runner.load_seeds())
        if u.path == "/api/findings":
            n = int(parse_qs(u.query).get("n", ["40"])[0])
            rows = load_findings(n)
            return self._send(200, [{"target": r["target"], "severity": r["severity"],
                                     "title": r["title"], "evidence": r.get("evidence", ""),
                                     "ts": r.get("ts", "")} for r in rows])
        if u.path == "/api/reports":
            if not os.path.isdir(REPORTS):
                return self._send(200, [])
            files = sorted(os.listdir(REPORTS))
            return self._send(200, [f"/reports/{f}" for f in files][-25:])
        if u.path.startswith("/api/job/"):
            jid = u.path.rsplit("/", 1)[-1]
            with JOBS_LOCK:
                job = JOBS.get(jid)
            return self._send(200 if job else 404, job or {"error": "no such job"})
        if u.path.startswith("/reports/"):
            f = os.path.join(REPORTS, os.path.basename(u.path))
            if os.path.exists(f):
                with open(f) as fh:
                    return self._send(200, fh.read(), "text/plain")
            return self._send(404, {"error": "not found"})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            body = {}
        if u.path == "/api/scan":
            url = body.get("url") or ""
            if not url:
                return self._send(400, {"error": "url required"})
            jid = uuid.uuid4().hex[:10]
            _run_job(jid, lambda: runner.scan_target(
                url, do_attack=not body.get("no_attack", False)).to_dict())
            return self._send(200, {"id": jid})
        if u.path == "/api/patrol":
            limit = int(body.get("limit") or 6)
            jid = uuid.uuid4().hex[:10]
            _run_job(jid, lambda: runner.patrol(limit_targets=limit,
                                                do_attack=not body.get("no_attack", False)))
            return self._send(200, {"id": jid})
        return self._send(404, {"error": "not found"})


def serve(port: int = 8900):
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"forge serving on http://127.0.0.1:{port} (tailscale serve for phone)")
    srv.serve_forever()