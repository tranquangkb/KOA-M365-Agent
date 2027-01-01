# Changelog

All notable changes to KOA Assistant for Microsoft 365 Copilot. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/).
`version` in `appPackage/manifest.json` is the version of the app.

## [Unreleased]

Shorter, standard answers, standard project knowledge and document control, after three months of real use showed
long, over-detailed output that was hard to send to managers; a guard layer for Claude Code; one KOA standard shared
with KOA Kit; and a workflow per project from a BPMN 2.0 file.

### Added
- Three output modes in the response contract, the agent instruction and the koa-intake skill: **Brief** for managers
  and customers (at most 250 words, conclusion and status first, decision needed, 3-5 key points, up to 3 risks, next
  step, no internal ids), **Working** by default (at most 400 words, answer first, at most 3 open items, one status
  line) and **Audit** (the full frame, when asked or for T3).
- Writing rules after ISO 24495-1 (plain language): each fact once, short sentences, the result rather than the
  process, status labels in words in a Brief.
- Four output document templates in `koa/templates/`, also in the koa-intake skill and added by `clean_core.py` to
  `00_COS_Core/11_Artifact_Contracts_Templates/output_templates/`: report brief (BLUF, Minto pyramid, RAG status),
  decision record (ADR), design note (ISO/IEC/IEEE 42010, arc42 short form) and work document (ISO/IEC/IEEE 15289
  information item types).
- Output quality gate: 14 pass/fail checks run before every answer and document; a failed check is revised; Brief and
  Working show one line `QA: passed n/14`, Audit shows the full table. Final QA in koa-review uses it.
- UC-13 prompt template: report for a manager. Two new evaluation prompts (Brief and Audit).
- `check_package.py`: checks for the new contract sections, the 13 gate checks, the templates and the standard-formats
  build.
- KOA Markdown knowledge standard for project knowledge packs (`koa/knowledge/KOA_KNOWLEDGE_STANDARD.md`), used when
  KOA is asked to create or update the package of an active project. It is the Markdown form of the package's project
  knowledge standard 3.0.0: the same eight sections under `10_KOA_Standard_Knowledge/`, one Markdown file per item
  with YAML front matter (id, type, title, project, status, version, owner, updated, sources, trace links), fixed
  headings for 11 types (profile, requirement, decision, rule, flow, api, data, component, test, evidence, glossary),
  `[[ID]]` links and `trace_up` along the change chain, an index and registers as Markdown tables, and JSON only as
  generated `_machine/` companions.
- 20 templates in `koa/knowledge/templates/` and a made-up example pack (`Clinic_Booking_Demo`, no real data).
- `tools/check_knowledge.py`: 12 pack checks (KC-01 to KC-12); `--write` rebuilds the index and trace matrix,
  `--write-machine` the JSON companions, `--terms` looks for private terms. CI runs it on the example pack.
- The response contract and the koa-evidence skill tell KOA to write packs in this standard and apply the pack checks
  and the output quality gate. `clean_core.py` adds the standard and templates to
  `00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md/` (new files; existing packs untouched).
- UC-14 prompt template; memory prompt 3 points to the standard.
- Document control for every document KOA produces or revises (section 7 of the knowledge standard and the response
  contract): front matter with id `DOC-nnn`, kind, version, status (DRAFT, IN_REVIEW, APPROVED, SUPERSEDED,
  WITHDRAWN), owner, approver and date, change reason, `based_on` item versions (`RUL-002@0.1.0`), source documents,
  supersedes and superseded-by; one file per version (`DOC-nnn_v<version>_<name>.md`); a revision history table.
  Approved versions are never edited in place and old versions are kept.
- Document traceability in packs: `05_Artifacts/DOCUMENT_REGISTER.md` (every version with a content hash) and
  `03_Traceability/DOCUMENT_TRACE.md` (which document versions use each item; CURRENT, STALE or HISTORICAL). A changed
  item flags the documents built on its old version as STALE; koa-change lists them.
- `check_knowledge.py` KC-13 to KC-15: document fields and revision history, version rules (one approved version, no
  edit in place, no deleted version, even after `--write`), trace links, stale documents and current registers. The
  four output templates and three new knowledge templates carry document control; the example pack has three document
  versions. Output quality gate check 14 is document control. UC-15 prompt template; memory prompt 2 adds the rule.
  `check_package.py`: 119 checks.

- Guard layer for Claude Code working in this repo, modeled on KOA Kit: `.claude/settings.json` with permissions and
  hooks; `.claude/hooks/block_protected.py` (PreToolUse) blocks edits to locked paths (`.claude/protected-paths.txt`: `.claude/`, workflows, CODEOWNERS, `CLAUDE.md`, LICENSE, NOTICE,
  `koa/spec/`, `koa/contract/KOA_RESPONSE_CONTRACT.md`, `appPackage/skills/koa-reference/core/`), deleting, moving
  or renaming files under no-delete paths (`.claude/no-delete-paths.txt`: any `00_COS_Core/` folder, `koa/`,
  `appPackage/skills/`) unless listed with a reason in `.claude/approved-deletions.txt`, pushes to main, force
  pushes, merges, tags and releases; `.claude/hooks/gate_on_stop.py` (Stop, SubagentStop) blocks stopping while the
  offline checks fail, at most 3 rounds.
- `CLAUDE.md` with the owner's rules and the checks to run; `.claude/README.md`.
- CI job GT-GUARD (`.github/workflows/guard.yml`, `tools/check_guard.py`): a pull request that changes a locked path
  or deletes a protected file fails until the owner adds the label `protected-change-approved`. Read-only, no
  secrets; no `claude.yml`.
- `check_package.py` tests the hook on sample calls, an approved deletion and GT-GUARD on sample changes (125 checks).
- One KOA standard shared with KOA Kit (Claude Code): the knowledge standard and its templates, the example pack,
  `check_knowledge.py`, `koa_bpmn.py`, the four output templates and five sections of the response contract (output
  modes, writing rules, document templates, quality gate, document control) are the same, file for file, in both
  repositories. `koa-shared.json` records them with their hashes, and `tools/check_shared.py` (also in CI) fails when
  one changed in a single repository; `--other <checkout>` compares the two.
- A workflow per project, drawn in BPMN 2.0 (section 8 of the knowledge standard): `00_Project_Profile/WORKFLOW.bpmn`
  is the source, `WORKFLOW.md` is its step table (step, owner lane, inputs, outputs, branch conditions), generated by
  `check_knowledge.py --write`, and `07_Assurance/WORKFLOW_LOG.md` records each step. Approval steps are tasks marked
  `koa:approval="true"`. KOA follows the file: it does only the current step, stops at approval steps for the role in
  the lane and says what comes next (response contract, UC-16). It is not a BPMN engine. Made-up example workflow and
  log in the example pack; templates `KOA_KN_WORKFLOW.md` and `KOA_KN_WORKFLOW_LOG.md`.
- Flows can be drawn in BPMN 2.0 too (`FLW-nnn_<name>.bpmn`); VERIFIED and APPROVED flows must be. The example flow
  FLW-001 has its diagram.
- `tools/koa_bpmn.py` reads a BPMN 2.0 file, checks the drawing rules (after the BPMN 2.0.2 specification, ISO/IEC
  19510, and bpmnlint: start and end events, a lane or pool for every task, verb-and-noun task names, conditions on
  split flows, connected flows, a diagram for modelling tools), writes the step table and finds the current step from
  the log. It reads no DOCTYPE or entities.
- Quotes: VERIFIED and APPROVED requirements, decisions, rules, flows, APIs, data and components quote the words of
  their source (`quotes`), as KOA Kit already required. When a source file can be read, the checker looks for each
  quote in it and compares its SHA-256 with the source register. The example pack includes one made-up source file.
- `check_knowledge.py` checks KC-16 (BPMN rules), KC-17 (step tables match their BPMN files), KC-18 (quotes present),
  KC-19 (quotes found, sources unchanged) and KC-20 (the workflow log keeps the order and records approvals only by
  the lane's role); `--sources-root` adds a folder where sources are looked up. It runs without PyYAML too (KOA Kit
  has no third-party packages), reading the front matter the same way.

### Changed
- The answer frame (header line and seven closing parts) is now the Audit frame, used only in Audit mode; empty parts
  are left out instead of written as "none".
- Tier by risk and output, not by the verb: reporting, summarizing or checking one subject with no new artifact is T1.
  Stages, packets and gate statuses are worked through internally and shown only in Audit mode.
- Security risks: top three, one line each, in a Brief; the full list in Working and Audit modes.
- `clean_core.py` builds the KOA folder in standard formats only: `00_COS_Core` keeps Markdown, JSON and YAML, and
  every other core file (scripts, CSV, Excel, text, logs, ZIP, Word) is kept only as its Markdown version, which then
  holds the content. Approved by the framework owner on 2026-12-31 so Copilot reads the folder reliably.
  `KOA_CLEAN_MANIFEST.json` lists each such file under `removed_non_standard` with its path, type, original SHA-256
  and Markdown version. `--keep-all-formats` keeps the originals as well. The package ZIP is not changed.
- Reading the KOA folder (response contract): a Markdown version stands in for a file left out of the build; a JSON
  or YAML file stays authoritative over its Markdown version.
- Memory prompts 2 and 3 (setup 1.3): prompt 2 sets the output modes and the quality gate instead of the fixed frame;
  prompt 3 points to the templates.
- A CANDIDATE item that cannot name its trace link yet may leave `trace_up` empty when `open_items` says so (KC-06).
- The document templates section of the response contract names where the templates are for both the agent and KOA
  Kit. The check count is 130.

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
