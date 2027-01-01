# KOA template: design note

Version 0.7.0. For an architecture, design, migration or integration proposal.
Based on ISO/IEC/IEEE 42010 (architecture description: stakeholders, concerns, views, decisions) and a short form of
arc42. Mode: Working by default (at most 400 words in the body); Audit when full detail is asked. For management, send a
report brief instead and attach this note only when asked. Leave out empty sections. Configuration, code and command
lines go in the appendix, only when the user asked for them.

Document control: when the document is saved as a file, put this front matter at the very top, name the file
`DOC-<nnn>_v<version>_<short-name>.md`, and keep the revision history as its last section (KOA knowledge standard,
section 7). Each new version is a new file; an approved version is never edited, and old versions are kept. In a
Brief, the front matter stays in the file header, not in the text the reader sees.

```yaml
---
id: DOC-<nnn>
type: document
doc_kind: design-note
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

**<System or change>: design note (<draft | candidate | confirmed>)**

**Recommendation.** <The proposed design in two sentences, and whether it is ready to build or needs a proof of
concept first.>

**Goals and constraints.** <What the design must achieve, and the fixed limits: required platform, protocols, data,
deadlines. Each with its source.>

**Stakeholders and concerns.** <Who cares about what: operations, security, cost, the customer's policy.>

**Solution.** <The main parts and how data flows between them, in a short list or one diagram.>

**Options considered.** <Each other option in one line, with why it was not chosen.>

**Security risks.** <Each risk with High, Medium or Low and the control that closes it: clear-text protocols,
credentials, public exposure, encryption, access control, logging, personal or customer data.>

**Open items.** <At most three that block the design, each with an owner.>

**Next step.** <The proof of concept or decision, who does it, by when.>

Appendix (only when asked): <configuration, sizing, detailed comparison>.

<Based on: sources named, with date.>
Status: <draft | candidate | confirmed> · Open: <n> · Sources: <n> read, <n> not verified · QA: <passed>/<total>

## Revision history

| Version | Date | Author | Change | Approved by |
|---|---|---|---|---|
| 0.1.0 | <YYYY-MM-DD> | <role> | First draft | none |
