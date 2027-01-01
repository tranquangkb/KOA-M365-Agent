# KOA-M365-Agent: rules for Claude Code

KOA Assistant brings KOA (Knowledge Orchestration & Assurance) into Microsoft 365 Copilot. Start with README.md;
setup and usage are in docs/. These rules are for Claude Code working in this repo; they do not change how KOA runs
in Copilot.

## Owner's rules (hooks and CI enforce them)
- KOA core files are never deleted without the owner's approval and a reason: only add files or edit content. This
  covers any `00_COS_Core/` folder, `koa/` and `appPackage/skills/` (`.claude/no-delete-paths.txt`). An approved
  deletion is listed in `.claude/approved-deletions.txt`, which only the owner edits.
- Locked paths may not be changed at all by Claude (`.claude/protected-paths.txt`): `.claude/`, workflows,
  CODEOWNERS, this file, LICENSE, NOTICE, `koa/spec/`, `koa/contract/KOA_RESPONSE_CONTRACT.md` and the hash-checked
  KOA copies in `appPackage/skills/koa-reference/core/`. Propose the change instead; the owner makes it, or approves
  it with the label `protected-change-approved` on the pull request (CI job GT-GUARD).
- Changes reach `main` only through a pull request that the owner merges. No push to main, no force push, no merge,
  no tags and no releases (the owner publishes releases).
- No customer or company data, project names, tenant URLs, e-mail addresses or secrets in the repo. Examples are made
  up. The private terms list for `tools/clean_core.py` is never committed.

## Before you stop
The Stop hook runs these and blocks while they fail (at most 3 repair rounds, then report what still fails):
- `python3 tools/check_package.py` (add `--schemas <dir>` for Microsoft's JSON schemas; CI does)
- `python3 tools/check_knowledge.py koa/knowledge/example-pack/01_Active_Projects/Clinic_Booking_Demo/10_KOA_Standard_Knowledge`
- `python3 tools/build_reference.py --check` when `koa/spec/` or `koa/agent/` changed
- `python3 tools/check_shared.py` (files shared with KOA Kit, listed in `koa-shared.json`)

## Where things are
- Agent: `appPackage/` (instruction under 8,000 characters, 8 skills at most).
- One source, checked copies: `koa/contract/` (same text as the koa-intake sections), `koa/templates/` (copied into
  koa-intake), `koa/knowledge/` (copied into koa-evidence). Change the source, copy it, run the checks.
- Clean KOA build for OneDrive: `tools/clean_core.py` (standard formats only; redacts, never deletes without approval).
- Files shared with KOA Kit (`koa-shared.json`): a change to one is made in KOA Kit too, in the same words; run
  `python3 tools/check_shared.py --update` in both, and `--other <kit checkout>` to compare.
- Update CHANGELOG.md under Unreleased for every change.
