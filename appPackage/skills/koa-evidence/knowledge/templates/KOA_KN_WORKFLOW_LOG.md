---
id: REG-WORKFLOW-LOG
type: register
title: Workflow log
project: <Project folder name>
status: CANDIDATE
version: 0.1.0
owner: <role>
updated: <YYYY-MM-DD>
---
<!-- KOA knowledge template: register. Save as 07_Assurance/WORKFLOW_LOG.md; remove this line. -->
# Workflow log

One row each time a step of `00_Project_Profile/WORKFLOW.md` starts, ends or is approved. Step is the BPMN id.
Status is STARTED, DONE, APPROVED, REJECTED or BLOCKED; APPROVED and REJECTED only at approval steps, by the role of
the step's lane. Rows are added, never edited or removed.

| Step | Status | By | Date | Evidence |
|---|---|---|---|---|
