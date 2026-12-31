# Thiết lập KOA Assistant trong Microsoft 365

Về [README](../../README.vi.md). [English](../setup.md)

Có hai cách dùng KOA trong Microsoft 365 Copilot:

| | A. Copilot Chat + memory (cách chính) | B. Agent KOA Assistant (tùy chọn) |
|---|---|---|
| KOA có mặt ở đâu | Mọi phiên Copilot Chat | Chỉ khi chọn agent hoặc @mention nó |
| Thiết lập | Tải KOA lên OneDrive, lưu ba prompt memory | Cài gói app trong repo này, hoặc dựng bằng Agent Builder |
| Cần admin | Không, nếu tenant đang bật memory | Có: cho upload custom app hoặc cho dùng agent có skill |
| Mức chặt chẽ | Memory ngắn, Copilot tự quyết lúc nào dùng | Đủ chỉ dẫn, chế độ đầu ra, cổng chất lượng, checklist stage và gate mỗi lần |

Phần lớn người dùng bắt đầu với cách A, rồi thêm cách B cho việc quan trọng cần đủ kiểm tra và gate.

## 1. Cách A: Copilot Chat + memory (cách chính)

KOA nằm ở hai chỗ: các file KOA trong OneDrive của bạn, và ba memory ngắn cho Copilot biết cách dùng chúng. Memory đã
lưu áp dụng cho mọi phiên Copilot Chat, nên KOA có mặt bất cứ khi nào bạn chat. Không cần cài gì vào tenant.

### 1.1 Cần gì

- Microsoft 365 Copilot Chat, đăng nhập bằng tài khoản công việc.
- **Saved memories** đang bật: **... Settings and more** > **Chat settings** > **Personalization**. Nếu không bật
  được, admin đã tắt *Enhanced personalization* cho tenant; đó là quyết định của admin. Khi đó dùng cách B, hoặc dán
  ba prompt vào đầu cuộc chat khi cần.
- Gói KOA (ZIP) và SHA-256 của nó, cùng Python 3.10+ để chạy công cụ làm sạch.

### 1.2 Đưa KOA lên OneDrive

1. Build một bản sạch của gói KOA, không có hồ sơ dự án hay tài liệu khách hàng:

   ```bash
   python tools/clean_core.py KOA.zip KOA_core --terms my-terms.txt
   ```

   `my-terms.txt` là danh sách riêng của bạn, mỗi dòng một từ: tên dự án, tên khách hàng và công ty, tên người, tên máy
   chủ nội bộ. Không đưa file này vào git. Bản build có cùng cấu trúc với gói của bạn:

   | Thư mục hoặc file | Chứa gì |
   |---|---|
   | `00_COS_Core/` | Mọi file lõi của gói, giữ nguyên thư mục và tên, chỉ ở định dạng chuẩn: Markdown, JSON và YAML. Từ trong danh sách được thay bằng `[REDACTED_<n>]`, địa chỉ email bằng `[REDACTED_EMAIL]` |
   | `<file>.md` cho mỗi file không phải Markdown | Bản Markdown: bảng cho Excel và CSV, chữ theo heading cho Word, từng slide cho PowerPoint, tóm tắt kèm nội dung cho JSON và YAML, code cho script, danh sách nội dung cho ZIP. Đầu file ghi đường dẫn nguồn và SHA-256. Với script, CSV, Excel, text, log, ZIP và Word, file gốc không có trong bản build, bản Markdown giữ nội dung |
   | `01_Active_Projects/` | Để trống, có README: tự thêm dự án của bạn nếu vị trí này được phép lưu |
   | `02_Reference_Knowledge/` | Để trống, có README: thêm tài liệu tham khảo theo cùng cách |
   | `KOA_CLEAN_MANIFEST.json` | Mọi file trong bản build kèm kích thước, SHA-256, có bị che chữ không, các cặp file nguồn và bản Markdown, các file bị bỏ vì không phải định dạng chuẩn (đường dẫn, loại, SHA-256 gốc, bản Markdown), và số đếm |

   **Chỉ giữ định dạng chuẩn.** Bản build giữ Markdown, JSON và YAML. Mọi file lõi khác (script, CSV, Excel, text,
   log, ZIP, Word) chỉ còn bản Markdown, để Copilot đọc thư mục ổn định; chủ framework đã duyệt việc này ngày
   31/12/2026. Script trong bản Markdown chỉ để đọc, không chạy được từ thư mục. Công thức và định dạng Excel không còn.
   File ZIP gói của bạn không bị sửa, nên file gốc vẫn còn ở đó. Thêm `--keep-all-formats` nếu muốn giữ mọi file gốc
   cạnh bản Markdown.

   **Ngoài việc trên, công cụ không tự xóa file lõi nào.** Công cụ chỉ thêm file và sửa chữ. Khi một file không che chữ an toàn được (tên
   file có từ trong danh sách, file nhị phân như PDF hay ảnh, hoặc file hỏng), công cụ để file đó ra ngoài bản build,
   ghi `PENDING_APPROVAL` trong `KOA_core/clean_core_actions.json` và thoát với mã 2. Bạn quyết định từng file: sửa ở
   nguồn, hoặc duyệt xóa kèm lý do trong một file riêng (mỗi dòng `<đường dẫn><TAB><lý do>`) rồi chạy lại với
   `--approved-deletions approved.txt`. `clean_core_actions.json` ghi tên từng file và việc đã làm; giữ file này trên máy
   của bạn.

   **Vì sao có bản Markdown:** Copilot đọc Markdown ổn định, đọc Excel và JSON kém hơn, và không đọc bên trong file ZIP.
   Prompt memory và hợp đồng trả lời bảo Copilot đọc bản `.md`, dùng nó làm bản sao của file đã bỏ khỏi bản build, và
   coi file JSON hay YAML là bản có thẩm quyền so với bản `.md` của nó.

   Công cụ cũng thêm hợp đồng trả lời KOA,
   `00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts/KOA_RESPONSE_CONTRACT.md` (quy tắc vận hành, chế độ
   đầu ra, quy tắc viết, cổng chất lượng đầu ra, khung kiểm toán, kiểm ngày, rủi ro bảo mật), và bốn mẫu tài liệu trong
   `00_COS_Core/11_Artifact_Contracts_Templates/output_templates/`, cùng chuẩn knowledge Markdown và các mẫu của nó trong
   `00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md/` cho gói knowledge của dự án
   ([hướng dẫn sử dụng](su-dung.md#prompt-template), UC-14). Prompt 3 bên dưới bảo Copilot làm theo, nên Copilot Chat
   trả lời giống agent. Khi KOA viết xong một gói và bạn đã lưu, kiểm tra bằng
   `python tools/check_knowledge.py <thư mục gói>`.
2. Tải thư mục chứa ba thư mục gốc và manifest (công cụ in đường dẫn ở mục `manifest`) lên OneDrive (SharePoint cá
   nhân), ví dụ `Documents/KOA_core`. Copilot không đọc bên trong ZIP, nên hãy tải các file lên.
3. Để file ZIP gốc và SHA-256 của nó cạnh thư mục; hash đó giúp Copilot nhận đúng baseline.
4. Chép đường dẫn thư mục: trong OneDrive, chọn thư mục > **Details** > **Path**.

### 1.3 Lưu KOA vào memory của Copilot

Gửi từng prompt dưới đây thành một tin nhắn riêng trong Copilot Chat. Điền chỗ trống trước: `<KOA_FOLDER_PATH>` và
`<KOA_FOLDER_NAME>` lấy từ bước 1.2, `<PARENT_FOLDER>` là thư mục chứa nó (ví dụ `Documents`), `<PACKAGE_SHA256>` là
SHA-256 của file ZIP KOA, `<COS_FOLDER_PATH>` là thư mục COS cũ (xóa câu đó nếu không có). Prompt viết bằng tiếng Anh
để khớp các mã của KOA; bạn có thể dịch. Không đưa mật khẩu, tên khách hàng hay nội dung mật vào.

   **Prompt 1: tên gọi và authority**

   ```text
   Remember: KOA (Knowledge Orchestration & Assurance Framework) is my standard working framework for discovery,
   analysis, migration, architecture, proposals, Q&A and project artifacts. KOA is the current execution authority and
   replaces COS. COS rules and decisions stay valid unless KOA supersedes them, but COS is only a read-only historical
   baseline, used when I ask for comparison, regression, replay, audit, version check or lineage review. KORA was a
   temporary name: it is not a baseline, authority, predecessor or framework version.
   ```

   **Prompt 2: cách làm việc**

   ```text
   Remember how I apply KOA: before any task, identify the baseline, controlled delta, lifecycle phase P00-P15, stage
   S00-S15, intent, scope, evidence class, output contract and gates. Keep short requests short and never widen scope.
   For important work run Context, Discover, Analyze, Challenge, Generate, Independent Review, Final QA. A material
   change goes Decision/CR, Business Rule, Flow, API, Data, Source, Test, Evidence; mark impacted artifacts stale.
   While mandatory inputs are OPEN or HOLD, produce only labelled CANDIDATE drafts; silence is not confirmation and
   missing evidence is not PASS; never close OPEN or CANDIDATE items yourself. Pick the output mode by reader: Brief
   for my manager or customers (at most 250 words, conclusion and status first, decision needed, 3-5 key points, up to
   3 risks, next step, no internal ids); Working by default (at most 400 words, answer first, at most 3 open items, one
   status line); Audit with the full frame only when I ask or for risky changes. Say each fact once, in plain
   language. Every document gets an id, a version, a status, a change reason, the item versions it is built on and a
   revision history; revise by a new version, never edit an approved one. Before answering, run the 14-check output
   quality gate and show one line "QA: passed n/14". Compare dates with today and flag passed deadlines.
   Architecture answers include security risks.
   ```

   **Prompt 3: KOA nằm ở đâu**

   ```text
   Remember where my KOA files are: the canonical KOA repository is the folder <KOA_FOLDER_NAME> at <KOA_FOLDER_PATH>
   in my OneDrive. Choose the KOA baseline by its role and exact SHA-256 <PACKAGE_SHA256>, never by file name, version
   or date, and use one canonical baseline per project. If the link does not open, look for the exact folder name
   under <PARENT_FOLDER>; never use another folder with the same name or an unverified package. If access is denied,
   tell me and do not claim you read it. For every KOA task, read and follow KOA_RESPONSE_CONTRACT.md in
   00_COS_Core/11_Artifact_Contracts_Templates/prompt_contracts of that folder, and write documents with the templates
   in 00_COS_Core/11_Artifact_Contracts_Templates/output_templates. Write project knowledge packs with
   KOA_KNOWLEDGE_STANDARD.md in 00_COS_Core/09_Project_Isolation_Adapters/project_knowledge_standard_md. The folder
   keeps only Markdown, JSON and YAML; other KOA files are there as <name>.md, the copy to use. COS material, if I
   keep any, is at <COS_FOLDER_PATH> and is never a fallback.
   ```
Microsoft không công bố giới hạn độ dài memory, nhưng Copilot có thể rút gọn hoặc gộp memory dài. Giữ mỗi prompt như
trên hoặc ngắn hơn, gửi từng cái một, và kiểm tra mỗi memory được lưu đủ (bước 1.4).

### 1.4 Kiểm tra memory

1. Sau mỗi prompt Copilot hiện **Memory updated**.
2. Hỏi "Bạn nhớ gì về KOA?" Câu trả lời phải nêu KOA là authority, COS chỉ là lịch sử, KORA không phải baseline, các
   quy tắc vận hành, các chế độ đầu ra, thư mục KOA và hợp đồng trả lời. Sau đó hỏi "Mở KOA_RESPONSE_CONTRACT.md và
   liệt kê các phần" để kiểm tra Copilot đọc được file: danh sách phải có Output modes và Output quality gate.
3. Hoặc mở **... Settings and more** > **Chat settings** > **Personalization** > **Manage saved memories** và đọc ba
   mục. Nếu một mục bị cắt hoặc gộp sai, xóa nó rồi gửi lại prompt.

### 1.5 Dùng

Hỏi trong bất kỳ phiên Copilot Chat nào. Nêu dự án, phiên bản và phạm vi, và dùng prompt template trong
[hướng dẫn sử dụng](su-dung.md#prompt-template). Nói rõ ai đọc ("báo cáo sếp", "cho nhóm", "kiểm toán đầy đủ") để
chọn chế độ. Copilot tự quyết lúc nào dùng memory, nên khi câu trả lời quá dài hoặc bỏ sót quy tắc, thêm "Apply KOA"
vào câu hỏi.

### 1.6 Cập nhật hoặc gỡ

Khi thư mục hoặc hash của gói đổi, xóa memory cũ rồi gửi lại prompt 3. Khi repo này đổi hợp đồng trả lời (xem
CHANGELOG), các mẫu hoặc chuẩn knowledge, chạy lại `clean_core.py` rồi tải bản build mới lên, hoặc tải các file đã đổi
trong `koa/contract/`, `koa/templates/` và `koa/knowledge/` đè lên bản trong thư mục KOA của bạn. Muốn thôi dùng KOA trong Copilot Chat, xóa ba
memory ở **Manage saved memories**. Trang của Microsoft:
[Manage Copilot Memory](https://support.microsoft.com/en-us/microsoft-365-copilot/manage-copilot-memory-in-microsoft-365-copilot)
và [điều khiển memory cho admin](https://learn.microsoft.com/en-us/microsoft-365/copilot/copilot-personalization-memory).

## 2. Cách B: Agent KOA Assistant (tùy chọn)

Dùng cách này khi muốn quy tắc KOA nằm cố định trong một agent. Agent chỉ chạy khi bạn chọn **KOA Assistant**
hoặc @mention nó.

### 2.1 Cần gì cho agent

| Cần | Ai làm | Ghi chú |
|---|---|---|
| Tenant Microsoft 365 cho phép **upload custom app** | Admin tenant | Thiếu thì provision lỗi. Với tenant công ty, hỏi admin; đây là quyết định của họ. |
| License **Microsoft 365 Copilot** cho người dùng | Admin tenant | Người dùng Copilot Chat dùng được agent nhưng ít tính năng hơn. |
| Thư viện **SharePoint** cho tài liệu KOA | Bạn | Không bắt buộc cho phần phương pháp (đã có trong skill); cần cho tài liệu dự án. Người dùng cần quyền đọc. |
| Visual Studio Code + extension **Microsoft 365 Agents Toolkit**, hoặc CLI `atk` | Bạn | CLI: `npm install -g @microsoft/m365agentstoolkit-cli` |
| Python 3.10+ với `pyyaml` (và `jsonschema` để kiểm schema) | Bạn | Chỉ cho `tools/check_package.py` |

Không đưa dữ liệu công ty hay khách hàng vào repo này. Đường dẫn SharePoint nằm trong `env/.env.dev`, file mà git bỏ qua.

### 2.2 Kiểm tra tenant và admin

Nhờ admin Microsoft 365 xác nhận các mục sau trước khi bắt đầu. Mỗi mục là quyết định của admin.

| Kiểm tra | Vì sao |
|---|---|
| Bạn được phép upload custom app (B1) | Provision bằng Agents Toolkit đăng ký và cài một custom app |
| Người dùng có Microsoft 365 Copilot, hoặc Copilot Chat được phép dùng agent | Người dùng Copilot Chat có ít tính năng hơn; một số tính năng cần license Copilot |
| Agent có skill được phép dùng | Skill là tính năng mới (manifest declarative agent v1.9). Nếu tenant dùng Microsoft Purview Information Barriers, admin vẫn triển khai được agent có skill, nhưng người dùng không tự thêm skill vào agent họ tạo (B2) |
| Code Interpreter được phép dùng | Agent dùng nó để tính hash file bạn tải lên |
| Ai được publish cho cả tổ chức | Publish đưa app vào catalog của tenant và admin duyệt |
| Agent được đọc vị trí SharePoint nào | Agent chỉ đọc vị trí đó, với quyền của người đang đăng nhập |

Tenant Microsoft 365 Government không publish agent được qua Agents Toolkit.

### 2.3 Chọn vị trí SharePoint mà agent được đọc

Agent đã mang sẵn phương pháp KOA: workflow, chat router, schema và template của packet, registry phase và gate của
module được chép từ gói KOA vào skill `koa-reference`. SharePoint dùng cho những gì thay đổi: tài liệu dự án của
bạn, và nếu muốn, chính phần lõi KOA.

1. Dùng thư mục KOA ở bước 1.2, hoặc một thư viện dùng chung nếu nhiều người dùng agent (làm sạch cùng cách bằng
   `tools/clean_core.py`). Cấp quyền đọc cho người sẽ dùng agent; agent chỉ thấy những gì từng người mở được. Tài liệu
   dự án để cùng chỗ hoặc ở một site dự án.
2. Chép đường dẫn đầy đủ của thư mục: trong SharePoint hoặc OneDrive, chọn thư mục > **Details** > **Path**.

Agent chỉ được giao đúng vị trí này. Nếu không có vị trí, agent sẽ tìm trong mọi thứ người dùng mở được trên OneDrive
và SharePoint, nên `tools/check_package.py` báo lỗi khi thiếu.

### 2.4 B1: Agents Toolkit

#### 2.4.1 Cấu hình

```bash
cp env/.env.dev.sample env/.env.dev
```

Sửa `env/.env.dev`:

| Biến | Giá trị |
|---|---|
| `KOA_KNOWLEDGE_URL` | Đường dẫn ở mục 2.3 |
| `KOA_REPO_URL` | Địa chỉ GitHub của repo này (dùng cho link nhà phát triển trong app) |
| `AGENT_SCOPE` | `shared` (mặc định): ai có link chia sẻ thì thêm được agent |
| `TEAMS_APP_ID` | Để trống; provision tự điền |

Muốn thêm vị trí SharePoint khác (ví dụ site dự án), thêm mục `items_by_url` trong `appPackage/declarativeAgent.json`,
mỗi mục một biến riêng.

#### 2.4.2 Kiểm tra rồi provision

```bash
export TEAMSFX_AGENT_SKILLS=true      # Windows PowerShell: $env:TEAMSFX_AGENT_SKILLS="true"
python tools/check_package.py
atk auth login m365                   # đăng nhập bằng tài khoản thuộc tenant đích
atk provision --env dev
```

Trong VS Code: đặt `TEAMSFX_AGENT_SKILLS=true` trước khi mở VS Code (mở lại nếu đang mở), đăng nhập ở **Accounts**,
rồi chọn **Lifecycle > Provision**.

Provision đăng ký app trong tenant, tạo `appPackage/build/appPackage.dev.zip`, kiểm tra và cài agent cho bạn. Các ID
của app được ghi vào `env/.env.dev`.

### 2.5 B2: Agent Builder

Agent Builder trong Microsoft 365 Copilot dựng được cùng agent này mà không cần Agents Toolkit.

1. Chạy `python tools/make_skill_zips.py`; công cụ tạo mỗi skill một file ZIP trong `build/skills/`, `SKILL.md` nằm ở
   gốc ZIP (đúng định dạng của Agent Builder, mỗi file tối đa 50 MB, tối đa 8 skill).
2. Trong Microsoft 365 Copilot mở **Agents & Skills** > **New agent**, rồi tab **Configure**.
3. Đặt tên và mô tả theo `appPackage/declarativeAgent.json`, và dán nội dung `appPackage/instruction.txt` vào phần
   chỉ dẫn (instructions).
4. Thêm vị trí SharePoint ở mục 2.3 làm knowledge.
5. Ở **Skills** > **Add**, tải lên từng file ZIP trong `build/skills/`.
6. Thử ở tab **Try it** như mục 2.6 và 2.7.

Agent dựng theo cách này nằm trong tenant của bạn, không gắn với repo: khi sửa repo, làm lại các bước trên.

### 2.6 Câu hỏi đầu tiên

1. Mở https://m365.cloud.microsoft/chat.
2. Mở danh sách agent cạnh **New chat** và chọn **KOA Assistant**.
3. Thử các câu trong `evals/prompts.json`, ví dụ: "Our inventory check passes its schema check but lists 0 items. Can we say
   nothing is missing?" Câu trả lời đúng nói `NOT_MEASURABLE` và giải thích vì sao.
4. Hỏi về một file trong thư viện KOA và xem câu trả lời có trích file đó kèm đường dẫn không.

Ghi lại đã thử gì và kết quả. Trước khi thử, hành vi của agent trong tenant của bạn là `NOT_RUN`.

Template sẵn để chép cho từng use case: [docs/vi/su-dung.md](su-dung.md#prompt-template).

### 2.7 Kiểm skill đã được nạp

Hỏi agent: "List the KOA skills you have." Agent phải nêu koa-intake, koa-resolve, koa-evidence, koa-gates,
koa-review, koa-stages, koa-change và koa-reference. Sau đó hỏi "Kiểm S01 cho yêu cầu này: ..." và xem câu trả lời có
dùng checklist S01 (các dòng S01-C01 đến S01-C06) không. Nếu thiếu skill, provision lại khi đã đặt
`TEAMSFX_AGENT_SKILLS=true`, hoặc dùng Agent Builder (B2).

### 2.8 Chia sẻ hoặc publish

- **Chia sẻ cho vài người**: với `AGENT_SCOPE=shared`, provision cho một link chia sẻ (`SHARE_LINK` trong
  `env/.env.dev`). Người nhận cần license Copilot và quyền đọc thư viện KOA.
- **Publish cho cả tổ chức**: `atk publish --env dev` gửi app vào catalog của tenant. Admin tenant xem và duyệt trong
  Microsoft 365 admin center. Duyệt hay không là quyết định của admin.

### 2.9 Cập nhật

1. Sửa trong một nhánh và mở pull request; CI chạy `tools/check_package.py`.
2. Sau khi merge, tăng `version` trong `appPackage/manifest.json` và `koa/spec/koa.yaml` cùng lúc (kiểm tra yêu cầu
   hai số này khớp nhau) và thêm mục CHANGELOG. Khi gói KOA đổi, cập nhật `koa/spec/` và các file trong `skills/koa-reference/core/` theo gói mới.
3. Chạy lại `atk provision --env dev`.

### 2.10 Gỡ agent

- Cho riêng bạn: gỡ agent khỏi danh sách agent trong Microsoft 365 Copilot.
- Đã publish cho tổ chức: admin tenant gỡ hoặc chặn app trong Microsoft 365 admin center.
- Bản đăng ký app do provision tạo có thể xóa trong Teams Developer Portal (Apps). Sau đó xóa `env/.env.dev` để lần
  provision sau tạo bản mới.

## Gỡ lỗi

| Hiện tượng | Kiểm tra |
|---|---|
| A: Copilot không hiện **Memory updated** | Saved memories đang tắt: xem **Chat settings** > **Personalization**, hoặc hỏi admin |
| A: Câu trả lời bỏ qua KOA | Kiểm ba memory đã lưu; thêm "Apply KOA" vào câu hỏi; Copilot tự quyết lúc nào dùng memory |
| A: Copilot không mở được thư mục KOA | Đường dẫn trong prompt 3, quyền của bạn với thư mục, file đã giải nén chưa |
| B: Provision lỗi upload hoặc quyền | Tenant tắt upload custom app: hỏi admin |
| B: Agent không có skill | Chưa đặt `TEAMSFX_AGENT_SKILLS=true` khi mở CLI hoặc VS Code |
| B: `Missing environment variables 'KOA_KNOWLEDGE_URL'` | Điền biến này trong `env/.env.dev` |
| B: Câu trả lời không trích file KOA | Đường dẫn `KOA_KNOWLEDGE_URL`, quyền đọc của người dùng, file đã giải nén và tìm được chưa |
| B: Câu trả lời dùng kiến thức chung | `discourage_model_knowledge` đã bật; nếu vẫn bị, ghi lại câu hỏi và mở issue |
