---
id: REG-INDEX
type: register
title: Pack index
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Product owner
updated: 2026-12-31
---
# Clinic booking demo knowledge pack

A made-up example of the KOA knowledge standard. The booking rules are verified; the flow, API and data are drafts,
and the pack waits on an independent reviewer.

Rebuilt by `tools/check_knowledge.py --write`; do not edit the table by hand.

| Id | Type | Status | Title | File |
|---|---|---|---|---|
| API-001 | api | CANDIDATE | Create a booking | 02_Knowledge/API-001_create-booking.md |
| CMP-001 | component | CANDIDATE | Booking service | 02_Knowledge/CMP-001_booking-service.md |
| DAT-001 | data | CANDIDATE | Booking | 02_Knowledge/DAT-001_booking.md |
| DEC-001 | decision | APPROVED | Hold a slot for 15 minutes while the patient confirms | 04_Decisions_Risks_Gaps/DEC-001_hold-time.md |
| EVD-001 | evidence | VERIFIED | Test run of the hold expiry | 01_Source_Evidence/EVD-001_hold-test-run.md |
| FLW-001 | flow | CANDIDATE | Book a slot | 02_Knowledge/FLW-001_book-a-slot.md |
| GLO-001 | glossary | VERIFIED | Glossary | 02_Knowledge/GLOSSARY.md |
| PRJ-001 | profile | VERIFIED | Clinic booking demo | 00_Project_Profile/PROJECT_PROFILE.md |
| REQ-001 | requirement | VERIFIED | Patients book a slot online | 02_Knowledge/REQ-001_online-booking.md |
| RUL-001 | rule | VERIFIED | Bookings open up to 30 days ahead | 02_Knowledge/RUL-001_booking-window.md |
| RUL-002 | rule | VERIFIED | A hold ends after 15 minutes | 02_Knowledge/RUL-002_hold-expiry.md |
| TST-001 | test | VERIFIED | A hold ends after 15 minutes | 07_Assurance/TST-001_hold-expires.md |
| TST-002 | test | CANDIDATE | Slots beyond 30 days cannot be booked | 07_Assurance/TST-002_booking-window.md |
| WFL-001 | workflow | CANDIDATE | Delivery workflow for a change | 00_Project_Profile/WORKFLOW.md |
