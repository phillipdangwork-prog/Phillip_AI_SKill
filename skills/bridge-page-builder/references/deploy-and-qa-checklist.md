# Hướng Dẫn Deploy Lên Cloudflare Pages & Checklist QA Trước Khi Chạy Ads

Tài liệu hướng dẫn triển khai trang đệm **miễn phí 0đ** trên **Cloudflare Pages** (tốc độ cực nhanh tại Việt Nam nhờ edge server gần khu vực Đông Nam Á, có sẵn **Pages Functions** chạy Meta CAPI và tự cấp SSL cho tên miền riêng), kèm quy trình kiểm chứng sống trên Meta Events Manager.

---

## 1. Cấu trúc thư mục deploy-ready

Sau khi chạy `scripts/build_bridge_page.py build`, bạn sẽ có một thư mục hoàn chỉnh:

```text
<thu_muc_du_an>/
├── index.html                  # Trang đệm tối ưu tốc độ (<50KB), đã gắn Pixel + thẻ domain verification
├── privacy.html                # Chính sách bảo mật & Công bố Affiliate (bắt buộc cho Meta Policy)
├── _headers                    # Cấu hình cache & header bảo mật tối ưu trên Cloudflare Pages
├── .env.example                # Danh sách biến môi trường cần khai báo (KHÔNG commit token thật)
├── DEPLOY.md                   # Tóm tắt các bước deploy nhanh cho dự án này
├── assets/
│   └── tracking-core.js        # Logic Pixel + CAPI dedup + UTM → Shopee SubID
└── functions/
    └── api/
        └── capi.js             # Cloudflare Pages Function tự động phục vụ endpoint POST /api/capi
```

> **Lưu ý quan trọng về Cloudflare Pages Functions**: Thư mục `functions/api/capi.js` nằm ở **cấp gốc của thư mục deploy** sẽ tự động được Cloudflare nhận diện làm serverless endpoint tại đường dẫn `https://<domain>/api/capi` mà không cần cài thêm framework hay bước build nào.

---

## 2. Deploy từng bước lên Cloudflare Pages (2 cách)

### Cách A — Qua GitHub (Khuyến nghị: sửa code tự động cập nhật)
1. Đẩy thư mục dự án lên một repo GitHub (có thể để **Private**).
2. Vào **Cloudflare Dashboard** → mục **Workers & Pages** → bấm **Create** → chọn tab **Pages** → **Connect to Git**.
3. Chọn repo vừa tạo, cấu hình Build settings:
   - **Framework preset**: `None`
   - **Build command**: *(để trống)*
   - **Build output directory**: `/` *(hoặc tên thư mục con chứa `index.html` và `functions/` nếu để chung repo)*
4. Bấm **Save and Deploy**. Sau ~30 giây Cloudflare sẽ cấp link chạy thử `https://<ten-du-an>.pages.dev`.

### Cách B — Deploy trực tiếp từ máy bằng Wrangler CLI (Nhanh trong 10 giây)
```bash
# Cài đăng nhập 1 lần duy nhất
npx wrangler login

# Deploy thẳng thư mục dự án (tự nhận cả functions/api/capi.js)
npx wrangler pages deploy <thu_muc_du_an> --project-name <ten-du-an>
```

> ⚠️ **Lưu ý nếu dùng kéo-thả (Direct Upload) trên giao diện web**: Tính năng kéo-thả trực tiếp trên trình duyệt của Cloudflare Pages đôi khi **không upload kèm thư mục `functions/`** như GitHub hoặc `wrangler pages deploy`. Do đó để CAPI (`/api/capi`) hoạt động chắc chắn 100%, **luôn dùng Cách A (GitHub) hoặc Cách B (`wrangler pages deploy`)**.

---

## 3. Cài đặt Biến Môi Trường (Environment Variables) cho Meta CAPI

Vào dự án vừa tạo trên **Cloudflare Pages** → **Settings** → **Variables and Secrets** → thêm các biến sau cho **Production** (và **Preview** nếu cần test):

| Tên biến | Kiểu | Giá trị | Bắt buộc |
|---|---|---|---|
| `META_PIXEL_ID` | Plaintext | Mã Pixel ID (VD: `123456789012345`) | **Có** |
| `META_CAPI_ACCESS_TOKEN` | **Secret (Encrypt)** | Access Token tạo trong Events Manager → Settings → Conversions API → *Generate access token* | **Có** |
| `META_TEST_EVENT_CODE` | Plaintext | Mã test (VD: `TEST12345`) lấy ở tab **Test Events** — **NHỚ XÓA sau khi test xong!** | Chỉ lúc test |
| `ALLOWED_ORIGINS` | Plaintext | Danh sách domain được phép gọi CAPI, ngăn cách dấu phẩy (VD: `https://deal.tenmien.com,https://ten-du-an.pages.dev`) | Khuyến nghị |
| `META_GRAPH_VERSION` | Plaintext | Mặc định `v21.0` (chỉ điền nếu muốn đổi phiên bản) | Tùy chọn |

Sau khi thêm/sửa biến môi trường trên Cloudflare Pages, **bắt buộc bấm Retry deployment / Deploy lại** để Function nhận giá trị mới!

---

## 4. Gắn Tên Miền Riêng, Xác Minh Meta & Cấu Hình AEM

1. **Gắn Custom Domain trên Cloudflare Pages**:
   - Vào **Custom domains** → **Set up a custom domain** → nhập tên miền (VD: `deal.tenmiencuaban.com`).
   - Nếu DNS đang nằm trên Cloudflare, hệ thống tự tạo bản ghi CNAME và cấp chứng chỉ HTTPS trong vài phút.
2. **Xác minh tên miền trong Meta Business Settings**:
   - Vào **Business Settings → Brand Safety and Suitability → Domains → Add**.
   - Chọn cách **Add a meta-tag to your HTML source code** → copy đoạn mã `content="..."` gắn vào `domainVerification` khi sinh trang (hoặc dán vào thẻ `<meta name="facebook-domain-verification" content="...">` trong `<head>` của `index.html`).
   - Deploy lại rồi bấm **Verify Domain** trên Meta.
3. **Sắp xếp sự kiện AEM (Aggregated Event Measurement)**:
   - Vào **Events Manager → Aggregated Event Measurement** → ưu tiên sự kiện **`InitiateCheckout`** ở vị trí cao nhất (trên `ViewContent` và `Lead` nếu có).

---

## 5. Quy trình Kiểm chứng Sống (Live QA Checklist) trước khi bật Ads

### Bước 1: Chạy Audit tự động trên mã nguồn
```bash
python3 skills/bridge-page-builder/scripts/build_bridge_page.py audit --dir <thu_muc_du_an>
```
Đảm bảo **0 lỗi `FAIL`** (không lộ token, không auto-redirect, đủ `privacy.html`, không dính từ cấm Meta).

### Bước 2: Test Deduplication & EMQ trong Meta Events Manager
1. Điền tạm `META_TEST_EVENT_CODE` trên Cloudflare Pages và deploy lại.
2. Mở **Meta Events Manager → Data Sources → chọn Pixel → tab Test Events**.
3. Mở trang đệm của bạn bằng **trình duyệt ẩn danh** (tắt AdBlock) với URL giả lập click quảng cáo Facebook:
   ```text
   https://<ten-mien-cua-ban>/?fbclid=IwAR_test_bridge_01&utm_source=facebook&utm_medium=paid&utm_campaign=test_camp_t12&utm_term=broad_vn&utm_content=vid01_hook1
   ```
4. Xác nhận lần lượt 3 dấu mốc trong **Test Events**:
   - **`PageView`**: Xuất hiện cả **Browser** và **Server** → trạng thái hiển thị **Deduplicated** (cùng `Event ID`).
   - Cuộn trang xuống / đợi 3 giây → **`ViewContent`**: Xuất hiện cả **Browser** và **Server** → **Deduplicated**.
   - Bấm nút CTA chuyển sang Shopee → **`InitiateCheckout`**: Xuất hiện cả **Browser** và **Server** → **Deduplicated**, có đủ `fbc`, `fbp`, `IP`, `User Agent`, `External ID`.
5. Kiểm tra URL Shopee đích vừa mở ra (hoặc kiểm tra trong DevTools → Network / Console với `?debug_bridge=1`):
   - Xác nhận URL đích đã mang theo `sub_id=test_camp_t12-broad_vn-vid01_hook1-facebook-...`.

### Bước 3: Dọn dẹp trước khi chạy tiền thật (Production Cutover)
1. **Xóa biến `META_TEST_EVENT_CODE`** trong Cloudflare Pages Settings và **Deploy lại**.
2. Kiểm tra trên điện thoại thật (mở link trong **Facebook Messenger** hoặc bài đăng ẩn để test đúng môi trường **FB In-App Browser**):
   - Tải trang dưới 1.5 giây?
   - Nút Sticky CTA hiển thị đẹp, không bị thanh điều hướng che?
   - Bấm nút CTA mở thẳng sản phẩm trên App Shopee mượt mà?
3. Chuyển gói **Bridge Page Handoff** sang skill `fb-ads-shopee-aff` để lên chiến dịch tối ưu **`InitiateCheckout`**!

---

## 6. Ghi chú dự phòng nếu sau này dùng nền tảng khác

- **Vercel / Netlify**: Có thể tái sử dụng nguyên `index.html`, `privacy.html` và `assets/tracking-core.js`; chỉ cần chuyển `functions/api/capi.js` sang cấu trúc serverless tương ứng (`/api/capi.js` cho Vercel dùng `req.headers['x-forwarded-for']`, hoặc `netlify/functions/capi.js` cho Netlify) và đổi `capiEndpoint` trong `window.BRIDGE_CONFIG`.
