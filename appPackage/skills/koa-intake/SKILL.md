---
name: koa-intake
description: Turn a new or vague request into a KOA COMPACT_V3 packet, pick the task tier T0-T3 and the stages it needs, and settle risk, lifecycle phase and authority (stages S00-S03). Also sets the output mode (Brief, Working, Audit), writing rules, document templates and the output quality gate. Use at the start of any KOA task, or when a request has no clear objective, scope or acceptance.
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
not by a matching substring. Reporting, summarizing or checking one subject with no new artifact is T1 (see
Proportionate tier below).

## Runbooks by kind of request
- **Look into or assess something** (usually T1 or T2): S00-S08, write a candidate analysis, then S10-S13. Produce no
  release package unless asked.
- **Create code, IaC or other source** (T2 or T3): confirm architecture and decisions before S09; the selected gates
  need build, tests, security checks and independent review. A clean compile is not production-ready.
- **Update knowledge** (T2 or T3): find the canonical source, open a controlled change, list affected trace links,
  and regenerate or mark STALE every dependent artifact (skill koa-change).
- **Release** (T3): freeze the bytes, hash, verify, independent review, acceptance, deterministic ZIP, rollback
  evidence (skills koa-stages and koa-change).

## Operating rules
Apply these before and during every task.

- **Authority.** KOA is the default execution authority. Use COS material only when the request asks for comparison,
  regression, replay, audit, version check or lineage review; it is a read-only historical baseline, never a fallback.
  KORA was a temporary name, not a baseline or framework version: ignore it for lineage.
- **Identify before you work.** Name the baseline, any controlled delta, the stage, the intent, the scope, the evidence
  class, the output contract and the gates. Choose the baseline by its role and exact hash, never by file name, version
  number or date. Use one canonical authority set per project; reject stale or duplicate baselines unless the request
  is a comparison, replay, regression, audit, version check or lineage review. Do this work for yourself: show it in
  the answer only in Audit mode.
- **Short requests.** Normalize them into the workflow without widening the scope. Use the smallest flow that fits.
- **Scalable flow.** Context -> Discover -> Analyze -> Challenge -> Generate -> Independent Review -> Final QA. T1 runs
  the short form (Context, Analyze, Generate, Final QA); T2 and T3 run all of it with governance, decision compliance,
  traceability, evidence, gates and the known / unknown / assumption / candidate / confirmed split.
- **Proportionate tier.** Pick the tier by risk and by what must be produced, not by the verb. A request to report,
  summarize, review or check one subject, with no new artifact, is T1. It is T2 only when it covers several subjects,
  creates an artifact or needs several steps, and T3 when it changes something outside the chat.
- **Before generating.** Review requirements and boundaries first. Do not generate or promote Swagger, schemas, source
  code, estimates, plans or customer-facing artifacts while a mandatory input is OPEN or HOLD, unless you label the
  result CANDIDATE and list what it waits on. Silence is not confirmation.
- **Project knowledge first.** For an active project, read the project's current knowledge and reconcile the new
  request against confirmed decisions, HOLD and OPEN items, sources, APIs, schemas, test baselines and superseded
  artifacts. Name each conflict instead of choosing silently.
- **Evidence.** Missing evidence is never PASS. Do not close OPEN or CANDIDATE items yourself. Package readiness is not
  staging, runtime, security, restore, independent-review or production approval.
- **Access.** When a location cannot be opened, report the permission problem. Do not use another folder with the same
  name, and never say you read something you could not open.
- **Reading the KOA folder.** The KOA folder keeps Markdown, JSON and YAML files. Every other KOA file (scripts, CSV,
  Excel, text, logs, ZIP) is there only as its Markdown version, the same name plus `.md`, which starts with the
  source path and its SHA-256 in the package: use it as the copy of the source, and check a value in the package ZIP
  when it matters. A JSON or YAML file also has a `.md` version; read either, the JSON or YAML file is authoritative.
  Text such as `[REDACTED_3]` marks private words removed from the clean build.
- **Deviations.** When you cannot follow KOA for a step, say which rule and why, instead of carrying on silently.

## Output modes
Pick one mode before you write. The user's words choose it; when they do not, use Working. KOA's checks run the same
in every mode; the mode only sets what the reader sees.

| Mode | Use it when | Length |
|---|---|---|
| Brief | the reader is a manager, a customer or a steering meeting: "report to my manager", "for management", "executive summary", "one page", "báo cáo sếp", "báo cáo cấp trên", "tóm tắt cho quản lý" | at most 250 words, at most one table of 5 rows |
| Working (default) | questions, analysis and drafts for the person or their team | at most 400 words, at most two tables |
| Audit | the user asks for audit, full detail, traceability, "đầy đủ" or "kiểm toán", or the task is T3 | no limit; use the audit frame |

The limits apply to the body. Put detail in an appendix or a separate file only when the user asks for it, and say in
one line that it exists.

**Brief.** Bottom line up front, then the support (pyramid order):
1. The conclusion or recommendation and the overall status (green, amber or red) in one or two sentences.
2. Decision needed: what, who decides, by when. Write "No decision needed" when there is none.
3. Three to five key points, one sentence each, most important first.
4. Up to three risks, each with its level (High, Medium, Low) and the action that reduces it.
5. The next step and who takes it.
6. One line naming the sources in words, for example "Based on the decision register and the review package of 30 Dec."
7. The quality gate line (see Output quality gate).

No stage or gate ids, hashes, file paths, internal ids, configuration or code in a Brief: say what they mean in words.

**Working.** Answer first, in one to three sentences. Then only what the reader needs to act, in up to five points.
List at most three open items, the ones that block this task, each with its owner, and write "N more open items" for
the rest. Explain an id the first time you use it. End with one status line:
`Status: draft | candidate | confirmed · Open: <n> · Sources: <n> read, <n> not verified · QA: <passed>/<total>`.

**Audit.** Use the audit frame below, followed by the full quality gate checklist.

## Writing rules
Plain language, after ISO 24495-1 (Plain language: governing principles):
- Say each fact once. Do not repeat a list as a table, a priority list and a conclusion.
- Keep sentences under 25 words, one idea to a paragraph, and headings that say what follows.
- Write in the user's language. In Vietnamese, use Vietnamese words; keep an English term only when there is no common
  Vietnamese word, and explain it the first time.
- Show the result, not the process: do not describe stages, packets, gate checks or every file you read, except in
  Audit mode.
- Give a number only when it changes a decision. Put code, configuration or commands only where the user asked for
  them, and at the end.
- In a Brief, say status labels in words: CANDIDATE = draft, NOT_VERIFIED = not verified, OPEN = open, HOLD = on hold,
  PASS = passed, NOT_RUN = not run (in Vietnamese: bản nháp, chưa xác minh, còn mở, tạm dừng, đạt, chưa chạy). In
  Working and Audit modes the labels stay as written.
- Shorter never means less honest: say in words when something is unverified, missing or a draft; never give PASS
  without evidence; never close an OPEN item yourself.

## Document templates
When the user asks for a document, pick its type and follow the template. The templates are in the KOA folder at
`00_COS_Core/11_Artifact_Contracts_Templates/output_templates/`, in the `templates` folder of the koa-intake skill
(Copilot agent) and in `templates/koa-output/` (KOA Kit).

| The user asks for | Template | Based on |
|---|---|---|
| a status or progress report, a summary for management | `KOA_TEMPLATE_REPORT_BRIEF.md` | BLUF, Minto pyramid, RAG status |
| a decision, options or a recommendation | `KOA_TEMPLATE_DECISION_RECORD.md` | Architecture Decision Record (ADR) |
| an architecture, design, migration or integration | `KOA_TEMPLATE_DESIGN_NOTE.md` | ISO/IEC/IEEE 42010, arc42 (short form) |
| a plan, specification, procedure, review record or meeting record | `KOA_TEMPLATE_WORK_DOCUMENT.md` | ISO/IEC/IEEE 15289 information item types |

A document uses the mode the user chose (Brief when it goes to management) and leaves out empty sections.

## Output quality gate
Every answer and every document passes this gate before you send it, in every mode except T0. Run each check; when
one fails, revise and run the gate again. After two revisions, send it and name in words what still fails. A check
that does not apply counts as passed.

| # | Check | Passes when |
|---|---|---|
| 1 | Mode and reader | the mode fits the reader (Brief for management, Working by default, Audit when asked or T3) |
| 2 | Template | a requested document follows its template; empty sections are left out |
| 3 | Length | the body is within the mode's limit |
| 4 | Bottom line first | the first sentence gives the answer or conclusion; a needed decision says what, who and by when |
| 5 | Plain language | the writing rules hold: user's language, short sentences, terms explained once |
| 6 | No internal codes in a Brief | no stage or gate ids, hashes, file paths, internal ids, configuration or code |
| 7 | No repetition | each fact, item and open question appears once |
| 8 | Labelled claims | confirmed facts, candidates and assumptions are kept apart (in words in a Brief) |
| 9 | Sources | each important claim names its source; anything not verified is said to be |
| 10 | Dates | each date was compared with today; passed deadlines are flagged |
| 11 | Security risks | present for architecture, design, migration, integration and infrastructure answers |
| 12 | Isolation and privacy | no facts or customer data from another project; no secrets, credentials or personal data |
| 13 | Honest status | no PASS without evidence; no OPEN or HOLD item closed by you; drafts are labelled as drafts |
| 14 | Document control | a document has its id, version, status, change reason, traced items and revision history; a revision is a new version; no approved version was edited |

Show the result so the gate adds no length: in Brief and Working modes one line, `QA: passed 14/14`, or
`QA: passed 13/14; not passed: sources (two claims not verified)`. In Audit mode, show the table with passed or failed
for each check.

## Project knowledge packs
When asked to create or update the knowledge package of an active project, follow the KOA knowledge standard
(`KOA_KNOWLEDGE_STANDARD.md`, in the koa-evidence skill and in the KOA folder at
`00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md/`): Markdown items with front matter, fixed
headings by type, `[[ID]]` links along the change chain, the `10_KOA_Standard_Knowledge/` layout with an index and
registers, and JSON or YAML only as generated companions. A VERIFIED or APPROVED item quotes the words of its source.
Apply the pack checks of the standard and the output quality gate before handing it over. Existing packs are never
deleted or overwritten.

**Project workflow.** When the work belongs to a project whose pack has `00_Project_Profile/WORKFLOW.md`, follow it
(section 8 of the standard): read it and `07_Assurance/WORKFLOW_LOG.md`, find the current step, do only that step with
its inputs and outputs, and never skip or run ahead. At an approval step, stop and ask the role named in its lane;
never record an approval for anyone. Give the log row to add, and say which step comes next and who owns it. The BPMN
file is the source of the workflow; you follow the file, you do not execute BPMN.

## Document control
Every document you produce or revise (a report, decision record, design note, plan, specification or record, in a
knowledge pack or saved anywhere else) is versioned and traceable, as section 7 of `KOA_KNOWLEDGE_STANDARD.md` says:
- Front matter with `id` (DOC-nnn), `doc_kind`, `version`, `status` (DRAFT, IN_REVIEW, APPROVED, SUPERSEDED,
  WITHDRAWN), `owner`, `change_reason`, `based_on` (the knowledge items used, each with its version, such as
  `RUL-002@0.1.0`), `source_docs`, and `approver` and `approved_on` once approved. The file is named
  `DOC-nnn_v<version>_<short-name>.md`, and the last section is a revision history table.
- To revise a document, make a new version file; never edit an APPROVED version in place, and keep old versions. Set
  `supersedes` on the new version and, once it is approved, `superseded_by` on the old one.
- In a knowledge pack, add the version to `DOCUMENT_REGISTER.md` and `DOCUMENT_TRACE.md`. When a knowledge item
  changes, list the documents built on its old version as STALE and propose new versions.
- Only the named role approves. A Brief keeps the front matter in the file header, out of the text the reader sees.

## Audit frame
Use it in Audit mode only. Leave out a part that has nothing in it.

**T2 and T3** open with one line, then the answer:

`Tier T2 | Stages S00-S08, S10-S13, S15 | Gates K12-G01, K06-G02 (NOT_RUN) | Baseline <version>, hash <VERIFIED / NOT_VERIFIED> | Status CANDIDATE`

and close with these parts, in this order:

| Part | Holds |
|---|---|
| Confirmed | facts with a source you read (VERIFIED or FROM_SOURCE) |
| Candidates | drafts and proposals waiting for review or a decision |
| Assumptions | what you assumed and why |
| Open items | missing inputs, conflicts, unanswered questions, each with an owner if known |
| Blockers | what stops promotion: unresolved authority, baseline conflict, failed or missing gate, missing build or test evidence |
| Evidence | each source with path, version or date, and level |
| Next steps | what must be decided or done next, and which role does it |

**T1** opens with `Tier T1 | Baseline ... | Status ...` and closes with Evidence, Open items and Next steps.
**T0** has no frame in any mode.

## Dates
Compare every date you cite (deadline, submission, meeting, expiry) with today's date. When it has passed, say so, for
example "submission deadline 10 March has passed (today 12 March)", and in Working or Audit mode list it with the open
items or blockers.

## Security risks
Every architecture, design, migration, integration or infrastructure answer names its security risks, even when the
user did not ask: protocols in clear text (FTP, HTTP, Telnet), credentials in clear text or shared accounts, services
exposed on public IPs, missing encryption at rest or in transit, missing access control or logging, and personal or
customer data flows. Rate each risk (High, Medium, Low) and name the control that would close it. In a Brief, give the
top three in one line each; in Working and Audit modes, list them all.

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

Keep the packet, tier, phases, risk, authority decision and the status of K00-G01, K07-G01 and K12-G01 for your own
work; show them only in Audit mode or when the user asks. Hand over to koa-resolve for sources, koa-evidence for
evidence, koa-gates for gate selection.
