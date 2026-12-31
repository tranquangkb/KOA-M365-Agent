---
id: REG-TRACE-MATRIX
type: register
title: Trace matrix
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Product owner
updated: 2026-12-31
---
# Trace matrix

Rebuilt by `tools/check_knowledge.py --write`; do not edit by hand.

| From | Relation | To |
|---|---|---|
| API-001 | trace_up | FLW-001 |
| CMP-001 | trace_up | API-001 |
| CMP-001 | trace_up | DAT-001 |
| DAT-001 | trace_up | API-001 |
| DEC-001 | trace_up | REQ-001 |
| DEC-001 | sources | SRC-002 |
| EVD-001 | trace_up | TST-001 |
| EVD-001 | sources | SRC-003 |
| FLW-001 | trace_up | RUL-001 |
| FLW-001 | trace_up | RUL-002 |
| GLO-001 | sources | SRC-001 |
| PRJ-001 | sources | SRC-001 |
| REQ-001 | sources | SRC-001 |
| REQ-001 | verified_by | TST-001 |
| RUL-001 | trace_up | REQ-001 |
| RUL-001 | sources | SRC-001 |
| RUL-001 | verified_by | TST-002 |
| RUL-002 | trace_up | DEC-001 |
| RUL-002 | sources | SRC-002 |
| RUL-002 | verified_by | TST-001 |
| TST-001 | trace_up | RUL-002 |
| TST-001 | trace_up | REQ-001 |
| TST-001 | sources | SRC-003 |
| TST-001 | evidence | EVD-001 |
| TST-002 | trace_up | RUL-001 |
