---
id: TST-002
type: test
title: Slots beyond 30 days cannot be booked
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: QA lead
updated: 2026-12-31
trace_up: [RUL-001]
evidence: []
open_items: [Run in the prototype (QA lead)]
---
# TST-002 Slots beyond 30 days cannot be booked

## Objective

Prove [[RUL-001]].

## Preconditions

A slot 31 days ahead.

## Steps

1. Try to book it.

## Expected result

`422` and no booking.

## Result

NOT_RUN.

## Open items

- Run in the prototype (QA lead).
