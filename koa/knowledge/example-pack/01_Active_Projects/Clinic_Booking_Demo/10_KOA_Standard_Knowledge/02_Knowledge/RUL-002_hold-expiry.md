---
id: RUL-002
type: rule
title: A hold ends after 15 minutes
project: Clinic_Booking_Demo
status: VERIFIED
version: 0.1.0
owner: Clinic operations lead
updated: 2026-12-31
sources: [SRC-002]
trace_up: [DEC-001]
verified_by: [TST-001]
quotes:
  - source: SRC-002
    text: "A held slot is released after 15 minutes without confirmation."
---
# RUL-002 A hold ends after 15 minutes

## Purpose

Stop double bookings without blocking slots for long ([[DEC-001]]).

## Scope

Slots in the booking flow.

## Rule

A held slot is free again 15 minutes after the hold starts unless the patient confirms.

## Exceptions

None.

## Open items

None.
