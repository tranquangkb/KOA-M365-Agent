# Changelog

All notable changes to KOA Assistant for Microsoft 365 Copilot. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/).
`version` in `appPackage/manifest.json` is the version of the app.

## [Unreleased]

## [0.7.0] - 2026-12-31

First public release of KOA Assistant, with KOA 0.7.0, numbered like KOA Kit. The KOA files come from the package's
`00_COS_Core`, checked against its manifest. Tried in a real Microsoft 365 tenant.

### Added
- Two ways to use KOA in Microsoft 365 Copilot. **Path A, Copilot Chat + memory (main):** a clean KOA folder in
  OneDrive and three memory prompts (names and authority, how to work, where KOA lives), so KOA applies in every
  Copilot Chat session with nothing to install. **Path B, the KOA Assistant agent:** a declarative agent (manifest
  v1.9) with instructions and 8 skills (intake, resolve, evidence, gates, review, stages, change, reference) and
  English and Vietnamese conversation starters, for work that needs the full frame and gates.
- KOA operating rules: KOA as default authority (COS only for comparison, regression, replay, audit or lineage; KORA
  not a baseline), baseline by role and exact hash, baseline, delta, stage, scope, evidence and gates identified before
  work, no generating or promoting on OPEN or HOLD inputs, access problems reported, change propagation
  Decision/CR -> Business rule -> Flow -> API -> Data -> Source -> Test -> Evidence.
- Answer frame for T1-T3 answers: header with tier, stages, gates, baseline and status; closing parts Confirmed,
  Candidates, Assumptions, Open items, Blockers, Evidence, Next steps. Dates compared with today; a Security risks
  section in every architecture, design, migration or integration answer.
- `koa/contract/KOA_RESPONSE_CONTRACT.md`: the operating rules and answer frame as one document, put into the clean
  KOA folder for path A and kept identical to the `koa-intake` skill by the checks.
- `tools/clean_core.py`: builds the clean KOA folder. Keeps every file in `00_COS_Core` and replaces private words and
  e-mail addresses in place (also inside Excel, Word and ZIP files); deletes a core file only with the owner's approval
  and a reason; adds a Markdown version next to each non-Markdown file; keeps the three root folders and writes
  `KOA_CLEAN_MANIFEST.json`.
- KOA files (workflow, chat router, packet schema and template, phase registry, module gates) inside the skills,
  checked by hash; `koa-stages` guide and acceptance checklist for each stage S00-S15; `koa/spec/koa.yaml` with KOA as
  data and the COMPACT_V3 schema.
- Tools to build the skills, run 70 offline checks (including Microsoft's JSON schemas) and make skill ZIPs; CI runs
  the checks on every pull request. Twelve eval prompts.
- Setup and usage guides with prompt templates for twelve use cases, and design notes, in English and Vietnamese; the
  KOA operating manual in Vietnamese.

[Unreleased]: https://github.com/tranquangkb/KOA-M365-Agent/compare/V0.7.0...HEAD
[0.7.0]: https://github.com/tranquangkb/KOA-M365-Agent/releases/tag/V0.7.0
