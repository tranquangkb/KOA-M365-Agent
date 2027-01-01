# KOA Assistant for Microsoft 365 Copilot

[![CI](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.7.0-informational.svg)](CHANGELOG.md)

**Work in Microsoft 365 Copilot the KOA way: one canonical source, every claim traced to evidence, gates that never
pass without a run, and people deciding.**

[English](README.md) · [Tiếng Việt](README.vi.md) · Version 0.7.0 · [Apache 2.0](LICENSE) · [Docs](#documentation)

KOA Assistant brings **KOA**, the Knowledge Orchestration & Assurance Framework, into Microsoft 365 Copilot. KOA
turns a request into a COMPACT_V3 work packet, picks the task tier and the stages it needs, traces every claim to a
source, and prepares the records that people sign: traces, gate status, review packages, change requests and
release checklists.

There are two ways to run it:

- **A. Copilot Chat + memory (main).** Put the KOA files in your OneDrive and save three memory prompts. KOA then
  applies in every Copilot Chat session, with nothing to install.
- **B. KOA Assistant agent (optional).** A declarative agent built from this repo, with KOA's rules, output modes,
  quality gate, stage checklists and gates fixed in its instructions and skills. It runs when you pick it or @mention it.

> [!NOTE]
> KOA Assistant is a personal project, not made or endorsed by Microsoft.

## Why KOA Assistant

- **KOA wherever you chat.** With memory, Copilot Chat applies KOA in every session; the agent adds the full workflow,
  chat router, packet schema, phase registry and module gates, copied from the KOA package and checked by hash.
- **Short answers for the reader.** Three output modes: Brief for managers (one page, conclusion first, no internal
  ids), Working by default (at most 400 words), Audit with the full record. Documents follow four templates based on
  BLUF, ADR, ISO/IEC/IEEE 42010 and 15289, written in plain language (ISO 24495-1).
- **Project knowledge in one standard.** When KOA builds the knowledge pack of an active project, it writes Markdown
  items with fixed front matter and headings, linked along KOA's change chain, each verified item quoting its source,
  and a checker validates the pack. The same standard and checker are in [KOA Kit](https://github.com/tranquangkb/KOA-Claude-Kit)
  for Claude Code, file for file.
- **A workflow per project, from a BPMN file.** Each project can draw its own workflow in BPMN 2.0 (bpmn.io, Camunda
  Modeler). KOA reads the step table generated from it, does only the current step, stops at approval steps for the
  named role and says what comes next. It follows the file; it is not a BPMN engine.
- **Documents under version control.** Every document has an id, a version, a status and the item versions it is built
  on. A revision is a new version, approved versions are never edited, and a changed item flags its documents stale.
- **Checked before it is sent.** Every answer passes a 14-check output quality gate; you see one line, `QA: passed 14/14`.
- **No claim without a source.** Each claim is marked VERIFIED, FROM_SOURCE, REPORTED or INFERENCE (in words in a Brief).
- **Honest gates.** A gate is PASS only when a check really ran with evidence; otherwise NOT_RUN, OPEN or HOLD.
- **People decide.** The agent never approves, releases or changes files; it prepares the record and names who decides.
- **Your data stays yours.** It reads only the SharePoint location you give it, as the signed-in user. No project or
  customer data is in this repo.

## Install

**A. Copilot Chat + memory** (no admin needed if memory is on in your tenant):

1. Build a clean KOA folder (same three root folders, projects left out, standard formats md, json and yaml only)
   and upload it to your OneDrive:
   `python tools/clean_core.py KOA.zip KOA_core --terms my-terms.txt`
2. In Copilot Chat, send the three memory prompts in [docs/setup.md](docs/setup.md#13-save-koa-in-copilot-memory)
   (names and authority, how to work, where KOA lives), with your folder path and package hash filled in.
3. Ask "What do you remember about KOA?" to check, then use the [prompt templates](docs/usage.md#prompt-templates).

**B. KOA Assistant agent** (needs custom app upload, or Agent Builder with skills):

```bash
git clone https://github.com/tranquangkb/KOA-M365-Agent && cd KOA-M365-Agent
cp env/.env.dev.sample env/.env.dev             # set KOA_KNOWLEDGE_URL to your SharePoint or OneDrive path
export TEAMSFX_AGENT_SKILLS=true                # skills support in Agents Toolkit
npm install -g @microsoft/m365agentstoolkit-cli
python tools/check_package.py                   # offline checks; exit code 0 means the package is complete
atk auth login m365 && atk provision --env dev
```

Without Agents Toolkit, run `python tools/make_skill_zips.py` and build the agent in Copilot under **Agents & Skills**:
paste `appPackage/instruction.txt`, add your KOA folder and upload the eight skill ZIPs. Check it by picking
**KOA Assistant** and asking "List the KOA skills you have."

Every step, admin checks, Windows commands and removal: [docs/setup.md](docs/setup.md).

## How it works

KOA picks a tier from its chat router, then runs only the stages that tier needs:

| Tier | For | Stages |
|---|---|---|
| T0 | Greeting, thanks | S00, S01, S15 |
| T1 | One bounded question or task | S00, S01, S02, S05, S08, S10, S13, S15 |
| T2 | Analysis, review, an artifact | S00-S02, S04-S08, S10-S13, S15 |
| T3 | Send, delete, publish, deploy, change access | S00-S04, S07-S15 (people and runners do the change) |

**Request → COMPACT_V3 packet → sources and trace → gates selected → checklist per stage → record for the person who
decides**

Ready-to-copy prompts for fifteen use cases are in [docs/usage.md](docs/usage.md#prompt-templates).

## What's inside

| Part | Count | Where |
|---|---|---|
| Core instructions | 1, under Microsoft's 8,000-character limit | `appPackage/instruction.txt` |
| Skills | 8: intake, resolve, evidence, gates, review, stages, change, reference | `appPackage/skills/` |
| KOA files, checked by hash | 5: workflow, chat router, packet schema and template, phase registry | `appPackage/skills/koa-reference/core/`, `koa/spec/core-files.json` |
| KOA as data | workflow, tiers, S00-S15, P00-P15, K00-K14, gates, registries | `koa/spec/koa.yaml` |
| KOA response contract | operating rules, output modes, writing rules, quality gate and audit frame for both paths; added to your KOA folder by `clean_core.py` | `koa/contract/KOA_RESPONSE_CONTRACT.md` |
| Output templates | report brief, decision record, design note, work document; in the koa-intake skill and your KOA folder | `koa/templates/` |
| Knowledge standard | Markdown project knowledge packs: front matter, headings by type, trace links, quotes from sources, BPMN 2.0 workflows and flows, templates, a made-up example pack, `tools/check_knowledge.py` and `tools/koa_bpmn.py` | `koa/knowledge/` |
| Shared with KOA Kit | the files above that KOA Kit uses too, with their hashes; `tools/check_shared.py` checks them | `koa-shared.json` |
| Tools | build skills from the spec, offline checks, clean KOA build for OneDrive or SharePoint, skill ZIPs | `tools/` |
| Offline checks | 130, including Microsoft's JSON schemas | `python tools/check_package.py --schemas <dir>` |

## Updating

Change files in a pull request; CI runs the checks. Raise `version` in `appPackage/manifest.json` and `koa/spec/koa.yaml`,
add a CHANGELOG entry, then provision the agent again or upload the changed skills again (path B). When KOA changes, update `koa/spec/`
and the files in `skills/koa-reference/core/` from the new package, then run `python tools/build_reference.py`.
Details: [docs/setup.md](docs/setup.md#29-update). For path A, send prompt 3 again when the folder or hash changes.

Claude Code in this repo follows [CLAUDE.md](CLAUDE.md) and the guard layer in [.claude/](.claude/README.md): hooks
block deleting KOA core files without the owner's approval, changes to locked files (spec, response contract, KOA
copies, settings, workflows), pushes to main, merges, tags and releases. In pull requests, the CI job GT-GUARD needs
the owner's label `protected-change-approved` for locked-path changes and protected deletions.

## Documentation

| Need | File |
|---|---|
| Set it up: Copilot Chat + memory, or the agent with Agents Toolkit or Agent Builder | [docs/setup.md](docs/setup.md) |
| Use it: tiers, examples, prompt templates for each use case | [docs/usage.md](docs/usage.md) |
| How it is built: where KOA lives, skills, gate ids, versions, relation to KOA Kit | [docs/design.md](docs/design.md) |
| Operating manual for KOA itself (Vietnamese) | [docs/vi/manual.md](docs/vi/manual.md) |
| Privacy and security | [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md) |

Related: [KOA Kit for Claude Code](https://github.com/tranquangkb/KOA-Claude-Kit) carries KOA's knowledge layer into
Claude Code, where gates run as commands.

## Contributing

`main` takes changes only through pull requests that pass CI. Read [CONTRIBUTING.md](CONTRIBUTING.md) first; report
security problems privately as [SECURITY.md](SECURITY.md) says. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[Apache License 2.0](LICENSE). You may use, change and share it, also commercially, if you keep the license and the
[NOTICE](NOTICE) file and say which files you changed. Copyright 2026 Quang Xuân Trần.
