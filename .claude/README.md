# Claude Code guard layer

Modeled on KOA Kit. Claude Code loads `settings.json` when it runs in this repo.

| File | What it does |
|---|---|
| `settings.json` | Permissions (deny edits to locked paths, merges, tags, releases) and the hooks below |
| `hooks/block_protected.py` | PreToolUse: blocks edits to locked paths, deleting or moving files under no-delete paths (any `00_COS_Core/` included) unless approved, pushes to main, force pushes, merges, tags, releases |
| `hooks/gate_on_stop.py` | Stop and SubagentStop: runs the offline checks when files changed and blocks the stop while they fail, at most 3 rounds |
| `protected-paths.txt` | Locked paths: no change by Claude; in a pull request they need the label `protected-change-approved` |
| `no-delete-paths.txt` | Paths whose files may be added and edited but not deleted, moved or renamed without approval |
| `approved-deletions.txt` | Deletions the owner approved: `<path><TAB><reason>` |

CI job GT-GUARD (`.github/workflows/guard.yml`, `tools/check_guard.py`) applies the same two lists to every pull
request. The owner can allow edits (never deletions) of locked paths for one local session by starting Claude Code
with `KOA_PROTECTED_CHANGE_APPROVED` set to a reason. Hooks only see what Claude Code does: a person editing files,
or a program that Claude starts and that writes files by itself, is not blocked; GT-GUARD and CODEOWNERS cover that.
