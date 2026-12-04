"""Drive the orcaslicer-mcp stdio server: initialize, tools/list, then one tool call."""
import json
import os
import subprocess
import sys
import threading
import time

CMD = sys.argv[1:]
if not CMD:
    raise SystemExit("usage: mcp_probe.py <command...>")

env = dict(os.environ)
env.setdefault("ORCA_API_URL", "http://127.0.0.1:13130")
# Token is read from ORCA_API_TOKEN, or discovered from OrcaSlicer's connection.json.

proc = subprocess.Popen(CMD, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, env=env, text=True, encoding="utf-8",
                        errors="replace", bufsize=1)

lines = []


def pump_out():
    for line in proc.stdout:
        lines.append(line.rstrip("\n"))


def pump_err():
    for line in proc.stderr:
        sys.stderr.write("[stderr] " + line)


threading.Thread(target=pump_out, daemon=True).start()
threading.Thread(target=pump_err, daemon=True).start()


def send(obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def wait_for(msg_id, timeout=120):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for line in list(lines):
            try:
                m = json.loads(line)
            except Exception:
                continue
            if m.get("id") == msg_id:
                return m
        time.sleep(0.2)
    return None


send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
      "params": {"protocolVersion": "2025-06-18",
                 "capabilities": {},
                 "clientInfo": {"name": "probe", "version": "0"}}})
r = wait_for(1)
print("== initialize ==")
print(json.dumps(r, ensure_ascii=False)[:600] if r else "TIMEOUT")

send({"jsonrpc": "2.0", "method": "notifications/initialized"})
time.sleep(0.5)

send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
r = wait_for(2)
print("\n== tools/list ==")
if r and "result" in r:
    tools = r["result"].get("tools", [])
    print("tools:", len(tools))
    for t in tools:
        print("  -", t["name"], "|", (t.get("description") or "").split("\n")[0][:80])
else:
    print(json.dumps(r, ensure_ascii=False)[:800] if r else "TIMEOUT")

if len(sys.argv) > 1 and os.environ.get("PROBE_CALL"):
    name = os.environ["PROBE_CALL"]
    send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
          "params": {"name": name, "arguments": {}}})
    r = wait_for(3)
    print("\n== tools/call %s ==" % name)
    print(json.dumps(r, ensure_ascii=False)[:1200] if r else "TIMEOUT")

try:
    proc.stdin.close()
except Exception:
    pass
time.sleep(0.5)
proc.terminate()
