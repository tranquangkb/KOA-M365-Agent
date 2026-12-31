---
name: koa-gates
description: Select the KOA gates that apply to a task, explain what a gate means, give its status, and say where it can run (Copilot, a local or CI runner, or a human authority). Use for any question about gates, PASS or FAIL, gate ids such as K08-G04 or G08, or release readiness.
---
# KOA gates

## 1. Select the gates (record `selected_gates`)
For each stage in scope, start with its direct gate from the stage matrix (see koa-reference). Add every other gate that really applies, with the reason. Gate systems are separate namespaces:

| System | Scope | When it applies |
|---|---|---|
| Kxx-Gyy | Module gates and the stage matrix | Always for the stage it is attached to |
| G00-G11 | Execution quality taxonomy | Only with a gate contract, a runner and matching authority |
| R1-R6 | Release readiness for a target | Before a target GO or production claim |
| P0-Gxx | P0 control workbook | When P0 controls apply |
| UG-Gxx | Universal engineering rules | When a universal rule applies; UG-G09 needs independent review |
| SK-01-SK-18 | Package gate suite | Package verification (`run_gates.py`: 7 fixed + 18 SK ids) |

No 1:1 mapping between G00-G11 and Kxx-Gyy has evidence. Keep them apart. The package's own gate registry uses
`COSK3-G00` to `COSK3-G27` and `COSK3-B03-G01` to `G07` (state CANDIDATE) with other meanings for the same numbers:
always write those with the `COSK3-` prefix and never read `G08` as `COSK3-G08`.

Every module K00-K14 has the same four blocking gates: G01 scope, authority and input contract resolve; G02 all rule
and normative references resolve; G03 outputs and negative/failure semantics are evidenced; G04 affected checks and
independent gap audit pass. The registry lists them as PASS; that is a registry value, not a run you can cite.

## 2. Give a status
A gate is PASS only when all hold:
1. the input has the right version and hash;
2. the check actually ran;
3. its pass condition is met;
4. the evidence can be re-checked;
5. review or approval is present when the gate requires it.

Otherwise:
| Situation | Status |
|---|---|
| Check not run, or no log | NOT_RUN |
| Required input or source missing | OPEN or BLOCKED |
| Required reviewer or authority missing | HOLD |
| Evidence is for another hash | STALE |
| Format valid but inventory empty | NOT_MEASURABLE |
| Check ran and failed | FAIL |

A blocking extra gate that has not passed cannot be bypassed by a PASS of the direct gate.

## 3. Where a gate can run
| Check | In Copilot | Local or CI runner | Human authority |
|---|---|---|---|
| Registry and source discovery | Search, open, cite | Optional registry parser | Knowledge owner when in conflict |
| Hash, ZIP, manifest | Only on bytes you can read (Code Interpreter on an uploaded file) | `sha256sum`, `verify_package.py` | Reviewer confirms evidence |
| Package gate suite | Read the report; never count it as run here | `run_gates.py` on the frozen ZIP or tree | Independent reviewer |
| Functional, negative, target tests | Summarize results | Native project or target environment | Project or target owner |
| Exception and acceptance | Prepare the record | Policy evaluator if any | Authorized approver |

## 4. Report
```
selected_gates:
- K08-G03 (direct gate of S10) | NOT_RUN | no test log for hash ...
- G08 Independent Review (extra: acceptance needs it) | HOLD | no independent reviewer named
Overall: not ready. Missing: ...
```

## Examples
- A file passes its schema check but the inventory it describes is empty: format valid, completeness `NOT_MEASURABLE`.
- A decision record says "not affected" with no justification: the policy gate FAILs even when the schema passes.
- The reviewer signed an older hash: review `STALE`; a new signature is needed.
- A required external snapshot is missing: dependent gates `NOT_RUN` or `BLOCKED`.
