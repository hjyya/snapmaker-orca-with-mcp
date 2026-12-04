"""Call a list of MCP tools over real stdio JSON-RPC and print compact results.

usage: mcp_call.py 'tool1={"k":1}' 'tool2={}'
"""
import json
import os
import subprocess
import sys
import threading
import time

SPECS = sys.argv[1:]
if not SPECS:
    raise SystemExit('usage: mcp_call.py \'get_status={}\' ...')

CMD = ["uvx", "--from", "orcaslicer-mcp", "orcaslicer-mcp"]

env = dict(os.environ)
env.setdefault("ORCA_API_URL", "http://127.0.0.1:13130")

proc = subprocess.Popen(
    CMD, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    env=env, text=True, encoding="utf-8", errors="replace", bufsize=1,
)

lines = []


def pump_out():
    for line in proc.stdout:
        lines.append(line.rstrip("\n"))


threading.Thread(target=pump_out, daemon=True).start()
threading.Thread(target=lambda: [None for _ in proc.stderr], daemon=True).start()

_id = [0]


def send(obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def wait_for(rid, timeout=120):
    deadline = time.time() + timeout
    while time.time() < deadline:
        for ln in list(lines):
            try:
                m = json.loads(ln)
            except Exception:
                continue
            if m.get("id") == rid:
                return m
        time.sleep(0.1)
    return None


def call(method, params=None):
    _id[0] += 1
    msg = {"jsonrpc": "2.0", "id": _id[0], "method": method}
    if params is not None:
        msg["params"] = params
    send(msg)
    return wait_for(_id[0])


init = call("initialize", {
    "protocolVersion": "2024-11-05",
    "capabilities": {},
    "clientInfo": {"name": "probe", "version": "1"},
})
srv = (init or {}).get("result", {}).get("serverInfo", {})
print("initialize ->", srv.get("name"), srv.get("version"), "| protocol",
      (init or {}).get("result", {}).get("protocolVersion"))
send({"jsonrpc": "2.0", "method": "notifications/initialized"})

for spec in SPECS:
    name, _, raw = spec.partition("=")
    args = json.loads(raw or "{}")
    r = call("tools/call", {"name": name, "arguments": args})
    print("\n=== %s %s" % (name, json.dumps(args, ensure_ascii=False)))
    if not r:
        print("  TIMEOUT")
        continue
    if "error" in r:
        print("  ERROR", json.dumps(r["error"], ensure_ascii=False)[:400])
        continue
    res = r.get("result", {})
    out = []
    for c in res.get("content", []):
        if c.get("type") == "text":
            out.append(c.get("text", ""))
        else:
            out.append("[%s]" % c.get("type"))
    txt = "\n".join(out)
    print("  isError:", res.get("isError", False), "| chars:", len(txt))
    print("  " + txt[:900].replace("\n", "\n  "))

try:
    proc.stdin.close()
except Exception:
    pass
time.sleep(0.5)
proc.terminate()
