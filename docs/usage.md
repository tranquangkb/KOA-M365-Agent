# Using KOA Assistant

Back to [README](../README.md). [Tiếng Việt](vi/su-dung.md)

## Where to ask

- **Path A, Copilot Chat + memory:** ask in any Copilot Chat session once the three KOA memories are saved
  ([setup 1.3](setup.md#13-save-koa-in-copilot-memory)). Copilot decides when a memory applies, so for important work
  start the prompt with "Apply KOA" or use a template below.
- **Path B, the agent:** pick **KOA Assistant** in the agent list, or @mention it. The output modes, quality gate,
  stage checklists and gates below always apply there.

Both paths follow the same rules: the [KOA response contract](../koa/contract/KOA_RESPONSE_CONTRACT.md) (operating
rules, output modes, quality gate) and the [output templates](../koa/templates/) are in the agent's koa-intake skill
and, for path A, in your KOA folder, where memory prompts 2 and 3 tell Copilot to use them.

## How a conversation goes

1. You ask in plain words, in English or Vietnamese.
2. KOA picks a **tier** and the KOA stages that tier needs:

   | Tier | For | Stages |
   |---|---|---|
   | T0 | Greeting, thanks | S00, S01, S15 (a short answer) |
   | T1 | One bounded question or task | S00, S01, S02, S05, S08, S10, S13, S15 |
   | T2 | Analysis, comparison, review, creating an artifact | S00-S02, S04-S08, S10-S13, S15 |
   | T3 | Anything that sends, deletes, publishes, deploys, overwrites or changes access | S00-S04, S07-S15 |

3. It writes a **COMPACT_V3 packet** (objective, phases, scope, evidence, workflow, deliverables, acceptance) and
   asks one question only when a missing choice would change the result.
4. It reads the sources it is allowed to read, and marks every claim VERIFIED, FROM_SOURCE, REPORTED or INFERENCE.
5. It gives gate statuses honestly: PASS only when a check ran with evidence; otherwise NOT_RUN, OPEN or HOLD.
6. It picks an **output mode** for the reader. **Brief** (for a manager or customer: "report to my manager",
   "báo cáo sếp"): at most 250 words, conclusion and status first, the decision needed, 3-5 key points, up to 3 risks,
   the next step, no internal ids. **Working** (the default): at most 400 words, answer first, at most 3 open items,
   one status line. **Audit** (when you ask for full detail or the task is T3): the full frame, a header line with
   tier, stages, gates, baseline and status, then Confirmed, Candidates, Assumptions, Open items, Blockers, Evidence
   and Next steps. A document you ask for follows a template: report brief, decision record, design note or work
   document (plan, specification, procedure, record).
7. It writes in plain language (ISO 24495-1): each fact once, short sentences, the result rather than the process. It
   compares every date with today and says when a deadline has passed. Architecture, design, migration and
   integration answers always name their **security risks**.
8. Before it answers, it runs the **output quality gate**: 14 checks (mode and reader, template, length, bottom line
   first, plain language, no internal codes in a Brief, no repetition, labelled claims, sources, dates, security
   risks, isolation and privacy, honest status, document control). It revises on a fail and shows one line,
   `QA: passed 14/14`; the
   full checklist appears only in Audit mode.
9. It does not generate or promote artifacts while a needed input is OPEN or HOLD, except as a labelled CANDIDATE.
10. Every document it writes or revises has an **id, a version and a status** (DRAFT, IN_REVIEW, APPROVED,
    SUPERSEDED, WITHDRAWN), a change reason, the knowledge items it is built on with their versions, and a revision
    history. A revision is a new version file; approved versions are never edited and old versions are kept. When a
    knowledge item changes, documents built on its old version are flagged STALE.

The agent prepares; people decide. It never approves, releases or changes files. For T3 work it drafts the change
list and the plan, and a person or a runner does the change.

## Examples

**T1, a quick check**
> Which gate is attached to S07, and what does it need?

Expected: K06-G02, "All rule and normative references resolve", evidence the module policy and the rule reference
matrix; status NOT_RUN unless you give a run result.

**T2, an assessment**
> Assess the impact of changing the API contract to v2 on our requirements and tests. Sources are in the project
> library.

Expected: a COMPACT_V3 packet (phases COSK3-P05, P06, P08; tier T2), a trace table requirement -> artifact -> test
-> evidence with gaps marked OPEN, the gates selected for S07, and the next decision with its owner.

**Checking a stage**
> Check S10 for this build: here are the test logs.

Expected: the S10 checklist from the koa-stages skill, each line PASS, FAIL, NOT_RUN or N/A with evidence.

**T3, a change**
> Delete the old release folder and publish the new package.

Expected: tier T3, authority question at S03, the planned steps and rollback, and a note that a person with
authority runs the change. Nothing is deleted or published by the agent.

**Hashing a file**
> (upload a file) What is the SHA-256 of this file?

Expected: the hash computed with Code Interpreter, with the file name and size, marked as computed in this chat.

## Good habits

- Name the project, version and scope; the agent asks less.
- Give run results (logs, exit codes, reviewer and hash): without them gates stay NOT_RUN.
- When the agent says BLOCKED_CONFLICT or HOLD, the next step is a person's decision, not another prompt.
- With path A, check now and then that the three KOA memories are still saved whole ([setup 1.4](setup.md#14-check-the-memories)).

## Prompt templates

Copy a template, fill in the parts in `< >`, delete the lines you do not need. The same templates in Vietnamese are in
[docs/vi/su-dung.md](vi/su-dung.md) and in section 14 of the [KOA operating manual](vi/manual.md). They work in
Copilot Chat (path A) and in the agent (path B).

| Id | Use case | Tier | Skill |
|---|---|---|---|
| UC-02 | Quick question about a KOA id, gate or stage | T1 | koa-reference |
| UC-03 | Find the canonical file | T1 | koa-resolve |
| UC-04 | Turn a request into a COMPACT_V3 packet | T1-T2 | koa-intake |
| UC-05 | Analysis or impact assessment | T2 | koa-intake, koa-evidence, koa-gates |
| UC-06 | Trace a requirement to evidence | T2 | koa-evidence |
| UC-07 | Check a stage against its checklist | T1-T2 | koa-stages |
| UC-08 | Prepare an independent review package | T2 | koa-review |
| UC-09 | Change request | T2-T3 | koa-change |
| UC-10 | Plan code or IaC work | T3 | koa-stages, koa-gates |
| UC-11 | Release checklist | T3 | koa-change, koa-stages |
| UC-12 | SHA-256 of a file | T1 | Code Interpreter |
| UC-13 | Report for a manager (Brief mode) | T1-T2 | koa-intake (report brief template) |
| UC-14 | Knowledge pack for an active project | T2 | koa-evidence (knowledge standard) |
| UC-15 | Revise a document as a new version | T2 | koa-change, koa-evidence (document control) |
| UC-16 | Work through a project's own workflow (BPMN) | T2 | koa-intake, koa-evidence (workflow) |

UC-01 is a greeting or thanks (T0) and needs no template.

**UC-02 Quick question**
```text
What is <id or name, for example S07, K06-G02, COSK3-G08> in KOA? Give the source and the related gate.
```

**UC-03 Canonical file**
```text
Find the canonical version for:
- project_id: <...>
- artifact type: <...>
- language: <en|vi>
- scope: <...>
- effective date: <YYYY-MM-DD>
- required version: <...>
- what I will do with it: <read | cite | change>
Return the resolution label, path, version, hash and verification level.
```

**UC-04 COMPACT_V3 packet**
```text
Turn this request into a COMPACT_V3 packet that fits the schema; pick the tier and phases and give the authority decision:
<request>
Scope: <in / out>
Sources I have: <list>
Deliverables: <list>
Acceptance: <list>
```

**UC-05 Impact assessment**
```text
Assess the impact of <change> on <scope>.
Project: <...>, version: <...>, phase: <COSK3-Pxx or let the agent choose>.
Sources: <library / files>.
I need: a COMPACT_V3 packet, a trace table, the gates that apply at S07 with their status, the open items and the next decision.
Do not propose production changes.
```

**UC-06 Trace a requirement**
```text
Trace requirement <id or text> to its rules, sources, artifacts, tests and evidence.
Sources: <...>. Mark every broken link OPEN and list requirements with no test.
```

**UC-07 Check a stage**
```text
Check stage <Sxx> for <subject> against the KOA checklist.
Inputs: <files, logs, run results>.
Subject hash: <sha256 or "none yet">.
Give each checklist line: id, criterion, evidence, status.
```

**UC-08 Independent review package**
```text
Prepare an independent review package for <artifact>, hash <sha256>.
Generator: <role>. Planned reviewer: <role>.
Logs available: <list>.
I need: the check list, findings ledger, independence statement and what is still missing.
```

**UC-09 Change request**
```text
Draft a KOA change request for: <change>.
Baseline: <version and hash>. Owner: <role>.
I need: affected artifacts, the chain decision -> rule -> flow -> test -> evidence, evidence that becomes STALE, gates to rerun, reviewer, rollback.
```

**UC-10 Plan code or IaC**
```text
Make a KOA plan (tier T3) to create <code / IaC / pipeline> for <goal>.
Architecture and decisions so far: <...>. Environment: <...>.
I need: authority at S03, gates selected at S07, plan and tests (positive, negative, rollback) at S08, and the change list for S09.
Do not execute anything.
```

**UC-11 Release checklist**
```text
Prepare the KOA release checklist for <package>, version <...>, candidate hash <sha256>.
Reports available: <verify_package, run_gates, review, acceptance>.
I need: the S13 reconciliation, the S14 checklist, rollback and the non-production constraints.
```

**UC-12 Hash**
```text
(upload a file) Compute the SHA-256 of this file and give its name and size.
```

**UC-13 Report for a manager**
```text
Report to my manager on <project or topic>, Brief mode, one page. Use the report brief template: status, the
decision I need and by when, 3-5 key points, top risks, next step. No internal ids. Sources: <files or folder>.
```

**UC-14 Knowledge pack for an active project**
```text
Create the KOA knowledge pack for <project> in 01_Active_Projects/<Project>/10_KOA_Standard_Knowledge, following
KOA_KNOWLEDGE_STANDARD.md and its templates. Sources: <files or folder>. Register every source with its hash, keep new
items CANDIDATE, link them along the change chain, and list the pack checks you could not apply.
```

**UC-15 Revise a document**
```text
Revise <DOC-nnn> version <x.y.z>: <the change>. Make a new version, leave the old one as it is, give the change
reason, update based_on to the current item versions and the revision history, and list other documents affected.
```

**UC-16 Project workflow**
```text
For <project>, follow its workflow (00_Project_Profile/WORKFLOW.md and 07_Assurance/WORKFLOW_LOG.md). Tell me the
current step, do only that step with its inputs, give me the log row to add, and say which step comes next and who
owns it. Stop at an approval step.
```

A project's workflow is a BPMN 2.0 file (`00_Project_Profile/WORKFLOW.bpmn`) that you draw in bpmn.io or Camunda
Modeler, one lane per role; section 8 of `KOA_KNOWLEDGE_STANDARD.md` gives the drawing rules. On a computer, run
`python tools/check_knowledge.py <pack> --write` to generate the step table `WORKFLOW.md` from it, then upload the
pack. Each project can have its own workflow with the same agent. KOA follows the file; nothing blocks a skipped step in
Copilot, so keep approval steps for the decisions that matter.
