---
id: REG-DOCUMENT-REGISTER
type: register
title: Document register
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Product owner
updated: 2026-12-31
---
# Document register

Every version of every document. Rebuilt by `tools/check_knowledge.py --write`, which keeps the recorded content hash of
approved, superseded and withdrawn versions so that an edit in place shows.

| Document | Version | Status | Title | File | Content SHA-256 | Based on |
|---|---|---|---|---|---|---|
| DOC-001 | 1.0.0 | SUPERSEDED | Booking design | 05_Artifacts/documents/DOC-001_v1.0.0_booking-design.md | d95d4286dda0d569c45fe9d98a3f2d2f63bdb5378b40ce22d51d8b08101aafef | REQ-001@0.1.0, RUL-001@0.1.0 |
| DOC-001 | 1.1.0 | APPROVED | Booking design | 05_Artifacts/documents/DOC-001_v1.1.0_booking-design.md | b27133b4bbe830d985920f044ea6416c945af1cdf0f609877f733cd9aa863aac | REQ-001@0.1.0, RUL-001@0.1.0, RUL-002@0.1.0, DEC-001@0.1.0 |
| DOC-002 | 0.1.0 | DRAFT | Booking status for the clinic manager | 05_Artifacts/documents/DOC-002_v0.1.0_status-report.md | 8f9a83112c75305e02e6a487db5a8b7e76a65774be6a47a3493e526ba90a34b0 | REQ-001@0.1.0, TST-001@0.1.0, EVD-001@0.1.0 |
