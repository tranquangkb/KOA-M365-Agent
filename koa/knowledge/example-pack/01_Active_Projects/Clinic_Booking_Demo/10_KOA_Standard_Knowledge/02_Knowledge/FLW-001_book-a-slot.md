---
id: FLW-001
type: flow
title: Book a slot
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.2.0
owner: Product owner
updated: 2026-12-31
trace_up: [RUL-001, RUL-002]
bpmn: FLW-001_book-a-slot.bpmn
bpmn_sha256: b0a12463ae5005c164222ffbc70678c2f92833cc6e75827f8e635210eb040a22
---
# FLW-001 Book a slot

## Purpose

A patient books an appointment.

## Trigger

The patient opens the booking page.

## Steps

| Step | Id | Kind | Name | Owner | Inputs | Outputs | Next |
|---|---|---|---|---|---|---|---|
| 1 | Start_Book | start | Booking page opened | Patient | - | - | 2 |
| 2 | Task_PickSlot | task | Pick free slot | Patient | - | - | 3 |
| 3 | Task_HoldSlot | task | Hold the slot | Booking system | - | - | 4 |
| 4 | Gateway_Confirm | decision | Confirmed within 15 minutes? | Booking system | - | - | 5 (confirmed); 6 (hold expired, default) |
| 5 | Task_BookSlot | task | Book the slot | Booking system | - | - | 7 |
| 6 | Task_ReleaseSlot | task | Release the slot | Booking system | - | - | 8 |
| 7 | End_Booked | end | Slot booked | Booking system | - | - | end |
| 8 | End_Free | end | Slot free again | Patient | - | - | end |

## Outcomes

Booked, or the hold ends and the slot is free again. The patient can pick only slots within 30 days
([[RUL-001]]); the hold lasts 15 minutes ([[RUL-002]]). The diagram is `FLW-001_book-a-slot.bpmn`; the steps
are generated from it.

## Open items

None.
