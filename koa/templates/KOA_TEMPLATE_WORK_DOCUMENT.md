# KOA template: work document (plan, specification, procedure, record)

Version 0.7.0. For plans, specifications, procedures, review records and meeting records.
Based on ISO/IEC/IEEE 15289 (content of life-cycle information items), which sorts documents into a few generic types
and gives each a minimum content. Pick the type first, then fill only its sections. Mode: Working by default; Audit when
the document is a formal record for review or acceptance. Leave out empty sections.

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
