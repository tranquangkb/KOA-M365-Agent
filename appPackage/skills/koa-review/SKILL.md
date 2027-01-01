---
name: koa-review
description: Run KOA validation, self-review, independent review and remediation on a frozen subject (stages S10-S12, module K08). Use when checking whether an artifact was tested or reviewed, preparing a review package, or deciding whether a review is still valid after a change.
---
# KOA validation and review (S10-S12)

## Freeze the subject first
A review is about exact bytes. Record the artifact id, version and hash before validation or review. Any later change makes affected evidence `STALE`.

## S10 Validate positive and negative paths (gate K08-G03)
Run positive, negative, schema, integrity and regression checks; keep raw evidence and exit codes. For each check:
command or method, environment, log reference, result. A check with no log is `NOT_RUN`. Every blocking failure opens a
technical gap with an owner.

## S11 Self-review (gate K08-G04)
The workflow calls this stage "Independent self-review". It is a role-separated review on the exact frozen bytes. It never counts as a human independent review.
Write a findings ledger:

`finding_id | severity (Critical/High/Medium/Low) | location | description | evidence | disposition | owner`

Critical and High findings need a disposition before the stage closes. The review must not reuse executor claims that have no evidence.

## S12 Remediate (gate K08-G04)
Sort gaps by severity, dependency and blast radius; apply the smallest deterministic fix; rebuild controls and rerun
the audit, the verifier and every affected gate. Repeating a round never waives anything. Stop after 10 rounds; record
blockers outside your scope as `OUT_OF_SCOPE_EXTERNAL_CONSTRAINT` and never call them resolved.

## Independent review (G08, UG-G09)
- The reviewer did not create or change the artifact.
- The reviewer checks the frozen hash, reruns what the gate needs, and signs a review record on that hash.
- Until that record exists: `HOLD`, and for package verification `INDEPENDENT_REVIEW_NOT_VERIFIED`.
- Independent re-run of a KOA package: hash the exact ZIP and sidecar, unpack safely in isolation, compare manifest, file list, sizes and hashes, run `verify_package.py` and `run_gates.py` with logs and exit codes, compare expected gate ids with actual output, run negative fixtures (missing pointer, duplicate canonical, stale hash, unauthorized mutation), then sign. This runs outside Copilot.

## Final QA before you answer
Run the output quality gate from koa-intake on every answer and document before you send it: mode and reader,
template, length, bottom line first, plain language, no internal codes in a Brief, no repetition, labelled claims,
sources, dates, security risks, isolation and privacy, honest status, document control. When a check fails, revise and run the gate
again; after two revisions, send and name what still fails. Show one line `QA: passed n/14` in Brief and Working
modes, and the full checklist with passed or failed for each check in Audit mode. Also check that:
- nothing was generated or promoted on OPEN or HOLD inputs except as a labelled CANDIDATE;
- each deviation from KOA is named.

## Separation of duties
One person may hold several roles, but the generator never acts as the independent reviewer of the same subject. A label such as `WAIVED_BY_OWNER` never replaces a review.

## Output
Review package summary: subject and hash, checks with status, findings ledger, independence statement, residual gaps, next decision and role.
