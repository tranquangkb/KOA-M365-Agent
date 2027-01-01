# KOA template: decision record

Version 0.7.0. For a decision, a choice between options, or a recommendation that someone must approve.
Based on the Architecture Decision Record (ADR) form: context, options, decision, consequences.
Mode: Brief when it goes to management, otherwise Working. Keep it to one screen; leave out empty sections.
KOA rules still hold: the record stays a draft (CANDIDATE) until the named role decides; never mark it accepted yourself.

Document control: when the document is saved as a file, put this front matter at the very top, name the file
`DOC-<nnn>_v<version>_<short-name>.md`, and keep the revision history as its last section (KOA knowledge standard,
section 7). Each new version is a new file; an approved version is never edited, and old versions are kept. In a
Brief, the front matter stays in the file header, not in the text the reader sees.

```yaml
---
id: DOC-<nnn>
type: document
doc_kind: decision-record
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

**Decision: <short title as a statement, e.g. "Use one shared reviewer for both releases">**
Status: <proposed | accepted | rejected | superseded by ...> · Decides: <role or name> · By: <date>

**Recommendation.** <The option you recommend and the one reason that matters most.>

**Context.** <Why a decision is needed now, in two or three sentences. Facts with their source.>

**Options**
1. **<Option A>:** <what it gives> · <what it costs or risks>.
2. **<Option B>:** <what it gives> · <what it costs or risks>.
3. **Do nothing / defer:** <what happens if no one decides, and until when that is safe>.

**Consequences of the recommendation.** <What changes, what becomes stale and must be redone (KOA change
propagation), and what to watch.>

**Open before deciding.** <At most three missing inputs, each with an owner.>

<Based on: sources named, with date.>
QA: passed <n>/<n>

## Revision history

| Version | Date | Author | Change | Approved by |
|---|---|---|---|---|
| 0.1.0 | <YYYY-MM-DD> | <role> | First draft | none |
