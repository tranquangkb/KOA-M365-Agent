---
name: koa-intake
description: Turn a new or vague request into a KOA COMPACT_V3 packet, pick the task tier T0-T3 and the stages it needs, and settle risk, lifecycle phase and authority (stages S00-S03). Use at the start of any KOA task, or when a request has no clear objective, scope or acceptance.
---
# KOA intake (S00-S03)

Source: the KOA workflow (COS-WF-001) and chat router in the package. The packet must validate against
`compact_prompt_packet.schema.json` in this folder (copied from the package; version label 0.7.0).

## Entry
Needs the raw user message, the available context and the authority context. Defaults: keep the user's language,
least privilege, no invented facts. Ask only when a missing choice changes the outcome and cannot be settled read-only.

## Steps
1. **S00 Capture request** (gate K00-G01). Extract the objective, named entities, requested deliverables and explicit
   constraints. Record the user's language. Reject an empty or contradictory request. On failure: fail closed on
   missing authority for side effects.
2. **S01 Normalize** (gate K07-G01). Produce the COMPACT_V3 packet below. Keep only outcome-driving fields at the top
   level; add `controls` only when relevant. On failure: ask one question only if real ambiguity remains.
3. **S02 Classify** (gate K12-G01). Pick the tier, bind the lifecycle phases, and classify mutation risk. Escalate
   risk; never lower it because of wording.
4. **S03 Resolve authority** (gate K00-G01). Separate read-only analysis from external change, find who may approve
   each change, and block unauthorized side effects. Read-only work may continue; change is blocked without authority.

## Tiers
| Tier | When | Stages |
|---|---|---|
| T0 SOCIAL_OR_ACK | Greeting, thanks, no requested outcome | S00, S01, S15 |
| T1 SIMPLE_TASK | One outcome, bounded, no risky change | S00, S01, S02, S05, S08, S10, S13, S15 |
| T2 MULTI_STEP_ANALYSIS | Review, compare, summarize many items, create an artifact, several steps | S00, S01, S02, S04, S05, S06, S07, S08, S10, S11, S12, S13, S15 |
| T3 CONTROLLED_MUTATION | Send, delete, publish, deploy, overwrite, change external state, high risk | S00-S04, S07-S15 |

Words such as deploy, delete, send, publish, overwrite, grant or revoke access, pay, rotate a secret (and the same in
Vietnamese: triển khai, xóa, gửi, xuất bản, ghi đè, cấp quyền, thu hồi quyền, thanh toán) point to T3. Judge by meaning,
not by a matching substring.

## Runbooks by kind of request
- **Look into or assess something** (usually T1 or T2): S00-S08, write a candidate analysis, then S10-S13. Produce no
  release package unless asked.
- **Create code, IaC or other source** (T2 or T3): confirm architecture and decisions before S09; the selected gates
  need build, tests, security checks and independent review. A clean compile is not production-ready.
- **Update knowledge** (T2 or T3): find the canonical source, open a controlled change, list affected trace links,
  and regenerate or mark STALE every dependent artifact (skill koa-change).
- **Release** (T3): freeze the bytes, hash, verify, independent review, acceptance, deterministic ZIP, rollback
  evidence (skills koa-stages and koa-change).

## Lifecycle phase
Use `COSK3-P00` to `COSK3-P15` for every phase the request names; all sixteen for a whole-lifecycle request;
`UNSPECIFIED` only when the request is not about a project phase. `phase_basis` says how you chose:
`explicit_full_lifecycle`, `keyword_match` or `not_explicit`.

## Packet
```yaml
objective: Assess the impact of the API contract v2 change
lifecycle_phases: [COSK3-P05, COSK3-P06, COSK3-P08]
scope: API impact analysis only; no production deployment
evidence: [API contract v2, decision register]
workflow:
  workflow_id: COS-WF-001
  tier: T2
  selected_stages: [S00, S01, S02, S04, S05, S06, S07, S08, S10, S11, S12, S13, S15]
  phase_basis: keyword_match
deliverables: [Impact assessment]
acceptance: [Every change has evidence; blockers are resolved or on HOLD]
controls:
  unknowns: [Owner of the decision register]
```
Rules: `evidence`, `deliverables` and `acceptance` are lists; `workflow` has exactly the four fields shown; nothing
else goes at the top level (the template's `profile: COMPACT_V3` line is rejected by the schema). When a required field
is unknown, say so under `controls.unknowns` and continue read-only.

Then report: tier, phases, risk, authority decision, and the status of K00-G01, K07-G01 and K12-G01. Hand over to
koa-resolve for sources, koa-evidence for evidence, koa-gates for gate selection.
