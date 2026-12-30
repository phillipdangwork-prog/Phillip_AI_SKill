# Quy trình & Hợp đồng Tool Meta Ads MCP (`mcp.facebook.com/ads`)

Tổng hợp đầy đủ từ `sepivip/meta-ads-skill` (`SKILL.md`, `tool-contracts.md`, `launch-playbook.md`, `troubleshooting.md`), giúp AI thao tác tạo chiến dịch, lấy preview và kéo báo cáo trực tiếp trên trình quản lý quảng cáo Meta **an toàn, chính xác, không vướng bẫy tham số**.

> **Nguyên tắc sống còn**: Hợp đồng tham số của Meta Ads MCP **KHÔNG giống Graph API truyền thống**. Luôn tra đúng tên tham số bên dưới. Nếu gặp lỗi `VALIDATION` có danh sách `"Supported fields are:"`, danh sách do máy chủ trả về là nguồn chuẩn cuối cùng.

---

## 1. Cài đặt kết nối Meta Ads MCP (Làm 1 lần)

- **Cách khuyến nghị (Official MCP — không cần tạo Developer App, không dính lỗi Dev Mode)**:
  - URL MCP: `https://mcp.facebook.com/ads` (HTTP transport).
  - Xác thực OAuth bằng tài khoản Facebook có quyền **Admin** của Business Portfolio & Ad Account mục tiêu.
- **Dự phòng cho script tự động (System-user token + Meta Ads CLI)**:
  - Chỉ dùng khi chạy headless/cron (`pip install meta-ads`, đọc `.env`: `ACCESS_TOKEN`, `AD_ACCOUNT_ID`, `BUSINESS_ID`). Xem mục Troubleshooting nếu gặp 2 bức tường cấp quyền/Live mode.

---

## 2. Pipeline 9 bước tạo chiến dịch (Kèm bẫy cần tránh & 2 điểm dừng PAUSE)

Mọi đối tượng tạo qua MCP đều mặc định ở trạng thái **`PAUSED`** — đây là lớp bảo vệ bắt buộc.

| Bước | Tool MCP | Bẫy (Landmine) phải tránh |
|---|---|---|
| **1. Tài khoản** | `ads_get_ad_accounts` | Lấy `ad_account_id` dạng số (**không** có tiền tố `act_`). Bắt buộc kiểm tra `is_ads_mcp_enabled`, `is_queryable`, `has_payment_method`, `currency` và `min_daily_budget_cents`. Thiếu phương thức thanh toán thì vẫn tạo draft được nhưng sẽ không cắn tiền. |
| **2. Fanpage** | `ads_get_ad_account_pages` | Bắt buộc có `page_id` làm danh tính hiển thị quảng cáo. |
| **3. Tải ảnh** | `ads_creative_upload_image` | **Chỉ nhận URL công khai (`image_url`)** — không đọc được file cục bộ trên máy; link chia sẻ Google Drive/Dropbox sẽ lỗi. Kiểm tra ảnh đã có sẵn bằng `ads_get_ad_images`. *(Với video: tải sẵn lên Thư viện Media trong Ads Manager để lấy `video_id`, rồi truyền `video_id` vào bước 6).* |
| **— PAUSE 1 —** | *(Hỏi người dùng xác nhận)* | Chốt trước khi gọi lệnh tạo: Tài khoản + đơn vị tiền tệ, Fanpage, Ngân sách & lịch chạy, Targeting, Link đích (đã có UTM/Shopee SubID), Ad Copy, CTA. |
| **4. Chiến dịch** | `ads_create_campaign` | `buying_type: "AUCTION"` là **BẮT BUỘC**. `objective` chỉ dùng ODAX (`OUTCOME_TRAFFIC`, `OUTCOME_ENGAGEMENT`, `OUTCOME_LEADS`, `OUTCOME_SALES`, `OUTCOME_AWARENESS`, `OUTCOME_APP_PROMOTION`). Ngân sách tính theo **đơn vị nhỏ nhất (cents/minor units)** của `currency` tài khoản (kiểm tra `min_daily_budget_cents` ở Bước 1 để chắc chắn hệ số nhân với VND hay USD!). **CBO**: đặt `campaign_daily_budget` hoặc `campaign_lifetime_budget` (+ bắt buộc `campaign_stop_time`) tại đây. **ABO**: KHÔNG đặt ngân sách ở bước này. |
| **5. Nhóm QC** | `ads_create_ad_set` | `targeting` bắt buộc là **JSON string** (chuỗi JSON, không phải object lồng). **Cấm bịa Interest ID** (ID thật dài 13–16 chữ số). Nếu Campaign là CBO thì **tuyệt đối không** truyền budget/bid vào Ad Set. Muốn khóa cứng độ tuổi phải thêm `"targeting_automation":{"advantage_audience":0}` trong chuỗi JSON `targeting`. |
| **6. Creative** | `ads_create_creative` | Dùng **tham số phẳng (flat params)** — KHÔNG tự dựng `object_story_spec`: `ad_account_id`, `page_id`, `name`, `message`, `headline`, `description`, `call_to_action_type` (IN HOA, VD: `SHOP_NOW`, `LEARN_MORE`), `link_url` (gắn sẵn UTM + SubID trực tiếp vào URL), và `image_hash`/`image_url` hoặc `video_id`. Bỏ qua `instagram_user_id` nếu chạy Facebook trước. |
| **7. Quảng cáo** | `ads_create_ad` | Tên quảng cáo là `ad_name` (KHÔNG phải `name`). Tham số `creative` là **JSON string**, VD: `"{\"creative_id\":\"123456\"}"` (hoặc dùng `object_story_id` dạng `"pageID_postID"` để đẩy bài có sẵn trên Page). |
| **8. Xem trước** | `ads_get_ad_preview` | Truyền `ad_id` (nếu báo 404 do draft chưa kịp đồng bộ thì truyền `creative_id`), `ad_format` như `MOBILE_FEED_STANDARD` hoặc `INSTAGRAM_REELS`. **Luôn gửi link `preview_url` cho người dùng bấm xem.** |
| **— PAUSE 2 —** | *(Chờ lệnh Go/No-Go)* | Gửi đầy đủ link xem trước + tóm tắt ngân sách, lịch chạy, tệp, link đích. **Chỉ kích hoạt khi người dùng đồng ý rõ ràng.** |
| **9. Kích hoạt** | `ads_activate_entity` | Kích hoạt **từ trên xuống dưới cho TỪNG cấp**: 1 Campaign → từng Ad Set (lưu ý `entity_type: "ad_set"` **CÓ dấu gạch dưới**) → từng Ad. Kích hoạt cha không tự kích hoạt con! (Để tạm dừng lại thì dùng `ads_update_entity`). |

---

## 3. Bảng hợp đồng Objective → `optimization_goal` hợp lệ

| Objective (ODAX) | `optimization_goal` hợp lệ (khuyến nghị đứng đầu) | Lưu ý cho AFF Shopee |
|---|---|---|
| `OUTCOME_TRAFFIC` | `LINK_CLICKS`, `LANDING_PAGE_VIEWS`, `OFFSITE_CONVERSIONS`, `IMPRESSIONS`, `POST_ENGAGEMENT`, `REACH`, `THRUPLAY` | **Direct Link Shopee** không có Pixel → dùng `LINK_CLICKS`. Có **Bridge Page gắn Pixel** → dùng `LANDING_PAGE_VIEWS` (+ `promoted_object` pixel). |
| `OUTCOME_ENGAGEMENT` | `THRUPLAY`, `POST_ENGAGEMENT`, `CONVERSATIONS`, `LINK_CLICKS`, `LANDING_PAGE_VIEWS`, `OFFSITE_CONVERSIONS` | Rất hợp khi chạy video review kéo bình luận/inbox để gửi link Shopee. |
| `OUTCOME_SALES` | `OFFSITE_CONVERSIONS`, `VALUE`, `LANDING_PAGE_VIEWS`, `LINK_CLICKS`, `CONVERSATIONS` | Dùng khi có **Bridge Page gắn Pixel + CAPI** tối ưu nút bấm sang Shopee (`InitiateCheckout`). |
| `OUTCOME_LEADS` | `OFFSITE_CONVERSIONS`, `LEAD_GENERATION`, `QUALITY_LEAD`, `LANDING_PAGE_VIEWS`, `CONVERSATIONS` | Dùng khi thu khách nhận mã giảm giá/vào nhóm săn deal Shopee. |
| `OUTCOME_AWARENESS` | `REACH`, `IMPRESSIONS`, `AD_RECALL_LIFT`, `THRUPLAY`, `TWO_SECOND_CONTINUOUS_VIDEO_VIEWS` | Không khuyến nghị cho người mới cần ra đơn AFF ngay. |

---

## 4. Mẫu JSON Targeting thực chiến (Việt Nam)

- **Toàn quốc Việt Nam (Broad — khuyên dùng cho AFF Shopee)**:
```json
{"geo_locations":{"countries":["VN"]},"age_min":18,"age_max":45}
```
- **Khóa cứng độ tuổi (tắt mở rộng Advantage+ Audience)**:
```json
{"geo_locations":{"countries":["VN"]},"age_min":22,"age_max":40,"targeting_automation":{"advantage_audience":0}}
```
- **Bán kính quanh TP.HCM (hoặc bất kỳ tọa độ nào — không cần tra city key)**:
```json
{"geo_locations":{"custom_locations":[{"latitude":10.7769,"longitude":106.7009,"radius":25,"distance_unit":"kilometer"}]},"age_min":18,"age_max":45}
```
- **Bán kính quanh Hà Nội**: `latitude: 21.0285, longitude: 105.8542`.
- **Tiếng Việt có dấu**: `message`, `headline`, `description` hỗ trợ UTF-8 nguyên bản, không cần escape.

---

## 5. Kéo báo cáo hiệu suất (Insights) bằng `ads_get_ad_entities`

### Các bẫy quan trọng khi gọi `ads_get_ad_entities`
- `level` ∈ `ad_account | campaign | adset | ad` (**lưu ý**: ở đây là `adset` *không* gạch dưới — chỉ `ads_activate_entity` mới dùng `ad_set`).
- **Bắt buộc có `date_preset` HOẶC `time_range`** (không dùng cả hai cùng lúc) thì mới trả về chỉ số; thiếu sẽ chỉ trả thuộc tính.
- `date_preset` phổ biến: `today`, `yesterday`, `last_3d`, `last_7d`, `last_14d`, `last_30d`, `this_month`, `last_month`, `maximum`.
- **Tên trường chuẩn (tránh dùng tên Graph API cũ)**:
  - Dùng `amount_spent` (KHÔNG dùng `spend`, đặc biệt khi `sort: "amount_spent_descending"`).
  - Dùng `name` (KHÔNG dùng `ad_name`).
  - Dùng `actions:link_click` (KHÔNG dùng `actions` trần).
- Chỉ truyền tối đa **1 giá trị `breakdowns`** mỗi lần gọi.

### Mẫu gọi bảng điểm hiệu suất từng Quảng cáo (Creative & Video)
```json
{
  "ad_account_id": "<NUMERIC_ID>",
  "level": "ad",
  "fields": [
    "id", "name", "status", "effective_status", "delivery",
    "impressions", "reach", "frequency", "amount_spent",
    "ctr", "cpc", "cpm",
    "outbound_clicks", "outbound_clicks_ctr", "cost_per_outbound_click",
    "actions:link_click", "cost_per_link_click",
    "landing_page_view", "results", "cost_per_result",
    "video_play_actions", "video_thruplay_watched_actions",
    "video_p25_watched_actions", "video_p50_watched_actions", "video_p75_watched_actions",
    "purchase_roas"
  ],
  "date_preset": "last_7d",
  "sort": "amount_spent_descending"
}
```
> Nếu dữ liệu lớn (hàng nghìn dòng), dùng luồng báo cáo bất đồng bộ: `ads_entity_schedule_report` → `report_run_id` → `ads_entity_get_report` (long-poll ~25s, phân trang bằng `next_cursor`).

---

## 6. Xử lý sự cố (Troubleshooting nhanh)

| Triệu chứng / Lỗi | Nguyên nhân | Cách xử lý chuẩn |
|---|---|---|
| `The socket connection was closed unexpectedly` | Rớt kết nối tạm thời (hay gặp ở lần gọi đầu sau khi nhàn rỗi) | Thử lại 1 lần. Nếu xảy ra ở lệnh **tạo (create)**, phải **list entities kiểm tra trước** xem đã tạo trên server chưa rồi mới retry. |
| `INTERNAL` error, `is_retryable: false` khi tạo entity | Trục trặc phía server, không rõ đối tượng đã được tạo hay chưa | **Tuyệt đối không retry mù.** Gọi `ads_get_ad_entities` kiểm tra danh sách con của đối tượng cha trước; nếu chưa có mới tạo lại 1 lần. |
| `VALIDATION: Unsupported field(s)` | Dùng nhầm tên field kiểu Graph API | Đọc danh sách `"Supported fields are:"` trong thông báo lỗi, thay đúng tên và gọi lại. |
| `This tool is new and is being gradually rolled out` (VD: `ads_get_ig_accounts`) | Tính năng đang mở theo từng tài khoản | Bỏ qua IG trong MCP, chạy Facebook trước và nhắc người dùng thêm Instagram trong Ads Manager nếu cần. |
| `Ad not found` khi gọi `ads_get_ad_preview` cho ad vừa tạo | Bản nháp chưa kịp đồng bộ | Gọi lại `ads_get_ad_preview` bằng `creative_id` thay vì `ad_id`. |
| Muốn tải ảnh/video từ máy cá nhân | `ads_creative_upload_image` chỉ nhận public URL | 1) Kiểm tra `ads_get_ad_images` xem đã up chưa → 2) Kéo thả lên Thư viện Media trong Ads Manager rồi đọc lại `image_hash` / `video_id` → 3) Hoặc đưa lên CDN/hosting trực tiếp. |
| `has_payment_method: false` | Tài khoản chưa thêm thẻ/phương thức thanh toán | Vào **Ads Manager → Billing (Lập hóa đơn)** thêm thẻ (chỉ thao tác được trên UI). |
| `"Your business is prohibited from advertising"` | Hạn chế Business Portfolio (rất hay gặp ở tài khoản mới) | Vào `business.facebook.com/accountquality` → chọn Business → **Request review (Yêu cầu xem xét lại)** (thường xác minh danh tính, mất vài phút đến 48h). **Tuyệt đối không tạo Business mới để né** — Meta sẽ liên kết và khóa vĩnh viễn. |
| `"No permissions available"` (khi dùng System User token) | Developer App chưa thêm Use Cases | Vào App Dashboard → Use cases → thêm **"Create & manage ads with Marketing API"**, **"Measure ad performance data"** và quyền Page → gán app & asset cho System User → tạo lại token. |
| `"Ads creative post was created by an app that is in development mode"` | App ở chế độ Dev bị chặn tạo creative | 1) Thêm **Privacy Policy URL** trong App Settings → Basic rồi chuyển App sang **Live mode**, HOẶC 2) Dùng **Official MCP (`mcp.facebook.com/ads`)** để không vướng lỗi này. |
