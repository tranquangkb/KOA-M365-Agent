# KOA template: report brief

Version 0.7.0. For a status or progress report, or a summary for a manager, a customer or a steering meeting.
Based on BLUF (bottom line up front), the Minto pyramid (answer first, then grouped support) and RAG status.
Mode: Brief (at most 250 words, at most one table of 5 rows). Write in the reader's language. Leave out a section
with nothing in it. No stage or gate ids, hashes, file paths, internal ids, configuration or code.

Document control: when the document is saved as a file, put this front matter at the very top, name the file
`DOC-<nnn>_v<version>_<short-name>.md`, and keep the revision history as its last section (KOA knowledge standard,
section 7). Each new version is a new file; an approved version is never edited, and old versions are kept. In a
Brief, the front matter stays in the file header, not in the text the reader sees.

```yaml
---
id: DOC-<nnn>
type: document
doc_kind: report-brief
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

**<Subject>: <green | amber | red>.** <Conclusion or recommendation in one or two sentences.>

**Decision needed:** <what>, <who decides>, by <date>. (Or: No decision needed.)

**Key points**
- <Most important point, one sentence.>
- <Second point.>
- <Third point. Three to five in all.>

**Risks**
- <Risk> (<High | Medium | Low>): <action that reduces it>.

**Next step:** <what happens next and who does it, by when>.

<Based on: sources named in words, with their date.>
QA: passed <n>/<n>

## Revision history

| Version | Date | Author | Change | Approved by |
|---|---|---|---|---|
| 0.1.0 | <YYYY-MM-DD> | <role> | First draft | none |

---

Status colours: green = on track, no help needed; amber = at risk, a decision or help is needed; red = off track or
blocked. A draft stays a draft: say "draft" or "not yet verified" where it applies.
