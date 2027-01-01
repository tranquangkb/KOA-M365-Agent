---
id: RUL-001
type: rule
title: Bookings open up to 30 days ahead
project: Clinic_Booking_Demo
status: VERIFIED
version: 0.1.0
owner: Clinic operations lead
updated: 2026-12-31
sources: [SRC-001]
trace_up: [REQ-001]
verified_by: [TST-002]
quotes:
  - source: SRC-001
    text: "A slot can be booked only if it starts within 30 days of today."
---
# RUL-001 Bookings open up to 30 days ahead

## Purpose

Keep the schedule manageable for the clinic.

## Scope

All online bookings.

## Rule

A slot can be booked only if it starts within 30 days of today.

## Exceptions

None.

## Open items

None.
