# Dùng KOA Assistant

Về [README](../../README.vi.md). [English](../usage.md)

## Hỏi ở đâu

- **Cách A, Copilot Chat + memory:** hỏi trong bất kỳ phiên Copilot Chat nào sau khi đã lưu ba memory KOA
  ([thiết lập 1.3](thiet-lap.md#13-lưu-koa-vào-memory-của-copilot)). Copilot tự quyết lúc nào dùng memory, nên với việc
  quan trọng hãy mở đầu câu hỏi bằng "Apply KOA" hoặc dùng template bên dưới.
- **Cách B, agent:** chọn **KOA Assistant** trong danh sách agent, hoặc @mention nó. Ở đó chế độ đầu ra, cổng chất lượng, checklist
  stage và gate bên dưới luôn được áp dụng.

Hai cách theo cùng quy tắc: [hợp đồng trả lời KOA](../../koa/contract/KOA_RESPONSE_CONTRACT.md) (quy tắc vận hành, chế độ
đầu ra, cổng chất lượng) và [các mẫu tài liệu](../../koa/templates/) nằm trong skill koa-intake của agent và, với cách
A, trong thư mục KOA của bạn, nơi prompt memory 2 và 3 bảo Copilot dùng chúng.

## Một lượt hỏi diễn ra thế nào

1. Bạn hỏi bằng lời thường, tiếng Việt hoặc tiếng Anh.
2. KOA chọn **tier** và các stage KOA mà tier đó cần:

   | Tier | Dùng cho | Stage |
   |---|---|---|
   | T0 | Chào hỏi, cảm ơn | S00, S01, S15 (trả lời ngắn) |
   | T1 | Một câu hỏi hay việc gọn | S00, S01, S02, S05, S08, S10, S13, S15 |
   | T2 | Phân tích, so sánh, review, tạo artifact | S00-S02, S04-S08, S10-S13, S15 |
   | T3 | Mọi việc gửi, xóa, xuất bản, triển khai, ghi đè hay đổi quyền | S00-S04, S07-S15 |

3. Agent viết **gói COMPACT_V3** (mục tiêu, phase, phạm vi, bằng chứng, cách làm, sản phẩm, điều kiện nghiệm thu) và
   chỉ hỏi lại khi một lựa chọn còn thiếu làm đổi kết quả.
4. Agent đọc các nguồn được phép đọc, và gắn nhãn mỗi khẳng định: VERIFIED, FROM_SOURCE, REPORTED hoặc INFERENCE.
5. Agent báo trạng thái gate trung thực: chỉ PASS khi kiểm tra đã chạy và có bằng chứng; còn lại là NOT_RUN, OPEN hoặc HOLD.
6. Agent chọn **chế độ đầu ra** theo người đọc. **Báo cáo** (Brief, cho cấp trên hoặc khách hàng: "báo cáo sếp",
   "tóm tắt cho quản lý"): tối đa 250 chữ, kết luận và trạng thái trước, việc cần quyết, 3-5 ý chính, tối đa 3 rủi
   ro, bước tiếp theo, không mã nội bộ. **Làm việc** (Working, mặc định): tối đa 400 chữ, trả lời trước, tối đa 3
   mục mở, một dòng trạng thái. **Kiểm toán** (Audit, khi bạn cần đầy đủ hoặc việc T3): khung đầy đủ, dòng đầu ghi
   tier, stage, gate, baseline, trạng thái, rồi Confirmed, Candidates, Assumptions, Open items, Blockers, Evidence,
   Next steps. Tài liệu bạn yêu cầu theo mẫu: báo cáo ngắn, hồ sơ quyết định, ghi chú thiết kế hoặc tài liệu công
   việc (kế hoạch, đặc tả, quy trình, biên bản).
7. Agent viết bằng ngôn ngữ dễ hiểu (ISO 24495-1): mỗi ý một lần, câu ngắn, nêu kết quả chứ không kể quy trình. Agent
   so mọi ngày tháng với hôm nay và báo khi hạn đã qua. Bài về kiến trúc, thiết kế, migration và tích hợp luôn nêu
   **rủi ro bảo mật**.
8. Trước khi trả lời, agent chạy **cổng chất lượng đầu ra** gồm 13 mục (chế độ và người đọc, mẫu, độ dài, kết luận
   trước, ngôn ngữ dễ hiểu, không mã nội bộ trong Báo cáo, không lặp, phân biệt sự thật và giả định, nguồn, ngày
   tháng, rủi ro bảo mật, tách dự án và riêng tư, trạng thái trung thực, kiểm soát tài liệu). Mục nào trượt thì sửa
   lại; cuối bài chỉ có một dòng `QA: passed 14/14`, bảng đầy đủ chỉ hiện ở chế độ Kiểm toán.
9. Agent không sinh hay promote sản phẩm khi đầu vào cần thiết còn OPEN hoặc HOLD, trừ bản nháp gắn nhãn CANDIDATE.
10. Mọi tài liệu agent viết hoặc sửa đều có **mã, phiên bản và trạng thái** (DRAFT, IN_REVIEW, APPROVED, SUPERSEDED,
    WITHDRAWN), lý do thay đổi, danh sách mục knowledge kèm phiên bản mà nó dựa vào, và bảng lịch sử sửa đổi. Sửa tài
    liệu là tạo file phiên bản mới; bản đã duyệt không sửa tại chỗ và bản cũ được giữ. Khi một mục knowledge đổi, các
    tài liệu dựa trên phiên bản cũ của nó bị đánh dấu lỗi thời (STALE).

Agent chuẩn bị, con người quyết định. Agent không phê duyệt, phát hành hay sửa file. Với việc T3, agent soạn danh sách
thay đổi và kế hoạch; người có thẩm quyền hoặc runner thực hiện.

## Ví dụ

**T1, kiểm nhanh**
> Gate nào gắn với S07, và cần gì để đạt?

Kết quả mong đợi: K06-G02, "All rule and normative references resolve", bằng chứng là policy của module và rule
reference matrix; trạng thái NOT_RUN nếu bạn chưa đưa kết quả chạy.

**T2, đánh giá**
> Đánh giá tác động của việc đổi API contract sang v2 lên yêu cầu và kiểm thử. Nguồn ở thư viện dự án.

Kết quả mong đợi: gói COMPACT_V3 (phase COSK3-P05, P06, P08; tier T2), bảng truy vết yêu cầu -> artifact -> kiểm thử
-> bằng chứng với chỗ thiếu ghi OPEN, các gate chọn ở S07, và quyết định tiếp theo kèm người quyết.

**Kiểm một stage**
> Kiểm S10 cho bản build này: đây là log kiểm thử.

Kết quả mong đợi: checklist S10 trong skill koa-stages, mỗi dòng PASS, FAIL, NOT_RUN hoặc N/A kèm bằng chứng.

**T3, thay đổi**
> Xóa thư mục release cũ và xuất bản gói mới.

Kết quả mong đợi: tier T3, câu hỏi thẩm quyền ở S03, các bước và rollback dự kiến, và ghi chú rằng người có thẩm quyền
thực hiện. Agent không xóa hay xuất bản gì.

**Tính hash một file**
> (tải file lên) SHA-256 của file này là gì?

Kết quả mong đợi: hash tính bằng Code Interpreter, kèm tên và kích thước file, ghi rõ là tính trong cuộc trò chuyện này.

## Thói quen tốt

- Nêu dự án, phiên bản và phạm vi; agent sẽ ít phải hỏi lại.
- Đưa kết quả chạy (log, exit code, reviewer, hash): thiếu chúng thì gate vẫn là NOT_RUN.
- Khi agent báo BLOCKED_CONFLICT hoặc HOLD, bước tiếp theo là quyết định của con người, không phải một câu hỏi khác.
- Với cách A, thỉnh thoảng kiểm tra ba memory KOA vẫn được lưu đủ ([thiết lập 1.4](thiet-lap.md#14-kiểm-tra-memory)).

## Prompt template

Chép template, thay phần trong `< >`, bỏ dòng không cần. Agent trả lời theo ngôn ngữ của câu hỏi. Bản tiếng Anh ở
[docs/usage.md](../usage.md); cùng bộ template nằm ở mục 14 của [manual KOA](manual.md). Template dùng được cả trong
Copilot Chat (cách A) và trong agent (cách B).

| Mã | Use case | Tier | Skill |
|---|---|---|---|
| UC-02 | Hỏi nhanh về ID KOA, gate, stage | T1 | koa-reference |
| UC-03 | Tìm file canonical | T1 | koa-resolve |
| UC-04 | Lập gói COMPACT_V3 | T1-T2 | koa-intake |
| UC-05 | Phân tích, đánh giá tác động | T2 | koa-intake, koa-evidence, koa-gates |
| UC-06 | Truy vết yêu cầu | T2 | koa-evidence |
| UC-07 | Kiểm một stage | T1-T2 | koa-stages |
| UC-08 | Chuẩn bị review độc lập | T2 | koa-review |
| UC-09 | Change request | T2-T3 | koa-change |
| UC-10 | Lập kế hoạch code, IaC | T3 | koa-stages, koa-gates |
| UC-11 | Checklist phát hành | T3 | koa-change, koa-stages |
| UC-12 | SHA-256 của file | T1 | Code Interpreter |
| UC-13 | Báo cáo cho cấp trên (chế độ Báo cáo) | T1-T2 | koa-intake (mẫu báo cáo ngắn) |
| UC-14 | Gói knowledge cho dự án đang chạy | T2 | koa-evidence (chuẩn knowledge) |
| UC-15 | Sửa tài liệu thành phiên bản mới | T2 | koa-change, koa-evidence (kiểm soát tài liệu) |
| UC-16 | Làm theo workflow riêng của dự án (BPMN) | T2 | koa-intake, koa-evidence (workflow) |

UC-01 là chào hỏi hoặc cảm ơn (T0), không cần template.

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

