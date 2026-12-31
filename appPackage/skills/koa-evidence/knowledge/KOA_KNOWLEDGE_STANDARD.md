# KOA knowledge standard (Markdown)

Version 0.7.0. Status: CANDIDATE until the framework owner approves it.

Use it when KOA is asked to create or update the knowledge package (pack) of an active project in
`01_Active_Projects`. It is the Markdown form of the package's project knowledge standard
(`00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_v3.0.0/`, COSK3-PROJECT-KNOWLEDGE-STANDARD-3.0.0):
it keeps the same eight sections and controls and writes them as Markdown, so people and Copilot read the same
files. Existing packs are not changed or deleted; a new or updated pack is written next to them (copy-on-write).

`tools/check_knowledge.py` checks a pack against this standard.

## 1. Principles

- **Markdown is the source.** Every knowledge item is a Markdown file with YAML front matter. JSON or YAML copies are
  only machine-readable companions, generated from the Markdown in `_machine/`, never edited by hand.
- **One item, one file, one id.** Each fact lives in one place; other files link to it by id.
- **No claim without a source.** A VERIFIED or APPROVED item names its sources; each source is in the source register
  with its location and SHA-256 or another immutable identifier.
- **Honest status.** Missing input stays an open item; nothing becomes VERIFIED or APPROVED without evidence and the
  named role.
- **Project isolation.** A pack holds one project's knowledge. Reuse in another project goes through a lessons or
  applicability record, never a copy.

## 2. Pack layout

```text
01_Active_Projects/<Project>/10_KOA_Standard_Knowledge/
  00_INDEX.md                              every item: id, type, status, title, file
  00_Project_Profile/PROJECT_PROFILE.md    profile (PRJ)
  01_Source_Evidence/SOURCE_REGISTER.md    sources (SRC) in a table
  01_Source_Evidence/EVD-*.md              evidence items
  02_Knowledge/REQ-*.md RUL-*.md FLW-*.md API-*.md DAT-*.md CMP-*.md
  02_Knowledge/GLOSSARY.md                 terms (GLO)
  03_Traceability/TRACE_MATRIX.md          the trace links, one row per link
  03_Traceability/DOCUMENT_TRACE.md        which document versions use which items (CURRENT, STALE)
  04_Decisions_Risks_Gaps/DEC-*.md         decisions and change requests (ADR form)
  04_Decisions_Risks_Gaps/RAID_REGISTER.md risks, assumptions, issues, dependencies
  04_Decisions_Risks_Gaps/GAP_REGISTER.md  gaps and unknowns
  05_Artifacts/ARTIFACT_REGISTER.md        produced artifacts (ART)
  05_Artifacts/DOCUMENT_REGISTER.md        every version of every document (DOC)
  05_Artifacts/documents/DOC-*_v*.md       documents, one file per version
  06_Lessons_Reuse/LESSONS.md              lessons and applicability (LSN)
  07_Assurance/TST-*.md                    tests
  07_Assurance/GATE_RESULTS.md             gate results
  07_Assurance/REVIEW_REPORT.md            review record
  _machine/<id>.json                       optional companions, generated
```

The eight numbered sections are those of the package standard. File names start with the item id, then an optional
short name: `RUL-003_booking-window.md`.

## 3. Front matter

Every item file and register starts with YAML front matter between `---` lines.

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | type prefix and number, e.g. `RUL-003`; unique in the pack |
| `type` | yes | one of the types in section 4 |
| `title` | yes | short name, plain words |
| `project` | yes | the project folder name |
| `status` | yes | CANDIDATE, VERIFIED, APPROVED, SUPERSEDED or STALE (KOA knowledge states) |
| `version` | yes | version of this item, `MAJOR.MINOR.PATCH` |
| `owner` | yes | the role that owns the item |
| `updated` | yes | date of the last change, `YYYY-MM-DD` |
| `sources` | for VERIFIED and APPROVED | source ids (`SRC-…`) from the source register |
| `trace_up` | by type (section 5) | ids of the items this one comes from |
| `verified_by` | no | test ids (`TST-…`) |
| `evidence` | tests: for VERIFIED and APPROVED | evidence ids (`EVD-…`) |
| `module` | no | the project module or component it belongs to |
| `lifecycle_phases` | no | `COSK3-P00` … `COSK3-P15` |
| `approved_by`, `approved_on` | for APPROVED | role and date of the approval |
| `supersedes`, `superseded_by` | `superseded_by` for SUPERSEDED | ids |
| `open_items` | no | missing inputs or questions, one line each, with owner |

Registers (`type: register`) need `id`, `type`, `title`, `project`, `status`, `version`, `owner`, `updated`; their
rows carry the ids.

## 4. Types and headings

Each item file has these second-level headings, in this order. Write "None." under a heading with nothing in it.

| Type | Prefix | Folder | Headings |
|---|---|---|---|
| profile | PRJ | 00_Project_Profile | Summary, Scope, Lifecycle phases, Stakeholders, Constraints, Open items |
| requirement | REQ | 02_Knowledge | Statement, Rationale, Acceptance criteria, Open items |
| decision | DEC | 04_Decisions_Risks_Gaps | Context, Options, Decision, Consequences, Open items |
| rule | RUL | 02_Knowledge | Purpose, Scope, Rule, Exceptions, Open items |
| flow | FLW | 02_Knowledge | Purpose, Trigger, Steps, Outcomes, Open items |
| api | API | 02_Knowledge | Purpose, Endpoint, Request, Response, Errors, Open items |
| data | DAT | 02_Knowledge | Purpose, Fields, Constraints, Lifecycle, Open items |
| component | CMP | 02_Knowledge | Purpose, Location, Interfaces, Open items |
| test | TST | 07_Assurance | Objective, Preconditions, Steps, Expected result, Result, Open items |
| evidence | EVD | 01_Source_Evidence | What it shows, How it was produced, Result, Limits |
| glossary | GLO | 02_Knowledge | Terms |

A decision covers a change request too: say so in its title (`DEC-007 Change request: …`).

## 5. Trace links

KOA's change chain is Decision/CR -> Business rule -> Flow -> API -> Data -> Source -> Test -> Evidence. In a pack,
each item points up the chain with `trace_up`, tests point to evidence with `evidence`, and items point to their tests
with `verified_by`.

| Type | `trace_up` may point to | Must have one |
|---|---|---|
| requirement | decision | no |
| decision | requirement, decision | no |
| rule | requirement, decision | yes |
| flow | rule, requirement | yes |
| api | flow, rule | yes |
| data | api, flow, rule | yes |
| component | api, data, flow | yes |
| test | requirement, rule, flow, api, data, component | yes |
| evidence | test | yes |
| profile, glossary | none | no |

In the text, refer to an item as `[[RUL-003]]`. `TRACE_MATRIX.md` lists every link (from, relation, to);
`tools/check_knowledge.py --write` rebuilds it and `00_INDEX.md`.

## 6. Registers

Registers are Markdown tables. The first column is the row id.

| Register | Ids | Columns |
|---|---|---|
| SOURCE_REGISTER.md | SRC | Id, Title, Location, SHA-256 or identifier, Access, Date |
| RAID_REGISTER.md | RSK, ASM, ISS, DEP | Id, Kind, Description, Level, Owner, Status |
| GAP_REGISTER.md | GAP | Id, Gap, Impact, Owner, Status |
| ARTIFACT_REGISTER.md | ART | Id, Artifact, Location, SHA-256, Status, Trace |
| LESSONS.md | LSN | Id, Lesson, Applies to, Promotion status |
| GATE_RESULTS.md | (gate id) | Gate, Subject, Status, Evidence, Date |
| DOCUMENT_REGISTER.md | (DOC id, version) | Document, Version, Status, Title, File, Content SHA-256, Based on |
| DOCUMENT_TRACE.md | (item, document) | Item, Item version, Document, Document version, Trace status |
| REVIEW_REPORT.md | none | front matter and the headings Subject, Reviewer, Findings, Conclusion |

A source needs a location (package-relative path or immutable external identifier) and a SHA-256 (64 hex
characters) or a stated identifier. A source that cannot be opened has Access `NO_ACCESS` and stays an open item.

## 7. Documents: traceability and versions

A document is anything KOA writes for people to read or approve: a report, a decision record, a design note, a plan,
a specification, a review record. Knowledge items hold the facts; documents are built from them.

**Files.** Every version is its own file in `05_Artifacts/documents/`, named `DOC-007_v1.2.0_<short-name>.md`.
Versions follow `MAJOR.MINOR.PATCH`: MAJOR for a change in meaning or scope, MINOR for added content, PATCH for
wording.

**Front matter.**

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | `DOC-nnn`, the same for every version of the document |
| `type` | yes | `document` |
| `doc_kind` | yes | report-brief, decision-record, design-note, work-document or other (the output templates) |
| `title`, `project`, `owner`, `updated` | yes | as for items |
| `version` | yes | this version |
| `status` | yes | DRAFT, IN_REVIEW, APPROVED, SUPERSEDED or WITHDRAWN |
| `change_reason` | yes | why this version exists, in one line |
| `based_on` | yes | the knowledge items it is built on, each with the version used: `RUL-002@0.1.0` |
| `source_docs` | no | source ids (`SRC-…`) and other documents (`DOC-004@2.0.0`) it draws on |
| `approver`, `approved_on` | for APPROVED | role and date of the approval |
| `supersedes`, `superseded_by` | `superseded_by` for SUPERSEDED | other versions of the same document: `DOC-007@1.1.0` |

**Revision history.** The last heading of every version is `## Revision history`, a table with the columns Version,
Date, Author, Change, Approved by, and a row for every version up to this one.

**Rules.**
- An APPROVED, SUPERSEDED or WITHDRAWN version is never edited in place. To change it, copy it to a new version,
  change the copy and set `supersedes`. When the new version is approved, set the old one to SUPERSEDED with
  `superseded_by`; only `status`, `superseded_by` and `updated` may change on an old version.
- Old versions are kept, never deleted.
- At most one version of a document is APPROVED at a time; the latest version is never SUPERSEDED.
- `DOCUMENT_REGISTER.md` lists every version with a content hash. `tools/check_knowledge.py --write` keeps the hash
  recorded when a version became APPROVED, so an edit in place or a deleted version fails the checks.

**Traceability and impact.** `based_on` links a document version to the exact item versions it used.
`DOCUMENT_TRACE.md` shows the reverse view: for each item, the document versions that use it. When an item gets a new
version, every DRAFT, IN_REVIEW or APPROVED document built on the old version is STALE: make a new document version
that uses the new item version, or record why it still holds. SUPERSEDED and WITHDRAWN versions are HISTORICAL.

A document written outside a pack (an answer saved as a file) carries the same front matter and revision history; its
`based_on` names the sources or items it used.

## 8. Pack checks

`tools/check_knowledge.py <pack>` runs these checks. Copilot cannot run it: when KOA writes a pack in Copilot, it
applies the same checks itself and reports them in the output quality gate line.

| # | Check |
|---|---|
| KC-01 | The eight sections, `00_INDEX.md` and the registers exist |
| KC-02 | Every Markdown file has front matter with the required fields and known values |
| KC-03 | Ids match their type prefix, are unique, and start the file name; files are in their type's folder |
| KC-04 | Each item has its type's headings in order |
| KC-05 | Every id in `trace_up`, `sources`, `verified_by`, `evidence`, `supersedes`, `superseded_by` and `[[…]]` exists |
| KC-06 | `trace_up` points only to allowed types, and types that need a link have one |
| KC-07 | VERIFIED and APPROVED items name sources; each source has a location and a SHA-256 or identifier |
| KC-08 | APPROVED items name `approved_by` and `approved_on`; SUPERSEDED items name `superseded_by` |
| KC-09 | A VERIFIED or APPROVED test names evidence |
| KC-10 | `00_INDEX.md` and `TRACE_MATRIX.md` match the items (rebuild them with `--write`) |
| KC-11 | Each `_machine/<id>.json` matches its item's front matter |
| KC-12 | No term from a private terms file appears (`--terms`, optional) |
| KC-13 | Documents have id, kind, version, status, change reason, `based_on`, the file name convention and a revision history covering every earlier version |
| KC-14 | Document versions: at most one APPROVED, superseded links to an existing later version, no approved version edited in place, no version deleted |
| KC-15 | Document links resolve, no live document is STALE, and `DOCUMENT_REGISTER.md` and `DOCUMENT_TRACE.md` are current |
