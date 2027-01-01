---
id: DEC-001
type: decision
title: Hold a slot for 15 minutes while the patient confirms
project: Clinic_Booking_Demo
status: APPROVED
version: 0.1.0
owner: Product owner
updated: 2026-12-31
sources: [SRC-002]
trace_up: [REQ-001]
approved_by: Product owner
approved_on: 2026-12-31
quotes:
  - source: SRC-002
    text: "We agreed to hold a slot for 15 minutes."
---
# DEC-001 Hold a slot for 15 minutes while the patient confirms

## Context

Two patients can pick the same slot at once ([[REQ-001]]). The meeting of 2026-12-20 discussed a hold ([[SRC-002]]).

## Options

1. **Hold 15 minutes:** few lost slots · a slot can sit unused for 15 minutes.
2. **No hold:** simplest · double bookings possible.

## Decision

Hold a slot for 15 minutes.

## Consequences

[[RUL-002]] is added; [[FLW-001]] and [[API-001]] must show the hold.

## Open items

None.
