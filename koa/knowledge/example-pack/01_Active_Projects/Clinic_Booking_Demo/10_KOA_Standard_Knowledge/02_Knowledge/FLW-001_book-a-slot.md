---
id: FLW-001
type: flow
title: Book a slot
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Product owner
updated: 2026-12-31
trace_up: [RUL-001, RUL-002]
---
# FLW-001 Book a slot

## Purpose

A patient books an appointment.

## Trigger

The patient opens the booking page.

## Steps

1. The patient picks a free slot within 30 days ([[RUL-001]]).
2. The system holds the slot ([[RUL-002]]).
3. The patient confirms and the slot is booked.

## Outcomes

Booked, or the hold ends and the slot is free again.

## Open items

None.
