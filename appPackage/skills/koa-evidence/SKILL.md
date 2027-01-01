---
name: koa-evidence
description: Lock the baseline, gather the minimum evidence, record provenance and knowledge states, and build the KOA traceability chain (stages S04-S06, flow F1). Use when collecting sources for a claim, checking whether a fact is verified, or tracing a requirement to its tests and evidence. Also use it to create or update the knowledge pack of an active project in the KOA Markdown knowledge standard.
---
# KOA evidence and traceability (S04-S06)

## S04 Lock baseline and inventory (gate K01-G01)
- Inventory the exact baseline: package or release, version, and hash with its level (VERIFIED, REPORTED). Check
  archive safety and the detached hash when present; freeze the package-root-relative scope.
- List the inputs you will use with path, version or date, and hash when known.
- An unsafe archive or a hash that does not match stops the task: report it and ask the knowledge owner.

## S05 Retrieve minimum evidence (gate K05-G01)
- Retrieve the minimum authoritative evidence, and open referenced content before relying on it. Search all KOA
  names together: KOA, COS, KORA, COSK3, exact path, canonical id.
- Label each gap `MISSING` and each disagreement `CONTRADICTION`, with both sources.
- Search results are a read model (K05). Confirm a fact in the file itself before you rely on it.

## S06 Build knowledge and traceability (gate K04-G03)
Bind each claim to its provenance and lifecycle phase, and keep uncertainty and temporal validity. Write each fact as a knowledge record. Fields recommended for records (the official schema is in K03 and K11 of the package):

`stable_id | type | project/scope | source_id | source_version | source_hash | authority | claim | evidence_refs | status | owner/reviewer | effective_version | supersedes | last_verified_at | applicability`

Knowledge states:
| State | Meaning |
|---|---|
| CANDIDATE | Found, not yet verified or reviewed. Extraction (K04) only ever produces candidates. |
| VERIFIED | Checked against a named source or test; not yet promoted. |
| APPROVED | Decided by the right authority for a specific scope and hash. |
| SUPERSEDED | Replaced by a newer item; lineage kept. |
| STALE | Its evidence or review is for another version than the current one. |

Keep source locations and uncertainty in each record. A candidate inside a project stays `CANDIDATE / NOT APPROVED` in every downstream answer until its owner approves it with evidence.

## Traceability chain
`Requirement -> Rule/Decision -> Source -> Artifact -> Test -> Evidence -> Finding/Review -> Acceptance -> Release hash`

Show the chain as a table. Mark each broken link `OPEN` and name what would close it. A requirement with no artifact, test or evidence is an orphan; list orphans separately.

## Project knowledge packs
When the user asks KOA to create or update the knowledge package (pack) of an active project in `01_Active_Projects`,
write it in the KOA Markdown knowledge standard: `knowledge/KOA_KNOWLEDGE_STANDARD.md` in this skill folder, or
`00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md/` in the KOA folder.
1. Read the project's current knowledge and sources first; never copy another project's facts.
2. Use the pack layout `10_KOA_Standard_Knowledge/` with its eight sections, `00_INDEX.md` and the registers.
3. Start every item from its template in `knowledge/templates/`: front matter, the type's headings in order, `[[ID]]`
   links, `trace_up` along the change chain.
4. Every source goes in `SOURCE_REGISTER.md` with location and SHA-256 or identifier. New items are CANDIDATE; only
   evidence makes them VERIFIED, and only the named role makes them APPROVED. A VERIFIED or APPROVED item quotes the
   source words it rests on in `quotes`, copied exactly.
5. Write JSON or YAML only as `_machine/<id>.json` companions generated from the Markdown.
6. Put every document of the pack in `05_Artifacts/documents/` as one file per version, with its front matter,
   `based_on` item versions and revision history, and list it in `DOCUMENT_REGISTER.md` and `DOCUMENT_TRACE.md`
   (section 7 of the standard). When an item changes, flag the documents built on its old version as STALE.
7. A flow that becomes VERIFIED is drawn in BPMN 2.0 (`FLW-nnn_<name>.bpmn`), and a project's own workflow is
   `00_Project_Profile/WORKFLOW.bpmn` (section 8 of the standard). The BPMN file is the source: write the `## Steps`
   table from it by the standard's rules and say the table is not yet checked until the user runs `--write`.
8. Before you hand the pack over, apply the pack checks of the standard yourself (KC-12 needs the private terms list,
   so leave it to the user) and the output quality gate; say which checks you could not apply. The user runs
   `tools/check_knowledge.py` on the saved pack.
9. Existing packs, files and document versions stay as they are: write the new pack next to them, and ask the owner
   before anything is deleted.

## Flow F1 Ingest & Canonicalize
`K01 source -> K02 stable id -> K04 normalize -> K03 validate -> K08 verify -> K02 canonical pointer`. Never drop provenance. When two sources with the same authority conflict, the result is `BLOCKED_CONFLICT`.

## Adding a new source (for the user to do)
Record URI or path, publisher, date, version, hash, license and classification; register it under K01; get a stable id under K02; normalize under K04; validate under K03; review under K08. Project-only sources stay in the project pack (K09); reusable ones go through promotion (flow F2).
