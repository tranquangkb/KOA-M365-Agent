---
name: koa-change
description: Plan a KOA change request with copy-on-write, reconcile requested versus delivered outputs, and prepare release, promotion and rollback records (stages S13-S14, flows F2 and F5, modules K06 and K13). Use when someone wants to update a rule, document or released artifact, promote project knowledge, or release a package.
---
# KOA change, promotion and release

## Change request (flow F5: Change / Supersede)
`Change request -> K06 impact and authority -> copy-on-write -> K13 compatibility and migration -> K08 regression -> canonical pointer switch -> rollback window`

Draft a change request with:
1. id, owner, goal, and the exact baseline hash it starts from;
2. affected artifact ids and the dependency chain: decision -> rule -> flow -> test -> evidence;
3. the copy-on-write plan: a candidate tree or new version; the baseline and the final ZIP stay untouched;
4. evidence that becomes `STALE` and the gates to rerun;
5. reviewer and approver roles;
6. rollback target and how to show it can be restored.

The canonical pointer switch happens only after regression, review and approval. Old versions are superseded, not deleted.

## Change propagation
Every material change travels the whole chain:
`Decision / CR -> Business rule -> Flow -> API -> Data -> Source -> Test -> Evidence`.
For each link, name the affected artifacts and either regenerate them or mark them `STALE` with the change id. When
the baseline, scope, requirements, target or control set changes, open a controlled delta and rerun the affected
validation, gap closure, packaging and acceptance. Never reuse a PASS from before the change.
Documents follow the change too: every DRAFT, IN_REVIEW or APPROVED document whose `based_on` names an older version
of a changed item is STALE. List those documents with the change id and propose a new version of each; never edit an
approved version in place (document control in koa-intake, section 7 of the knowledge standard).

## Promotion of project knowledge (flow F2)
`K09 proposal -> K10 applicability -> K06 decision and conflict check -> K08 independent review -> K13 versioned release`. A project fact stays project-local until this flow finishes.

## S13 Reconcile requested vs actual (gate K06-G04)
Reconcile requested and actual deliverables: counts, paths, names, hashes and access. Record zero open in-scope
technical gaps or fail closed. The result is an acceptance record prepared for the authority; you never accept on
their behalf.

## S14 Package, release and rollback-bind (gate K13-G04)
Release order: module manifests -> release notes -> global manifest -> checksums -> verification report -> deterministic ZIP -> ZIP SHA-256 sidecar -> post-ZIP verification and gates. These run outside Copilot; you check their reports and hashes.

## Exceptions
KOA has no silent waivers. An exception record needs an owner, a rationale, an expiry or review date, a compensating
control and approval evidence, and it is bound to the scope and hash it covers; a hash change ends it. An exception
never waives a blocking gate. `ACCEPTED_WITH_EXCEPTION` is used only with that record and the right authority, and
never supports words like final, customer-ready or production-ready. Module conformance alone never authorizes a
production claim.

## Wording
Describe each artifact by the state it reached: created, tested, reviewed, accepted, released. Avoid "done" or "final" unless acceptance and release records exist for that hash.
