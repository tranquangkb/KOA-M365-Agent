---
id: WFL-001
type: workflow
title: Delivery workflow for a change
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Product owner
updated: 2026-12-31
bpmn: WORKFLOW.bpmn
bpmn_sha256: bd923fc0ab1135bccd5a863e6cdf108af0a37e8b7c14bfad5729da16d792c009
open_items: []
---
# WFL-001 Delivery workflow for a change

## Purpose

How this project takes a change from request to delivery: who does each step, what each step needs and makes, and
where the product owner approves. A made-up example. The BPMN file `WORKFLOW.bpmn` is the source; the table below is
generated from it with `check_knowledge.py --write`. KOA follows it one step at a time and records each step in
`07_Assurance/WORKFLOW_LOG.md`.

## Steps

| Step | Id | Kind | Name | Owner | Inputs | Outputs | Next |
|---|---|---|---|---|---|---|---|
| 1 | Start_Delivery | start | Change requested | Business analyst | - | - | 2 |
| 2 | Task_WriteRequirements | task | Write requirements | Business analyst | - | Requirements | 3 |
| 3 | Task_DraftDesign | task | Draft design note | Architect | Requirements | Design note | 4 |
| 4 | Task_ApproveDesign | approval | Approve design note | Product owner | Design note | - | 5 |
| 5 | Gateway_Design | decision | Design approved? | Product owner | - | - | 6 (approved); 7 (rejected) |
| 6 | Task_BuildFeature | task | Build booking feature | Developer | Design note | Pull request | 8 |
| 7 | Task_ReviseDesign | task | Revise design note | Architect | - | Design note | 4 |
| 8 | Task_RunTests | task | Run acceptance tests | Tester | Pull request | Test evidence | 9 |
| 9 | End_Delivery | end | Change delivered | Tester | - | - | end |

## Open items

None.
