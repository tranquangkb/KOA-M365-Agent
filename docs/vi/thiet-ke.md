# Thiết kế

Về [README](../../README.vi.md). [English](../design.md)

## Vì sao chọn declarative agent

Microsoft có vài cách đưa một agent riêng vào Copilot: Agent Builder (ngay trong app Copilot), Copilot Studio
(low-code, lưu trong tenant), và declarative agent dựng bằng Microsoft 365 Agents Toolkit (các file trong repo).
Repo này dùng cách cuối, vì mọi quy tắc của agent là file văn bản: thay đổi đi qua pull request, CI kiểm tra, và lịch
sử cho biết ai đổi gì. Điều đó khớp với chính quy tắc của KOA (copy-on-write, review trước khi nghiệm thu).

Copilot chạy agent bằng model và bộ điều phối của nó. Repo chỉ mô tả agent: chỉ dẫn, vị trí knowledge, capability và skill.

## KOA nằm ở đâu trong agent

| Phần | File | Vì sao |
|---|---|---|
| Mục đích, 7 nguyên tắc, nhãn trạng thái, giới hạn | `appPackage/instruction.txt` | Luôn được nạp; Microsoft giới hạn 8.000 ký tự |
| Quy trình từng bước | `appPackage/skills/koa-*/SKILL.md` | Nạp khi cần; 8 skill (mức tối đa), mỗi skill dưới 20.000 ký tự |
| Bảng tier, stage, phase, module, gate, flow | `skills/koa-reference/SKILL.md` và `catalog.md` | Sinh từ `koa/spec/koa.yaml` nên không lệch nhau |
| File KOA (workflow, router, template packet, registry phase, gate module) | `skills/koa-reference/core/` | Chép từ gói (nhãn phiên bản 0.7.0); `tools/check_package.py` kiểm SHA-256 theo `koa/spec/core-files.json` |
| Hướng dẫn và checklist từng stage | `skills/koa-stages/SKILL.md` | Sinh từ spec và `koa/agent/stage-roles.yaml` (việc Copilot làm và việc người hoặc runner làm) |
| Tài liệu dự án, và nếu muốn, bản lõi KOA đã làm sạch | SharePoint, qua `KOA_KNOWLEDGE_URL` | Là knowledge, không phải chỉ dẫn: Microsoft coi nguồn knowledge là nội dung không tin cậy |
| Hash của file người dùng tải lên | Code Interpreter | Agent tính được SHA-256 khi có đúng bytes |

Chỉ dẫn không bao giờ đặt trong SharePoint. Hướng dẫn của Microsoft cũng nói vậy: nguồn knowledge không phải nội dung
chỉ dẫn tin cậy và có thể bị bộ lọc prompt injection chặn.

## Các skill

| Skill | Phần KOA | Cho ra |
|---|---|---|
| koa-intake | S00-S03, COMPACT_V3 | Gói công việc, mức rủi ro, quyết định thẩm quyền |
| koa-resolve | Resolve canonical K02 (protocol đề xuất) | Một file canonical, hoặc NOT_RESOLVED / BLOCKED_CONFLICT |
| koa-evidence | S04-S06, K01-K05, flow F1 | Baseline, tập bằng chứng, record tri thức, chuỗi truy vết |
| koa-gates | Gate của stage, G00-G11, các hệ gate | selected_gates với trạng thái trung thực và nơi chạy |
| koa-review | S10-S12, K08 | Danh sách kiểm, sổ findings, kiểm tính độc lập |
| koa-stages | S00-S15 | Hướng dẫn từng stage: actions, gate và điều kiện đạt, vai trò Copilot, checklist |
| koa-change | S13-S14, K06, K13, flow F2 và F5 | Change request, đối chiếu, hồ sơ release và rollback |
| koa-reference | Mọi ID | Bảng tham chiếu (sinh tự động) |

## Agent không làm gì

Copilot là bề mặt truy xuất và điều phối, không phải nơi chạy test (KOA Operational Reference, mục A5). Vì vậy:

- `run_gates.py`, `verify_package.py` và test dự án chạy ở runner local hoặc CI; agent đọc báo cáo và kiểm hash;
- agent không phê duyệt, nghiệm thu, phát hành hay promote; agent soạn hồ sơ và nêu vai trò quyết định;
- agent không ghi vào SharePoint, không gửi tin nhắn.

## Quan hệ với KOA Kit for Claude Code

| | KOA Kit (Claude Code) | KOA Assistant (repo này) |
|---|---|---|
| Chạy ở | Claude Code trên máy dev và CI | Microsoft 365 Copilot |
| Phần KOA | Lớp tri thức: nguồn có hash, kiểm trích dẫn, candidate -> approved, gate GT-KB | Toàn bộ phương pháp dưới dạng hướng dẫn: intake, resolve, bằng chứng, gate, review, thay đổi |
| Gate | Chạy bằng lệnh thật (`run_gates.sh`) | Chọn và báo trạng thái; gate native chạy nơi khác |
| Dữ liệu KOA | `kb/` trong từng repo dự án | File KOA trong skill; tài liệu dự án trên SharePoint |

## Ba loại mã gate

KOA dùng cùng con số trong ba hệ, nên agent luôn giữ tiền tố: `Kxx-Gyy` là gate của module (mỗi module có G01-G04,
từ `gates.csv`), `COSK3-Gxx` là gate trong registry của gói (CANDIDATE), còn `G00`-`G11` là gate thực thi của bản
architecture review (tài liệu diễn giải). `G08` và `COSK3-G08` là hai gate khác nhau.

## Phiên bản

Mọi thứ đều là phiên bản 0.7.0, đánh số như KOA Kit: app (`appPackage/manifest.json`), KOA trong `koa/spec/koa.yaml`
và CHANGELOG. `tools/check_package.py` kiểm ba chỗ này khớp nhau. `koa/spec/core-files.json` ghi mỗi file KOA lấy
từ đâu trong gói và file nào mang nhãn 0.7.0.

## Giới hạn mà `tools/check_package.py` kiểm

Theo trang declarative agent manifest v1.9 và agent skills của Microsoft (tháng 12/2026): instructions tối đa 8.000 ký
tự, tên 100, mô tả 1.000, tối đa 12 câu gợi ý, disclaimer 500, tối đa 8 skill, mỗi skill 20.000 ký tự, độ sâu thư mục
3, tối đa 350 file skill, gói app tối đa 10 MB. Với `--schemas`, công cụ còn kiểm cả hai manifest theo JSON schema đi
kèm Agents Toolkit CLI 1.1.19.
