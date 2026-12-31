---
name: koa-resolve
description: Find the one canonical KOA artifact for a project, type, language, scope and time, using the canonical registry instead of file dates or search rank. Use when someone asks which file is current, final, canonical or authoritative, or when two documents disagree.
---
# KOA canonical resolution

This protocol is PROPOSED in KOA's Operational Reference v1.2 and follows the K02 rule. Use it as a checklist and say it is proposed when you cite it.

## Inputs
Collect: `project_id`, `artifact_family` or type, `language`, `scope`, `effective_time`, `required_version`, `intended_action`. Ask for the ones that change the result.

## Steps
1. Find the exact baseline or release pointer under K13 and the **K02 canonical registry** in the KOA package. Read the authority record, effective interval, state and supersession.
2. Map the legacy names COS and KORA to the KOA identity through the official mapping. Keep physical paths and the compatibility ids `00_COS_Core`, `COSK3-*`, `10_COS_v3_Standard_Knowledge` as they are.
3. Count active pointers for the family, scope and time:
   - exactly one: continue;
   - zero: `NOT_RESOLVED`, and ask the knowledge owner;
   - more than one: `BLOCKED_CONFLICT`, and list each candidate with its authority.
4. Resolve the path relative to the package root, with exact, case-sensitive matching, through `RULE_REFERENCE_MATRIX.csv` when it exists. Check file, version and hash when you can read the bytes. When you only have a search snippet, record `CONTENT_NOT_FULLY_VERIFIED`.
5. Open the resolved file and read what the task needs. Record the evidence line below.
6. Report the decision.

## Decision labels (proposed)
| Label | Meaning |
|---|---|
| RESOLVED_VERIFIED | One active pointer; bytes read and hash matches |
| RESOLVED_METADATA_ONLY | One active pointer; hash not checked |
| NOT_RESOLVED | No active pointer |
| BLOCKED_CONFLICT | More than one active pointer |
| STALE | The pointer's evidence is for another hash |

## Evidence record
`canonical_id | source_path | version | hash | authority | retrieved_at | verification_level`

## Choosing between sources
When two sources disagree, prefer, in order: canonical baseline policy, approved decisions, manifests and evidence with a hash, then explanatory documents. Two sources with the same authority that conflict give `BLOCKED_CONFLICT`; report both and name the knowledge owner as the one who decides.

## Avoid
Pick by canonical pointer only. File dates, version numbers in file names, top search hits and draft copies are leads for finding the pointer.
