# Design

Back to [README](../README.md). [Tiếng Việt](vi/thiet-ke.md)

## Why a declarative agent

Microsoft offers several ways to give Copilot a custom agent: Agent Builder (in the Copilot app), Copilot Studio
(low-code, stored in the tenant), and declarative agents built with Microsoft 365 Agents Toolkit (files in a repo).
This repo uses the last one because every rule of the agent is a text file: changes go through pull requests, CI
checks them, and the history shows who changed what. That fits KOA's own rules (copy-on-write, review before
acceptance).

Copilot runs the agent with its own model and orchestrator. The repo only describes the agent: instructions,
knowledge locations, capabilities and skills.

## Where KOA lives in the agent

| Part | File | Why there |
|---|---|---|
| Purpose, 7 principles, status labels, limits | `appPackage/instruction.txt` | Always loaded; Microsoft caps it at 8,000 characters |
| Step-by-step procedures | `appPackage/skills/koa-*/SKILL.md` | Loaded when the task needs them; 8 skills (the maximum), each under 20,000 characters |
| Tables: tiers, stages, phases, modules, gates, flows | `skills/koa-reference/SKILL.md` and `catalog.md` | Generated from `koa/spec/koa.yaml` so the tables cannot drift |
| KOA files (workflow, router, packet template, phase registry, module gates) | `skills/koa-reference/core/` | Copied from the package (version label 0.7.0); `tools/check_package.py` checks their SHA-256 against `koa/spec/core-files.json` |
| Stage guide and checklists | `skills/koa-stages/SKILL.md` | Generated from the spec and `koa/agent/stage-roles.yaml` (what Copilot does and what people or runners do) |
| Project documents, and optionally a clean KOA core | SharePoint, via `KOA_KNOWLEDGE_URL` | Knowledge, not instructions: Microsoft treats knowledge sources as untrusted content |
| Hash of an uploaded file | Code Interpreter | Lets the agent compute a SHA-256 when the user gives it the bytes |

The instructions never live in SharePoint. Microsoft's guidance is the same: knowledge sources are not trusted
instruction content and can be blocked by its prompt-injection filters.

## Skills

| Skill | KOA part | Gives |
|---|---|---|
| koa-intake | S00-S03, COMPACT_V3 | Work packet, risk, authority decision |
| koa-resolve | K02 canonical resolution (proposed protocol) | One canonical file or NOT_RESOLVED / BLOCKED_CONFLICT |
| koa-evidence | S04-S06, K01-K05, flow F1 | Baseline, evidence set, knowledge records, trace chain |
| koa-gates | Stage gates, G00-G11, gate systems | selected_gates with honest status and where each runs |
| koa-review | S10-S12, K08 | Validation list, findings ledger, independence check |
| koa-stages | S00-S15 | Per-stage guide: actions, gate and pass condition, Copilot role, checklist |
| koa-change | S13-S14, K06, K13, flows F2 and F5 | Change request, reconciliation, release and rollback records |
| koa-reference | All ids | Reference tables (generated) |

## What the agent does not do

Copilot is a retrieval and orchestration surface, not a test runner (KOA Operational Reference, section A5). So:

- `run_gates.py`, `verify_package.py` and project tests run in a local or CI runner; the agent reads their reports
  and checks the subject hash;
- the agent never approves, accepts, releases or promotes; it prepares the record and names the role;
- the agent never writes to SharePoint or sends messages.

## Relation to KOA Kit for Claude Code

| | KOA Kit (Claude Code) | KOA Assistant (this repo) |
|---|---|---|
| Runs in | Claude Code on a developer machine and CI | Microsoft 365 Copilot |
| KOA part | Knowledge layer: sources with hashes, quotes checked, candidate -> approved, gate GT-KB | Whole method as guidance: intake, resolution, evidence, gates, review, change |
| Gates | Run as real commands (`run_gates.sh`) | Selected and reported; native gates run elsewhere |
| KOA data | `kb/` inside each project repo | KOA files in the skills; project documents in SharePoint |

## Three kinds of gate id

KOA uses the same numbers in three systems, so the agent always keeps the prefix:
`Kxx-Gyy` are module gates (each module has G01-G04, from `gates.csv`), `COSK3-Gxx` are registry gates (package
registry, CANDIDATE), and `G00`-`G11` are the execution gates of the architecture review (explanatory). `G08` and
`COSK3-G08` are different gates.

## Versions

Everything is version 0.7.0, numbered like KOA Kit: the app (`appPackage/manifest.json`), KOA in `koa/spec/koa.yaml`
and the CHANGELOG. `tools/check_package.py` checks that they agree. `koa/spec/core-files.json` lists where each KOA
file comes from in the package and which ones carry the 0.7.0 label.

## Limits checked by `tools/check_package.py`

From Microsoft's declarative agent manifest v1.9 and agent skills pages (December 2026): instructions up to 8,000
characters, name 100, description 1,000, up to 12 conversation starters, disclaimer up to 500, up to 8 skills, skill
instructions up to 20,000 characters, folder depth up to 3, up to 350 skill files, app package up to 10 MB. With
`--schemas` it also validates both manifests against the JSON schemas bundled with Agents Toolkit CLI 1.1.19.
