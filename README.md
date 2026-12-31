# KOA Assistant for Microsoft 365 Copilot

[![CI](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.7.0-informational.svg)](CHANGELOG.md)

**Work in Microsoft 365 Copilot the KOA way: one canonical source, every claim traced to evidence, gates that never
pass without a run, and people deciding.**

[English](README.md) · [Tiếng Việt](README.vi.md) · Version 0.7.0 · [Apache 2.0](LICENSE) · [Docs](#documentation)

KOA Assistant is a declarative agent for Microsoft 365 Copilot that follows **KOA**, the Knowledge Orchestration &
Assurance Framework. It turns a request into a COMPACT_V3 work packet, picks the task tier and the KOA stages it
needs, reads your project documents from SharePoint, and prepares the records that people sign: traces, gate status,
review packages, change requests and release checklists.

> [!NOTE]
> KOA Assistant is a personal project, not made or endorsed by Microsoft. The app package passes its offline checks
> against Microsoft's schemas, but the agent has not yet been tried in a real tenant; see [OPEN.md](OPEN.md).

## Why KOA Assistant

- **KOA built in.** The KOA workflow, chat router, packet schema, phase registry and module gates ship inside the
  agent, copied from the KOA package and checked by hash.
- **No claim without a source.** Every answer marks each claim VERIFIED, FROM_SOURCE, REPORTED or INFERENCE and ends
  with Evidence, Open and Next decision.
- **Honest gates.** A gate is PASS only when a check really ran with evidence; otherwise NOT_RUN, OPEN or HOLD.
- **People decide.** The agent never approves, releases or changes files; it prepares the record and names who decides.
- **Your data stays yours.** It reads only the SharePoint location you give it, as the signed-in user. No project or
  customer data is in this repo.

## Install

**You need:** a Microsoft 365 tenant with Copilot where agents are allowed (ask your admin), and a SharePoint location
for your project documents.

**Path A, Agents Toolkit** (admins and developers; needs Node.js, Python 3.10+ and custom app upload):

```bash
git clone https://github.com/tranquangkb/KOA-M365-Agent && cd KOA-M365-Agent
cp env/.env.dev.sample env/.env.dev             # set KOA_KNOWLEDGE_URL to your SharePoint path
export TEAMSFX_AGENT_SKILLS=true                # skills support in Agents Toolkit
npm install -g @microsoft/m365agentstoolkit-cli
python tools/check_package.py                   # offline checks; exit code 0 means the package is complete
atk auth login m365 && atk provision --env dev
```

**Path B, Agent Builder** (nothing to install in Copilot): run `python tools/make_skill_zips.py`, then create the agent
in Copilot under **Agents & Skills**, paste `appPackage/instruction.txt`, add your SharePoint location and upload the
eight skill ZIPs.

Every step, the admin checks, Windows commands and removal: [docs/setup.md](docs/setup.md).

**Check it worked:** open https://m365.cloud.microsoft/chat, pick **KOA Assistant** and ask "List the KOA skills you
have." It should name eight skills.

## How it works

The agent picks a tier from the KOA chat router, then runs only the stages that tier needs:

| Tier | For | Stages |
|---|---|---|
| T0 | Greeting, thanks | S00, S01, S15 |
| T1 | One bounded question or task | S00, S01, S02, S05, S08, S10, S13, S15 |
| T2 | Analysis, review, an artifact | S00-S02, S04-S08, S10-S13, S15 |
| T3 | Send, delete, publish, deploy, change access | S00-S04, S07-S15 (people and runners do the change) |

**Request → COMPACT_V3 packet → sources and trace → gates selected → checklist per stage → record for the person who
decides**

Ready-to-copy prompts for twelve use cases are in [docs/usage.md](docs/usage.md#prompt-templates).

## What's inside

| Part | Count | Where |
|---|---|---|
| Core instructions | 1, under Microsoft's 8,000-character limit | `appPackage/instruction.txt` |
| Skills | 8: intake, resolve, evidence, gates, review, stages, change, reference | `appPackage/skills/` |
| KOA files, checked by hash | 5: workflow, chat router, packet schema and template, phase registry | `appPackage/skills/koa-reference/core/`, `koa/spec/core-files.json` |
| KOA as data | workflow, tiers, S00-S15, P00-P15, K00-K14, gates, registries | `koa/spec/koa.yaml` |
| Tools | build skills from the spec, offline checks, clean KOA core for SharePoint, skill ZIPs | `tools/` |
| Offline checks | 67, including Microsoft's JSON schemas | `python tools/check_package.py --schemas <dir>` |

## Updating

Change files in a pull request; CI runs the checks. Raise `version` in `appPackage/manifest.json` and `koa/spec/koa.yaml`,
add a CHANGELOG entry, then provision again (path A) or upload the changed skills again (path B). When KOA changes, update `koa/spec/`
and the files in `skills/koa-reference/core/` from the new package, then run `python tools/build_reference.py`.
Details: [docs/setup.md](docs/setup.md#9-update).

## Documentation

| Need | File |
|---|---|
| Set it up: admin checks, Agents Toolkit, Agent Builder, SharePoint, removal | [docs/setup.md](docs/setup.md) |
| Use it: tiers, examples, prompt templates for each use case | [docs/usage.md](docs/usage.md) |
| How it is built: where KOA lives, skills, gate ids, versions, relation to KOA Kit | [docs/design.md](docs/design.md) |
| Operating manual for KOA itself (Vietnamese) | [docs/vi/manual.md](docs/vi/manual.md) |
| What is not settled or not tested yet | [OPEN.md](OPEN.md) |
| Privacy and security | [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md) |

Related: [KOA Kit for Claude Code](https://github.com/tranquangkb/KOA-Claude-Kit) carries KOA's knowledge layer into
Claude Code, where gates run as commands.

## Contributing

`main` takes changes only through pull requests that pass CI. Read [CONTRIBUTING.md](CONTRIBUTING.md) first; report
security problems privately as [SECURITY.md](SECURITY.md) says. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[Apache License 2.0](LICENSE). You may use, change and share it, also commercially, if you keep the license and the
[NOTICE](NOTICE) file and say which files you changed. Copyright 2026 Quang Xuân Trần.
