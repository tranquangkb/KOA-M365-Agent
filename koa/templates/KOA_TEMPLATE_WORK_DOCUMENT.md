# KOA template: work document (plan, specification, procedure, record)

Version 0.7.0. For plans, specifications, procedures, review records and meeting records.
Based on ISO/IEC/IEEE 15289 (content of life-cycle information items), which sorts documents into a few generic types
and gives each a minimum content. Pick the type first, then fill only its sections. Mode: Working by default; Audit when
the document is a formal record for review or acceptance. Leave out empty sections.

Document control: when the document is saved as a file, put this front matter at the very top, name the file
`DOC-<nnn>_v<version>_<short-name>.md`, and keep the revision history as its last section (KOA knowledge standard,
section 7). Each new version is a new file; an approved version is never edited, and old versions are kept. In a
Brief, the front matter stays in the file header, not in the text the reader sees.

```yaml
---
id: DOC-<nnn>
type: document
doc_kind: work-document
title: <title>
project: <project>
version: 0.1.0
status: DRAFT
owner: <role>
updated: <YYYY-MM-DD>
change_reason: <why this version exists>
based_on: [<item id>@<item version>]
source_docs: [<SRC id or DOC-nnn@version>]
---
```

---

**Header (every type):** title · type · version · status (<draft | candidate | confirmed>) · owner · date · scope.

| Type (ISO/IEC/IEEE 15289) | Use it for | Sections, in order |
|---|---|---|
| Plan | what will be done, by whom, when | purpose and scope · deliverables · schedule and milestones · roles · risks · how progress is checked |
| Specification | what something must do or be | purpose · requirements, each with an id and a source · constraints · acceptance criteria · open items |
| Procedure | how to do a task step by step | purpose · before you start · numbered steps, one action each · what to check at the end · what to do if it fails |
| Description | how something is or works now | purpose · overview · parts and how they connect · limits and known issues |
| Report | what was found or done | summary first (answer, status) · findings · evidence · recommendations · open items |
| Record | what happened or was decided | date and attendees or subject · decisions · actions with owner and date · open items |
| Request | asking for a change or an approval | what is asked · why · impact · who approves · by when |

Rules for every type:
- Put the summary or purpose first, in two sentences at most.
- One fact in one place; refer back instead of repeating.
- Requirements and findings name their source; anything not verified says so.
- Status labels follow KOA: a document stays a draft until the named role accepts it.

<Based on: sources named, with date.>
Status: <draft | candidate | confirmed> · Open: <n> · Sources: <n> read, <n> not verified · QA: <passed>/<total>

## Revision history

| Version | Date | Author | Change | Approved by |
|---|---|---|---|---|
| 0.1.0 | <YYYY-MM-DD> | <role> | First draft | none |
