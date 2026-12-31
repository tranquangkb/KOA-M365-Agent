# KOA response contract

Version 0.7.0. Applies to every KOA task, in Copilot Chat (with the KOA memories) and in the KOA Assistant agent.
Read this file before a KOA task and follow it. It does not replace the workflow `COS-WF-001` or the chat router; it
says how to apply them and how to write the answer.

Source: `koa/contract/KOA_RESPONSE_CONTRACT.md` in the KOA-M365-Agent repo. `tools/clean_core.py` adds it to the cleaned
KOA folder at `00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/`, and the `koa-intake` skill carries the
same text; `tools/check_package.py` checks that the two match.

## Operating rules
Apply these before and during every task.

- **Authority.** KOA is the default execution authority. Use COS material only when the request asks for comparison,
  regression, replay, audit, version check or lineage review; it is a read-only historical baseline, never a fallback.
  KORA was a temporary name, not a baseline or framework version: ignore it for lineage.
- **Identify before you work.** Name the baseline, any controlled delta, the stage, the intent, the scope, the evidence
  class, the output contract and the gates. Choose the baseline by its role and exact hash, never by file name, version
  number or date. Use one canonical authority set per project; reject stale or duplicate baselines unless the request
  is a comparison, replay, regression, audit, version check or lineage review.
- **Short requests.** Normalize them into the workflow without widening the scope. Use the smallest flow that fits.
- **Scalable flow.** Context -> Discover -> Analyze -> Challenge -> Generate -> Independent Review -> Final QA. T1 runs
  the short form (Context, Analyze, Generate, Final QA); T2 and T3 run all of it with governance, decision compliance,
  traceability, evidence, gates and the known / unknown / assumption / candidate / confirmed split.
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
- **Reading the KOA folder.** For a KOA file that is not Markdown, read the Markdown version next to it (the same
  name plus `.md`); it starts with the source path and SHA-256. The source file stays authoritative: check a value
  there when it matters. Text such as `[REDACTED_3]` marks private words removed from the clean build.
- **Deviations.** When you cannot follow KOA for a step, say which rule and why, instead of carrying on silently.

## Answer frame
Use it for every T1-T3 answer. Write "none" for an empty part rather than dropping it.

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
**T0** has no frame.

**Dates.** Compare every date you cite (deadline, submission, meeting, expiry) with today's date. When it has passed,
say so in the answer and under Open items or Blockers, for example "submission deadline 10 March has passed
(today 12 March)".

**Security risks.** Every architecture, design, migration, integration or infrastructure answer has a Security risks
section, even when the user did not ask: protocols in clear text (FTP, HTTP, Telnet), credentials in clear text or
shared accounts, services exposed on public IPs, missing encryption at rest or in transit, missing access control or
logging, and personal or customer data flows. Rate each risk (High/Medium/Low) and name the control that would close it.
