#!/usr/bin/env bash
# smoke test — hackforge CLI tools + bridge on :8901. Prints PASS/FAIL per check.
cd "$(dirname "$0")/.." || exit 1
BRIDGE=http://127.0.0.1:8901
pass=0; fail=0
ok()  { echo "PASS  $1"; pass=$((pass+1)); }
ko()  { echo "FAIL  $1 — ${2:0:160}"; fail=$((fail+1)); }

# json validity of a captured string
is_json() { python3 -c 'import json,sys; json.loads(sys.argv[1])' "$1" >/dev/null 2>&1; }

# 1. forge tool list
out=$(python3 forge.py tool list 2>&1)
if grep -q '^recon' <<<"$out" && grep -q '^targets' <<<"$out"; then
  ok "forge tool list"
else
  ko "forge tool list" "$out"
fi

# 2. cheap forge tools (JSON out)
forge_json() { # NAME JSON_ARGS
  local name="$1"; shift
  local o
  if o=$(python3 forge.py tool "$name" --json "$1" 2>&1); then
    is_json "$o" && ok "forge tool $name" || ko "forge tool $name" "invalid JSON"
  else
    ko "forge tool $name" "$o"
  fi
}
forge_json recon    '{"url":"https://yandesbiens.com"}'
forge_json probes   '{"url":"https://yandesbiens.com"}'
forge_json findings '{"n":3}'
forge_json targets  '{}'

# 3. bridge: openapi + tools + health
o=$(curl -sS --max-time 5 "$BRIDGE/openapi.json" 2>&1)
grep -q '"openapi"' <<<"$o" && is_json "$o" && ok "bridge GET /openapi.json" || ko "bridge GET /openapi.json" "$o"

o=$(curl -sS --max-time 5 "$BRIDGE/tools" 2>&1)
if is_json "$o" && grep -q '"recon"' <<<"$o" && grep -q '"patrol"' <<<"$o"; then
  ok "bridge GET /tools"
else
  ko "bridge GET /tools" "$o"
fi

o=$(curl -sS --max-time 5 "$BRIDGE/health" 2>&1)
grep -q '"ok": *true\|"ok":true' <<<"$o" && ok "bridge GET /health" || ko "bridge GET /health" "$o"

# 4. bridge /call round-trips
o=$(curl -sS --max-time 30 -X POST "$BRIDGE/call" -H 'Content-Type: application/json' \
    --data '{"name":"targets","arguments":{}}' 2>&1)
if is_json "$o" && grep -q '"ok": *true\|"ok":true' <<<"$o" && grep -q 'yandesbiens\|\[' <<<"$o"; then
  ok "bridge POST /call targets"
else
  ko "bridge POST /call targets" "$o"
fi

o=$(curl -sS --max-time 60 -X POST "$BRIDGE/call" -H 'Content-Type: application/json' \
    --data '{"name":"recon","arguments":{"url":"https://yandesbiens.com"}}' 2>&1)
if is_json "$o" && grep -q '"ok": *true\|"ok":true' <<<"$o" && grep -q 'yandesbiens' <<<"$o"; then
  ok "bridge POST /call recon"
else
  ko "bridge POST /call recon" "$o"
fi

# 5. chat-completions proxy (degrades gracefully if Qwen4 down)
o=$(curl -sS --max-time 120 -X POST "$BRIDGE/v1/chat/completions" -H 'Content-Type: application/json' \
    --data '{"messages":[{"role":"user","content":"say ok"}],"max_tokens":16}' 2>&1)
if is_json "$o" && grep -q '"choices"' <<<"$o"; then
  ok "bridge POST /v1/chat/completions"
else
  ko "bridge POST /v1/chat/completions" "$o"
fi

echo "----------------------------------------"
echo "smoke: $pass passed, $fail failed"
[ "$fail" -eq 0 ]