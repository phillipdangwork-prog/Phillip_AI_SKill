# Chuẩn Khớp Nối UTM ↔ Shopee SubID & Công Thức Tính P&L Thực Tế

Tài liệu tham chiếu cho `shopee-aff-pnl-tracker` để đảm bảo dữ liệu từ **Meta Ads Manager**, **Bridge Page (`bridge-page-builder`)** và **Shopee Affiliate Portal** khớp nhau 100% không lệch một đồng.

---

## 1. Bản Đồ Khớp Nối Chuẩn `Meta UTM ↔ Shopee SubID`

Toàn bộ hệ sinh thái `Phillip_AI_SKill` sử dụng chung một chuẩn ánh xạ duy nhất:

| Trường trên Shopee CSV | Nguồn UTM từ Meta Ads | Ý nghĩa quản trị | Ví dụ giá trị chuẩn hóa (ASCII, không dấu, gạch dưới `_`) |
|---|---|---|---|
| **`Sub_id1`** | `utm_campaign` (`{{campaign.name}}`) | Tên Chiến dịch Meta Ads | `meta_sales_caylaunha_broad_vn_202612` |
| **`Sub_id2`** | `utm_term` (`{{adset.name}}`) | Tên Nhóm quảng cáo (Ad Set) | `as01_nu_25_44_nhacua` |
| **`Sub_id3`** | `utm_content` (`{{ad.name}}`) | Mã Video / Biến thể Hook | `vid01_h2_wowdemo` |
| **`Sub_id4`** | `utm_source` | Nguồn nền tảng traffic | `facebook` hoặc `ig_reels` |
| **`Sub_id5`** | Tự sinh trên Bridge Page | Mã Sản phẩm + Vị trí nút CTA | `sp01_kitimop_sticky` |

> **Quy tắc chuẩn hóa khi khớp khóa (Key Normalization)**:
> Vì `bridge-page-builder` tự động bỏ dấu tiếng Việt, chuyển chữ thường, đổi khoảng trắng/ký tự đặc biệt thành `_` và cắt tối đa **50 ký tự** để Shopee không làm rơi `SubID`, nên khi đối soát tên Chiến dịch/Quảng cáo từ CSV Meta Ads với `Sub_id1..3` của Shopee, luôn chuẩn hóa cả hai đầu theo cùng quy tắc (`slugify_subid(..., max_len=50)`).

---

## 2. Hướng Dẫn Xuất Đúng 2 File CSV Để Đối Soát

### A. Xuất CSV từ Meta Ads Manager
1. Chọn đúng khoảng ngày cần đối soát (VD: *7 ngày qua* hoặc *Tuần trước* — nên cách thời điểm hiện tại ít nhất 24h để đơn Shopee kịp đổ về).
2. Chọn cấp xem: **Chiến dịch (Campaigns)** nếu đối soát theo `sub_id1`, hoặc **Quảng cáo (Ads)** nếu muốn đối soát chi tiết tới từng Video/Hook (`sub_id3`).
3. Đảm bảo bảng có các cột cơ bản:
   - `Tên chiến dịch` (`Campaign name`), `Tên nhóm quảng cáo` (`Ad set name`), `Tên quảng cáo` (`Ad name`)
   - `Số tiền đã chi tiêu (VND)` (`Amount spent (VND)`)
   - `Lượt hiển thị` (`Impressions`), `Số lần nhấp vào liên kết` (`Link clicks` / `Outbound clicks`), `CTR`, `CPC`.
4. Bấm **Báo cáo → Xuất dữ liệu bảng → Xuất dưới dạng `.csv`**.

### B. Xuất CSV từ Shopee Affiliate Portal (`affiliate.shopee.vn`)
1. Vào **Báo cáo → Báo cáo chuyển đổi (Conversion Report)**.
2. Lọc đúng **Thời gian đặt hàng (Order Time)** trùng khớp 100% với khoảng ngày xuất trên Meta Ads Manager.
3. Bấm **Xuất dữ liệu (Export CSV)**. Các cột quan trọng script tự nhận diện (hỗ trợ cả bản tiếng Việt & tiếng Anh):
   - Mã đơn / Mã chuyển đổi (`ID đơn hàng` / `Order ID` / `Conversion ID`)
   - Trạng thái đơn hàng (`Trạng thái đơn hàng` / `Order Status`: *Hoàn thành / Đang chờ xử lý / Đã hủy / Không hợp lệ*)
   - Loại đơn (`Loại đơn hàng` / `Attribution Type`: *Đơn trực tiếp / Đơn gián tiếp* hoặc *Same Shop / Cross Shop*)
   - Giá trị đơn hàng (`Giá trị đơn hàng` / `Order Value` / `GMV`)
   - Tổng hoa hồng ước tính (`Tổng hoa hồng đơn hàng` / `Total Commission` / `Estimated Commission` — bao gồm Hoa hồng Shopee + Hoa hồng XTRA/Thương hiệu)
   - Các cột `Sub_id1`, `Sub_id2`, `Sub_id3`, `Sub_id4`, `Sub_id5`.

---

## 3. Công Thức Tính Lãi/Lỗ Ròng Thực Tế (True Pocket P&L Formulas)

Giả sử trong kỳ đối soát có:
- $C_{\text{done}}$: Tổng hoa hồng các đơn trạng thái **Hoàn thành (Completed)**.
- $C_{\text{pending}}$: Tổng hoa hồng các đơn trạng thái **Đang chờ xử lý (Pending / Unpaid)**.
- $C_{\text{cancel}}$: Tổng hoa hồng các đơn **Đã hủy / Trả hàng / Không hợp lệ** *(chỉ dùng để đo tỷ lệ hủy, giá trị ghi nhận = 0đ)*.
- $r_{\text{cancel}}$: Tỷ lệ dự phòng hủy/hoàn áp dụng lên giỏ đơn *Pending* (mặc định `15%` = `0.15`; nếu kỳ báo cáo đã đủ lớn và quan sát thấy tỷ lệ hủy thực tế cao hơn, lấy mức thận trọng hơn).
- $t_{\text{pit}}$: Thuế TNCN Shopee khấu trừ tại nguồn khi thanh toán (mặc định `10%` = `0.10` cho cá nhân có kỳ thanh toán ≥ 2.000.000đ).
- $S_{\text{raw}}$: Số tiền chi tiêu hiển thị trên Meta Ads Manager.
- $f_{\text{ads}}$: Tổng tỷ lệ thuế VAT Meta + phí thuê tài khoản / phí chuyển đổi thẻ (mặc định `5%` = `0.05` cho TK quảng cáo tại VN; nếu thuê TK agency thêm 3% thì tổng là `8%`).

### Các bước tính chuẩn:

1. **Hoa hồng gộp trước hủy (`Gross Commission`)**:
   $$\text{Gross Commission} = C_{\text{done}} + C_{\text{pending}} + C_{\text{cancel}}$$

2. **Hoa hồng kỳ vọng hợp lệ sau dự phòng hoàn (`Expected Valid Commission`)**:
   $$C_{\text{valid}} = C_{\text{done}} + C_{\text{pending}} \times (1 - r_{\text{cancel}})$$

3. **Hoa hồng thực nhận bỏ túi sau thuế TNCN (`Net Payout`)**:
   $$\text{Net Payout} = C_{\text{valid}} \times (1 - t_{\text{pit}})$$

4. **Tổng chi phí quảng cáo thực trả (`Total Ad Cost`)**:
   $$\text{Total Ad Cost} = S_{\text{raw}} \times (1 + f_{\text{ads}})$$

5. **Lãi / Lỗ ròng bỏ túi (`True Net Profit`)**:
   $$\text{True Net Profit} = \text{Net Payout} - \text{Total Ad Cost}$$

6. **Chỉ số hiệu quả thực tế**:
   - **True Net ROAS** = $\dfrac{\text{Net Payout}}{\text{Total Ad Cost}}$ *(≥ 1.0x là hòa vốn tiền thật; ≥ 1.3x–1.5x là có lãi tốt để mở rộng)*.
   - **Net ROI (%)** = $\dfrac{\text{True Net Profit}}{\text{Total Ad Cost}} \times 100\%$.
   - **Net EPC (Thu nhập ròng trên 1 lượt click)** = $\dfrac{\text{Net Payout}}{\text{Link Clicks}}$ → So sánh trực tiếp với **CPC thực trả** ($\text{Total Ad Cost} / \text{Link Clicks}$). Nếu $\text{Net EPC} > \text{True CPC}$ thì mỗi cú click đang sinh lời!

---

## 4. Lưu Ý Đặc Thù Của Shopee Affiliate Khi Đọc Số

1. **Trần hoa hồng mỗi đơn (Commission Cap)**:
   - Hoa hồng Shopee cơ bản và Hoa hồng XTRA đều có trần tối đa trên mỗi đơn/sản phẩm (VD: trần hoa hồng cơ bản 10.000đ–30.000đ/đơn; riêng **Hoa hồng XTRA của nhãn hàng** thường có trần cao hơn nhiều hoặc không giới hạn thấp như hoa hồng sàn). Trong file CSV Báo cáo chuyển đổi, Shopee đã áp trần sẵn vào cột hoa hồng đơn hàng — vì vậy số trong CSV Shopee luôn chuẩn xác hơn số tự nhẩm `% × Giá bán`.
2. **Đơn Trực Tiếp (Direct) vs Đơn Gián Tiếp (Indirect / Cross-shop)**:
   - Khách bấm vào link Cây lau nhà của bạn nhưng tiện tay thanh toán luôn giỏ hàng gồm Nước giặt + Khăn giấy có hoa hồng XTRA → bạn vẫn được tính hoa hồng gián tiếp theo quy chế Last-Click 7 ngày (hoặc theo phiên App của Shopee).
   - Khi chạy Ads sản phẩm phễu nhu cầu cao, **Đơn gián tiếp thường đóng góp thêm 20%–45% tổng hoa hồng**, giúp chiến dịch tưởng hòa vốn ở sản phẩm chính lại thành **Lãi đậm** trên tổng giỏ!
