---
name: bridge-page-builder
description: Tạo trang đệm (Pre-lander 1 màn hình / Review Page ngắn / Mini-store 1 màn hình) tốc độ cao cho Shopee Affiliate (AFF Shopee), tối ưu riêng cho Facebook/Instagram In-App Browser tại Việt Nam — gắn sẵn Meta Pixel + Conversions API (CAPI) song song chống trùng lặp bằng event_id để đạt EMQ ≥ 8.0, nút chuyển tiếp 1 chạm tự động mang theo UTM & Shopee SubID (hỗ trợ cả Shopee an_redir / Universal Link), tuân thủ chính sách Meta Landing Page, và đóng gói sẵn để deploy miễn phí lên Cloudflare Pages kèm hướng dẫn từng bước. Dùng skill này khi người dùng muốn làm trang đệm chạy FB Ads AFF Shopee, tạo pre-lander/review page/mini-store, gắn Pixel + CAPI cho link Shopee, chuyển UTM sang Shopee SubID tự động, kiểm tra (audit) trang đích trước khi chạy quảng cáo, hoặc triển khai trang đệm lên Cloudflare Pages.
---
# Bridge Page Builder cho Shopee Affiliate (Pre-lander · Review · Mini-store · Pixel + CAPI · Cloudflare Pages)

Skill chuyên biệt giúp bạn đi từ **Product Brief (từ `shopee-product-research`) → Trang đệm siêu nhẹ (<50KB, LCP <1.2s) có sẵn Meta Pixel + CAPI + chuyển tiếp UTM → Shopee SubID → Deploy miễn phí lên Cloudflare Pages → Bàn giao link & cấu hình sang `fb-ads-shopee-aff`**.

## Nguyên tắc cốt lõi (Hard Rules — Không bao giờ vi phạm)

1. **Mặc định 1 chạm chuyển thẳng Shopee (Zero-Friction UX)**:
   - Mọi trang đệm tạo ra mặc định tối ưu **1 chạm chuyển thẳng sang Shopee** để giữ CTR chuyển tiếp (Outbound CTR) cao nhất — **không tự ý chèn form bắt điền SĐT/Email** chắn đường khách mua.
   - Chỉ bật **tùy chọn mini-form nhận mã giảm giá / thông báo deal** (đặt phụ, không khóa nút mua chính) khi người dùng **yêu cầu rõ** để băm SHA-256 đẩy CAPI kéo EMQ > 9.0.
2. **An toàn chính sách Meta Landing Page (Chống khóa tài khoản)**:
   - **Tuyệt đối không** tạo auto-redirect 0 giây (`<meta http-equiv="refresh">` hoặc tự động `window.location` khi chưa có thao tác bấm) — đây là lỗi *Circumventing Systems* (cloaking) dễ khóa BM/tài khoản quảng cáo.
   - **Tuyệt đối không** giả mạo giao diện chính thức của Shopee, không dùng logo Shopee làm thương hiệu trang, không gắn đồng hồ đếm ngược giả hoặc thông báo mua hàng ảo.
   - Mọi trang đệm **bắt buộc** có **Công bố Affiliate minh bạch** và trang **Chính sách bảo mật (`privacy.html`)** gắn ở footer.
3. **Đo lường chuẩn Pixel + CAPI song song & Bảo mật Token**:
   - Luôn bắn đồng thời **Browser Pixel + Server CAPI** với cùng một `event_id` duy nhất (mục tiêu Dedup ≥ 90%), tối ưu sự kiện **`InitiateCheckout`** khi khách bấm nút chuyển sang Shopee.
   - **Tuyệt đối không** hardcode `META_CAPI_ACCESS_TOKEN` vào HTML/JS client. Token chỉ được đọc từ **Environment Variables (Secret)** trong Cloudflare Pages Functions (`/functions/api/capi.js`).
   - Luôn thu thập và gửi `_fbp`, `_fbc` (từ `fbclid`), `external_id`, `client_ip_address` (`CF-Connecting-IP`) và `client_user_agent` để kéo **EMQ ≥ 8.0** ngay cả khi không dùng form.
4. **Truyền đúng UTM → Shopee SubID**:
   - Tự động đọc UTM từ link quảng cáo Facebook, chuẩn hóa ký tự (bỏ dấu tiếng Việt, đổi ký tự đặc biệt thành `_`, cắt gọn độ dài) và nối thành `sub_id1..5` đồng bộ 100% với quy ước của `fb-ads-shopee-aff`.
   - Luôn kiểm tra định dạng link Shopee: ưu tiên **Shopee Universal Link / `an_redir`** để truyền `sub_id` động theo từng quảng cáo. Nếu người dùng chỉ đưa link rút gọn tĩnh `s.shopee.vn/xxxx`, **bắt buộc cảnh báo** nguy cơ link tĩnh không nhận tham số `sub_id` động và hướng dẫn cách lấy link đúng.
5. **Tốc độ tối đa cho 4G & FB In-App Browser (VN)**:
   - Dùng HTML/CSS/Vanilla JS thuần, system font stack (không chặn hiển thị bằng Google Fonts ngoài), tổng kích thước mã nguồn trang < 50KB, nút CTA ghim đáy màn hình (`sticky`), hỗ trợ `safe-area-inset-bottom` cho iOS/Android WebView.
6. **Deploy mặc định lên Cloudflare Pages kèm hướng dẫn từng bước**:
   - Mỗi dự án xuất ra luôn có sẵn `functions/api/capi.js`, `_headers`, `.env.example` và `DEPLOY.md`. Sau mỗi lần tạo/sửa trang đệm, **luôn gửi kèm hướng dẫn deploy lên Cloudflare Pages rõ ràng** (cách đưa code lên, điền biến môi trường, xác minh tên miền, và kiểm tra bằng Test Events).

---

## Khi nào đọc file tham chiếu nào? (Progressive Disclosure)

Chỉ mở đúng tài liệu trong `references/` khi bước hiện tại cần đến:

| Nhu cầu / Bước làm việc | Tài liệu / Công cụ cần dùng |
|---|---|
| Thiết kế 3 mẫu trang đệm (Pre-lander 1 màn hình, Review Page, Mini-store), CRO cho FB In-App Browser, mini-form tùy chọn & checklist chính sách Meta | [references/page-archetypes-cro.md](references/page-archetypes-cro.md) |
| Cơ chế Meta Pixel + CAPI dedup (`event_id`), kéo EMQ ≥ 8.0, `sendBeacon`/`keepalive`, chuẩn hóa UTM → Shopee SubID (`an_redir` vs `s.shopee.vn`) | [references/tracking-pixel-capi-subid.md](references/tracking-pixel-capi-subid.md) |
| Hướng dẫn deploy từng bước lên **Cloudflare Pages**, cài Environment Variables, xác minh tên miền Meta, AEM & test thực tế trong Test Events | [references/deploy-and-qa-checklist.md](references/deploy-and-qa-checklist.md) |
| Code lõi Frontend tracking (`tracking-core.js`) & Cloudflare Pages Function (`capi-cloudflare.js`) | `assets/tracking-core.js`, `assets/capi-cloudflare.js` |
| Sinh trọn bộ thư mục deploy-ready & tự động kiểm toán (audit) lỗi tracking/token/chính sách | `scripts/build_bridge_page.py` |

---

## Quy trình 4 chế độ làm việc (Workflow Router)

Xác định đúng nhu cầu người dùng và chạy theo luồng tương ứng:

### Luồng A — Tạo Bridge Page mới cho 1 sản phẩm (`prelander` hoặc `review`)

1. **Thu thập đầu vào tối thiểu** (nếu người dùng đã dán *Product Brief* từ `shopee-product-research` thì trích xuất luôn, chỉ hỏi phần còn thiếu trong 1 lượt gọn):
   - **Sản phẩm**: Tên, giá bán (và giá gốc nếu có), tên shop + loại shop (Mall / Yêu Thích+), số sao & lượt bán, 3 USP nổi bật, link ảnh sản phẩm (hoặc dùng placeholder để người dùng thay ảnh WebP sau).
   - **Link Shopee Affiliate**: Link sản phẩm gốc + `affiliate_id` (khuyến nghị để truyền SubID động qua `an_redir`) **HOẶC** link Shopee AFF sẵn có.
   - **Đo lường**: `META_PIXEL_ID` *(có thể dùng placeholder trước nếu chưa tạo)* và mã `meta-domain-verification` *(nếu đã xác minh tên miền)*.
   - **Mẫu giao diện**: `prelander` (1 màn hình nhanh — mặc định cho Paid Ads) hay `review` (đánh giá ngắn — cho hàng 300k–2tr+).
   - **Mini-form nhận voucher**: Mặc định **TẮT** (1 chạm chuyển thẳng Shopee); chỉ bật nếu người dùng yêu cầu.
2. **Đọc [references/page-archetypes-cro.md](references/page-archetypes-cro.md) và [references/tracking-pixel-capi-subid.md](references/tracking-pixel-capi-subid.md)** để kiểm duyệt nội dung (lọc từ cấm chính sách Meta, tránh cam kết quá đà) và thiết lập cấu hình chuẩn.
3. **Sinh dự án deploy-ready bằng `scripts/build_bridge_page.py`** (từ file JSON config hoặc tham số CLI), sau đó tùy chỉnh thêm copy/hình ảnh theo sản phẩm nếu cần.
4. **Chạy kiểm toán tự động** ngay trên thư mục vừa tạo:
   ```bash
   python3 skills/bridge-page-builder/scripts/build_bridge_page.py audit --dir <thu_muc_du_an>
   ```
5. **Bàn giao đầy đủ**:
   - Đường dẫn thư mục source đã sẵn sàng deploy.
   - **Hướng dẫn deploy Cloudflare Pages từng bước** theo [references/deploy-and-qa-checklist.md](references/deploy-and-qa-checklist.md).
   - **Gói Bridge Page Handoff** (mục bên dưới) sẵn sàng đưa sang `fb-ads-shopee-aff`.

### Luồng B — Tạo Mini-store 1 màn hình (`ministore` — Nhiều sản phẩm)

Phù hợp cho traffic Organic Reels / Bio hoặc chiến dịch Retargeting tổng hợp 3–12 sản phẩm:
1. Thu thập danh sách sản phẩm (dán trực tiếp, từ JSON hoặc CSV xuất từ `shopee-product-research`), tên kênh/thương hiệu, `affiliate_id` / từng link Shopee và `META_PIXEL_ID`.
2. Đảm bảo mỗi sản phẩm có mã `slug` riêng (VD: `sp01_cay_lau_nha`) để tự gắn vào `sub_id5`, đồng thời bắn `ViewContent` / `InitiateCheckout` với đúng `content_ids`, `content_name`, `value` của từng món.
3. Dùng `scripts/build_bridge_page.py build --type ministore --config <config.json> --output <dir>` và chạy `audit` kiểm tra trước khi bàn giao + hướng dẫn deploy Cloudflare Pages.

### Luồng C — Gắn Pixel + CAPI + UTM→SubID vào trang có sẵn

Khi người dùng đã có sẵn file HTML / Landing Page:
1. Kiểm tra mã nguồn hiện tại của người dùng.
2. Đọc [references/tracking-pixel-capi-subid.md](references/tracking-pixel-capi-subid.md), tích hợp `assets/tracking-core.js`, `assets/capi-cloudflare.js` (vào `functions/api/capi.js`), khai báo `window.BRIDGE_CONFIG`, và gắn thuộc tính `data-shopee-cta`, `data-cta-slot`, `data-product-id`, `data-product-name`, `data-product-value` lên các nút chuyển sang Shopee.
3. Bổ sung công bố Affiliate + `privacy.html` nếu còn thiếu, rồi chạy `build_bridge_page.py audit --dir <dir>` xác minh.

### Luồng D — Kiểm tra (Audit) & Gỡ lỗi Bridge Page trước khi chạy Ads

Khi người dùng muốn kiểm tra trang đệm trước lúc bật tiền quảng cáo hoặc gỡ lỗi rớt sự kiện / mất SubID / EMQ thấp:
1. Chạy `python3 skills/bridge-page-builder/scripts/build_bridge_page.py audit --dir <dir>` để quét tự động 5 nhóm: Bảo mật Token, Pixel/CAPI Dedup, Shopee SubID, Chính sách Meta, và Tốc độ/Mobile UX.
2. Kiểm tra chéo với [references/deploy-and-qa-checklist.md](references/deploy-and-qa-checklist.md) để hướng dẫn người dùng kiểm chứng trực tiếp trong **Meta Events Manager → Test Events** (xác nhận chữ **Deduplicated**, điểm EMQ, và link Shopee đích đã nhận đủ `sub_id`).

---

## Gói bàn giao chuẩn sang `fb-ads-shopee-aff` (Bridge Page Handoff)

Sau khi tạo & kiểm tra xong trang đệm, luôn xuất khối tóm tắt này để người dùng đưa thẳng sang skill `fb-ads-shopee-aff`:

```markdown
## Bridge Page Handoff — Sẵn sàng lên chiến dịch Facebook Ads
- **Loại trang**: [Pre-lander 1 màn hình / Review Page / Mini-store] | **Chế độ UX**: [1 chạm thẳng Shopee / Có tùy chọn mini-form voucher]
- **Nền tảng deploy**: Cloudflare Pages (`index.html` + `functions/api/capi.js`)
- **Link đích dự kiến**: `https://<ten-mien-cua-ban>/`
- **Mẫu URL gắn vào Quảng cáo Meta (tự truyền UTM → Shopee SubID)**:
  `https://<ten-mien-cua-ban>/?utm_source=facebook&utm_medium=paid&utm_campaign={{campaign.name}}&utm_term={{adset.name}}&utm_content={{ad.name}}`
- **Cấu hình Meta Ads khuyến nghị**:
  - Mục tiêu (ODAX): `OUTCOME_SALES` (hoặc `OUTCOME_TRAFFIC` giai đoạn test đầu nếu chưa đủ sự kiện)
  - Sự kiện tối ưu chính: **`InitiateCheckout`** (bắn khi khách bấm nút chuyển sang Shopee — lọc sạch click rác)
  - Đo lường: Browser Pixel + Server CAPI song song, chống trùng lặp bằng `event_id`
- **Ánh xạ Shopee SubID tự động**:
  - `sub_id1` = `utm_campaign` | `sub_id2` = `utm_term` | `sub_id3` = `utm_content` | `sub_id4` = `utm_source` | `sub_id5` = `<ma_sp>_<vi_tri_cta>`
- **Checklist trước khi bấm chạy thật (Live)**:
  1. Đã thêm `META_PIXEL_ID` và `META_CAPI_ACCESS_TOKEN` (Secret) trên Cloudflare Pages.
  2. Đã xác minh tên miền (`meta-domain-verification`) & xếp ưu tiên `InitiateCheckout` trong AEM.
  3. Đã test trong **Events Manager → Test Events** thấy **Deduplicated** và **đã xóa `META_TEST_EVENT_CODE`**.
```

---

## Bảng chọn nhanh mẫu trang & Ánh xạ SubID

| Mẫu trang (`--type`) | Khi nào nên dùng | Sự kiện chính | Kích thước mục tiêu |
|---|---|---|---|
| **`prelander`** *(Mặc định)* | Scale Paid Ads cho 1 sản phẩm giá 150k–500k, cần chuyển tiếp nhanh 1 chạm | `PageView` → `ViewContent` → `InitiateCheckout` | < 35KB (HTML+JS) |
| **`review`** | Sản phẩm giá cao 300k–2tr+ hoặc cần giải thích/tạo niềm tin trước khi sang Shopee | `PageView` → `ViewContent` → `InitiateCheckout` | < 45KB (HTML+JS) |
| **`ministore`** | Kênh Organic Reels/Bio, tổng hợp 3–12 sản phẩm cùng ngách, hoặc Retargeting | `PageView` → `ViewContent` (theo SP) → `InitiateCheckout` | < 50KB (HTML+JS) |

---

## Sử dụng nhanh script hỗ trợ (`scripts/build_bridge_page.py`)

```bash
# 1. Tạo nhanh Pre-lander 1 màn hình từ CLI (mặc định 1 chạm thẳng Shopee, sẵn Cloudflare Pages CAPI)
python3 skills/bridge-page-builder/scripts/build_bridge_page.py build \
  --type prelander \
  --output ./dist-cay-lau-nha \
  --title "Cây lau nhà tự vắt Kitimop xoay 360 độ" \
  --price 249000 \
  --original-price 399000 \
  --shop-name "Kitimop Official Store" \
  --shop-type mall \
  --rating 4.9 \
  --sold "8,2k đã bán" \
  --shopee-url "https://shopee.vn/product/123456/789012" \
  --affiliate-id "17345678901" \
  --pixel-id "123456789012345" \
  --output-clean

# 2. Tạo từ file cấu hình JSON (hỗ trợ đầy đủ Pre-lander, Review Page, Mini-store & mini-form tùy chọn)
python3 skills/bridge-page-builder/scripts/build_bridge_page.py build \
  --config ./bridge-config.json \
  --output ./dist-ministore

# 3. Kiểm toán (Audit) trang đệm trước khi deploy & chạy Ads
python3 skills/bridge-page-builder/scripts/build_bridge_page.py audit \
  --dir ./dist-cay-lau-nha
```
