# Quy Tắc Ra Quyết Định SCALE / HOLD / KILL & Bắt Bệnh Rò Rỉ SubID

Tài liệu tham chiếu giúp chuyển bảng đối soát P&L thành hành động điều chỉnh ngân sách dứt khoát, an toàn trên Meta Ads Manager.

---

## 1. Ma Trận Quyết Định Ngân Sách Theo `True Net ROAS`

Chỉ áp dụng lệnh **KILL (Cắt lỗ)** khi chiến dịch/quảng cáo đã qua ngưỡng dữ liệu tối thiểu (**Chi tiêu ≥ 1.5×–2× hoa hồng ròng mục tiêu/đơn** hoặc **≥ 80–120 Link Clicks** và dữ liệu đã qua **≥ 24–36h** để đơn Shopee đổ về):

| Nhãn quyết định | Điều kiện `True Net ROAS` | Ý nghĩa kinh doanh thực tế | Hành động cụ thể trên Ads Manager (`fb-ads-shopee-aff`) |
|---|---|---|---|
| **🟢 `SCALE` (Tăng ngân sách)** | **≥ 1.35x** *(tương đương Lãi ròng ≥ +35% trên vốn Ads)* và lượng đơn ổn định ≥ 3 ngày | Mỗi 1 triệu tiền Ads (đã gồm VAT) thu về ≥ 1,35 triệu tiền mặt sau thuế & hoàn đơn | Tăng ngân sách **+20% đến +30% mỗi 24–48h** (tránh tăng sốc x2–x3 làm vỡ máy học), hoặc nhân bản video thắng sang Campaign CBO Scale + sản xuất thêm 3 biến thể Hook mới cùng góc thắng. |
| **🟡 `HOLD / TỐI ƯU` (Giữ theo dõi)** | **0.95x – 1.34x** *(hoặc mới chạy < 36h chưa đủ đơn trễ)* | Đang hòa vốn hoặc lãi mỏng; chỉ cần cải thiện nhẹ CPC hoặc tỷ lệ chốt trang đệm là bật sang lãi tốt | Giữ nguyên ngân sách thêm 24–48h chờ đơn trễ Shopee đổ đủ; tắt bớt các video phụ ăn tiền không ra đơn trong cùng nhóm; kiểm tra tốc độ tải Bridge Page & voucher Shop còn hiệu lực không. |
| **🔴 `KILL` (Tắt cắt lỗ ngay)** | **< 0.95x** *(đã đủ mẫu click & đã qua độ trễ 36h)*, đặc biệt **< 0.70x** cắt ngay không chần chừ | Mỗi đồng chạy thêm là đang đốt tiền túi; Net EPC thấp hơn hẳn CPC thực trả | **Tắt ngay (`PAUSED`)** chiến dịch/video thua lỗ. Phân tích nguyên nhân: nếu CTR < 0.8% → lỗi Creative/Hook; nếu CTR ≥ 1.5% nhưng không có đơn Shopee → lỗi giá bán/đánh giá Shop hoặc sản phẩm hết hot. |
| **⚪ `CHƯA ĐỦ MẪU` (Low Sample)** | Chi tiêu còn quá nhỏ (< 50 click) hoặc dữ liệu vừa chạy trong ngày hôm nay (`Today`) | Chưa đủ căn cứ thống kê và đơn Shopee chưa kịp cập nhật | Chưa tắt vội trừ khi CPC đắt gấp >2.5× mức CPC hòa vốn dự kiến trong `Product Brief`. |

---

## 2. Quy Trình Bắt Bệnh Khi Thấy Dòng `Không Có SubID (Empty SubID)` Cao

Nếu báo cáo Shopee có nhiều đơn hàng/hoa hồng nhưng cột `Sub_id1..5` bị trống (`> 15%` tổng hoa hồng trong khi bạn không đăng bài Organic):

1. **Nguyên nhân 1 — Dùng link rút gọn tĩnh `s.shopee.vn/xxxx` trên Bridge Page**:
   - Link rút gọn tạo sẵn trong app Shopee **không nhận** chuỗi `?sub_id=...` nối thêm phía sau.
   - *Cách khắc phục*: Chuyển sang cấu trúc chuẩn **`https://s.shopee.vn/an_redir?origin_link=<encoded_url>&affiliate_id=<id>&sub_id=<s1>-<s2>-<s3>-<s4>-<s5>`** trong `bridge-page-builder`, hoặc tạo từng link riêng có gắn sẵn SubID trong Shopee Affiliate Portal Web.
2. **Nguyên nhân 2 — Template URL trên Meta Ads thiếu tham số động**:
   - Quên điền khối `URL Parameters` (`utm_source=facebook&utm_campaign={{campaign.name}}...`) ở cấp Quảng cáo trên Ads Manager → Khách vào Bridge Page với URL trơn nên `sub_id1..3` về mặc định/rỗng.
   - *Cách khắc phục*: Vào Ads Manager kiểm tra mục **Tracking → URL Parameters** của tất cả quảng cáo đang Active.
3. **Nguyên nhân 3 — Khách bấm từ Facebook In-App Browser, lưu giỏ hàng rồi vài tiếng sau tự mở App Shopee thanh toán**:
   - Ở một số phiên iOS/Android, cookie/deep-link vẫn ghi nhận `affiliate_id` của bạn (bạn vẫn nhận đủ tiền hoa hồng!) nhưng tham số phụ `sub_id` của phiên web trước bị rơi khoảng `5%–10%`.
   - *Cách xử lý kế toán*: Trong báo cáo P&L tổng thể toàn tài khoản, `scripts/reconcile_pnl.py` vừa hiển thị **P&L từng chiến dịch khớp trực tiếp**, vừa cộng cả phần **Hoa hồng chưa gán SubID (`Unattributed`)** vào **Tổng P&L Toàn Tài Khoản** (có thể phân bổ tỷ lệ theo lượt Click nếu người dùng chỉ chạy thuần Paid Ads) để bạn/Sếp biết đúng tổng tiền thực sự về ví!

---

## 3. Phân Biệt Lỗi Ở Đâu Nhờ Kết Hợp `Net EPC` vs `True CPC`

Khi một chiến dịch bị Lỗ (`True Net ROAS < 1.0x`), nhìn đúng 2 con số này để biết sửa ở khâu nào:

- **Trường hợp 1 — `True CPC` quá đắt (VD: > 1.800đ–2.500đ/click), trong khi tỷ lệ ra đơn trên mỗi 100 click vẫn tốt (CVR ≥ 3.5%)**:
  - Sản phẩm & Shop bán rất tốt, chỉ là quảng cáo đang mua traffic đắt!
  - **Giải pháp**: Giữ nguyên sản phẩm & Bridge Page → Làm mới **Hook 3 giây đầu** để kéo CTR tăng gấp đôi, CPC sẽ tự giảm một nửa và chiến dịch lập tức chuyển sang Lãi lớn.
- **Trường hợp 2 — `True CPC` rất rẻ (VD: 500đ–800đ/click), click nhiều nhưng `Net EPC` cực thấp (< 400đ/click, hầu như không ra đơn)**:
  - Video đang thu hút tệp "xem cho vui / bấm tò mò" hoặc trang Shopee bên kia bị đứt gãy chốt đơn (Shop tăng giá, hết mã freeship, hết size/màu chủ lực, hoặc chạy mục tiêu `LINK_CLICKS` dính nhiều click bấm nhầm).
  - **Giải pháp**: Kiểm tra ngay gian hàng Shopee + chuyển sang tối ưu sự kiện **`InitiateCheckout`** qua Bridge Page (`Pixel + CAPI`) để lọc khách có ý định mua thật.
