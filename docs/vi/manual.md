# KOA — Hướng dẫn vận hành (Operating Manual)

**Phiên bản:** 0.7.0 | **Trạng thái:** CANDIDATE (chưa phê duyệt) | **Áp dụng:** KOA 0.7.0, workflow `COS-WF-001`

Nhãn dùng trong tài liệu: **[WF]** = yêu cầu có trong workflow YAML; **[MP]** = thực hành đề xuất của manual, không phải yêu cầu của workflow.

## 1. Mục đích và giới hạn
KOA (Knowledge Orchestration & Assurance Framework) điều phối công việc từ yêu cầu, chọn nguồn, kiểm soát baseline, xây dựng knowledge, thực thi, kiểm thử, review, phát hành đến ghi nhận bài học. Tài liệu này diễn giải **workflow đã xác nhận** thành thao tác cho người vận hành. Các biểu mẫu và ví dụ trong manual là hướng dẫn triển khai, không tự tạo rule/gate mới.

**Nguồn authority chính:** `00_COS_Core/07_Generation_Reconstruction/workflows/KOA_OPERATING_WORKFLOW.md` (KOA Operating Workflow 0.7.0). Phải đối chiếu YAML companion, registry, gates và artifact contracts của đúng baseline trước khi dùng để phê duyệt sản phẩm.

## 2. Repository và baseline
KOA giữ nguyên ba thư mục gốc vật lý:
- `00_COS_Core`: rules, workflow, schemas, gates, templates, verification, release.
- `01_Active_Projects`: hồ sơ, quyết định, evidence và artifacts từng dự án.
- `02_Reference_Knowledge`: tài liệu tham khảo có provenance và phạm vi áp dụng.

Tên `COS` trong đường dẫn và mã `COSK3-*` chỉ là compatibility identifier; **KOA** là logical authority. Không tự đổi tên folder/ID. Không sử dụng COS historical baseline làm authority hiện tại.

**Gói canonical:** ghi tên file ZIP và SHA-256 kỳ vọng của gói KOA đang dùng theo hồ sơ phát hành của gói.

### Khởi tạo phiên làm việc
1. Xác định yêu cầu, project, quyền truy cập và scope.
2. Xác định đúng package/role, phiên bản, hash, các quyết định đang có hiệu lực và controlled delta.
3. Nếu chưa kiểm tra được hash/authority: ghi `NOT_VERIFIED` hoặc `HOLD`, không thay bằng package cùng tên.
4. Làm việc trên bản sao khi cần thay đổi; không ghi đè canonical baseline.
5. Giữ các trạng thái `CONFIRMED`, `CANDIDATE`, `ASSUMPTION`, `OPEN`, `HOLD` riêng biệt.

**Windows: kiểm tra ZIP trước khi giải nén** (ví dụ nếu file đã được tải hợp lệ):
```powershell
$zip = 'C:\KOA\KOA.zip'
(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLowerInvariant()
```
Chỉ tiếp tục khi hash khớp toàn bộ chuỗi kỳ vọng và quyền truy cập hợp lệ. Không dùng `--allow-hash-mismatch` để vượt baseline lock.

## 2A. Entry, điều kiện dừng toàn cục và vòng lặp (từ YAML)

| Trường YAML | Giá trị |
|---|---|
| workflow_id | `COS-WF-001` (ổn định, giữ nguyên; schema yêu cầu đúng giá trị này) |
| name / version / status | KOA end-to-end evidence-driven operating workflow / 0.7.0 / APPROVED |
| framework_identity.status | ACTIVE_STANDARD |
| applies_to | simple chat chuẩn hóa thành task; analysis; artifact creation; controlled mutation; gap remediation; release; toàn bộ lifecycle COSK3-P00 đến P15 |
| entry.required | raw user message; available context; authority context |
| entry.defaults | preserve user language; least-privilege execution; no invented facts |
| entry.clarify_only_when | một lựa chọn còn thiếu làm đổi kết quả và không giải quyết được bằng thao tác read-only |
| canonical_path | `00_COS_Core/07_Generation_Reconstruction/workflows/KOA_OPERATING_WORKFLOW.yaml` |
| compatibility | stable_workflow_id_preserved = true; legacy_aliases = COS, KORA; legacy_path = `.../COS_OPERATING_WORKFLOW.yaml`; physical_root_preserved = `00_COS_Core`; canonical_id_namespace_preserved = COSK3 |

**Điều kiện dừng toàn cục (`global_stop_conditions`):** unresolved blocking authority; unsafe or unauthorized mutation; baseline hash mismatch; missing required evidence; failed blocking gate; iteration limit exceeded.

**Vòng lặp (`iteration`):** tối đa 10 vòng. Tiếp tục khi: còn in-scope technical gap > 0; gate bị ảnh hưởng FAIL; có reference chưa resolve; acceptance criterion chưa đạt. Dừng khi: in-scope technical gap = 0; mọi gate bị ảnh hưởng PASS; mọi deliverable yêu cầu có mặt. Blocker phụ thuộc điều kiện ngoài phạm vi: ghi `OUT_OF_SCOPE_EXTERNAL_CONSTRAINT`, không bao giờ báo là đã giải quyết.

## 3. Compact prompt contract (COMPACT_V3)
Mỗi yêu cầu được chuẩn hóa theo bảy trường quyết định kết quả:

| Trường | Câu hỏi vận hành |
|---|---|
| objective | Cần đạt kết quả gì? |
| lifecycle phases | Áp dụng P00–P15 nào? |
| scope | Bao gồm và loại trừ gì? |
| evidence | Nguồn và bằng chứng nào có thể dùng? |
| workflow | Nhánh thực thi/kiểm soát nào? |
| deliverables | Đầu ra, vị trí, định dạng nào? |
| acceptance | Điều kiện nghiệm thu và bằng chứng gì? |

Authority, rollback và unknowns là conditional controls, nằm trong khối `controls` và chỉ bổ sung khi liên quan. Schema: `00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/compact_prompt_packet.schema.json`; template: `.../COMPACT_PROMPT_PACKET_TEMPLATE.yaml`. Không tự tạo giá trị mặc định có tính phê duyệt.

**Ví dụ packet (hợp lệ theo schema):**
```yaml
objective: Đánh giá tác động của thay đổi API contract v2
lifecycle_phases:
- COSK3-P05
- COSK3-P06
- COSK3-P08
scope: Chỉ phân tích tác động API; không triển khai production
evidence:
- API contract v2
- Decision register
workflow:
  workflow_id: COS-WF-001
  tier: T1
  selected_stages:
  - S00
  - S01
  - S02
  - S03
  - S04
  - S05
  - S06
  - S07
  - S08
  - S10
  - S11
  - S13
  - S15
  phase_basis: keyword_match
deliverables:
- Impact assessment
acceptance:
- Mọi thay đổi có evidence; blocker được xử lý hoặc HOLD
controls:
  unknowns: []
```
- `lifecycle_phases` dùng dạng `COSK3-Pxx` hoặc `UNSPECIFIED`; `evidence`, `deliverables`, `acceptance` là mảng; `workflow` là object có đủ bốn trường; `authority`, `rollback`, `unknowns` nằm trong `controls`.
- Giá trị `tier: T1` và `phase_basis: keyword_match` chỉ để minh họa. Tier T0-T3 được định nghĩa trong chat router `00_COS_Core/07_Generation_Reconstruction/chat_router/CHAT_TO_WORKFLOW_ROUTER.yaml` (tên tier và stage chạy: mục 14.1). Ý nghĩa của ba giá trị phase_basis chưa tìm thấy ở nguồn chính thức nào đã đọc.
- **Lưu ý template:** `COMPACT_PROMPT_PACKET_TEMPLATE.yaml` có dòng `profile: COMPACT_V3`, nhưng schema không khai báo `profile` và đặt `additionalProperties: false` ở cấp cao nhất. Một packet có `profile` bị schema từ chối. Baseline bất biến nên manual không sửa; chủ framework cần quyết định bỏ `profile` khỏi template hoặc thêm vào schema qua controlled delta.

**Validate packet (cần Python 3, `jsonschema` ≥ 4 và `PyYAML`):** lưu đoạn dưới thành `validate_packet.py`, chạy `python validate_packet.py compact_prompt_packet.schema.json packet.yaml`. Exit code 0 là hợp lệ.
```python
import json, sys, yaml
from jsonschema import Draft202012Validator
schema = json.load(open(sys.argv[1], encoding="utf-8"))
packet = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))
errors = sorted(Draft202012Validator(schema).iter_errors(packet), key=lambda e: list(map(str, e.path)))
for e in errors:
    print("FAIL", "/".join(map(str, e.path)) or "(root)", "-", e.message[:120])
print("RESULT", "FAIL" if errors else "PASS")
sys.exit(1 if errors else 0)
```


## 4. Chọn lifecycle P00–P15
| Phase | Ý nghĩa |
|---|---|
| P00 | Knowledge Foundation |
| P01 | Opportunity / Presales / Proposal |
| P02 | Contract-to-Delivery |
| P03 | Project Governance |
| P04 | Discovery |
| P05 | Requirements |
| P06 | Architecture / Design |
| P07 | Source / IaC / Data / Integration |
| P08 | UT / IT / SAT / UAT |
| P09 | Migration / Upgrade / Modernization |
| P10 | Deployment / Go-Live |
| P11 | Transition / Handover |
| P12 | Warranty / Hypercare |
| P13 | Operations / Maintenance / Enhancement |
| P14 | Retirement / Decommission |
| P15 | Lessons Learned / Knowledge Reuse |

Bảng dưới lấy từ `project_lifecycle.phases` của YAML (coverage = `COMPLETE_P00_P15`). Ghi chú: YAML đặt P00 ở `COSK3-ROLE-001` còn P01-P15 ở `COSK3-ROLE-011` đến `-025`; manual chỉ ghi lại dữ kiện này. `registry_ref`: `00_COS_Core/02_Canonical_Registry/b01_b05_merged/B01/core/registry/lifecycle_phase_registry.json` (chưa đọc nội dung). `execution_rule`: áp dụng S00-S15 trong từng phase đã chọn và giữ phase owner, minimum artifacts, gate evidence, external runtime constraints. `runtime_status = NOT_CHECKED` nghĩa là chưa có kiểm tra runtime; không suy ra PASS.

| phase_id | Tên | owner_role_id | minimal_artifact_ids | coverage_status | runtime_status |
|---|---|---|---|---|---|
| COSK3-P00 | Knowledge Foundation | COSK3-ROLE-001 | ART-001, ART-002, ART-003 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P01 | Opportunity / Presales / Proposal | COSK3-ROLE-011 | ART-101, ART-102, ART-103 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P02 | Contract-to-Delivery | COSK3-ROLE-012 | ART-201, ART-202, ART-203 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P03 | Project Governance | COSK3-ROLE-013 | ART-301, ART-302 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P04 | Discovery | COSK3-ROLE-014 | ART-401, ART-402 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P05 | Requirements | COSK3-ROLE-015 | ART-501, ART-502 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P06 | Architecture / Design | COSK3-ROLE-016 | ART-601, ART-602, ART-603 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P07 | Source / IaC / Data / Integration | COSK3-ROLE-017 | ART-701, ART-702, ART-703, ART-704 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P08 | UT / IT / SAT / UAT | COSK3-ROLE-018 | ART-801, ART-802, ART-803, ART-804, ART-805 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P09 | Migration / Upgrade / Modernization | COSK3-ROLE-019 | ART-901, ART-902, ART-903 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P10 | Deployment / Go-Live | COSK3-ROLE-020 | ART-1001, ART-1002, ART-1003 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P11 | Transition / Handover | COSK3-ROLE-021 | ART-1101, ART-1102 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P12 | Warranty / Hypercare | COSK3-ROLE-022 | ART-1201, ART-1202 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P13 | Operations / Maintenance / Enhancement | COSK3-ROLE-023 | ART-1301, ART-1302, ART-1303 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P14 | Retirement / Decommission | COSK3-ROLE-024 | ART-1401, ART-1402 | COVERED_SINGLE_OWNER | NOT_CHECKED |
| COSK3-P15 | Lessons Learned / Knowledge Reuse | COSK3-ROLE-025 | ART-1501, ART-1502, ART-1503 | COVERED_SINGLE_OWNER | NOT_CHECKED |


Chọn mọi phase được yêu cầu rõ. Nếu yêu cầu toàn lifecycle, chọn toàn bộ P00–P15. `UNSPECIFIED` chỉ dùng khi yêu cầu không nói tới phase dự án. Coverage **không** đồng nghĩa production authorization.

## 5. Quy trình thực thi S00–S15
| Stage | Người vận hành làm gì | Bằng chứng/đầu ra | Gate trong workflow |
|---|---|---|---|
| S00 Capture request | Ghi nguyên yêu cầu, quyền thao tác | Request envelope | K00-G01 |
| S01 Normalize simple chat | Chuẩn hóa thành packet | Standard prompt packet | K07-G01 |
| S02 Classify intent, risk and scope | Xác định risk, boundary | Routing decision | K12-G01 |
| S03 Resolve authority and permissions | Kiểm tra authority; mutation phải được phép | Authority decision | K00-G01 |
| S04 Lock baseline and inventory | Chọn bản theo hash, inventory | Hash-bound baseline | K01-G01 |
| S05 Retrieve minimum evidence | Thu nguồn cần thiết, đánh dấu thiếu/xung đột | Evidence set | K05-G01 |
| S06 Build knowledge and traceability | Nối nguồn, rule, artifact, uncertainty | Canonical task knowledge | K04-G03 |
| S07 Select rules and workflow branch | Chọn rule/gate từ registry | Applicable rule/gate set | K06-G02 |
| S08 Plan deterministic execution | Chốt output, test, acceptance, rollback | Execution plan | K07-G01 |
| S09 Execute within bounded scope | Thực thi đúng scope, log mutation | Candidate outputs | K12-G03 |
| S10 Validate positive and negative paths | Kiểm tra normal, negative, boundary | Validation evidence | K08-G03 |
| S11 Independent self-review | Review không lặp lại claim chưa chứng minh | Findings ledger | K08-G04 |
| S12 Remediate iteratively | Sửa nhỏ nhất, chạy lại affected stages | Remediated candidate | K08-G04 |
| S13 Reconcile requested vs actual outputs | So yêu cầu, file, hash, quyền, số lượng | Acceptance record | K06-G04 |
| S14 Package, release and rollback-bind | ZIP deterministic, detached SHA-256 | Package + manifest + sidecar | K13-G04 |
| S15 Respond and capture learning | Trả kết quả, giới hạn, bài học | User result + telemetry | K14-G04 |

**Quy tắc xử lý lỗi:** thiếu authority thì chặn mutation; hash mismatch dừng; thiếu evidence phải gắn nhãn; blocking validation failure mở gap; sửa rồi chạy lại các gate chịu ảnh hưởng. Không vượt gate bằng cách diễn đạt lại yêu cầu.



## 5A. Hướng dẫn thao tác và checklist nghiệm thu từng stage

Mỗi stage dưới đây nêu input, actions, output, gate, on_fail **đúng như YAML** (actions giữ nguyên tiếng Anh), rồi các thao tác vận hành và checklist nghiệm thu. **Quy tắc nghiệm thu stage:** stage chỉ được coi là đạt khi mọi dòng **WF** là PASS (hoặc N/A kèm lý do bằng văn bản), gate của stage có kết quả kèm evidence, và không điều kiện `on_fail` nào bị kích hoạt. Dòng **MP** là khuyến nghị: không đạt thì ghi nhận nhưng không tự làm hỏng workflow. Trạng thái mỗi dòng: PASS, FAIL, NOT_RUN, N/A, HOLD; mặc định NOT_RUN, không suy ra PASS. Pass condition và evidence kỳ vọng của từng gate lấy từ `gates.csv` của module tương ứng.

### S00 — Capture request

- **YAML:** inputs = raw message; outputs = request envelope; gate = `K00-G01`; next = S01; on_fail = "Fail closed on missing authority for side effects"
- **Actions (YAML):** (1) extract objective, named entities, requested deliverables and explicit constraints; (2) record user language and direct identifiers; (3) reject empty or contradictory request envelopes
- **Gate `K00-G01`:** pass condition (`gates.csv` của K00): "Scope, authority and input contract resolve"; evidence kỳ vọng: `policy.yaml; module_manifest.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Trích objective, named entities, deliverables và explicit constraints từ raw message.
  - [WF] Ghi ngôn ngữ người dùng và direct identifiers (người, hệ thống, tệp hoặc URL được nêu đích danh).
  - [WF] Loại bỏ envelope rỗng hoặc tự mâu thuẫn; chỉ hỏi lại khi một lựa chọn còn thiếu làm đổi kết quả và không giải quyết được bằng thao tác read-only.
  - [MP] Lưu nguyên văn yêu cầu, requester, thời điểm; đánh dấu phần đọc và phần thay đổi.

**Checklist nghiệm thu S00**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S00-C01 | WF | Output `request envelope` tồn tại và đầy đủ theo các tiêu chí dưới đây | request envelope | NOT_RUN |
| S00-C02 | WF | Request envelope nêu objective, named entities, deliverables yêu cầu và explicit constraints | Request envelope | NOT_RUN |
| S00-C03 | WF | Ngôn ngữ người dùng và direct identifiers đã được ghi | Request envelope: trường ngôn ngữ và identifiers | NOT_RUN |
| S00-C04 | WF | Envelope rỗng hoặc mâu thuẫn bị từ chối, không chuyển sang S01 | Ghi nhận lý do từ chối hoặc xác nhận envelope hợp lệ | NOT_RUN |
| S00-C05 | WF | Điều kiện dừng được tuân thủ: Fail closed on missing authority for side effects | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S00-C06 | WF | Gate K00-G01 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Scope, authority and input contract resolve"; chưa chạy thì NOT_RUN | policy.yaml; module_manifest.json | NOT_RUN |
| S00-C07 | MP | Nguyên văn yêu cầu, requester và thời điểm được lưu | Request envelope | NOT_RUN |

### S01 — Normalize simple chat

- **YAML:** inputs = request envelope; outputs = standard prompt packet; gate = `K07-G01`; next = S02; on_fail = "Ask one question only if material ambiguity remains"
- **Actions (YAML):** (1) produce the COMPACT_V3 prompt packet; (2) retain only outcome-driving fields at top level; (3) emit authority, rollback and unknowns only when relevant
- **Gate `K07-G01`:** pass condition (`gates.csv` của K07): "Scope, authority and input contract resolve"; evidence kỳ vọng: `policy.yaml; module_manifest.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Điền bảy trường COMPACT_V3 ở cấp cao nhất.
  - [WF] Đặt authority, rollback, unknowns trong khối `controls`, và chỉ khi liên quan.
  - [MP] Validate packet bằng schema (mục 3). Ghi exit code.

**Checklist nghiệm thu S01**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S01-C01 | WF | Output `standard prompt packet` tồn tại và đầy đủ theo các tiêu chí dưới đây | standard prompt packet | NOT_RUN |
| S01-C02 | WF | Có prompt packet COMPACT_V3 được tạo từ request envelope | Prompt packet | NOT_RUN |
| S01-C03 | WF | Chỉ bảy trường outcome-driving nằm ở cấp cao nhất: objective, lifecycle_phases, scope, evidence, workflow, deliverables, acceptance | Packet và kết quả validate schema | NOT_RUN |
| S01-C04 | WF | authority, rollback, unknowns chỉ xuất hiện (trong khối controls) khi liên quan | Packet; lý do khi có controls | NOT_RUN |
| S01-C05 | WF | Điều kiện dừng được tuân thủ: Ask one question only if material ambiguity remains | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S01-C06 | WF | Gate K07-G01 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K07; chưa chạy thì NOT_RUN | policy.yaml; module_manifest.json | NOT_RUN |
| S01-C07 | MP | Packet pass jsonschema với compact_prompt_packet.schema.json (exit code 0); xem lưu ý về `profile` ở mục 3 | Log validate | NOT_RUN |

### S02 — Classify intent, risk and scope

- **YAML:** inputs = prompt packet; outputs = routing decision; gate = `K12-G01`; next = S03; on_fail = "Escalate risk; never downgrade by wording"
- **Actions (YAML):** (1) classify task tier T0-T3; (2) bind explicit project lifecycle phase(s) P00-P15; (3) classify mutation risk without substring false positives
- **Gate `K12-G01`:** pass condition (`gates.csv` của K12): "Scope, authority and input contract resolve"; evidence kỳ vọng: `policy.yaml; module_manifest.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Chọn task tier T0-T3 theo chat router `00_COS_Core/07_Generation_Reconstruction/chat_router/CHAT_TO_WORKFLOW_ROUTER.yaml` và ghi vào workflow.tier (tên tier, tiêu chí và stage chạy: mục 14.1).
  - [WF] Gắn lifecycle phase explicit (COSK3-P00..P15) hoặc UNSPECIFIED; chọn phase_basis.
  - [WF] Phân loại mutation risk theo ngữ nghĩa, không khớp chuỗi con; không hạ rủi ro bằng cách đổi lời.
  - [MP] Phân loại discovery, analysis, generation, mutation, release và ghi lý do rủi ro.

**Checklist nghiệm thu S02**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S02-C01 | WF | Output `routing decision` tồn tại và đầy đủ theo các tiêu chí dưới đây | routing decision | NOT_RUN |
| S02-C02 | WF | Task tier T0-T3 đã chọn và ghi vào workflow.tier | Routing decision | NOT_RUN |
| S02-C03 | WF | Lifecycle phase explicit đã gắn (COSK3-P00..P15 hoặc UNSPECIFIED), phase_basis được ghi | Routing decision, packet | NOT_RUN |
| S02-C04 | WF | Mutation risk phân loại không dựa vào khớp chuỗi con; không hạ rủi ro chỉ bằng đổi cách diễn đạt | Routing decision: risk rationale | NOT_RUN |
| S02-C05 | WF | Điều kiện dừng được tuân thủ: Escalate risk; never downgrade by wording | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S02-C06 | WF | Gate K12-G01 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Scope, authority and input contract resolve"; chưa chạy thì NOT_RUN | policy.yaml; module_manifest.json | NOT_RUN |

### S03 — Resolve authority and permissions

- **YAML:** inputs = routing decision; outputs = authority decision; gate = `K00-G01`; next = S04; on_fail = "Read-only may continue; mutation blocks without authority"
- **Actions (YAML):** (1) resolve authority boundary and applicable confirmation control; (2) separate read-only analysis from external mutation; (3) block unauthorized side effects
- **Gate `K00-G01`:** pass condition (`gates.csv` của K00): "Scope, authority and input contract resolve"; evidence kỳ vọng: `policy.yaml; module_manifest.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Xác định authority boundary và confirmation control áp dụng.
  - [WF] Tách phân tích read-only khỏi external mutation; chặn side effect không được phép.
  - [MP] Tách quyền đọc khỏi quyền sửa, xóa, tải lên; lưu authority decision cùng scope.

**Checklist nghiệm thu S03**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S03-C01 | WF | Output `authority decision` tồn tại và đầy đủ theo các tiêu chí dưới đây | authority decision | NOT_RUN |
| S03-C02 | WF | Authority boundary và confirmation control áp dụng đã xác định | Authority decision | NOT_RUN |
| S03-C03 | WF | Phân tách rõ phân tích read-only và external mutation | Authority decision | NOT_RUN |
| S03-C04 | WF | Không có side effect trái phép; mutation thiếu authority bị chặn | Authority decision và log chặn | NOT_RUN |
| S03-C05 | WF | Điều kiện dừng được tuân thủ: Read-only may continue; mutation blocks without authority | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S03-C06 | WF | Gate K00-G01 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Scope, authority and input contract resolve"; chưa chạy thì NOT_RUN | policy.yaml; module_manifest.json | NOT_RUN |

### S04 — Lock baseline and inventory

- **YAML:** inputs = authorized request; outputs = hash-bound baseline; gate = `K01-G01`; next = S05; on_fail = "Stop on unsafe archive or hash mismatch"
- **Actions (YAML):** (1) inventory the exact baseline; (2) validate archive safety and detached hash when present; (3) freeze package-root-relative scope
- **Gate `K01-G01`:** pass condition (`gates.csv` của K01): "Scope, authority and input contract resolve"; evidence kỳ vọng: `policy.yaml; module_manifest.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Lập inventory của đúng baseline; chọn bản theo role và hash, không theo tên.
  - [WF] Kiểm tra an toàn archive và detached hash nếu có; dừng nếu sai.
  - [WF] Đóng băng phạm vi theo đường dẫn tương đối từ root của package.
  - [MP] Lưu baseline lock record: path, version, SHA-256, manifest, thời điểm.

**Checklist nghiệm thu S04**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S04-C01 | WF | Output `hash-bound baseline` tồn tại và đầy đủ theo các tiêu chí dưới đây | hash-bound baseline | NOT_RUN |
| S04-C02 | WF | Inventory chính xác baseline đã lập (path, size, hash) | Baseline lock record | NOT_RUN |
| S04-C03 | WF | Archive an toàn; detached hash (nếu có) đã kiểm tra và khớp | Log kiểm tra; hash kỳ vọng so với hash thực tế | NOT_RUN |
| S04-C04 | WF | Phạm vi được đóng băng theo package-root-relative path | Baseline lock record: scope | NOT_RUN |
| S04-C05 | WF | Điều kiện dừng được tuân thủ: Stop on unsafe archive or hash mismatch | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S04-C06 | WF | Gate K01-G01 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K01; chưa chạy thì NOT_RUN | policy.yaml; module_manifest.json | NOT_RUN |
| S04-C07 | MP | Hash ZIP khớp hash kỳ vọng của đúng role theo hồ sơ phát hành của gói | Kết quả Get-FileHash và manifest | NOT_RUN |

### S05 — Retrieve minimum evidence

- **YAML:** inputs = baseline and query plan; outputs = evidence set; gate = `K05-G01`; next = S06; on_fail = "Label missing/contradictory evidence"
- **Actions (YAML):** (1) retrieve the minimum authoritative evidence; (2) open referenced content before reliance; (3) record missing, conflicting and inaccessible evidence
- **Gate `K05-G01`:** pass condition (`gates.csv` của K05): "Scope, authority and input contract resolve"; evidence kỳ vọng: `policy.yaml; module_manifest.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Lập query plan tối thiểu và chỉ lấy evidence authoritative cần thiết.
  - [WF] Mở và đọc nội dung được tham chiếu trước khi dựa vào.
  - [WF] Ghi evidence thiếu, mâu thuẫn và không truy cập được.
  - [MP] Ghi phiên bản, vị trí đoạn và độ tin cậy của từng nguồn.

**Checklist nghiệm thu S05**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S05-C01 | WF | Output `evidence set` tồn tại và đầy đủ theo các tiêu chí dưới đây | evidence set | NOT_RUN |
| S05-C02 | WF | Chỉ thu thập evidence authoritative tối thiểu cần cho scope | Evidence set và query plan | NOT_RUN |
| S05-C03 | WF | Mọi nguồn được dựa vào đã được mở và đọc trước khi dùng | Evidence set: trạng thái đã mở | NOT_RUN |
| S05-C04 | WF | Evidence thiếu, mâu thuẫn và không truy cập được đều được ghi | Danh sách missing, conflicting, inaccessible | NOT_RUN |
| S05-C05 | WF | Điều kiện dừng được tuân thủ: Label missing/contradictory evidence | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S05-C06 | WF | Gate K05-G01 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K05; chưa chạy thì NOT_RUN | policy.yaml; module_manifest.json | NOT_RUN |

### S06 — Build knowledge and traceability

- **YAML:** inputs = evidence set; outputs = canonical task knowledge; gate = `K04-G03`; next = S07; on_fail = "Preserve source locations, conflicts and uncertainty"
- **Actions (YAML):** (1) construct canonical task knowledge; (2) bind claims to provenance and lifecycle phase; (3) preserve uncertainty and temporal validity
- **Gate `K04-G03`:** pass condition (`gates.csv` của K04): "Outputs and negative/failure semantics are evidenced"; evidence kỳ vọng: `module_manifest.json; 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Xây canonical task knowledge từ evidence set.
  - [WF] Gắn mỗi claim với provenance và lifecycle phase.
  - [WF] Giữ uncertainty và hiệu lực theo thời gian; không nâng giả thuyết thành sự thật xác nhận.

**Checklist nghiệm thu S06**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S06-C01 | WF | Output `canonical task knowledge` tồn tại và đầy đủ theo các tiêu chí dưới đây | canonical task knowledge | NOT_RUN |
| S06-C02 | WF | Canonical task knowledge được xây dựng từ evidence set | Task knowledge | NOT_RUN |
| S06-C03 | WF | Mỗi claim gắn provenance và lifecycle phase | Traceability map | NOT_RUN |
| S06-C04 | WF | Uncertainty và hiệu lực theo thời gian (temporal validity) được giữ lại | Task knowledge: unknown, candidate, thời điểm hiệu lực | NOT_RUN |
| S06-C05 | WF | Điều kiện dừng được tuân thủ: Preserve source locations, conflicts and uncertainty | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S06-C06 | WF | Gate K04-G03 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Outputs and negative/failure semantics are evidenced"; chưa chạy thì NOT_RUN | module_manifest.json; 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |

### S07 — Select rules and workflow branch

- **YAML:** inputs = canonical task knowledge; outputs = applicable rule/gate set; gate = `K06-G02`; next = S08; on_fail = "Every selected rule resolves through the rule matrix"
- **Actions (YAML):** (1) resolve applicable rules through the canonical rule matrix; (2) select blocking gates and failure semantics; (3) record exclusions and external constraints
- **Gate `K06-G02`:** pass condition (`gates.csv` của K06): "All rule and normative references resolve"; evidence kỳ vọng: `policy.yaml; 00_COS_Core/02_Canonical_Registry/rule_references/RULE_REFERENCE_MATRIX.csv`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Tra canonical rule matrix để chọn rule; mọi rule phải resolve.
  - [WF] Chọn blocking gates cùng failure semantics.
  - [WF] Ghi exclusions và external constraints.
  - [MP] Ghi ID, version, blocking flag và owner của từng rule hoặc gate.

**Checklist nghiệm thu S07**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S07-C01 | WF | Output `applicable rule/gate set` tồn tại và đầy đủ theo các tiêu chí dưới đây | applicable rule/gate set | NOT_RUN |
| S07-C02 | WF | Mọi rule được chọn đều resolve qua canonical rule matrix | Rule/gate set và tham chiếu matrix | NOT_RUN |
| S07-C03 | WF | Blocking gates và failure semantics đã được chọn rõ | Rule/gate set | NOT_RUN |
| S07-C04 | WF | Exclusions và external constraints được ghi | Rule/gate set: exclusions, external constraints | NOT_RUN |
| S07-C05 | WF | Điều kiện dừng được tuân thủ: Every selected rule resolves through the rule matrix | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S07-C06 | WF | Gate K06-G02 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K06; chưa chạy thì NOT_RUN | policy.yaml; 00_COS_Core/02_Canonical_Registry/rule_references/RULE_REFERENCE_MATRIX.csv | NOT_RUN |

### S08 — Plan deterministic execution

- **YAML:** inputs = rule/gate set; outputs = execution plan; gate = `K07-G01`; next = S09; on_fail = "Define outputs, acceptance, rollback and test plan first"
- **Actions (YAML):** (1) define ordered execution steps and bounded outputs; (2) define positive, negative and rollback tests; (3) set observable acceptance criteria before execution
- **Gate `K07-G01`:** pass condition (`gates.csv` của K07): "Scope, authority and input contract resolve"; evidence kỳ vọng: `policy.yaml; module_manifest.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Định nghĩa các bước thực thi có thứ tự và output giới hạn.
  - [WF] Định nghĩa positive, negative và rollback tests.
  - [WF] Chốt acceptance criteria quan sát được trước khi thực thi.
  - [MP] Nêu owner, dependency và điểm dừng cho từng work unit.

**Checklist nghiệm thu S08**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S08-C01 | WF | Output `execution plan` tồn tại và đầy đủ theo các tiêu chí dưới đây | execution plan | NOT_RUN |
| S08-C02 | WF | Các bước thực thi có thứ tự và output giới hạn đã định nghĩa | Execution plan | NOT_RUN |
| S08-C03 | WF | Positive, negative và rollback tests đã định nghĩa | Execution plan: test plan | NOT_RUN |
| S08-C04 | WF | Acceptance criteria quan sát được đã chốt trước khi thực thi | Execution plan: acceptance | NOT_RUN |
| S08-C05 | WF | Điều kiện dừng được tuân thủ: Define outputs, acceptance, rollback and test plan first | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S08-C06 | WF | Gate K07-G01 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K07; chưa chạy thì NOT_RUN | policy.yaml; module_manifest.json | NOT_RUN |

### S09 — Execute within bounded scope

- **YAML:** inputs = approved plan; outputs = candidate outputs; gate = `K12-G03`; next = S10; on_fail = "No silent side effect; log each mutation"
- **Actions (YAML):** (1) execute only approved bounded operations; (2) log each mutation and exact target; (3) preserve unrelated content and three-root topology
- **Gate `K12-G03`:** pass condition (`gates.csv` của K12): "Outputs and negative/failure semantics are evidenced"; evidence kỳ vọng: `module_manifest.json; 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Chỉ thực hiện thao tác đã phê duyệt và giới hạn trong plan.
  - [WF] Log từng mutation và target chính xác.
  - [WF] Giữ nguyên nội dung không liên quan và cấu trúc ba thư mục gốc.
  - [MP] Làm việc trên bản sao; ghi trước và sau cho từng thay đổi.

**Checklist nghiệm thu S09**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S09-C01 | WF | Output `candidate outputs` tồn tại và đầy đủ theo các tiêu chí dưới đây | candidate outputs | NOT_RUN |
| S09-C02 | WF | Chỉ thực hiện các thao tác đã được phê duyệt và giới hạn trong plan | Change log đối chiếu plan | NOT_RUN |
| S09-C03 | WF | Mỗi mutation được log kèm target chính xác | Change log | NOT_RUN |
| S09-C04 | WF | Nội dung không liên quan và cấu trúc ba thư mục gốc giữ nguyên | Diff hoặc inventory trước và sau | NOT_RUN |
| S09-C05 | WF | Điều kiện dừng được tuân thủ: No silent side effect; log each mutation | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S09-C06 | WF | Gate K12-G03 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Outputs and negative/failure semantics are evidenced"; chưa chạy thì NOT_RUN | module_manifest.json; 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |
| S09-C07 | MP | Thay đổi thực hiện trên bản sao (copy-on-write), không ghi đè canonical baseline | Đường dẫn bản sao; hash baseline trước và sau | NOT_RUN |

### S10 — Validate positive and negative paths

- **YAML:** inputs = candidate outputs; outputs = validation evidence; gate = `K08-G03`; next = S11; on_fail = "Any blocking failure opens a gap"
- **Actions (YAML):** (1) run positive, negative, schema, integrity and regression checks; (2) open a technical gap for every blocking failure; (3) retain raw evidence and exit codes
- **Gate `K08-G03`:** pass condition (`gates.csv` của K08): "Outputs and negative/failure semantics are evidenced"; evidence kỳ vọng: `module_manifest.json; 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Chạy positive, negative, schema, integrity và regression checks.
  - [WF] Mở technical gap cho mỗi blocking failure.
  - [WF] Lưu raw evidence và exit code.
  - [MP] Thêm boundary cases; ghi command, phiên bản công cụ, hash đầu vào, actual so với expected.

**Checklist nghiệm thu S10**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S10-C01 | WF | Output `validation evidence` tồn tại và đầy đủ theo các tiêu chí dưới đây | validation evidence | NOT_RUN |
| S10-C02 | WF | Đã chạy positive, negative, schema, integrity và regression checks | Test log từng loại | NOT_RUN |
| S10-C03 | WF | Mỗi blocking failure có technical gap được mở | Gap register | NOT_RUN |
| S10-C04 | WF | Raw evidence và exit code được lưu | Log thô và exit codes | NOT_RUN |
| S10-C05 | WF | Điều kiện dừng được tuân thủ: Any blocking failure opens a gap | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S10-C06 | WF | Gate K08-G03 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Outputs and negative/failure semantics are evidenced"; chưa chạy thì NOT_RUN | module_manifest.json; 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |
| S10-C07 | MP | Có boundary cases ở các loại artifact có biên giá trị | Test log: boundary | NOT_RUN |

### S11 — Independent self-review

- **YAML:** inputs = validation evidence; outputs = findings ledger; gate = `K08-G04`; next = S12; on_fail = "Reviewer logic must not reuse unsupported executor claims"
- **Actions (YAML):** (1) freeze the review subject; (2) run role-separated technical review against exact bytes; (3) write a findings ledger without reusing unsupported executor claims
- **Gate `K08-G04`:** pass condition (`gates.csv` của K08): "Affected checks and independent gap audit pass"; evidence kỳ vọng: `00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Đóng băng review subject.
  - [WF] Thực hiện role-separated technical review trên đúng bytes đã đóng băng.
  - [WF] Viết findings ledger không dùng lại claim chưa chứng minh của executor.
  - [MP] Nếu gate đã chọn yêu cầu reviewer là người thật thì bố trí người đó; thiếu thì HOLD.

**Checklist nghiệm thu S11**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S11-C01 | WF | Output `findings ledger` tồn tại và đầy đủ theo các tiêu chí dưới đây | findings ledger | NOT_RUN |
| S11-C02 | WF | Review subject được đóng băng (hash) | Frozen-subject record | NOT_RUN |
| S11-C03 | WF | Review role-separated thực hiện trên đúng bytes đã đóng băng | Review record: reviewer role, subject hash | NOT_RUN |
| S11-C04 | WF | Findings ledger không dựa vào claim chưa được chứng minh của executor | Findings ledger: evidence anchor cho mỗi finding | NOT_RUN |
| S11-C05 | WF | Điều kiện dừng được tuân thủ: Reviewer logic must not reuse unsupported executor claims | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S11-C06 | WF | Gate K08-G04 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Affected checks and independent gap audit pass"; chưa chạy thì NOT_RUN | 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |
| S11-C07 | MP | Nếu gate đã chọn đòi reviewer là người thật: có reviewer người; nếu không có thì HOLD | Review record; quyết định xử lý | NOT_RUN |

### S12 — Remediate iteratively

- **YAML:** inputs = findings ledger; outputs = remediated candidate; gate = `K08-G04`; next = S13; on_fail = "Repeat affected stages; max 10; no waiver by repetition"
- **Actions (YAML):** (1) sort gaps by severity, dependency and blast radius; (2) apply the smallest deterministic fix; (3) rebuild controls and rerun audit, verifier and all affected gates
- **Gate `K08-G04`:** pass condition (`gates.csv` của K08): "Affected checks and independent gap audit pass"; evidence kỳ vọng: `00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Sắp gaps theo severity, dependency, blast radius.
  - [WF] Áp dụng fix nhỏ nhất, xác định.
  - [WF] Tái tạo controls; chạy lại audit, verifier và mọi gate bị ảnh hưởng.
  - [WF] Tối đa 10 vòng; không waiver bằng lặp lại; blocker ngoài phạm vi ghi OUT_OF_SCOPE_EXTERNAL_CONSTRAINT và không bao giờ báo là đã giải quyết.

**Checklist nghiệm thu S12**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S12-C01 | WF | Output `remediated candidate` tồn tại và đầy đủ theo các tiêu chí dưới đây | remediated candidate | NOT_RUN |
| S12-C02 | WF | Gaps được sắp theo severity, dependency và blast radius | Findings ledger đã sắp | NOT_RUN |
| S12-C03 | WF | Mỗi fix là thay đổi nhỏ nhất, xác định | Remediation log: diff | NOT_RUN |
| S12-C04 | WF | Controls được tái tạo; audit, verifier và mọi gate bị ảnh hưởng được chạy lại | Log chạy lại và exit codes | NOT_RUN |
| S12-C05 | WF | Điều kiện dừng được tuân thủ: Repeat affected stages; max 10; no waiver by repetition | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S12-C06 | WF | Gate K08-G04 có kết quả PASS hoặc FAIL kèm evidence theo pass condition "Affected checks and independent gap audit pass"; chưa chạy thì NOT_RUN | 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |

### S13 — Reconcile requested vs actual outputs

- **YAML:** inputs = remediated candidate; outputs = acceptance record; gate = `K06-G04`; next = S14; on_fail = "Counts, paths, hashes and access must match"
- **Actions (YAML):** (1) reconcile requested and actual deliverables; (2) verify counts, paths, names, hashes and access; (3) record zero open in-scope technical gaps or fail closed
- **Gate `K06-G04`:** pass condition (`gates.csv` của K06): "Affected checks and independent gap audit pass"; evidence kỳ vọng: `00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Đối chiếu deliverable yêu cầu với thực tế.
  - [WF] Kiểm tra counts, paths, names, hashes, access.
  - [WF] Ghi in-scope technical gap còn mở bằng 0, hoặc dừng fail closed.
  - [MP] Liệt kê OPEN, HOLD, NOT_RUN trong acceptance record.

**Checklist nghiệm thu S13**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S13-C01 | WF | Output `acceptance record` tồn tại và đầy đủ theo các tiêu chí dưới đây | acceptance record | NOT_RUN |
| S13-C02 | WF | Deliverable yêu cầu và thực tế đã được đối chiếu | Acceptance record | NOT_RUN |
| S13-C03 | WF | Counts, paths, names, hashes và access khớp | Bảng đối chiếu | NOT_RUN |
| S13-C04 | WF | Số in-scope technical gap còn mở bằng 0, hoặc run dừng fail closed | Gap register: open = 0, hoặc FAIL record | NOT_RUN |
| S13-C05 | WF | Điều kiện dừng được tuân thủ: Counts, paths, hashes and access must match | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S13-C06 | WF | Gate K06-G04 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K06; chưa chạy thì NOT_RUN | 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |
| S13-C07 | MP | Mọi OPEN, HOLD, NOT_RUN được liệt kê trong acceptance record | Acceptance record | NOT_RUN |

### S14 — Package, release and rollback-bind

- **YAML:** inputs = accepted outputs; outputs = package + manifest + sidecar; gate = `K13-G04`; next = S15; on_fail = "Deterministic ZIP and detached full-byte SHA-256"
- **Actions (YAML):** (1) regenerate manifests, checksums, review evidence and release bindings; (2) build a deterministic ZIP with the standard package name; (3) verify detached full-byte SHA-256 and rollback lineage
- **Gate `K13-G04`:** pass condition (`gates.csv` của K13): "Affected checks and independent gap audit pass"; evidence kỳ vọng: `00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Tái tạo manifests, checksums, review evidence, release bindings.
  - [WF] Dựng ZIP deterministic với tên package chuẩn.
  - [WF] Xác minh detached full-byte SHA-256 và rollback lineage.
  - [MP] Chỉ thực hiện khi có quyền release.

**Checklist nghiệm thu S14**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S14-C01 | WF | Output `package + manifest + sidecar` tồn tại và đầy đủ theo các tiêu chí dưới đây | package + manifest + sidecar | NOT_RUN |
| S14-C02 | WF | Manifests, checksums, review evidence và release bindings được tái tạo | Manifest, checksums, bindings | NOT_RUN |
| S14-C03 | WF | ZIP deterministic với tên package chuẩn | Tên file và build log | NOT_RUN |
| S14-C04 | WF | Detached full-byte SHA-256 và rollback lineage đã xác minh | Sidecar, kết quả đọc lại hash, rollback record | NOT_RUN |
| S14-C05 | WF | Điều kiện dừng được tuân thủ: Deterministic ZIP and detached full-byte SHA-256 | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S14-C06 | WF | Gate K13-G04 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K13; chưa chạy thì NOT_RUN | 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |
| S14-C07 | MP | Chỉ thực hiện khi có quyền release rõ ràng | Authority decision | NOT_RUN |

### S15 — Respond and capture learning

- **YAML:** inputs = release evidence; outputs = user result + lesson/telemetry; gate = `K14-G04`; next = END; on_fail = "State constraints and never overclaim production readiness"
- **Actions (YAML):** (1) deliver the result in the user language; (2) state production and external constraints without overclaim; (3) capture reusable learning and telemetry when authorized
- **Gate `K14-G04`:** pass condition (`gates.csv` của K14): "Affected checks and independent gap audit pass"; evidence kỳ vọng: `00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json`. Registry ghi PASS tại thời điểm phát hành, không phải kết quả chạy lại.
- **Thao tác vận hành:**
  - [WF] Trả kết quả bằng ngôn ngữ người dùng.
  - [WF] Nêu giới hạn production và external constraints, không overclaim.
  - [WF] Ghi learning và telemetry khi được phép.
  - [MP] Dùng đúng nhãn PASS, FAIL, NOT_RUN, OPEN, HOLD cho từng output.

**Checklist nghiệm thu S15**

| ID | Nguồn | Tiêu chí | Bằng chứng | Trạng thái |
|---|---|---|---|---|
| S15-C01 | WF | Output `user result + lesson/telemetry` tồn tại và đầy đủ theo các tiêu chí dưới đây | user result + lesson/telemetry | NOT_RUN |
| S15-C02 | WF | Kết quả trả bằng ngôn ngữ của người dùng | Phản hồi | NOT_RUN |
| S15-C03 | WF | Giới hạn production và external constraints được nêu, không overclaim | Phản hồi: mục constraints | NOT_RUN |
| S15-C04 | WF | Learning và telemetry chỉ được ghi khi được phép | Lesson record và bằng chứng authorization | NOT_RUN |
| S15-C05 | WF | Điều kiện dừng được tuân thủ: State constraints and never overclaim production readiness | Ghi nhận đã áp dụng hoặc không phát sinh | NOT_RUN |
| S15-C06 | WF | Gate K14-G04 có kết quả PASS hoặc FAIL kèm evidence theo pass condition trong `gates.csv` của K14; chưa chạy thì NOT_RUN | 00_COS_Core/08_Review_Assurance/gap_closure/GAP_CLOSURE_REPORT.json | NOT_RUN |
| S15-C07 | MP | Trạng thái từng output dùng đúng nhãn PASS, FAIL, NOT_RUN, OPEN, HOLD | Phản hồi | NOT_RUN |

## 6. Evidence và traceability
Với công việc quan trọng, lưu ít nhất:
- Requirement / decision ID và trạng thái hiệu lực.
- Source URI/path, version, timestamp, hash khi cần, quyền truy cập và trích dẫn đoạn liên quan.
- Rule/gate được chọn và lý do applicability.
- Artifact đầu ra, test case, actual result, log, reviewer, findings.
- Quan hệ `Requirement → Rule → Source → Evidence → Output → Test → Review`.

**Không có evidence không phải PASS.** Hypothesis hoặc reconstructed design không được nâng thành confirmed AS-IS. Nếu thay baseline, scope, rule hay control set, mở controlled delta và chạy lại các kiểm tra bị ảnh hưởng.

## 7. Review, gap closure và acceptance
- S10 phải có positive và negative validation phù hợp; case không chạy ghi `NOT_RUN`.
- S11 kiểm tra độc lập về logic và evidence trên bản output đã đóng băng. Khi gate yêu cầu reviewer là người độc lập, không thay bằng self-review.
- S12 sắp xếp findings theo blocking severity, dependency và blast radius; tối đa **10 vòng** remediation theo workflow. Mỗi vòng phải cập nhật hash/manifest/evidence và chạy lại affected gates.
- S13 so sánh yêu cầu với kết quả thực tế, xác minh count/path/hash/access.
- S14 chỉ package sau acceptance phù hợp, ghi rõ rollback và non-production constraints.

**Điều kiện hoàn thành workflow:** requested outputs tồn tại, tất cả selected blocking gates PASS, lifecycle binding hợp lệ, compact packet validate, zero open in-scope technical gaps, references resolve và mọi external/non-production constraints được nêu rõ.

### Cách ghi trạng thái
| Trạng thái | Cách hiểu |
|---|---|
| PASS | Có execution/evidence của đúng baseline và scope |
| FAIL | Điều kiện đã kiểm tra nhưng không đạt |
| NOT_RUN | Chưa chạy, không suy ra PASS |
| OPEN | Cần quyết định hoặc bằng chứng |
| HOLD | Không đủ điều kiện tiếp tục/promotion |
| CANDIDATE | Bản nháp/chưa được phê duyệt |
| ACCEPTED_WITH_EXCEPTION | Chỉ khi có thẩm quyền và không miễn blocking gate áp dụng |

## 8. Thay đổi có kiểm soát
1. Ghi change request, mục tiêu, phạm vi, owner, source baseline và affected artifacts.
2. Phân tích tác động xuyên suốt Decision/CR → Rule → Flow → API/Data/Source → Test → Evidence (tùy loại dự án).
3. Không áp patch trực tiếp lên canonical repository; tạo candidate tree.
4. Kiểm tra MD/YAML parity, schemas, dependencies, regression và reviewer.
5. Chỉ promote khi toàn bộ gate áp dụng và authority hợp lệ; nếu không giữ HOLD.


## 9. Verifier và gate runner
Workflow yêu cầu chạy enhanced gap audit, package verifier và executable gate suite trên **đúng working baseline**. Công cụ nằm dưới `00_COS_Core/13_Release_Migration_Rollback/tools/`; phải xác minh lại file thực tế và giao diện `--help` của đúng package trước khi chạy.

```powershell
# Chạy trên bản sao, sau khi đã kiểm tra sự tồn tại của file
$tools = 'C:\KOA\candidate\00_COS_Core\13_Release_Migration_Rollback\tools'
python (Join-Path $tools 'verify_package.py') --help
python (Join-Path $tools 'run_gates.py') --help
```

Không coi `--help` là kiểm thử gate. Lưu command, script hash, package hash, exit code, stdout/stderr, gate IDs và evidence paths.

## 10. Runbook nhanh theo tình huống
**A. Yêu cầu tìm hiểu/đánh giá:** S00–S08 → tạo candidate analysis → S10–S13; không phát hành package nếu không được yêu cầu.  
**B. Tạo source/code/IaC:** xác minh architecture và decision trước S09; chạy build, tests, security, independent review theo gates được chọn; không tuyên bố production-ready chỉ vì compile PASS.  
**C. Cập nhật knowledge:** xác định canonical source, controlled delta, affected trace links; regenerate hoặc đánh dấu STALE các artifact phụ thuộc.  
**D. Phát hành:** freeze bytes, hash, verify, independent review, acceptance, deterministic ZIP, rollback evidence.

## 11. Troubleshooting
| Tình huống | Xử lý |
|---|---|
| Không mở được thư mục gói (SharePoint, ổ dùng chung) | Tìm đúng canonical folder theo path, kiểm tra quyền; không dùng folder trùng tên làm fallback |
| ZIP hash không khớp | HOLD; tìm đúng package/hash, không bypass |
| Rule/gate không tìm thấy | OPEN/HOLD; tra registry và version, không tạo gate giả |
| Evidence xung đột | Ghi nguồn, version, mức authority; chưa chốt thì giữ OPEN |
| Reviewer không độc lập khi gate yêu cầu | HOLD; xin review đúng thẩm quyền |
| Script FAIL | Lưu log và inputs; xác định root cause; sửa candidate rồi chạy lại affected gates |
| Output thiếu/không khớp | S13 FAIL/HOLD, cập nhật traceability và kiểm thử |

## 12. Checklist vận hành tối thiểu
- [ ] Yêu cầu, scope, exclusions, authority và quyền thao tác rõ.
- [ ] Canonical baseline đúng role và SHA-256.
- [ ] COMPACT_V3 packet có 7 trường, validate theo schema.
- [ ] Lifecycle P00–P15 áp dụng được xác định.
- [ ] Nguồn, decisions, rules và evidence có provenance.
- [ ] Plan có deliverables, tests, acceptance, rollback.
- [ ] Outputs được kiểm tra positive/negative/boundary phù hợp.
- [ ] Review/gap closure có evidence và reviewer đúng gate.
- [ ] Selected blocking gates PASS; không còn in-scope technical gap mở.
- [ ] Requested vs actual files/counts/hashes/access đã reconcile.
- [ ] Nếu release: package, manifest, SHA-256, rollback và non-claims rõ.
- [ ] S15 báo cáo kết quả, limitations và bài học.

## 13. Tài liệu liên quan và mức authority
1. **Canonical workflow:** `00_COS_Core/07_Generation_Reconstruction/workflows/KOA_OPERATING_WORKFLOW.md`.
2. **Companion:** `KOA_OPERATING_WORKFLOW.yaml` — cần kiểm tra parity trực tiếp.
3. **COMPACT_V3:** `00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/compact_prompt_packet.schema.json` và `COMPACT_PROMPT_PACKET_TEMPLATE.yaml`. Cùng thư mục: `KOA_RESPONSE_CONTRACT.md` (quy tắc vận hành, chế độ đầu ra, cổng chất lượng đầu ra, khung kiểm toán, phiên bản 0.7.0); bốn mẫu tài liệu ở thư mục bên cạnh `output_templates/`.
4. **Registry/gates:** theo package canonical và applicability của từng project; không lấy trạng thái từ checklist COS lịch sử thay cho KOA.
5. **Historical COS:** read-only, chỉ dùng khi comparison, replay, regression hoặc lineage audit được yêu cầu.
6. **KOA trong Microsoft 365 Copilot:** Copilot Chat + memory (cách chính) hoặc agent KOA Assistant; cách dùng và prompt template ở mục 14.

---
**Phê duyệt tài liệu:** CHƯA CÓ. Manual này là bản biên soạn dựa trên workflow chính thức, không phải artifact đã được phát hành/phê duyệt trong KOA baseline. Những phần ví dụ, hướng dẫn thao tác và checklist là diễn giải vận hành, không thay đổi rule đã được phê duyệt.


## 14. Dùng KOA trong Microsoft 365 Copilot: use case và prompt template

Có hai cách dùng KOA trong Microsoft 365 Copilot (hướng dẫn thiết lập: [thiết lập](thiet-lap.md)):

- **Cách A, Copilot Chat + memory (cách chính).** Thư mục KOA đã làm sạch nằm trong OneDrive (`tools/clean_core.py` giữ mọi file trong `00_COS_Core` ở định dạng chuẩn (Markdown, JSON, YAML), chỉ che chữ riêng tư tại chỗ; file khác (script, CSV, Excel, text, log, ZIP, Word) chỉ còn bản `.md` giữ nội dung, theo duyệt của chủ framework ngày 31/12/2026, và manifest ghi SHA-256 gốc của từng file đó; xóa file lõi khác phải được chủ framework duyệt kèm lý do; giữ ba thư mục gốc, `01_Active_Projects` và `02_Reference_Knowledge` để trống cho bạn tự thêm; ghi `KOA_CLEAN_MANIFEST.json` kèm SHA-256 từng file), kèm hợp đồng trả lời `00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/KOA_RESPONSE_CONTRACT.md` (quy tắc vận hành, chế độ đầu ra, cổng chất lượng) và bốn mẫu tài liệu trong `output_templates/`; ba memory (tên gọi và authority, cách làm việc, KOA nằm ở đâu) cho Copilot biết cách áp dụng. Memory áp dụng cho mọi phiên Copilot Chat, không cần cài app; đổi lại memory ngắn và Copilot tự quyết lúc nào dùng, nên với việc quan trọng hãy mở đầu bằng "Apply KOA".
- **Cách B, agent KOA Assistant (tùy chọn).** Declarative agent dựng từ repo KOA-M365-Agent, chạy khi được chọn hoặc @mention. Agent mang sẵn workflow `COS-WF-001`, chat router, schema và template COMPACT_V3, registry phase và gate của module (lấy từ `00_COS_Core` của gói KOA). Agent chỉ đọc, đối chiếu và soạn hồ sơ; **không thực thi thay đổi, không phê duyệt, không phát hành**. Mọi gate chỉ PASS khi có kết quả chạy thật và bằng chứng; thiếu thì `NOT_RUN`, `OPEN` hoặc `HOLD`.

**Nguồn của tier T0-T3 trong mục này:** `00_COS_Core/07_Generation_Reconstruction/chat_router/CHAT_TO_WORKFLOW_ROUTER.yaml` (router `COS-CHAT-ROUTER-001`, APPROVED).

### 14.1 Tier và stage

| Tier | Khi nào | Stage chạy |
|---|---|---|
| T0 SOCIAL_OR_ACK | Chào hỏi, cảm ơn, không có kết quả cần đạt | S00, S01, S15 |
| T1 SIMPLE_TASK | Một kết quả, phạm vi gọn, không có thay đổi rủi ro | S00, S01, S02, S05, S08, S10, S13, S15 |
| T2 MULTI_STEP_ANALYSIS | Review, so sánh, tóm tắt nhiều mục, tạo artifact, nhiều bước | S00, S01, S02, S04, S05, S06, S07, S08, S10, S11, S12, S13, S15 |
| T3 CONTROLLED_MUTATION | Gửi, xóa, xuất bản, triển khai, ghi đè, đổi trạng thái bên ngoài, rủi ro cao | S00, S01, S02, S03, S04, S07, S08, S09, S10, S11, S12, S13, S14, S15 |

### 14.2 Phân vai trong từng stage

| Stage | Agent làm trong Copilot | Người hoặc runner làm |
|---|---|---|
| S00-S01 | Ghi lại yêu cầu, viết gói COMPACT_V3 | Trả lời câu hỏi khi thiếu lựa chọn làm đổi kết quả |
| S02-S03 | Chọn tier, gắn phase, phân loại rủi ro, nêu ai có thẩm quyền | Người có thẩm quyền quyết định mọi thay đổi |
| S04-S06 | Ghi baseline và mức xác minh hash, đọc nguồn, lập knowledge record và chuỗi truy vết | Hash ZIP đầy đủ, cấp quyền nguồn, Knowledge Owner xử lý xung đột |
| S07-S08 | Đề xuất rule/gate kèm lý do, soạn kế hoạch, test và rollback | Resolve rule qua rule reference matrix của gói; duyệt kế hoạch |
| S09 | Không thực thi; soạn danh sách thay đổi và log cần giữ | Thực hiện thay đổi, ghi từng mutation |
| S10-S12 | Đọc log, gắn NOT_RUN khi không có log, chuẩn bị gói review và sổ findings | Chạy kiểm thử và `verify_package.py`, `run_gates.py`; reviewer độc lập review; sửa lỗi |
| S13-S14 | Đối chiếu yêu cầu với kết quả, soạn acceptance record, kiểm báo cáo manifest và hash | Người có thẩm quyền nghiệm thu; build ZIP deterministic và sidecar |
| S15 | Trả kết quả bằng ngôn ngữ của người hỏi, nêu giới hạn, đề xuất bài học | Knowledge Owner quyết định có promote bài học không |

### 14.3 Use case

Mỗi câu trả lời có thực chất của agent kết thúc bằng ba phần: **Evidence** (nguồn, đường dẫn, phiên bản, mức xác minh), **Open** (điều còn thiếu hoặc xung đột) và **Next decision** (việc cần quyết và ai quyết). Mức xác minh: `VERIFIED`, `FROM_SOURCE`, `REPORTED`, `INFERENCE`.

| Mã | Use case | Tier | Stage chính | Skill | Kết quả mong đợi |
|---|---|---|---|---|---|
| UC-01 | Chào hỏi, cảm ơn | T0 | S00, S01, S15 | không | Trả lời ngắn; packet tối giản, chỉ hiện khi được hỏi |
| UC-02 | Hỏi nhanh về ID KOA, gate, stage | T1 | S00-S02, S05, S08, S10, S13, S15 | koa-reference | Định nghĩa kèm nguồn; trạng thái gate NOT_RUN nếu chưa có kết quả chạy |
| UC-03 | Tìm file canonical | T1 | S05, S13 | koa-resolve | Một trong các nhãn đề xuất RESOLVED_VERIFIED, RESOLVED_METADATA_ONLY, NOT_RESOLVED, BLOCKED_CONFLICT, STALE |
| UC-04 | Lập gói COMPACT_V3 cho yêu cầu mới | T1-T2 | S00-S03 | koa-intake | Packet đúng schema, tier, phase, quyết định thẩm quyền |
| UC-05 | Phân tích, đánh giá tác động | T2 | S00-S08, S10-S13 | koa-intake, koa-evidence, koa-gates | Bản phân tích CANDIDATE, bảng truy vết, gate đã chọn, quyết định tiếp theo |
| UC-06 | Truy vết yêu cầu tới bằng chứng | T2 | S05-S06 | koa-evidence | Chuỗi Requirement → Rule → Source → Artifact → Test → Evidence, link đứt ghi OPEN |
| UC-07 | Kiểm một stage theo checklist | T1-T2 | stage được hỏi | koa-stages | Checklist từng dòng PASS, FAIL, NOT_RUN hoặc N/A kèm bằng chứng |
| UC-08 | Chuẩn bị gói review độc lập | T2 | S10-S12 | koa-review | Hash đóng băng, danh sách kiểm, sổ findings, tuyên bố độc lập |
| UC-09 | Cập nhật knowledge, change request | T2-T3 | S07-S08, S12-S13 | koa-change | Change request copy-on-write, bằng chứng STALE, gate phải chạy lại, rollback |
| UC-10 | Tạo code, IaC, dữ liệu | T3 | S03, S07-S12 | koa-stages, koa-gates | Kế hoạch, test, gate cần chạy; người hoặc CI thực thi |
| UC-11 | Phát hành | T3 | S13-S14 | koa-change, koa-stages | Danh sách kiểm phát hành, rollback; người build và ký |
| UC-12 | Tính SHA-256 một file | T1 | S04 | Code Interpreter | Hash, tên file, kích thước, ghi rõ tính trong cuộc trò chuyện |
| UC-13 | Báo cáo cho cấp trên | T1-T2 | S00-S02, S05, S08, S10, S13 | koa-intake | Một trang theo mẫu báo cáo ngắn: kết luận và trạng thái, việc cần quyết, 3-5 ý chính, rủi ro, bước tiếp theo; dòng QA |
| UC-14 | Gói knowledge cho dự án đang chạy | T2 | S04-S08, S10-S13 | koa-evidence | Gói `10_KOA_Standard_Knowledge/` theo chuẩn knowledge Markdown: mục có front matter, heading cố định theo loại, liên kết theo chuỗi thay đổi, sổ nguồn kèm hash, chỉ mục, tài liệu có phiên bản và sổ tài liệu, câu trích từ nguồn cho mục đã xác minh, kết quả kiểm tra KC-01..KC-20 |
| UC-15 | Sửa tài liệu thành phiên bản mới | T2 | S07-S08, S12-S13 | koa-change, koa-evidence | File phiên bản mới, lý do thay đổi, `based_on` theo phiên bản mục hiện tại, lịch sử sửa đổi, danh sách tài liệu bị ảnh hưởng; bản cũ giữ nguyên |
| UC-16 | Làm theo workflow riêng của dự án | T2 | S07-S10, S13 | koa-intake, koa-evidence | Bước hiện tại theo `WORKFLOW.md` (sinh từ file BPMN), chỉ làm bước đó, dòng ghi vào `WORKFLOW_LOG.md`, bước tiếp theo và người làm; dừng ở bước cần duyệt |

### 14.4 Prompt template

Chép template, thay phần trong `< >`, bỏ dòng không cần. Agent trả lời theo ngôn ngữ của câu hỏi.

**UC-02 Hỏi nhanh**
```text
<ID hoặc tên: ví dụ S07, K06-G02, COSK3-G08> là gì trong KOA? Nêu nguồn và gate liên quan.
```

**UC-03 Tìm file canonical**
```text
Tìm bản canonical cho:
- project_id: <...>
- loại artifact: <...>
- ngôn ngữ: <vi|en>
- phạm vi: <...>
- thời điểm hiệu lực: <YYYY-MM-DD>
- phiên bản yêu cầu: <...>
- định làm gì với nó: <đọc | trích dẫn | thay đổi>
Trả về nhãn resolve, đường dẫn, phiên bản, hash và mức xác minh.
```

**UC-04 Lập gói COMPACT_V3**
```text
Chuyển yêu cầu sau thành gói COMPACT_V3 đúng schema, chọn tier và phase, nêu quyết định thẩm quyền:
<mô tả yêu cầu>
Phạm vi: <bao gồm / loại trừ>
Nguồn đã có: <danh sách>
Sản phẩm cần giao: <danh sách>
Điều kiện nghiệm thu: <danh sách>
```

**UC-05 Phân tích, đánh giá tác động**
```text
Đánh giá tác động của <thay đổi> lên <phạm vi>.
Dự án: <...>, phiên bản: <...>, phase: <COSK3-Pxx hoặc để agent chọn>.
Nguồn: <thư viện / file>.
Cần: gói COMPACT_V3, bảng truy vết, gate áp dụng ở S07 kèm trạng thái, danh sách OPEN và quyết định tiếp theo.
Không đề xuất thay đổi production.
```

**UC-06 Truy vết yêu cầu**
```text
Truy vết yêu cầu <ID hoặc nội dung> tới rule, nguồn, artifact, kiểm thử và bằng chứng.
Nguồn: <...>. Ghi rõ link nào đứt (OPEN) và yêu cầu nào không có kiểm thử.
```

**UC-07 Kiểm một stage**
```text
Kiểm stage <Sxx> cho <đối tượng> theo checklist KOA.
Đầu vào: <file, log, kết quả chạy>.
Hash đối tượng: <sha256 hoặc "chưa có">.
Trả checklist từng dòng: mã, tiêu chí, bằng chứng, trạng thái.
```

**UC-08 Chuẩn bị review độc lập**
```text
Chuẩn bị gói review độc lập cho <artifact>, hash <sha256>.
Người tạo: <vai trò>. Reviewer dự kiến: <vai trò>.
Log đã có: <danh sách>.
Cần: danh sách kiểm, sổ findings, tuyên bố độc lập, phần còn thiếu.
```

**UC-09 Change request**
```text
Soạn change request KOA cho: <thay đổi>.
Baseline: <phiên bản và hash>. Owner: <vai trò>.
Cần: artifact bị ảnh hưởng, chuỗi decision → rule → flow → test → evidence, bằng chứng bị STALE, gate chạy lại, reviewer, rollback.
```

**UC-10 Tạo code / IaC**
```text
Lập kế hoạch KOA (tier T3) để tạo <code / IaC / pipeline> cho <mục tiêu>.
Kiến trúc và quyết định đã có: <...>. Môi trường: <...>.
Cần: thẩm quyền ở S03, gate chọn ở S07, kế hoạch và test (positive, negative, rollback) ở S08, danh sách thay đổi cho S09.
Không thực thi.
```

**UC-11 Phát hành**
```text
Chuẩn bị checklist phát hành KOA cho <gói>, phiên bản <...>, hash ứng viên <sha256>.
Báo cáo đã có: <verify_package, run_gates, review, nghiệm thu>.
Cần: đối chiếu S13, danh sách kiểm S14, rollback, các ràng buộc non-production.
```

**UC-12 Tính hash**
```text
(tải file lên) Tính SHA-256 của file này và ghi tên, kích thước.
```

**UC-13 Báo cáo sếp**
```text
Báo cáo sếp về <dự án hoặc chủ đề>, chế độ Báo cáo, một trang. Dùng mẫu báo cáo ngắn: trạng thái, việc cần sếp quyết
và hạn, 3-5 ý chính, rủi ro chính, bước tiếp theo. Không dùng mã nội bộ. Nguồn: <file hoặc thư mục>.
```

**UC-14 Gói knowledge cho dự án đang chạy**
```text
Tạo gói knowledge KOA cho <dự án> trong 01_Active_Projects/<Dự_án>/10_KOA_Standard_Knowledge, theo
KOA_KNOWLEDGE_STANDARD.md và các mẫu của nó. Nguồn: <file hoặc thư mục>. Ghi mọi nguồn kèm hash vào sổ nguồn, để mục
mới ở CANDIDATE, nối các mục theo chuỗi thay đổi, và liệt kê các kiểm tra gói chưa áp dụng được.
```

**UC-15 Sửa tài liệu**
```text
Sửa <DOC-nnn> phiên bản <x.y.z>: <thay đổi cần làm>. Tạo phiên bản mới, không sửa bản cũ, ghi lý do thay đổi, cập
nhật based_on theo phiên bản mục hiện tại và bảng lịch sử sửa đổi, rồi liệt kê tài liệu khác bị ảnh hưởng.
```

**UC-16 Workflow riêng của dự án**
```text
Với <dự án>, làm theo workflow của dự án (00_Project_Profile/WORKFLOW.md và 07_Assurance/WORKFLOW_LOG.md). Cho tôi
biết bước hiện tại, chỉ làm bước đó với đầu vào của nó, đưa dòng cần ghi vào sổ, và nói bước tiếp theo, ai làm. Dừng
ở bước cần duyệt.
```

Workflow của dự án là một file BPMN 2.0 (`00_Project_Profile/WORKFLOW.bpmn`) vẽ bằng bpmn.io hoặc Camunda Modeler, mỗi
vai một lane; mục 8 của `KOA_KNOWLEDGE_STANDARD.md` có luật vẽ. Trên máy tính, chạy
`python tools/check_knowledge.py <gói> --write` để sinh bảng bước `WORKFLOW.md` từ file đó, rồi tải gói lên. Mỗi dự án
có workflow riêng mà vẫn dùng một agent. KOA làm theo file; trong Copilot không có gì chặn việc bỏ bước, nên đặt bước
duyệt cho những quyết định quan trọng.

### 14.5 Lưu ý khi dùng
- Nêu dự án, phiên bản, phạm vi và nguồn ngay trong câu hỏi; agent sẽ ít phải hỏi lại.
- Đưa kết quả chạy thật (log, exit code, reviewer, hash); thiếu thì gate vẫn NOT_RUN.
- Agent báo `BLOCKED_CONFLICT`, `HOLD` hoặc `NOT_RESOLVED` thì bước tiếp theo là quyết định của người có thẩm quyền.
- Cách trả lời nằm trong `KOA_RESPONSE_CONTRACT.md`, cùng một nội dung cho cả hai cách: agent mang sẵn trong skill koa-intake, còn cách A đọc từ thư mục KOA theo prompt memory 3. Có ba chế độ đầu ra theo người đọc: **Báo cáo** (cấp trên, khách hàng; tối đa 250 chữ, kết luận trước, không mã nội bộ), **Làm việc** (mặc định; tối đa 400 chữ, tối đa 3 mục mở, một dòng trạng thái) và **Kiểm toán** (khi cần đầy đủ hoặc việc T3; khung đủ: dòng đầu tier, stage, gate, baseline, trạng thái; cuối bài Confirmed, Candidates, Assumptions, Open items, Blockers, Evidence, Next steps). Tài liệu theo bốn mẫu trong `output_templates` (báo cáo ngắn theo BLUF/Minto, hồ sơ quyết định theo ADR, ghi chú thiết kế theo ISO/IEC/IEEE 42010 và arc42, tài liệu công việc theo ISO/IEC/IEEE 15289). Agent viết theo ISO 24495-1 (mỗi ý một lần, câu ngắn), so ngày tháng với hôm nay, nêu rủi ro bảo mật cho bài kiến trúc, thiết kế, migration, tích hợp.
- Khi được yêu cầu tạo gói knowledge cho một dự án trong `01_Active_Projects`, KOA viết theo **chuẩn knowledge Markdown** (`KOA_KNOWLEDGE_STANDARD.md`, trong thư mục KOA tại `00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md/`): giữ tám phần của chuẩn project knowledge trong gói (Project Profile, Source Evidence, Knowledge, Traceability, Decisions Risks Gaps, Artifacts, Lessons Reuse, Assurance) nhưng viết bằng Markdown; mỗi mục một file có front matter (id, loại, dự án, trạng thái, phiên bản, chủ sở hữu, nguồn, liên kết); heading cố định theo loại (requirement, decision, rule, flow, API, data, component, test, evidence, glossary); liên kết `[[ID]]` theo chuỗi Decision/CR → Rule → Flow → API → Data → Source → Test → Evidence; JSON và YAML chỉ là bản máy đọc sinh từ Markdown. Mục đã xác minh hoặc đã duyệt có câu trích đúng từ nguồn (`quotes`). Workflow riêng của dự án và flow được vẽ bằng BPMN 2.0; file BPMN là bản gốc, bảng bước sinh từ đó (mục 8 của chuẩn). `tools/check_knowledge.py` kiểm gói theo 20 mục KC-01..KC-20; gói cũ giữ nguyên, gói mới viết bên cạnh. KOA Kit dùng đúng chuẩn và công cụ này (`koa-shared.json`).
- **Kiểm soát tài liệu.** Mọi tài liệu KOA viết hoặc sửa (báo cáo, hồ sơ quyết định, thiết kế, kế hoạch, đặc tả, biên bản) có front matter: mã `DOC-nnn`, loại, phiên bản `MAJOR.MINOR.PATCH`, trạng thái (DRAFT, IN_REVIEW, APPROVED, SUPERSEDED, WITHDRAWN), chủ sở hữu, người duyệt và ngày duyệt, lý do thay đổi, `based_on` (các mục knowledge kèm phiên bản, ví dụ `RUL-002@0.1.0`), `source_docs`, `supersedes`/`superseded_by`; tên file `DOC-nnn_v<phiên bản>_<tên>.md`; phần cuối là bảng lịch sử sửa đổi. Sửa tài liệu là tạo file phiên bản mới; bản đã duyệt không bao giờ sửa tại chỗ, bản cũ được giữ. Trong gói knowledge, `05_Artifacts/DOCUMENT_REGISTER.md` ghi mọi phiên bản kèm hash nội dung (sửa bản đã duyệt hay xoá phiên bản đều bị kiểm tra bắt), `03_Traceability/DOCUMENT_TRACE.md` cho biết mỗi mục knowledge được tài liệu nào dùng; khi một mục đổi phiên bản, tài liệu dựa trên bản cũ bị đánh dấu STALE.
- Trước khi gửi, mọi câu trả lời và tài liệu qua **cổng chất lượng đầu ra** 14 mục: chế độ và người đọc, mẫu, độ dài, kết luận trước, ngôn ngữ dễ hiểu, không mã nội bộ trong Báo cáo, không lặp, phân biệt sự thật, bản nháp và giả định, nguồn, ngày tháng, rủi ro bảo mật, tách dự án và riêng tư, trạng thái trung thực, kiểm soát tài liệu. Mục trượt thì sửa lại (tối đa hai lần, sau đó nêu mục còn trượt). Ở Báo cáo và Làm việc chỉ hiện một dòng `QA: passed 14/14`; bảng đủ chỉ ở Kiểm toán.
- Cách A cần ba memory KOA đã lưu đủ ([thiết lập 1.3, 1.4](thiet-lap.md#13-lưu-koa-vào-memory-của-copilot)). Memory là của từng người và admin có thể tắt; khi đó dùng cách B hoặc dán ba prompt vào đầu cuộc chat.
- Mã gate có ba hệ: `Kxx-Gyy` (gate của module), `G00`-`G11` (gate thực thi trong tài liệu diễn giải), `COSK3-Gxx` (registry, CANDIDATE). Cùng số nhưng là gate khác nhau.
- Không đưa dữ liệu khách hàng hay dự án vào vị trí SharePoint dùng chung cho agent nếu chưa được phép.
