# KOA Assistant cho Microsoft 365 Copilot

[![CI](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.7.0-informational.svg)](CHANGELOG.md)

**Làm việc trong Microsoft 365 Copilot theo cách của KOA: một nguồn canonical, mọi khẳng định truy được về bằng chứng,
gate không bao giờ PASS khi chưa chạy, và con người quyết định.**

[English](README.md) · [Tiếng Việt](README.vi.md) · Phiên bản 0.7.0 · [Apache 2.0](LICENSE) · [Tài liệu](#tài-liệu)

KOA Assistant đưa **KOA** (Knowledge Orchestration & Assurance Framework) vào Microsoft 365 Copilot. KOA biến yêu cầu
thành gói COMPACT_V3, chọn tier và các stage cần chạy, truy mọi khẳng định về nguồn, và soạn hồ sơ để người có thẩm
quyền ký: truy vết, trạng thái gate, gói review, change request và checklist phát hành.

Có hai cách chạy:

- **A. Copilot Chat + memory (cách chính).** Đưa file KOA lên OneDrive và lưu ba prompt memory. Từ đó KOA áp dụng
  trong mọi phiên Copilot Chat, không cần cài gì.
- **B. Agent KOA Assistant (tùy chọn).** Declarative agent dựng từ repo này, quy tắc KOA, chế độ đầu ra, cổng chất lượng, checklist
  stage và gate nằm cố định trong chỉ dẫn và skill. Agent chạy khi bạn chọn nó hoặc @mention nó.

> [!NOTE]
> KOA Assistant là dự án cá nhân, không do Microsoft làm hay bảo trợ.

## Vì sao dùng KOA Assistant

- **KOA ở mọi cuộc chat.** Với memory, Copilot Chat áp dụng KOA trong mọi phiên; agent bổ sung đủ workflow, chat
  router, schema packet, registry phase và gate của module, chép từ gói KOA và kiểm bằng hash.
- **Ngắn gọn theo người đọc.** Ba chế độ đầu ra: Báo cáo cho cấp trên (một trang, kết luận trước, không mã nội bộ),
  Làm việc là mặc định (tối đa 400 chữ), Kiểm toán khi cần hồ sơ đầy đủ. Tài liệu theo bốn mẫu dựa trên BLUF, ADR,
  ISO/IEC/IEEE 42010 và 15289, viết bằng ngôn ngữ dễ hiểu (ISO 24495-1).
- **Knowledge dự án theo một chuẩn.** Khi KOA dựng gói knowledge cho dự án đang chạy, mỗi mục là một file Markdown có
  front matter và heading cố định, nối theo chuỗi thay đổi của KOA, mục đã xác minh có câu trích từ nguồn, và có công
  cụ kiểm tra gói. [KOA Kit](https://github.com/tranquangkb/KOA-Claude-Kit) cho Claude Code dùng đúng chuẩn và công cụ
  này, giống nhau từng file.
- **Mỗi dự án một workflow, từ file BPMN.** Mỗi dự án có thể vẽ workflow riêng bằng BPMN 2.0 (bpmn.io, Camunda
  Modeler). KOA đọc bảng bước sinh từ file đó, chỉ làm bước hiện tại, dừng ở bước cần duyệt để người có vai trò duyệt,
  và nói bước tiếp theo. KOA làm theo file, không phải engine BPMN.
- **Tài liệu có quản lý phiên bản.** Mỗi tài liệu có mã, phiên bản, trạng thái và các mục knowledge (kèm phiên bản) mà
  nó dựa vào. Sửa tài liệu là tạo phiên bản mới, bản đã duyệt không sửa tại chỗ, và khi một mục đổi thì tài liệu dựa
  trên bản cũ bị đánh dấu lỗi thời.
- **Kiểm trước khi gửi.** Mọi câu trả lời qua cổng chất lượng đầu ra 14 mục; bạn chỉ thấy một dòng `QA: passed 14/14`.
- **Không khẳng định khi không có nguồn.** Mỗi khẳng định gắn nhãn VERIFIED, FROM_SOURCE, REPORTED hoặc INFERENCE (nói
  bằng lời trong chế độ Báo cáo).
- **Gate trung thực.** Gate chỉ PASS khi kiểm tra thật sự đã chạy và có bằng chứng; còn lại là NOT_RUN, OPEN hoặc HOLD.
- **Con người quyết định.** Agent không phê duyệt, phát hành hay sửa file; agent soạn hồ sơ và nêu ai quyết định.
- **Dữ liệu của bạn vẫn là của bạn.** Agent chỉ đọc vị trí SharePoint bạn giao, với quyền của người đang đăng nhập.
  Repo này không chứa dữ liệu dự án hay khách hàng.

## Cài đặt

**A. Copilot Chat + memory** (không cần admin nếu tenant đang bật memory):

1. Build thư mục KOA sạch (giữ ba thư mục gốc, bỏ dự án, chỉ giữ định dạng chuẩn md, json, yaml) và tải lên
   OneDrive:
   `python tools/clean_core.py KOA.zip KOA_core --terms my-terms.txt`
2. Trong Copilot Chat, gửi ba prompt memory ở [docs/vi/thiet-lap.md](docs/vi/thiet-lap.md#13-lưu-koa-vào-memory-của-copilot)
   (tên gọi và authority, cách làm việc, KOA nằm ở đâu), đã điền đường dẫn thư mục và hash của gói.
3. Hỏi "Bạn nhớ gì về KOA?" để kiểm tra, rồi dùng [prompt template](docs/vi/su-dung.md#prompt-template).

**B. Agent KOA Assistant** (cần quyền upload custom app, hoặc Agent Builder có skill):

```bash
git clone https://github.com/tranquangkb/KOA-M365-Agent && cd KOA-M365-Agent
cp env/.env.dev.sample env/.env.dev             # điền KOA_KNOWLEDGE_URL là đường dẫn SharePoint hoặc OneDrive
export TEAMSFX_AGENT_SKILLS=true                # bật hỗ trợ skill trong Agents Toolkit
npm install -g @microsoft/m365agentstoolkit-cli
python tools/check_package.py                   # kiểm tra offline; exit code 0 là gói đầy đủ
atk auth login m365 && atk provision --env dev
```

Không dùng Agents Toolkit thì chạy `python tools/make_skill_zips.py` rồi dựng agent trong Copilot ở **Agents & Skills**:
dán `appPackage/instruction.txt`, thêm thư mục KOA và tải lên tám file ZIP skill. Kiểm tra bằng cách chọn
**KOA Assistant** và hỏi "List the KOA skills you have."

Đầy đủ các bước, kiểm tra với admin, lệnh cho Windows và cách gỡ: [docs/vi/thiet-lap.md](docs/vi/thiet-lap.md).

## Cách hoạt động

KOA chọn tier theo chat router, rồi chỉ chạy các stage mà tier đó cần:

| Tier | Dùng cho | Stage |
|---|---|---|
| T0 | Chào hỏi, cảm ơn | S00, S01, S15 |
| T1 | Một câu hỏi hay việc gọn | S00, S01, S02, S05, S08, S10, S13, S15 |
| T2 | Phân tích, review, tạo artifact | S00-S02, S04-S08, S10-S13, S15 |
| T3 | Gửi, xóa, xuất bản, triển khai, đổi quyền | S00-S04, S07-S15 (người và runner thực hiện thay đổi) |

**Yêu cầu → gói COMPACT_V3 → nguồn và truy vết → chọn gate → checklist từng stage → hồ sơ cho người quyết định**

Prompt sẵn để chép cho mười lăm use case nằm ở [docs/vi/su-dung.md](docs/vi/su-dung.md#prompt-template).

## Bên trong có gì

| Phần | Số lượng | Ở đâu |
|---|---|---|
| Chỉ dẫn lõi | 1, dưới giới hạn 8.000 ký tự của Microsoft | `appPackage/instruction.txt` |
| Skill | 8: intake, resolve, evidence, gates, review, stages, change, reference | `appPackage/skills/` |
| File KOA, kiểm bằng hash | 5: workflow, chat router, schema và template packet, registry phase | `appPackage/skills/koa-reference/core/`, `koa/spec/core-files.json` |
| KOA dạng dữ liệu | workflow, tier, S00-S15, P00-P15, K00-K14, gate, registry | `koa/spec/koa.yaml` |
| Hợp đồng trả lời KOA | quy tắc vận hành, chế độ đầu ra, quy tắc viết, cổng chất lượng và khung kiểm toán cho cả hai cách; `clean_core.py` thêm vào thư mục KOA | `koa/contract/KOA_RESPONSE_CONTRACT.md` |
| Mẫu tài liệu đầu ra | báo cáo ngắn, hồ sơ quyết định, ghi chú thiết kế, tài liệu công việc; trong skill koa-intake và thư mục KOA | `koa/templates/` |
| Chuẩn knowledge | gói knowledge dự án bằng Markdown: front matter, heading theo loại, liên kết truy vết, câu trích từ nguồn, workflow và flow bằng BPMN 2.0, mẫu, gói ví dụ giả, `tools/check_knowledge.py` và `tools/koa_bpmn.py` | `koa/knowledge/` |
| Dùng chung với KOA Kit | các file ở trên mà KOA Kit cũng dùng, kèm hash; `tools/check_shared.py` kiểm | `koa-shared.json` |
| Công cụ | sinh skill từ spec, kiểm tra offline, build KOA sạch cho OneDrive hoặc SharePoint, ZIP skill | `tools/` |
| Kiểm tra offline | 130, gồm cả JSON schema của Microsoft | `python tools/check_package.py --schemas <dir>` |

## Cập nhật

Sửa qua pull request; CI chạy các kiểm tra. Tăng `version` trong `appPackage/manifest.json` và `koa/spec/koa.yaml`, thêm mục CHANGELOG, rồi
provision lại agent hoặc tải lại các skill đã đổi (cách B). Khi KOA đổi, cập nhật `koa/spec/` và các file trong
`skills/koa-reference/core/` theo gói mới, rồi chạy `python tools/build_reference.py`. Chi tiết:
[docs/vi/thiet-lap.md](docs/vi/thiet-lap.md#29-cập-nhật). Với cách A, gửi lại prompt 3 khi thư mục hoặc hash đổi.

Claude Code trong repo này theo [CLAUDE.md](CLAUDE.md) và lớp chặn trong [.claude/](.claude/README.md): hook chặn xoá
file lõi KOA khi chưa được chủ framework duyệt, chặn sửa file bị khoá (spec, hợp đồng trả lời, bản sao KOA, settings,
workflow), chặn push lên main, merge, tạo tag và release. Trong pull request, job CI GT-GUARD cần nhãn
`protected-change-approved` của chủ repo cho thay đổi ở file bị khoá và việc xoá file được bảo vệ.

## Tài liệu

| Cần | File |
|---|---|
| Thiết lập: Copilot Chat + memory, hoặc agent qua Agents Toolkit hay Agent Builder | [docs/vi/thiet-lap.md](docs/vi/thiet-lap.md) |
| Sử dụng: tier, ví dụ, prompt template cho từng use case | [docs/vi/su-dung.md](docs/vi/su-dung.md) |
| Thiết kế: KOA nằm ở đâu, skill, mã gate, phiên bản, quan hệ với KOA Kit | [docs/vi/thiet-ke.md](docs/vi/thiet-ke.md) |
| Hướng dẫn vận hành KOA (manual) | [docs/vi/manual.md](docs/vi/manual.md) |
| Quyền riêng tư và bảo mật | [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md) |

Liên quan: [KOA Kit for Claude Code](https://github.com/tranquangkb/KOA-Claude-Kit) mang lớp tri thức của KOA vào
Claude Code, nơi gate chạy bằng lệnh thật.

## Đóng góp

`main` chỉ nhận thay đổi qua pull request đã qua CI. Đọc [CONTRIBUTING.md](CONTRIBUTING.md) trước; báo lỗi bảo mật
riêng tư như [SECURITY.md](SECURITY.md) hướng dẫn. Các thay đổi được ghi ở [CHANGELOG.md](CHANGELOG.md).

## Giấy phép

[Apache License 2.0](LICENSE). Bạn được dùng, sửa và chia sẻ, kể cả cho mục đích thương mại, nếu giữ license, file
[NOTICE](NOTICE) và ghi rõ file nào đã sửa. Copyright 2026 Quang Xuân Trần.
