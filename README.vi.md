# KOA Assistant cho Microsoft 365 Copilot

[![CI](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tranquangkb/KOA-M365-Agent/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.7.0-informational.svg)](CHANGELOG.md)

**Làm việc trong Microsoft 365 Copilot theo cách của KOA: một nguồn canonical, mọi khẳng định truy được về bằng chứng,
gate không bao giờ PASS khi chưa chạy, và con người quyết định.**

[English](README.md) · [Tiếng Việt](README.vi.md) · Phiên bản 0.7.0 · [Apache 2.0](LICENSE) · [Tài liệu](#tài-liệu)

KOA Assistant là một declarative agent cho Microsoft 365 Copilot làm việc theo **KOA** (Knowledge Orchestration &
Assurance Framework). Agent biến yêu cầu thành gói COMPACT_V3, chọn tier và các stage KOA cần chạy, đọc tài liệu dự
án trên SharePoint, và soạn hồ sơ để người có thẩm quyền ký: truy vết, trạng thái gate, gói review, change request và
checklist phát hành.

> [!NOTE]
> KOA Assistant là dự án cá nhân, không do Microsoft làm hay bảo trợ. Gói app qua các kiểm tra offline theo schema của
> Microsoft, nhưng agent chưa được thử trên tenant thật; xem [OPEN.md](OPEN.md).

## Vì sao dùng KOA Assistant

- **KOA có sẵn bên trong.** Workflow, chat router, schema packet, registry phase và gate của module KOA nằm sẵn trong
  agent, chép từ gói KOA và kiểm bằng hash.
- **Không khẳng định khi không có nguồn.** Mỗi câu trả lời gắn nhãn VERIFIED, FROM_SOURCE, REPORTED hoặc INFERENCE cho
  từng khẳng định và kết thúc bằng Evidence, Open, Next decision.
- **Gate trung thực.** Gate chỉ PASS khi kiểm tra thật sự đã chạy và có bằng chứng; còn lại là NOT_RUN, OPEN hoặc HOLD.
- **Con người quyết định.** Agent không phê duyệt, phát hành hay sửa file; agent soạn hồ sơ và nêu ai quyết định.
- **Dữ liệu của bạn vẫn là của bạn.** Agent chỉ đọc vị trí SharePoint bạn giao, với quyền của người đang đăng nhập.
  Repo này không chứa dữ liệu dự án hay khách hàng.

## Cài đặt

**Cần:** tenant Microsoft 365 có Copilot và cho phép dùng agent (hỏi admin), và một vị trí SharePoint cho tài liệu dự án.

**Cách A, Agents Toolkit** (cho admin và developer; cần Node.js, Python 3.10+ và quyền upload custom app):

```bash
git clone https://github.com/tranquangkb/KOA-M365-Agent && cd KOA-M365-Agent
cp env/.env.dev.sample env/.env.dev             # điền KOA_KNOWLEDGE_URL là đường dẫn SharePoint
export TEAMSFX_AGENT_SKILLS=true                # bật hỗ trợ skill trong Agents Toolkit
npm install -g @microsoft/m365agentstoolkit-cli
python tools/check_package.py                   # kiểm tra offline; exit code 0 là gói đầy đủ
atk auth login m365 && atk provision --env dev
```

**Cách B, Agent Builder** (không cần cài gì trong Copilot): chạy `python tools/make_skill_zips.py`, rồi tạo agent trong
Copilot ở **Agents & Skills**, dán `appPackage/instruction.txt`, thêm vị trí SharePoint và tải lên tám file ZIP skill.

Đầy đủ các bước, kiểm tra với admin, lệnh cho Windows và cách gỡ: [docs/vi/thiet-lap.md](docs/vi/thiet-lap.md).

**Kiểm tra đã chạy:** mở https://m365.cloud.microsoft/chat, chọn **KOA Assistant** và hỏi "List the KOA skills you
have." Agent phải nêu đủ tám skill.

## Cách hoạt động

Agent chọn tier theo chat router của KOA, rồi chỉ chạy các stage mà tier đó cần:

| Tier | Dùng cho | Stage |
|---|---|---|
| T0 | Chào hỏi, cảm ơn | S00, S01, S15 |
| T1 | Một câu hỏi hay việc gọn | S00, S01, S02, S05, S08, S10, S13, S15 |
| T2 | Phân tích, review, tạo artifact | S00-S02, S04-S08, S10-S13, S15 |
| T3 | Gửi, xóa, xuất bản, triển khai, đổi quyền | S00-S04, S07-S15 (người và runner thực hiện thay đổi) |

**Yêu cầu → gói COMPACT_V3 → nguồn và truy vết → chọn gate → checklist từng stage → hồ sơ cho người quyết định**

Prompt sẵn để chép cho mười hai use case nằm ở [docs/vi/su-dung.md](docs/vi/su-dung.md#prompt-template).

## Bên trong có gì

| Phần | Số lượng | Ở đâu |
|---|---|---|
| Chỉ dẫn lõi | 1, dưới giới hạn 8.000 ký tự của Microsoft | `appPackage/instruction.txt` |
| Skill | 8: intake, resolve, evidence, gates, review, stages, change, reference | `appPackage/skills/` |
| File KOA, kiểm bằng hash | 5: workflow, chat router, schema và template packet, registry phase | `appPackage/skills/koa-reference/core/`, `koa/spec/core-files.json` |
| KOA dạng dữ liệu | workflow, tier, S00-S15, P00-P15, K00-K14, gate, registry | `koa/spec/koa.yaml` |
| Công cụ | sinh skill từ spec, kiểm tra offline, làm sạch lõi KOA cho SharePoint, ZIP skill | `tools/` |
| Kiểm tra offline | 67, gồm cả JSON schema của Microsoft | `python tools/check_package.py --schemas <dir>` |

## Cập nhật

Sửa qua pull request; CI chạy các kiểm tra. Tăng `version` trong `appPackage/manifest.json` và `koa/spec/koa.yaml`, thêm mục CHANGELOG, rồi
provision lại (cách A) hoặc tải lại các skill đã đổi (cách B). Khi KOA đổi, cập nhật `koa/spec/` và các file trong
`skills/koa-reference/core/` theo gói mới, rồi chạy `python tools/build_reference.py`. Chi tiết:
[docs/vi/thiet-lap.md](docs/vi/thiet-lap.md#9-cập-nhật).

## Tài liệu

| Cần | File |
|---|---|
| Thiết lập: kiểm tra với admin, Agents Toolkit, Agent Builder, SharePoint, gỡ agent | [docs/vi/thiet-lap.md](docs/vi/thiet-lap.md) |
| Sử dụng: tier, ví dụ, prompt template cho từng use case | [docs/vi/su-dung.md](docs/vi/su-dung.md) |
| Thiết kế: KOA nằm ở đâu, skill, mã gate, phiên bản, quan hệ với KOA Kit | [docs/vi/thiet-ke.md](docs/vi/thiet-ke.md) |
| Hướng dẫn vận hành KOA (manual) | [docs/vi/manual.md](docs/vi/manual.md) |
| Những gì chưa chốt hoặc chưa thử | [OPEN.md](OPEN.md) |
| Quyền riêng tư và bảo mật | [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md) |

Liên quan: [KOA Kit for Claude Code](https://github.com/tranquangkb/KOA-Claude-Kit) mang lớp tri thức của KOA vào
Claude Code, nơi gate chạy bằng lệnh thật.

## Đóng góp

`main` chỉ nhận thay đổi qua pull request đã qua CI. Đọc [CONTRIBUTING.md](CONTRIBUTING.md) trước; báo lỗi bảo mật
riêng tư như [SECURITY.md](SECURITY.md) hướng dẫn. Các thay đổi được ghi ở [CHANGELOG.md](CHANGELOG.md).

## Giấy phép

[Apache License 2.0](LICENSE). Bạn được dùng, sửa và chia sẻ, kể cả cho mục đích thương mại, nếu giữ license, file
[NOTICE](NOTICE) và ghi rõ file nào đã sửa. Copyright 2026 Quang Xuân Trần.
