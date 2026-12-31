---
id: API-001
type: api
title: Create a booking
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Tech lead
updated: 2026-12-31
trace_up: [FLW-001]
---
# API-001 Create a booking

## Purpose

Hold and book a slot.

## Endpoint

`POST /bookings`

## Request

Slot id and patient id; see [[DAT-001]].

## Response

`201` with the booking id and hold end time.

## Errors

`409` when the slot is no longer free; `422` when the slot is more than 30 days ahead.

## Open items

None.
