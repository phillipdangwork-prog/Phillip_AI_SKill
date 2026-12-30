# Kiến Trúc Tracking: Meta Pixel + CAPI Song Song, EMQ ≥ 8.0 & UTM → Shopee SubID

Tài liệu kỹ thuật quy chuẩn cho bộ đo lường gắn trên Bridge Page Shopee Affiliate — đồng bộ 100% với quy ước trong `fb-ads-shopee-aff/references/shopee-aff-tracking.md`.

---

## 1. Luồng dữ liệu tổng thể (End-to-End Flow)

```text
[Facebook Ad]
  URL: https://deal.tenmien.com/?utm_source=facebook&utm_medium=paid
       &utm_campaign={{campaign.name}}&utm_term={{adset.name}}&utm_content={{ad.name}}
       (+ Meta tự động gắn thêm &fbclid=IwAR...)
        │
        ▼
[Bridge Page (Cloudflare Pages)]
  1. Tải trang → Lưu _fbp, dựng _fbc từ fbclid, tạo external_id bền vững
  2. Bắn PageView  (Browser Pixel + POST /api/capi dùng chung event_id #1)
  3. Sau 3 giây hoặc cuộn ≥ 25% (hoặc bấm xem món trên Mini-store):
     Bắn ViewContent (Browser Pixel + POST /api/capi dùng chung event_id #2)
  4. Khách bấm nút CTA (1 chạm):
     - Dựng link Shopee đích kèm sub_id1..5 đã làm sạch từ UTM
     - Bắn InitiateCheckout (Browser Pixel + POST /api/capi qua sendBeacon/keepalive, chung event_id #3)
     - (Tùy chọn) Bắn custom event OutboundClick_Shopee
     - Chờ an toàn ~180ms để gói tin rời khỏi trình duyệt
        │
        ▼
[Shopee App / Shopee Web]
  Ghi nhận click Affiliate kèm sub_id1..5 → Khách đặt đơn → Báo cáo Shopee Affiliate Portal khớp 100% bài Ads!
```

---

## 2. Cơ chế chống trùng lặp (`event_id` Deduplication ≥ 90%)

Meta bắt buộc **cùng 1 hành động** gửi từ trình duyệt (Pixel) và từ máy chủ (CAPI) phải khớp nhau:
1. **`event_name` giống hệt nhau** (VD: đều là `InitiateCheckout`).
2. **`event_id` giống hệt nhau** (VD: `evt_1735530000123_a8f92c1b`).
3. Gửi về Meta trong vòng **48 giờ** (thực tế gửi gần như tức thời, cách nhau < 1 giây).

Cách `assets/tracking-core.js` triển khai:
- Client tạo `eventId = "evt_" + Date.now() + "_" + randomHex(8)`.
- Gọi Browser Pixel: `fbq("track", eventName, customData, { eventID: eventId })`.
- Gọi Server CAPI (`POST /api/capi`): gửi JSON chứa `event_name`, `event_id: eventId`, `event_time`, `event_source_url`, `custom_data`, `user_data: { fbp, fbc, external_id, ... }`.
- Với sự kiện trước khi rời trang (`InitiateCheckout`), ưu tiên dùng `navigator.sendBeacon("/api/capi", blob)` (hoặc `fetch("/api/capi", { method: "POST", keepalive: true, ... })`) kết hợp `setTimeout(..., 180)` để không bao giờ bị trình duyệt hủy request khi chuyển sang Shopee.

---

## 3. Chiến lược kéo điểm EMQ ≥ 8.0 (Không cần form) & > 9.0 (Khi bật mini-form)

| Tham số `user_data` | Nguồn lấy | Xử lý băm SHA-256 | Tác dụng kéo EMQ |
|---|---|---|---|
| `fbp` | Cookie `_fbp` (hoặc tự khởi tạo `fb.1.<ms>.<10digits>` nếu chưa có) | **KHÔNG băm** | Rất cao (định danh trình duyệt) |
| `fbc` | Đọc `fbclid` trên URL → lưu cookie `_fbc` chuẩn `fb.1.<ms>.<fbclid>` *(giữ nguyên hoa/thường)* | **KHÔNG băm** | **Cực cao** (khớp trực tiếp cú click quảng cáo FB) |
| `client_ip_address` | Server Cloudflare đọc header `CF-Connecting-IP` | **KHÔNG băm** | Cao (khớp mạng người dùng) |
| `client_user_agent` | Server Cloudflare đọc header `User-Agent` | **KHÔNG băm** | Cao (khớp thiết bị/WebView) |
| `external_id` | Client tạo ID ẩn danh bền vững lưu `localStorage` + cookie | **Băm SHA-256** (server) | Trung bình–Cao (nối phiên quay lại) |
| `country` | Server Cloudflare đọc `request.cf.country` (VD: `vn`) | **Băm SHA-256** (server) | Hỗ trợ khớp địa lý |
| `em` / `ph` *(chỉ khi bật mini-form tùy chọn)* | Người dùng tự nhập nhận voucher (SĐT chuẩn hóa `09xxx` → `849xxx`, Email lowercase/trim) | **Băm SHA-256** (server) | Đẩy EMQ từ ~8.0 lên **9.0–9.5+** |

> **Lưu ý bảo mật quan trọng**:
> - `META_CAPI_ACCESS_TOKEN` **chỉ tồn tại** trong Environment Variables (Secret) của Cloudflare Pages.
> - File `/functions/api/capi.js` chỉ chấp nhận danh sách sự kiện cho phép (`PageView`, `ViewContent`, `InitiateCheckout`, `Lead`, `OutboundClick_Shopee`) và kiểm tra `Origin` (khi cấu hình `ALLOWED_ORIGINS`) để ngăn bị người lạ lợi dụng endpoint.

---

## 4. Tự động chuyển tiếp UTM → Shopee SubID (Chi tiết kỹ thuật thực tế tại VN)

### 4.1. Bảng ánh xạ chuẩn (khớp 100% với `fb-ads-shopee-aff`)

| Ô SubID Shopee | Ưu tiên lấy từ URL quảng cáo | Ý nghĩa theo dõi | Ví dụ sau khi chuẩn hóa |
|---|---|---|---|
| **`sub_id1`** | `sub_id1` → `utm_campaign` → mặc định config | Mã chiến dịch | `fb_giadung_t12` |
| **`sub_id2`** | `sub_id2` → `utm_term` → `adset` → mặc định config | Nhóm QC / Tệp đối tượng | `broad_nu22_40` |
| **`sub_id3`** | `sub_id3` → `utm_content` → `ad` → mặc định config | Mã Creative / Video / Hook | `vid01_hook_dau_lung` |
| **`sub_id4`** | `sub_id4` → `utm_source` (+ `placement`) → mặc định config | Kênh / Vị trí hiển thị | `facebook_reels` |
| **`sub_id5`** | `sub_id5` → `<product_id>_<cta_slot>` | Mã sản phẩm & vị trí nút bấm | `sp01_sticky_cta` |

### 4.2. Quy tắc làm sạch (Sanitization) bắt buộc
- Bỏ toàn bộ dấu tiếng Việt (`đ → d`, `ă/â → a`, v.v.).
- Đổi chữ hoa về chữ thường.
- Thay khoảng trắng, dấu gạch ngang `-` và mọi ký tự đặc biệt bên trong từng trường thành dấu gạch dưới `_`.
  - **Vì sao phải đổi `-` thành `_` bên trong từng ô?** Vì định dạng `sub_id` của Shopee dùng dấu gạch ngang **`-`** để phân tách 5 cột: `sub_id1-sub_id2-sub_id3-sub_id4-sub_id5`. Nếu bên trong `utm_campaign` có dấu `-`, Shopee sẽ cắt nhầm sang cột tiếp theo!
- Cắt tối đa **40 ký tự / ô** để không vượt giới hạn URL và giới hạn lưu trữ của Shopee Affiliate Portal.

### 4.3. Hai định dạng link Shopee cần phân biệt rõ (CỰC QUAN TRỌNG)

#### Cách 1 (Khuyến nghị mạnh — Truyền SubID động 100%): Shopee `an_redir` / Universal Link
Khi có **`affiliate_id`** (lấy trong Shopee Affiliate Portal) và **URL sản phẩm Shopee gốc** (`origin_link`, VD: `https://shopee.vn/product/123456/789012` hoặc link shop/sản phẩm sạch không kèm query thừa):

```text
https://s.shopee.vn/an_redir?origin_link=<URL_ENCODED_ORIGIN>&affiliate_id=<YOUR_AFF_ID>&sub_id=<sub1>-<sub2>-<sub3>-<sub4>-<sub5>
```

- **Ưu điểm vượt trội**:
  - Mỗi click từ từng Campaign / Ad Set / Video đều tự động sinh `sub_id` động chính xác 100% mà bạn **không cần tạo tay 20 link rút gọn** trên Portal.
  - Trên điện thoại iOS/Android, `s.shopee.vn/an_redir` hoạt động như Universal Link mở thẳng App Shopee và vẫn giữ cookie Affiliate đầy đủ.

#### Cách 2 (Dự phòng): Dùng link đã tạo sẵn trên Portal (`s.shopee.vn/xxxx` hoặc `shopee.vn/universal-link?...`)
- Nếu link là **Universal Link** (`shopee.vn/universal-link?...` hoặc `s.shopee.vn/an_redir?...` đã có sẵn `affiliate_id` / `utm_source=an_...`): `tracking-core.js` sẽ cập nhật trực tiếp tham số `sub_id=<s1>-<s2>-<s3>-<s4>-<s5>` ngay trên URL đó.
- Nếu link là **link rút gọn tĩnh `s.shopee.vn/AbCdEf`** (không chứa `an_redir` và không có `affiliate_id`):
  - **Cảnh báo**: Link rút gọn tĩnh trên Shopee Affiliate Portal thường đã khóa cứng `sub_id` tại thời điểm bạn tạo link — việc nối thêm `?sub_id=...` ở đuôi có thể bị Shopee bỏ qua khi redirect 302.
  - `tracking-core.js` vẫn giữ nguyên link rút gọn hoạt động an toàn (không làm hỏng link) và script `audit` sẽ bật **cảnh báo `WARN`** nhắc bạn chuyển sang cung cấp `affiliate_id` + link gốc sản phẩm nếu muốn truyền SubID động theo từng quảng cáo.

---

## 5. Mẫu URL gắn trong Facebook Ads Manager (hoặc Meta Ads MCP)

Khi tạo quảng cáo bên skill `fb-ads-shopee-aff`, gắn URL đích của Bridge Page kèm Dynamic URL Parameters của Meta:

```text
https://deal.tenmiencuaban.com/?utm_source=facebook&utm_medium=paid&utm_campaign={{campaign.name}}&utm_term={{adset.name}}&utm_content={{ad.name}}
```

- Nếu muốn lấy ID số ngắn gọn tránh lỗi tên chiến dịch quá dài (khuyến nghị khi chạy nhiều cam):
  ```text
  https://deal.tenmiencuaban.com/?utm_source=facebook&utm_medium={{placement}}&utm_campaign={{campaign.name}}&utm_term={{adset.name}}&utm_content={{ad.name}}
  ```
- Trên trang đệm, `tracking-core.js` sẽ tự đọc bộ tham số trên, lưu vào `sessionStorage` (phòng trường hợp khách duyệt qua lại trong trang không bị rơi mất UTM), rồi truyền trọn vẹn vào link Shopee khi khách bấm CTA.
