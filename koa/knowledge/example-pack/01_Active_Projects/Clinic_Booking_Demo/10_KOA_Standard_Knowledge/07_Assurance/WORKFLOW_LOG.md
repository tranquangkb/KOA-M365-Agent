---
id: REG-WORKFLOW-LOG
type: register
title: Workflow log
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Product owner
updated: 2026-12-31
---
# Workflow log

One row each time a step of `00_Project_Profile/WORKFLOW.md` starts, ends or is approved. Step is the BPMN id.
Rows are added, never edited or removed.

| Step | Status | By | Date | Evidence |
|---|---|---|---|---|
| Task_WriteRequirements | DONE | Business analyst | 2026-12-16 | REQ-001 |
| Task_DraftDesign | DONE | Architect | 2026-12-20 | DOC-001 v1.0.0 |
| Task_ApproveDesign | REJECTED | Product owner | 2026-12-21 | hold time not decided |
| Task_ReviseDesign | DONE | Architect | 2026-12-22 | DOC-001 v1.1.0 |
| Task_ApproveDesign | APPROVED | Product owner | 2026-12-23 | DOC-001 v1.1.0 |
