---
id: REG-DOCUMENT-TRACE
type: register
title: Document trace
project: Clinic_Booking_Demo
status: CANDIDATE
version: 0.1.0
owner: Product owner
updated: 2026-12-31
---
# Document trace

Which document versions use which knowledge items. STALE means the item changed after the document was written.
Rebuilt by `tools/check_knowledge.py --write`.

| Item | Item version | Document | Document version | Trace status |
|---|---|---|---|---|
| DEC-001 | 0.1.0 | DOC-001 | 1.1.0 | CURRENT |
| EVD-001 | 0.1.0 | DOC-002 | 0.1.0 | CURRENT |
| REQ-001 | 0.1.0 | DOC-001 | 1.0.0 | HISTORICAL |
| REQ-001 | 0.1.0 | DOC-001 | 1.1.0 | CURRENT |
| REQ-001 | 0.1.0 | DOC-002 | 0.1.0 | CURRENT |
| RUL-001 | 0.1.0 | DOC-001 | 1.0.0 | HISTORICAL |
| RUL-001 | 0.1.0 | DOC-001 | 1.1.0 | CURRENT |
| RUL-002 | 0.1.0 | DOC-001 | 1.1.0 | CURRENT |
| TST-001 | 0.1.0 | DOC-002 | 0.1.0 | CURRENT |
