# Changelog

All notable changes to KOA Assistant for Microsoft 365 Copilot. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/).
`version` in `appPackage/manifest.json` is the version of the app.

## [Unreleased]

### Added
- KOA operating rules in the instructions and `koa-intake`: KOA as default authority (COS only for comparison,
  regression, replay, audit or lineage; KORA not a baseline), baseline by role and exact hash, identify baseline,
  delta, stage, scope, evidence and gates before work, no generating or promoting on OPEN or HOLD inputs, access
  problems reported.
- Answer frame for T1-T3 answers: header with tier, stages, gates, baseline and status; closing parts Confirmed,
  Candidates, Assumptions, Open items, Blockers, Evidence, Next steps.
- Dates compared with today and passed deadlines flagged; a Security risks section in every architecture, design,
  migration or integration answer.
- `koa-change`: change propagation Decision/CR -> Business rule -> Flow -> API -> Data -> Source -> Test -> Evidence,
  no reuse of a PASS from before a change. `koa-review`: final QA before answering.
- Four new eval prompts.

### Changed
- Copilot Chat + memory is now the main way to use KOA (path A): upload the cleaned KOA folder to OneDrive, save three
  memory prompts (names and authority, how to work, where KOA lives), check them, then use the prompt templates.
  The declarative agent is path B, for work that needs the full frame and gates. README, setup, usage and the manual
  follow that order; the agent itself is unchanged.
- `koa/contract/KOA_RESPONSE_CONTRACT.md`: the operating rules and answer frame as one document. `tools/clean_core.py`
  adds it to the cleaned KOA folder (`00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/`) and memory
  prompt 3 tells Copilot Chat to follow it; `tools/check_package.py` checks it matches the `koa-intake` skill.

- `tools/clean_core.py` keeps every file in `00_COS_Core`: it replaces private words and e-mail addresses in place
  (also inside Excel, Word and ZIP files) instead of leaving files out, and deletes a core file only when the owner
  approves it with a reason (`--approved-deletions`); a file it cannot redact safely is held back and the run exits
  with code 2. It adds a Markdown version next to each non-Markdown core file, keeps the three root folders
  (`01_Active_Projects` and `02_Reference_Knowledge` empty with a README each) and writes `KOA_CLEAN_MANIFEST.json`.
  `tools/check_package.py` runs it on a sample ZIP. The response contract tells Copilot to read the `.md` versions.

### Removed
- `OPEN.md`: tried in a real tenant and working.

## [0.7.0] - Unreleased

First public release of KOA Assistant with KOA 0.7.0, numbered like KOA Kit. The KOA files come from the package's
`00_COS_Core`, checked against its manifest.

### Added
- Declarative agent (manifest v1.9) with instructions and 8 skills: intake, resolve, evidence, gates, review, stages,
  change, reference. English and Vietnamese conversation starters.
- KOA files (workflow, chat router, packet schema and template, phase registry, module gates) inside the skills,
  checked by hash.
- `koa-stages`: guide and acceptance checklist for each stage S00-S15, with what Copilot does and what people do.
- `koa/spec/koa.yaml`: KOA as data (workflow, tiers, stages, phases, modules, gates, registries) and the COMPACT_V3 schema.
- Tools to build the skills, run the offline checks, clean the KOA core for SharePoint and make skill ZIPs; CI runs the
  checks on every pull request.
- Setup and usage guides with prompt templates for twelve use cases, and design notes, in English and Vietnamese; the KOA operating manual in Vietnamese.
