# 3 Mẫu Trang Đệm, Tối Ưu Chuyển Đổi (CRO) Mobile & Chính Sách Meta

Tài liệu quy chuẩn thiết kế giao diện, trải nghiệm người dùng trên **Facebook / Instagram In-App Browser (IAB)** tại Việt Nam và bộ lọc an toàn chính sách Meta cho trang đệm Shopee Affiliate.

---

## 1. Ba mẫu trang đệm chuẩn (Page Archetypes)

### Mẫu 1: Pre-lander 1 màn hình (`prelander`) — Mặc định cho Paid Ads
- **Phù hợp**: Sản phẩm giá 150.000đ – 500.000đ có USP rõ ràng, hiệu ứng thị giác mạnh từ Video Reels/Feed, cần giữ **Outbound CTR cao (45%–70%+)**.
- **Bố cục trên 1 màn hình điện thoại (390×844px)**:
  1. **Thanh tin cậy gọn trên cùng** (36px): Badge loại shop (`Shopee Mall` / `Shop Yêu Thích+` — trình bày bằng chữ/nhãn tự thiết kế, không dùng logo độc quyền) + số sao (`4.9★`) + lượt bán (`8,2k đã bán`).
  2. **Khối sản phẩm chính (Above-the-Fold)**:
     - Ảnh sản phẩm sắc nét tỉ lệ `1:1` hoặc `4:3` (nén WebP < 80KB, `fetchpriority="high"`, không lazy-load ảnh hero).
     - Tiêu đề ngắn gọn tập trung **lợi ích** (tối đa 2 dòng).
     - Khối giá bán + giá tham khảo + gợi ý mã giảm giá/Freeship trung thực (ghi rõ *"Giá & mã ưu đãi áp dụng trực tiếp tại Shopee"*).
  3. **Nút CTA chính (1 chạm chuyển thẳng Shopee)** đặt ngay trong màn hình đầu tiên:
     - Nhãn rõ ràng, không gây hiểu nhầm: *"Xem giá ưu đãi & Mua trên Shopee →"* hoặc *"Kiểm tra mã giảm giá trên Shopee →"*.
  4. **3–4 gạch đầu dòng USP thực tế** (dạng checklist dễ lướt trong 3 giây).
  5. **Khối mở rộng gọn (tùy chọn bên dưới)**: 2–3 câu hỏi thường gặp (bảo hành, giao hàng, đổi trả theo chính sách Shopee).
  6. **Thanh Sticky CTA ghim đáy màn hình** (chỉ hiện khi nút chính cuộn qua hoặc luôn bám nhẹ ở đáy với `padding-bottom: env(safe-area-inset-bottom)`).
  7. **Footer minh bạch**: Công bố Affiliate + link `privacy.html` (Chính sách bảo mật & Điều khoản).

### Mẫu 2: Review Page / Advertorial ngắn (`review`) — Cho sản phẩm cần tạo niềm tin
- **Phù hợp**: Sản phẩm giá cao hơn (300.000đ – 2.000.000đ+), gia dụng thông minh, thiết bị làm đẹp/chăm sóc cá nhân hợp lệ, nơi khách cần đọc thêm đánh giá khách quan trước khi bấm mua.
- **Cấu trúc nội dung chuyển đổi cao**:
  1. **Header dạng bài đánh giá nhanh**: Tiêu đề chân thực (*"Trải nghiệm thực tế [Tên sản phẩm] sau 2 tuần: Có đáng mua?"*), ngày cập nhật, tác giả/kênh review.
  2. **Hộp tóm tắt 5 giây (TL;DR Box)**: Chấm điểm nhanh (Chất lượng / Dễ dùng / Đáng tiền) + 1 nút CTA cho người muốn sang Shopee xem luôn.
  3. **3 điểm đáng tiền nhất** (mỗi điểm 2–3 dòng ngắn, tập trung trải nghiệm thực tế, không tâng bốc quá đà).
  4. **Hộp trung thực: "Ai nên mua" vs "Ai KHÔNG nên mua"** — yếu tố tăng độ tin cậy và giảm tỷ lệ hoàn đơn Shopee mạnh nhất.
  5. **Hộp chốt đơn & Hướng dẫn săn ưu đãi Shopee**: Nhắc kiểm tra voucher shop + voucher sàn + Freeship Extra + nút CTA chính.
  6. **FAQ 3 câu ngắn** + Sticky CTA + Footer công bố Affiliate & `privacy.html`.

### Mẫu 3: Mini-store 1 màn hình (`ministore`) — Cho Organic Reels / Bio & Retargeting
- **Phù hợp**: Gắn link Bio TikTok/Reels/Fanpage, hoặc chạy Retargeting nhóm người đã xem video muốn xem thêm 3–12 sản phẩm cùng ngách.
- **Cấu trúc gọn, lọc tức thì không cần tải lại trang**:
  1. **Header kênh gọn**: Tên kênh/ngách, 1 câu mô tả giá trị (*"Tổng hợp đồ gia dụng Shop Mall đã dùng thử"*).
  2. **Thanh tìm kiếm nhanh + Chip lọc danh mục cuộn ngang** (VD: `Tất cả`, `Nhà bếp`, `Phòng ngủ`, `Tiện ích` — lọc 100% bằng JS tại chỗ, độ trễ 0ms).
  3. **Lưới thẻ sản phẩm (2 cột trên Mobile / 3 cột trên Desktop)**:
     - Ảnh vuông `1:1` (`loading="lazy"` cho ảnh từ thẻ thứ 5 trở đi).
     - Nhãn nhỏ (Mall / Yêu Thích+), tên ngắn gọn (2 dòng), giá tham khảo.
     - Nút **"Xem trên Shopee"** gắn `data-shopee-cta` + `data-product-id="<slug>"` riêng cho từng món để đo chính xác món nào được bấm nhiều nhất và truyền vào `sub_id5`.
  4. **Footer công bố Affiliate & `privacy.html`**.

---

## 2. Chế độ UX: 1 Chạm Mặc Định vs Mini-form Voucher Tùy Chọn

### Chế độ mặc định: 1 chạm chuyển thẳng Shopee (`enableVoucherForm: false`)
- **Không bắt khách điền bất kỳ ô thông tin nào.**
- Khách bấm CTA → bắn đồng thời `InitiateCheckout` (Pixel + CAPI với chung `event_id`) → chờ `180ms` đảm bảo gói tin rời đi an toàn → chuyển thẳng sang trang sản phẩm Shopee.
- Tối đa hóa tỷ lệ bấm đi (Outbound CTR) và phù hợp nhất cho phần lớn chiến dịch AFF Shopee tại Việt Nam.

### Chế độ tùy chọn: Mini-form nhận mã giảm giá (`enableVoucherForm: true`)
- **Chỉ bật khi người dùng chủ động yêu cầu** (ví dụ: muốn gom thêm tệp khách hàng hoặc kéo điểm **EMQ từ ~8.0 lên > 9.0** nhờ gửi thêm `em` hoặc `ph` băm SHA-256).
- **Quy tắc đặt vị trí an toàn CRO**:
  - Tuyệt đối **không khóa** nút chuyển thẳng Shopee. Nút mua chính vẫn hoạt động 1 chạm bình thường.
  - Mini-form nằm ở khối phụ gọn bên dưới (hoặc mở khi bấm nút phụ *"Nhận mã giảm thêm qua SĐT/Email"*), chỉ yêu cầu **1 trường duy nhất** (Email hoặc Số điện thoại).
  - Sau khi gửi: bắn sự kiện `Lead` (Pixel + CAPI dedup, server băm SHA-256 cho `em`/`ph` trước khi đẩy Meta), hiển thị ngay mã gợi ý / lời nhắc lưu voucher và nút sang Shopee.

---

## 3. Tối ưu tốc độ & Facebook In-App Browser (IAB) tại Việt Nam

Hơn **90–95% traffic FB Ads tại Việt Nam** mở trang đệm bên trong **Facebook / Instagram In-App Browser** trên mạng 4G. Luôn tuân thủ:

1. **Ngân sách dung lượng cực nhẹ**:
   - Tổng HTML + CSS nội tuyến + `tracking-core.js` **< 50KB** (chưa nén).
   - **Không dùng** React/Vue/Next.js/Bootstrap/Tailwind CDN hay Google Fonts ngoài cho trang đệm tĩnh — dùng system font stack (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`) giúp chữ hiển thị ở `0ms` (không bị FOIT/FOUT).
   - Ảnh sản phẩm ưu tiên định dạng **WebP**, chiều rộng tối đa `800px` (< 80KB/ảnh), luôn khai báo `width` và `height` rõ ràng để chống giật layout (`CLS = 0`).
2. **Xử lý chuẩn trong WebView (FB/IG IAB)**:
   - Dùng `min-height: 100dvh` thay vì `100vh` để tránh bị thanh công cụ của Facebook che khuất nút CTA.
   - Thanh Sticky CTA dùng `padding-bottom: calc(12px + env(safe-area-inset-bottom))` để không đè lên thanh điều hướng iPhone/Android.
   - **Điều hướng sang Shopee**: Dùng `window.location.assign(finalUrl)` (tránh dùng `window.open(..., '_blank')` vì dễ bị IAB chặn popup hoặc không kích hoạt Universal Link mở App Shopee mượt).
   - Khi khách bấm CTA, đổi nhẹ trạng thái nút sang *"Đang mở Shopee..."* trong `180ms` và khóa double-click (`pointer-events: none` tạm thời) để tránh bắn đúp sự kiện `InitiateCheckout`.

---

## 4. Checklist Chính sách Meta Landing Page (Bắt buộc duyệt trước khi chạy Ads)

Trang đích bị đánh giá kém sẽ kéo điểm chất lượng trang thấp, đội CPM lên gấp 2–3 lần hoặc gây hạn chế tài khoản. Kiểm tra đủ 7 tiêu chí sau:

| # | Tiêu chí Meta Policy | Chuẩn BẮT BUỘC (PASS) | Lỗi CẤM (FAIL) |
|---|---|---|---|
| 1 | **Không Cloaking / Auto-redirect** | Khách tự bấm nút CTA mới chuyển sang Shopee | `<meta http-equiv="refresh">`, tự chuyển trang 0–3s khi chưa bấm |
| 2 | **Không giả mạo thương hiệu** | Giao diện riêng sạch sẽ, dùng chữ mô tả (*"Mua trên Shopee"*) | Sao chép y hệt giao diện Shopee, dùng logo Shopee làm logo web, ghi *"Trang chính thức Shopee"* |
| 3 | **Minh bạch Affiliate & Pháp lý** | Có dòng công bố Affiliate rõ ràng + trang `privacy.html` ở footer | Không có footer, không có chính sách bảo mật, link chết |
| 4 | **Trung thực ưu đãi & khan hiếm** | Ghi đúng giá tham khảo & hướng dẫn xem voucher thực tế tại Shopee | Đồng hồ đếm ngược giả tự reset khi F5, popup giả *"Chị Lan vừa đặt 1 giây trước"* |
| 5 | **Nội dung & Y tế / Ngoại hình** | Mô tả tính năng, tiện ích, trải nghiệm thực tế hợp lệ | Cam kết chữa bệnh (*"trị dứt điểm"*, *"100% khỏi"*), *"giảm cân thần tốc"*, ảnh Before–After nhạy cảm |
| 6 | **Khớp kỳ vọng quảng cáo (Message Match)** | Tiêu đề & ảnh đầu trang khớp đúng sản phẩm trong Video/Ad | Quảng cáo sản phẩm A nhưng trang đệm dẫn sang danh sách rác hoặc sản phẩm B |
| 7 | **Trải nghiệm không gây phiền** | 1 chạm sạch sẽ, không popup che màn hình | Popup chặn nội dung, đòi quyền thông báo trình duyệt, nút giả gây bấm nhầm |
