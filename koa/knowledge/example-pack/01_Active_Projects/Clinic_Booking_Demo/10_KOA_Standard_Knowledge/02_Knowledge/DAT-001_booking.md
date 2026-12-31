---
id: DAT-001
type: data
title: Booking
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Tech lead
updated: 2026-12-31
trace_up: [API-001]
---
# DAT-001 Booking

## Purpose

One booking or hold of one slot.

## Fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| booking_id | string | yes | unique id |
| slot_id | string | yes | the slot |
| status | enum | yes | HELD, BOOKED, EXPIRED |
| hold_until | datetime | when HELD | end of the hold |

## Constraints

One HELD or BOOKED booking per slot.

## Lifecycle

Created HELD by [[API-001]], set BOOKED on confirmation, EXPIRED by [[RUL-002]].

## Open items

None.
