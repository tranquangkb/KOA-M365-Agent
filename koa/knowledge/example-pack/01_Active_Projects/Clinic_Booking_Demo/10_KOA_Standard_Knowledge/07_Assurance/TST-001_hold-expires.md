---
id: TST-001
type: test
title: A hold ends after 15 minutes
project: Clinic_Booking_Demo
status: VERIFIED
version: 0.1.0
owner: QA lead
updated: 2026-12-31
sources: [SRC-003]
trace_up: [RUL-002, REQ-001]
evidence: [EVD-001]
---
# TST-001 A hold ends after 15 minutes

## Objective

Prove [[RUL-002]] in the prototype.

## Preconditions

Prototype build of 2026-12-30 with a test clock.

## Steps

1. Hold a slot.
2. Move the clock 15 minutes.
3. Read the slot.

## Expected result

The slot is free again.

## Result

PASS on synthetic data ([[EVD-001]]).

## Open items

None.
