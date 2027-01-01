#!/usr/bin/env python3
"""GT-GUARD: a pull request may not change locked paths or delete protected files without the owner's label.

  python tools/check_guard.py --base <base ref or sha> [--approved]

Reads .claude/protected-paths.txt (locked: any change) and .claude/no-delete-paths.txt (deleted, moved or renamed
files) and compares the branch with the base (git diff --name-status --find-renames BASE...HEAD).
--approved means a person with write access added the label protected-change-approved to the pull request; the
changes are then listed and allowed. Exit code 1 when a change needs the label and it is missing. Standard library.
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def prefixes(name: str) -> list[str]:
    p = ROOT / ".claude" / name
    if not p.exists():
        return []
    return [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]


def matches(path: str, pres: list[str]) -> str:
    for pre in pres:
        if pre.startswith("**/"):
            if f"/{pre[3:]}" in f"/{path}/":
                return pre
        elif path == pre.rstrip("/") or path.startswith(pre if pre.endswith("/") else pre + "/"):
            return pre
    return ""


def violations(name_status: list[str], locked: list[str], no_delete: list[str]) -> list[str]:
    """name_status: lines of `git diff --name-status --find-renames` (status, path[, new path], tab-separated)."""
    out = []
    for line in name_status:
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 2:
            continue
        status, paths = parts[0], parts[1:]
        for p in paths:
            hit = matches(p, locked)
            if hit:
                out.append(f"{status[0]} {p}: locked path ({hit})")
        if status[0] in ("D", "R"):
            hit = matches(paths[0], no_delete)
            if hit and not matches(paths[0], locked):
                out.append(f"{status[0]} {paths[0]}: deleted or moved under a no-delete path ({hit})")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", required=True)
    ap.add_argument("--approved", action="store_true")
    a = ap.parse_args()
    r = subprocess.run(["git", "diff", "--name-status", "--find-renames", f"{a.base}...HEAD"], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"GT-GUARD NOT_RUN: git diff failed: {r.stderr.strip()}")
        return 1
    found = violations(r.stdout.splitlines(), prefixes("protected-paths.txt"), prefixes("no-delete-paths.txt"))
    if not found:
        print("GT-GUARD PASS: no locked path changed and no protected file deleted")
        return 0
    print("\n".join(found))
    if a.approved:
        print("GT-GUARD PASS: the owner approved these changes with the label protected-change-approved")
        return 0
    print("GT-GUARD FAIL: these changes need the owner's label protected-change-approved on the pull request, with "
          "the reason in the description. A KOA core file is deleted only with the owner's approval and a reason.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
