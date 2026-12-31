# Thiết lập KOA Assistant trong Microsoft 365

Về [README](../../README.vi.md). [English](../setup.md)

Có hai cách thiết lập: **cách A**, Microsoft 365 Agents Toolkit (gói app trong repo này, cho admin và developer), hoặc
**cách B**, Agent Builder ngay trong Microsoft 365 Copilot (không cần cài công cụ). Bước 1-3 dùng cho cả hai.

## 1. Cần gì

| Cần | Ai làm | Ghi chú |
|---|---|---|
| Tenant Microsoft 365 cho phép **upload custom app** | Admin tenant | Thiếu thì provision lỗi. Với tenant công ty, hỏi admin; đây là quyết định của họ. |
| License **Microsoft 365 Copilot** cho người dùng | Admin tenant | Người dùng Copilot Chat dùng được agent nhưng ít tính năng hơn. |
| Thư viện **SharePoint** cho tài liệu KOA | Bạn | Không bắt buộc cho phần phương pháp (đã có trong skill); cần cho tài liệu dự án. Người dùng cần quyền đọc. |
| Visual Studio Code + extension **Microsoft 365 Agents Toolkit**, hoặc CLI `atk` | Bạn | CLI: `npm install -g @microsoft/m365agentstoolkit-cli` |
| Python 3.10+ với `pyyaml` (và `jsonschema` để kiểm schema) | Bạn | Chỉ cho `tools/check_package.py` |

Không đưa dữ liệu công ty hay khách hàng vào repo này. Đường dẫn SharePoint nằm trong `env/.env.dev`, file mà git bỏ qua.

## 2. Kiểm tra tenant và admin

Nhờ admin Microsoft 365 xác nhận các mục sau trước khi bắt đầu. Mỗi mục là quyết định của admin.

| Kiểm tra | Vì sao |
|---|---|
| Bạn được phép upload custom app (cách A) | Provision bằng Agents Toolkit đăng ký và cài một custom app |
| Người dùng có Microsoft 365 Copilot, hoặc Copilot Chat được phép dùng agent | Người dùng Copilot Chat có ít tính năng hơn; một số tính năng cần license Copilot |
| Agent có skill được phép dùng | Skill là tính năng mới (manifest declarative agent v1.9). Nếu tenant dùng Microsoft Purview Information Barriers, admin vẫn triển khai được agent có skill, nhưng người dùng không tự thêm skill vào agent họ tạo (cách B) |
| Code Interpreter được phép dùng | Agent dùng nó để tính hash file bạn tải lên |
| Ai được publish cho cả tổ chức | Publish đưa app vào catalog của tenant và admin duyệt |
| Agent được đọc vị trí SharePoint nào | Agent chỉ đọc vị trí đó, với quyền của người đang đăng nhập |

Tenant Microsoft 365 Government không publish agent được qua Agents Toolkit.

## 3. Chọn vị trí SharePoint mà agent được đọc

Agent đã mang sẵn phương pháp KOA: workflow, chat router, schema và template của packet, registry phase và gate của
module được chép từ gói KOA vào skill `koa-reference`. SharePoint dùng cho những gì thay đổi: tài liệu dự án của
bạn, và nếu muốn, chính phần lõi KOA.

1. Chọn một thư viện hoặc thư mục (ví dụ site "KOA" với thư mục `KOA_core`). Cấp quyền đọc cho người sẽ dùng
   agent. Agent chỉ thấy những gì từng người mở được.
2. Nếu đưa lõi KOA lên đó, chỉ chép phần lõi chung, không bao giờ chép hồ sơ dự án hay tài liệu khách hàng:

   ```bash
   python tools/clean_core.py KOA.zip KOA_core --terms my-terms.txt
   ```

   `my-terms.txt` là danh sách riêng của bạn, mỗi dòng một từ: tên dự án, tên khách hàng và công ty, tên máy chủ nội bộ.
   Không đưa file này vào git. Công cụ chỉ chép `00_COS_Core` và bỏ mọi file có nhắc một từ trong danh sách hoặc có địa
   chỉ email; tải lên thư mục mà công cụ tạo ra. Copilot không đọc bên trong ZIP, nên hãy tải các file lên.
3. Để file ZIP gốc và file SHA-256 sidecar ở nơi reviewer truy cập được; đó là baseline mà các review tham chiếu.
4. Chép đường dẫn đầy đủ của thư mục: trong SharePoint, chuột phải thư mục > **Details** > **Path**.

Agent chỉ được giao đúng vị trí này. Nếu không có vị trí, agent sẽ tìm trong mọi thứ người dùng mở được trên OneDrive
và SharePoint, nên `tools/check_package.py` báo lỗi khi thiếu.

## 4. Cách A: Agents Toolkit

### 4.1 Cấu hình

```bash
cp env/.env.dev.sample env/.env.dev
```

Sửa `env/.env.dev`:

| Biến | Giá trị |
|---|---|
| `KOA_KNOWLEDGE_URL` | Đường dẫn ở bước 3 |
| `KOA_REPO_URL` | Địa chỉ GitHub của repo này (dùng cho link nhà phát triển trong app) |
| `AGENT_SCOPE` | `shared` (mặc định): ai có link chia sẻ thì thêm được agent |
| `TEAMS_APP_ID` | Để trống; provision tự điền |

Muốn thêm vị trí SharePoint khác (ví dụ site dự án), thêm mục `items_by_url` trong `appPackage/declarativeAgent.json`,
mỗi mục một biến riêng.

### 4.2 Kiểm tra rồi provision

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

## 5. Cách B: Agent Builder

Agent Builder trong Microsoft 365 Copilot dựng được cùng agent này mà không cần Agents Toolkit.

1. Chạy `python tools/make_skill_zips.py`; công cụ tạo mỗi skill một file ZIP trong `build/skills/`, `SKILL.md` nằm ở
   gốc ZIP (đúng định dạng của Agent Builder, mỗi file tối đa 50 MB, tối đa 8 skill).
2. Trong Microsoft 365 Copilot mở **Agents & Skills** > **New agent**, rồi tab **Configure**.
3. Đặt tên và mô tả theo `appPackage/declarativeAgent.json`, và dán nội dung `appPackage/instruction.txt` vào phần
   chỉ dẫn (instructions).
4. Thêm vị trí SharePoint ở mục 3 làm knowledge.
5. Ở **Skills** > **Add**, tải lên từng file ZIP trong `build/skills/`.
6. Thử ở tab **Try it** như mục 6 và 7.

Agent dựng theo cách này nằm trong tenant của bạn, không gắn với repo: khi sửa repo, làm lại các bước trên.

## 6. Câu hỏi đầu tiên

1. Mở https://m365.cloud.microsoft/chat.
2. Mở danh sách agent cạnh **New chat** và chọn **KOA Assistant**.
3. Thử các câu trong `evals/prompts.json`, ví dụ: "Our inventory check passes its schema check but lists 0 items. Can we say
   nothing is missing?" Câu trả lời đúng nói `NOT_MEASURABLE` và giải thích vì sao.
4. Hỏi về một file trong thư viện KOA và xem câu trả lời có trích file đó kèm đường dẫn không.

Ghi lại đã thử gì và kết quả. Trước khi thử, hành vi của agent trong tenant của bạn là `NOT_RUN`.

Template sẵn để chép cho từng use case: [docs/vi/su-dung.md](su-dung.md#prompt-template).

## 7. Kiểm skill đã được nạp

Hỏi agent: "List the KOA skills you have." Agent phải nêu koa-intake, koa-resolve, koa-evidence, koa-gates,
koa-review, koa-stages, koa-change và koa-reference. Sau đó hỏi "Kiểm S01 cho yêu cầu này: ..." và xem câu trả lời có
dùng checklist S01 (các dòng S01-C01 đến S01-C06) không. Nếu thiếu skill, provision lại khi đã đặt
`TEAMSFX_AGENT_SKILLS=true`, hoặc dùng Agent Builder (cách B).

## 8. Chia sẻ hoặc publish

- **Chia sẻ cho vài người**: với `AGENT_SCOPE=shared`, provision cho một link chia sẻ (`SHARE_LINK` trong
  `env/.env.dev`). Người nhận cần license Copilot và quyền đọc thư viện KOA.
- **Publish cho cả tổ chức**: `atk publish --env dev` gửi app vào catalog của tenant. Admin tenant xem và duyệt trong
  Microsoft 365 admin center. Duyệt hay không là quyết định của admin.

## 9. Cập nhật

1. Sửa trong một nhánh và mở pull request; CI chạy `tools/check_package.py`.
2. Sau khi merge, tăng `version` trong `appPackage/manifest.json` và `koa/spec/koa.yaml` cùng lúc (kiểm tra yêu cầu
   hai số này khớp nhau) và thêm mục CHANGELOG. Khi gói KOA đổi, cập nhật `koa/spec/` và các file trong `skills/koa-reference/core/` theo gói mới.
3. Chạy lại `atk provision --env dev`.

## 10. Gỡ agent

- Cho riêng bạn: gỡ agent khỏi danh sách agent trong Microsoft 365 Copilot.
- Đã publish cho tổ chức: admin tenant gỡ hoặc chặn app trong Microsoft 365 admin center.
- Bản đăng ký app do provision tạo có thể xóa trong Teams Developer Portal (Apps). Sau đó xóa `env/.env.dev` để lần
  provision sau tạo bản mới.

## Gỡ lỗi

| Hiện tượng | Kiểm tra |
|---|---|
| Provision lỗi upload hoặc quyền | Tenant tắt upload custom app: hỏi admin |
| Agent không có skill | Chưa đặt `TEAMSFX_AGENT_SKILLS=true` khi mở CLI hoặc VS Code |
| `Missing environment variables 'KOA_KNOWLEDGE_URL'` | Điền biến này trong `env/.env.dev` |
| Câu trả lời không trích file KOA | Đường dẫn `KOA_KNOWLEDGE_URL`, quyền đọc của người dùng, file đã giải nén và tìm được chưa |
| Câu trả lời dùng kiến thức chung | `discourage_model_knowledge` đã bật; nếu vẫn bị, ghi lại câu hỏi và mở issue |
