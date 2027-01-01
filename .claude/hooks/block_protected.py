#!/usr/bin/env python3
"""PreToolUse hook for Claude Code in this repo: protects KOA core files and the owner's rules.

Claude Code sends JSON on stdin (tool_name, tool_input). Exit code 2 with a message on stderr blocks the call, and
Claude reads the reason. Standard library only.

- Locked paths (.claude/protected-paths.txt): no Edit, Write, MultiEdit or NotebookEdit, and no Bash command that
  writes, moves or deletes them.
- No-delete paths (.claude/no-delete-paths.txt), including 00_COS_Core anywhere: files may be added and edited, but
  a Bash command that deletes, moves or renames them is blocked unless the file is in .claude/approved-deletions.txt.
- Banned commands: pushing to main or master, force pushes, merging pull requests, tags and releases, because
  changes reach main only through a pull request that the owner merges, and the owner publishes releases.
The owner can allow edits (never deletions) of locked paths for one session by starting Claude Code with
KOA_PROTECTED_CHANGE_APPROVED set to a reason.
"""
import json
import os
import pathlib
import re
import shlex
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]  # the .claude folder
ROOT = HERE.parent
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
BANNED = [
    (r"\bgit\s+push\b[^;&|]*\s(origin\s+)?(HEAD:)?(refs/heads/)?(main|master)\b", "pushing to main: open a pull request"),
    (r"\bgit\s+push\b[^;&|]*\s(--force\b|-f\b|--force-with-lease\b|\+)", "force push"),
    (r"\bgit\s+push\b[^;&|]*\s--(tags|mirror|delete)\b", "pushing tags, mirrors or deleting remote branches"),
    (r"\bgit\s+tag\b", "tags: the owner creates tags and releases"),
    (r"\bgh\s+(pr\s+merge|release\b)", "merging pull requests or releases: the owner does these"),
    (r"\bgh\s+api\b.*(/merge\b|/releases\b|/git/refs/tags\b)", "merging, releases or tags through the API"),
    (r"\bgit\s+merge\b", "merging: changes reach main through a pull request"),
    (r"\bgit\s+clean\b", "git clean deletes files"),
    (r"\brm\s+-rf?\s+/(\s|$)", "deleting the file system"),
]
DELETE_CMDS = {"rm", "rmdir", "unlink", "shred"}
MOVE_CMDS = {"mv"}


def lines(name: str) -> list[str]:
    p = HERE / name
    if not p.exists():
        return []
    return [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]


LOCKED = lines("protected-paths.txt") or [".claude/", ".github/workflows/", "koa/spec/"]
NO_DELETE = lines("no-delete-paths.txt") or ["**/00_COS_Core/"]
APPROVED = {l.split("\t", 1)[0].strip() for l in lines("approved-deletions.txt") if "\t" in l and l.split("\t", 1)[1].strip()}


def rel(path: str, cwd: str = "") -> str:
    p = pathlib.Path(path.replace("\\", "/"))
    if not p.is_absolute():
        p = pathlib.Path(cwd or os.getcwd()) / p
    try:
        return pathlib.Path(os.path.normpath(p)).relative_to(ROOT).as_posix()
    except ValueError:
        return os.path.normpath(p).replace("\\", "/")


def matches(path: str, prefixes: list[str]) -> str:
    for pre in prefixes:
        if pre.startswith("**/"):
            if f"/{pre[3:]}" in f"/{path}/" or f"/{pre[3:].rstrip('/')}" == f"/{path}"[-len(pre[3:].rstrip('/')) - 1:]:
                return pre
            continue
        if path == pre.rstrip("/") or path.startswith(pre if pre.endswith("/") else pre + "/") or path == pre:
            return pre
    return ""


def approved(path: str) -> bool:
    if path in APPROVED:
        return True
    i = path.find("00_COS_Core/")
    return i > 0 and path[i:] in APPROVED


def block(msg: str) -> None:
    print(f"Blocked: {msg}. Ask the owner; a change to a protected file goes in a pull request with a reason.",
          file=sys.stderr)
    sys.exit(2)


def check_bash(cmd: str, cwd: str) -> None:
    for pat, why in BANNED:
        if re.search(pat, cmd):
            block(f"the command is not allowed here ({why})")
    if re.search(r"\b(os\.(remove|unlink|rmdir|removedirs|rename|replace)|shutil\.(rmtree|move)|\.unlink\(|\.rmdir\(|"
                 r"Remove-Item|\bdel\s)", cmd):
        for pre in NO_DELETE + LOCKED:
            if pre.rstrip("/") in cmd:
                block(f"the command deletes or moves files under a protected path ({pre})")
    for part in re.split(r"(?:&&|\|\||;|\|)", cmd):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        if not words:
            continue
        if words[0] == "cd" and len(words) > 1:
            cwd = str((pathlib.Path(cwd) / words[1]).resolve())
            continue
        prog, args = words[0], [w for w in words[1:] if not w.startswith("-")]
        if prog == "git" and words[1:2] in (["rm"], ["mv"]):
            prog, args = words[1], [w for w in words[2:] if not w.startswith("-")]
        if prog == "find" and "-delete" in words:
            args = [w for w in words[1:] if not w.startswith("-")][:1]
            prog = "rm"
        if prog == "rsync" and any(w.startswith("--delete") for w in words):
            args = [w for w in words[1:] if not w.startswith("-")][-1:]
            prog = "rm"
        targets = []
        if prog in DELETE_CMDS:
            targets = args
        elif prog in MOVE_CMDS and args:
            targets = args[:-1] if len(args) > 1 else args
            if len(args) > 1:
                dest = rel(args[-1], cwd)
                if matches(dest, LOCKED) and not os.environ.get("KOA_PROTECTED_CHANGE_APPROVED"):
                    block(f"{dest} is a locked path ({matches(dest, LOCKED)})")
        for a in targets:
            r = rel(a, cwd)
            hit = matches(r, LOCKED)
            if hit:
                block(f"{r} is a locked path ({hit})")
            hit = matches(r, NO_DELETE)
            if hit and not approved(r):
                block(f"deleting or moving {r} needs the owner's approval ({hit}; add it to "
                      ".claude/approved-deletions.txt with a reason)")
        # writes into locked paths through redirection, tee, cp, sed -i and similar
        writes = re.findall(r"(?:>>?|\btee\s+(?:-a\s+)?)\s*([^\s;&|]+)", part)
        if prog in ("cp", "install", "ln", "touch", "truncate") and args:
            writes.append(args[-1])
        if prog == "sed" and any(w.startswith("-i") for w in words):
            writes += args[1:]
        for w in writes:
            r = rel(w, cwd)
            hit = matches(r, LOCKED)
            if hit and not os.environ.get("KOA_PROTECTED_CHANGE_APPROVED"):
                block(f"{r} is a locked path ({hit})")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        block("cannot read the hook input")
    tool = data.get("tool_name", "")
    inp = data.get("tool_input", {}) or {}
    cwd = data.get("cwd") or os.getcwd()
    if tool in WRITE_TOOLS:
        r = rel(inp.get("file_path") or inp.get("notebook_path") or "", cwd)
        hit = matches(r, LOCKED)
        if hit and not os.environ.get("KOA_PROTECTED_CHANGE_APPROVED"):
            block(f"{r} is a locked path ({hit})")
    elif tool == "Bash":
        check_bash(inp.get("command", ""), cwd)
    sys.exit(0)


if __name__ == "__main__":
    main()
