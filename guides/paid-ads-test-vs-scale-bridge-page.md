# Hướng Dẫn Chọn Luồng Paid Ads: Test Nhanh vs Scale Với Bridge Page

Hiểu đơn giản, tách thành 2 giai đoạn giúp bạn **không mất công làm hạ tầng nặng cho những sản phẩm chưa chắc bán được**, nhưng **có đủ công cụ đo lường và tối ưu thuật toán ngay khi tìm ra sản phẩm thắng**.

---

## 1. Giai đoạn Test sản phẩm mới (Đi tắt để kiểm chứng nhanh)

Mục tiêu duy nhất của giai đoạn này là bỏ ngân sách nhỏ (khoảng 200k–500k/sản phẩm trong 48–72 giờ) để xem **sản phẩm và video có thực sự ra đơn trên Shopee hay không**. Bạn có 2 cách đi tắt mà chưa cần dựng web:

- **Cách 1 — Đi qua Botcake Inbox (`meta-fanpage-warmup-ops`):**
  - **Cách chạy:** Chạy quảng cáo Video mục tiêu *Tương tác (Engagement)*, kêu gọi khách bình luận (VD: *"Bình luận 'LINK' để nhận mã giảm giá"*).
  - **Khách thấy gì:** Khách bình luận → **Botcake.io** (miễn phí) tự động trả lời bình luận và nhắn ngay vào Messenger một thẻ nút bấm mở link Shopee đã gắn sẵn `sub_id`.
  - **Lợi thế & giới hạn:** Không cần tên miền, bài quảng cáo nhiều bình luận nên trông uy tín hơn. Tuy nhiên khách phải đi qua thêm bước mở Messenger, và khó tách chi tiết đơn theo từng biến thể video nếu dùng chung 1 kịch bản Botcake.

- **Cách 2 — Chạy thẳng Direct Link `an_redir`:**
  - **Cách chạy:** Chạy mục tiêu *Lưu lượng truy cập (Traffic / Link Clicks)*, dán thẳng link Shopee Affiliate dạng dài **`an_redir`** (có kèm tham số `sub_id=...`, tránh dùng link rút gọn tĩnh `s.shopee.vn` vì dễ mất SubID) vào nút *Mua ngay*.
  - **Khách thấy gì:** Bấm nút trên quảng cáo là mở thẳng app Shopee tới đúng sản phẩm, không có bước trung gian.
  - **Lợi thế & giới hạn:** Dựng trong 5 phút, không bị rơi rụng lượt bấm. Nhưng vì **không thể gắn Meta Pixel lên trang Shopee**, Facebook chỉ tối ưu được *người hay bấm dạo* chứ không phân biệt được *người có ý định mua*, nên rất khó tăng tiền lớn.

Khi đối soát bằng `shopee-aff-pnl-tracker` thấy sản phẩm ra đơn đều, lãi ròng dương (hoặc tiệm cận hòa vốn nhưng CPC rẻ, tiềm năng tối ưu tốt) → bạn chuyển sang Giai đoạn 2.

---

## 2. Giai đoạn thấy có lãi & muốn Scale (Bật `bridge-page-builder` lên Cloudflare Pages)

Khi muốn tăng ngân sách từ vài trăm nghìn lên vài triệu/ngày, bạn cần **dạy thuật toán Facebook tìm đúng người có hành vi mua hàng** và **đo chính xác từng video Hook (`sub_id3`)**. Lúc này bạn bật `bridge-page-builder`:

1. **Dựng trang đệm 1 chạm siêu nhẹ (<50KB):** Chỉ gồm 1 màn hình tóm tắt ngắn gọn sản phẩm + nút *"Mở Shopee nhận ưu đãi"* ghim sẵn ở đáy màn hình.
2. **Đưa lên Cloudflare Pages (miễn phí):** Không tốn phí hosting, không giới hạn băng thông, tải dưới 1,2 giây trên mạng 4G để hạn chế rơi rụng khách.
3. **Tối ưu chuyển đổi bằng Pixel + CAPI song song:** Khi khách từ Facebook vào trang đệm và bấm nút sang Shopee, trang sẽ bắn sự kiện **`InitiateCheckout`** về Meta qua cả trình duyệt (Pixel) lẫn máy chủ Cloudflare (CAPI — chống bị iOS/trình duyệt chặn). Nhờ đó bạn chuyển được mục tiêu chiến dịch sang **Doanh số / Chuyển đổi (Sales)** để Meta tìm đúng tệp khách chất lượng.
4. **Đo `SubID` tự động, không rò rỉ:** Trang đệm tự động đọc các mã UTM trên quảng cáo Facebook (`utm_campaign`, `utm_medium`, `utm_content`...) rồi gắn thẳng vào `sub_id1..5` của link `an_redir` trước khi chuyển khách sang Shopee. Bạn sẽ biết chính xác video nào đang gánh lãi để bơm tiền và video nào lỗ để tắt.
5. **Tích lũy tệp dữ liệu:** Gom được tệp **Retargeting** (bám đuổi người đã vào xem) và **Lookalike** (tìm khách mới giống tệp đã bấm mua).

---

## Tóm gọn sự khác nhau

| Tiêu chí | Giai đoạn Test (Botcake / Direct `an_redir`) | Giai đoạn Scale (`bridge-page-builder` + Cloudflare) |
|---|---|---|
| **Tốc độ triển khai** | 5–15 phút, không cần tên miền | 15–30 phút (cần tên miền + Cloudflare miễn phí) |
| **Mục tiêu Meta Ads** | Traffic (Lượt bấm) hoặc Tương tác | **Sales / Conversions** (tối ưu `InitiateCheckout` qua Pixel + CAPI) |
| **Khả năng mở rộng (Scale)** | Dễ bão hòa, dễ hút tệp bấm dạo khi tăng tiền | Ổn định hơn, đo từng Video Hook (`sub_id3`) chuẩn, có tệp Retargeting |
