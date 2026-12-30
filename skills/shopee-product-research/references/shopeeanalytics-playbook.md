# Playbook Khai Thác Dữ Liệu ShopeeAnalytics.com

Hướng dẫn khai thác hiệu quả [ShopeeAnalytics.com](https://www.shopeeanalytics.com/) để săn, lọc và kiểm chứng sản phẩm thắng cho Shopee Affiliate (cả **Paid Ads** và **Organic**), đồng thời tránh các bẫy dữ liệu phổ biến.

---

## 1. Bản đồ công cụ hữu ích trên ShopeeAnalytics.com

| Công cụ / Đường dẫn | Dữ liệu lấy được | Dùng cho bước nào trong nghiên cứu? |
|---|---|---|
| **Sản phẩm xu hướng (Product Trends)**<br>`https://www.shopeeanalytics.com/vn/search/trends` | Top 100 sản phẩm tăng đơn nhanh nhất (cập nhật mỗi ~30 phút): `Bán tăng 24h`, `Thứ hạng 24h`, `Giá & % giảm`, `Vị thế giá 90 ngày`, `Bán 30 ngày / Tổng đã bán`, `Hoa hồng affiliate (%)`, tag `Mall`, `Đánh giá ★`, `Có video`, xuất **CSV** | **Luồng A (Săn sản phẩm mới)** & **Luồng C (Xếp hạng CSV)** |
| **Phân tích sản phẩm**<br>*(Dán link 1 sản phẩm Shopee)* | Lịch sử giá & **vị thế giá 90 ngày**, lượt bán theo thời gian, hoa hồng affiliate tham khảo, **so sánh sản phẩm cùng loại ở các shop khác** | **Luồng B (Thẩm định sâu 1 sản phẩm)** — kiểm tra xem giá shop này có bị "hớ" không |
| **Phân tích thị trường**<br>*(Theo từ khóa hoặc ngành hàng)* | Tổng số shop, tỷ lệ sản phẩm có đơn, doanh số 30 ngày, khoảng giá bán chạy, **điểm Đại dương xanh** của ngách | Kiểm tra ngách còn dư địa hay đã quá chật chội / cạnh tranh phá giá |
| **Phân tích từ khóa**<br>`https://www.shopeeanalytics.com/vn/search/keyword` | Lượng tìm kiếm 12 tháng (mobile + desktop), từ khóa liên quan, giá thầu CPC tham khảo, **độ khó từ khóa** (< 40 là dễ) | Kiểm tra nhu cầu thực tế có bền không (evergreen vs mùa vụ ngắn hạn), lấy từ khóa làm Hook video |
| **Phân tích Shop** | Doanh thu & đơn hàng 30 ngày, lượt theo dõi, tỷ lệ phản hồi, danh sách top sản phẩm chủ lực của shop | Đánh giá độ uy tín shop; phát hiện các sản phẩm thắng khác trong **cùng một Shop Mall** để gom quay 1 loạt |
| **Top KOC Shopee & TikTok Shop** | KOC ra nhiều đơn nhất theo ngành, sản phẩm affiliate đang kéo GMV tốt theo 1/7/30 ngày | Học góc quay video/hook đang chuyển đổi tốt ở chế độ **Organic** & **Paid Ads** |
| **Tìm mã giảm giá Hot** | Dán link sản phẩm để xem các mã giảm giá Shopee/Shop đang áp dụng được | Làm "mồi" CTA tăng tỷ lệ chuyển đổi (CVR) trên Shopee |

---

## 2. Quy trình lọc nhanh trên Product Trends (`/vn/search/trends`)

Sau khi đã chốt **Ngành hàng** và **Chế độ** với người dùng, áp dụng bộ lọc sau:

### Thiết lập bộ lọc cho Chế độ Paid Ads (FB Ads)
1. **Ngành hàng**: Chọn đúng ngành người dùng yêu cầu.
2. **Khung thời gian**: Ưu tiên xem **7 ngày** hoặc **30 ngày** (ổn định hơn `Hôm nay` — tránh nhảy vào trend ảo 1 ngày rồi tắt). Xem `Hôm nay` để bắt trend sớm nhưng bắt buộc đối chiếu `Bán 30 ngày`.
3. **Khoảng giá**: Chọn **`100k – 200k`**, **`200k – 500k`**, hoặc **`Trên 500k`** *(bỏ qua `Dưới 100k` vì khó đủ biên hòa vốn FB Ads, trừ khi bán theo combo)*.
4. **Bộ lọc nhanh**:
   - Bật **`Chỉ Shop Mall`** cho vòng lọc đầu tiên (CVR cao nhất, ít rủi ro hàng nhái/bản quyền Meta). Nếu ngành ít Mall, tắt lọc này ở vòng 2 nhưng vẫn chỉ chọn **Shop Yêu Thích+** có `★ ≥ 4.8`.
   - Sắp xếp theo **`Hoa hồng affiliate`** giảm dần, sau đó kiểm tra chéo theo **`Bán tăng`** và **`Đã bán 30 ngày`**.
5. **Xuất CSV** (nút `CSV` trên bảng) nếu muốn lọc hàng loạt 50–100 sản phẩm bằng `scripts/score_products.py`.

### Thiết lập bộ lọc cho Chế độ Organic (Reels / Shopee Video)
1. **Ngành hàng**: Chọn đúng ngành người dùng yêu cầu.
2. **Khung thời gian**: Xem **`Hôm nay`** và **`7 ngày`** để bắt kịp làn sóng đang lên sớm nhất.
3. **Kênh**: Thử lọc riêng kênh **`Video`** hoặc **`Mạng xã hội`** để thấy sản phẩm vốn đang chuyển đổi tốt nhờ video ngắn.
4. **Khoảng giá**: Mở rộng xuống **`Dưới 100k`** và **`100k – 200k`** (ngưỡng mua bốc đồng mạnh, khách ít đắn đo).
5. **Bộ lọc nhanh**: Bật **`Có video`** để tham khảo cách shop/KOC đang demo; sắp xếp theo **`Bán tăng`** kết hợp lọc `★ ≥ 4.7` và `Hoa hồng ≥ 8%`.

---

## 3. Đọc vị dữ liệu & Nhận diện bẫy (Data Hygiene)

ShopeeAnalytics rất mạnh để sàng lọc nhanh, nhưng cần đọc có kiểm chứng:

| Tín hiệu trên ShopeeAnalytics | Cách hiểu đúng | Hành động / Cảnh báo |
|---|---|---|
| **Hàng quà tặng / Giá 1k–9k / Deal sốc ảo** | Thường xuất hiện đột biến ở top `Bán tăng` (ShopeeAnalytics có tính năng ẩn hàng quà tặng, nhưng đôi khi vẫn lọt) | Loại thẳng — không có hoa hồng thực chất và không đại diện cho nhu cầu thật |
| **Nghi ngờ Buff đơn ảo** | `Bán tăng 24h` rất lớn (VD: `+700`) nhưng `Bán 30 ngày` nhỏ hơn hoặc gần bằng `Tổng đã bán` thấp, trong khi `★ ≤ 4.5` hoặc rất ít review có ảnh/video | Cắm cờ cảnh báo **Nghi buff đơn**, bắt buộc mở link Shopee kiểm tra bình luận thật của người mua |
| **Vị thế giá 90 ngày cao** | Giá hiện tại đang ở vùng đỉnh 90 ngày hoặc đắt hơn các shop khác bán cùng mã | **Cảnh báo tụt CVR** — khách bấm từ Ads sang Shopee sẽ so giá và mua của shop khác rẻ hơn (mất hoa hồng hoặc giảm chuyển đổi) |
| **% Hoa hồng hiển thị trên ShopeeAnalytics** | Là con số thu thập tham khảo, **có thể chưa phản ánh đúng Hoa hồng XTRA tức thời hoặc trần hoa hồng tối đa/đơn** của Shopee Affiliate | Luôn đánh dấu *"Cần xác minh trong Shopee Affiliate Portal trước khi lên cam"* |
| **Giá bán hiển thị là giá biến thể thấp nhất** | Nhiều sản phẩm Shopee để biến thể phụ (VD: gói dùng thử, phụ kiện lẻ) giá thấp để kéo click | Kiểm tra giá của **biến thể bán chạy nhất (hero SKU)** khi tính AOV và Biên hòa vốn |

---

## 4. Định dạng CSV tương thích với `scripts/score_products.py`

Script hỗ trợ tự động nhận diện cả cột **tiếng Việt** (xuất hoặc copy trực tiếp từ ShopeeAnalytics / Shopee Affiliate Portal) lẫn **tiếng Anh**. Các cột chính script đọc được:

- **Tên sản phẩm**: `Sản phẩm` / `Tên sản phẩm` / `name` / `product_name`
- **Ngành hàng**: `Ngành` / `Ngành hàng` / `category`
- **Shop & Loại shop**: `Shop` / `Tên shop` / `shop_name` và `Loại shop` / `shop_type` *(tự nhận diện nếu tên shop có chữ `Mall` hoặc `Yêu Thích+`)*
- **Đánh giá sao**: `Đánh giá` / `Sao` / `rating` *(xử lý được dạng `★ 4.9`, `4,9`)*
- **Giá bán**: `Giá` / `Giá bán` / `price` *(xử lý được dạng `179.000đ`, `250k`)*
- **Vị thế giá 90 ngày**: `Vị thế giá 90 ngày` / `price_position_90d` *(VD: `Thấp`, `Trung bình`, `Cao`, hoặc số % giảm)*
- **Lượt bán 24h / 30 ngày / Tổng**: `Bán tăng` / `sold_24h`, `Bán 30 ngày` / `sold_30d`, `Tổng đã bán` / `sold_total` *(xử lý được dạng `+767`, `10.000`, `1 tr`, `10k`)*
- **Hoa hồng (%) & Trần hoa hồng**: `Hoa hồng` / `commission_pct` *(xử lý được `12,5%`)* và `Trần hoa hồng` / `max_commission_vnd` *(nếu có)*
- **Có video / Điểm Visual / Rủi ro Policy**: `Có video` / `has_video`, `visual_score` (1–5), `policy_risk` (`low` / `medium` / `high`)
