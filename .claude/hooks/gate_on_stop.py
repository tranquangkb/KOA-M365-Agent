#!/usr/bin/env python3
"""Stop and SubagentStop hook: Claude may not stop while the repo's offline checks fail.

Runs tools/check_package.py and tools/check_knowledge.py on the example pack when files changed. On failure it prints
{"decision": "block", "reason": ...} so Claude reads the log and fixes it. At most 3 repair rounds (counted in
.git/koa-stop-rounds, outside the repo's files); after that Claude may stop and must report what still fails.
Standard library only; the checks themselves need PyYAML.
"""
import json
import pathlib
import subprocess
import sys

MAX_ROUNDS = 3
root = pathlib.Path(__file__).resolve().parents[2]
counter = root / ".git" / "koa-stop-rounds"
PACK = "koa/knowledge/example-pack/01_Active_Projects/Clinic_Booking_Demo/10_KOA_Standard_Knowledge"

try:
    data = json.load(sys.stdin)
except Exception:
    data = {}
if not data.get("stop_hook_active") and counter.parent.is_dir():
    counter.write_text("0")

changed = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True).stdout.strip()
if not changed:
    sys.exit(0)
try:
    import yaml  # noqa: F401
except ImportError:
    print(json.dumps({"systemMessage": "Offline checks not run: PyYAML is not installed (pip install pyyaml). "
                                        "Say in your report that the checks were not run."}))
    sys.exit(0)

logs, ok = [], True
for cmd in ([sys.executable, "tools/check_package.py"], [sys.executable, "tools/check_knowledge.py", PACK]):
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        ok = False
        logs.append(f"$ {' '.join(cmd[1:])}\n" + "\n".join(l for l in (r.stdout + r.stderr).splitlines()
                                                         if not l.startswith("PASS"))[-2500:])
if ok:
    if counter.parent.is_dir():
        counter.write_text("0")
    sys.exit(0)
n = (int(counter.read_text() or 0) if counter.exists() else 0) + 1
if counter.parent.is_dir():
    counter.write_text(str(n))
if n > MAX_ROUNDS:
    print(json.dumps({"systemMessage": f"The offline checks failed {MAX_ROUNDS} times. Stop and report exactly what "
                                        "still fails; do not mark the work done."}))
    sys.exit(0)
print(json.dumps({"decision": "block",
                  "reason": f"The offline checks fail (round {n}/{MAX_ROUNDS}). Fix what the log says, then stop "
                            "again.\n" + "\n".join(logs)}))
