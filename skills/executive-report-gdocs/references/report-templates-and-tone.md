# Mẫu Báo Cáo & Quy Tắc Viết Cho Người Không Chuyên

Tài liệu này cung cấp 3 mẫu báo cáo chuẩn (P&L định kỳ, Test sản phẩm, Kiểm tra quảng cáo) và bộ quy tắc chuyển ngữ kỹ thuật sang ngôn ngữ kinh doanh dễ hiểu trong 2 phút.

---

## 1. Quy tắc viết cho Sếp / Người không chuyên (Plain-Language Rules)

### 1.1. Công thức "Bỏ X thu về Y"
Mỗi khi nhắc tới ROAS, ROI hoặc EPC, luôn dịch ngay sang ví dụ tiền mặt quen thuộc (mốc **100.000đ** hoặc **1.000.000đ**):

| Chỉ số kỹ thuật | Cách viết khó hiểu (Tránh) | Cách viết cho Sếp (Nên dùng) |
|---|---|---|
| `True Net ROAS = 1.48x` | ROAS ròng đạt 1.48x vượt ngưỡng scale 1.35x | **Bỏ 100.000đ tiền quảng cáo thu về 148.000đ hoa hồng bỏ túi** (lãi ròng 48.000đ), đủ khỏe để tăng ngân sách. |
| `True Net ROAS = 1.05x` | ROAS tiệm cận breakeven, margin mỏng | **Bỏ 100.000đ thu về 105.000đ**, gần như hòa vốn. Chưa nên tăng tiền, cần sửa video mở đầu hoặc đổi sản phẩm phễu. |
| `True Net ROAS = 0.68x` | ROAS dưới ngưỡng kill, âm contribution | **Bỏ 100.000đ chỉ thu về 68.000đ** (lỗ 32.000đ mỗi 100k chạy), cần tắt ngay để chặn đốt tiền. |
| `True CPC = 920đ` vs `Net EPC = 1.350đ` | EPC > CPC positive spread | Mỗi lượt khách bấm tốn **920đ** tiền quảng cáo nhưng mang về **1.350đ** hoa hồng thực nhận (dư 430đ/lượt bấm). |
| `Empty SubID = 22%` | Attribution leak > 15% | Có **22% tiền hoa hồng không gắn mã theo dõi**, nên chưa biết chính xác từ video nào; cần kiểm tra lại link chuyển hướng ngay. |

### 1.2. Nguyên tắc 3-5 dòng đầu tiên (Inverted Pyramid)
Không mở đầu bằng bối cảnh dài dòng hay phương pháp tính toán. Mở đầu trực tiếp bằng 3 câu trả lời:
1. **Kết quả**: Kỳ này đang **LÃI** hay **LỖ**? (Kèm đèn 🟢 / 🟡 / 🔴).
2. **Con số thật**: Lãi/lỗ ròng thực tế bao nhiêu tiền trên tổng chi phí Ads thực trả? (Mức thu về trên mỗi 100k chi ra).
3. **Hành động chính**: Quyết định quan trọng nhất cần làm ngay trong 24h tới là gì?

### 1.3. Quy chuẩn Đèn tín hiệu (Traffic Light)

| Đèn tín hiệu | Nhãn hiển thị | Điều kiện áp dụng (P&L) | Hành động đề xuất |
|---|---|---|---|
| 🟢 | **Lãi tốt - Nên tăng tiền (SCALE)** | `True Net ROAS >= 1.35x` và đủ dữ liệu (`>= 50 click` hoặc `>= 100.000đ` chi tiêu) | Tăng ngân sách từ tốn +20% đến +30% mỗi 48h hoặc nhân bản sang nhóm mới. |
| 🟡 | **Theo dõi thêm / Tối ưu (HOLD)** | `True Net ROAS` từ `0.95x` đến `1.34x`, hoặc chưa đủ mẫu (`< 50 click`), hoặc dữ liệu mới `< 48h` | Giữ nguyên ngân sách, thay thử Hook 3 giây đầu hoặc kiểm tra lại trang đệm (Bridge Page). |
| 🔴 | **Cắt lỗ ngay (KILL)** | `True Net ROAS < 0.95x` sau khi đã chạy đủ mẫu (`>= 50 click` hoặc `>= 100.000đ`) | Tắt quảng cáo ngay, dồn ngân sách sang nhóm đang xanh. |

---

## 2. Mẫu 1 - Báo Cáo Hiệu Quả P&L (Ngày / Tuần / Tháng)

Cấu trúc chuẩn 8 phần (dùng cho Luồng A, B, C):

1. **Tóm tắt nhanh (3-5 dòng)**:
   - Kết luận Lãi/Lỗ + Đèn tín hiệu tổng thể.
   - Tổng chi Ads thực trả vs Hoa hồng thực nhận dự kiến vs Lãi/Lỗ ròng.
   - Đề xuất 1-2 hành động ưu tiên cao nhất.
   - *(Nếu là Báo cáo Tuần/Tháng)*: So sánh ngắn 1 dòng với kỳ trước.
2. **Đèn tín hiệu tổng quan**:
   - Khung nổi bật hiển thị trạng thái tổng tài khoản (🟢 / 🟡 / 🔴) + tóm tắt phân bổ số lượng nhóm Xanh / Vàng / Đỏ.
3. **Bảng chỉ số chính (Key Metrics)**:
   - 4 chỉ số cốt lõi ở đầu: **Chi phí Ads thực trả**, **Hoa hồng thực nhận**, **Lãi/Lỗ ròng bỏ túi**, **True Net ROAS**.
   - Bảng bóc tách dòng tiền từ Hoa hồng gộp Shopee → trừ Đơn hủy → trừ Dự phòng hoàn đơn Pending → trừ Thuế TNCN → Hoa hồng thực nhận → trừ Chi phí Ads + VAT → Lãi/Lỗ ròng.
4. **Bảng chi tiết theo Chiến dịch / Video / Sản phẩm**:
   - Cột: Tên nhóm (`SubID`) | Chi phí Ads thực | Lượt bấm | Đơn hợp lệ | Hoa hồng thực nhận | Lãi/Lỗ ròng | ROAS ròng | Quyết định (tô màu Xanh/Vàng/Đỏ).
5. **Giải thích cho Sếp**:
   - Liệt kê từng quyết định theo 3 cụm: **Nhóm nên tăng tiền (🟢)**, **Nhóm giữ theo dõi (🟡)**, **Nhóm cần cắt lỗ (🔴)**.
   - Mỗi dòng bắt buộc có 1 câu giải thích kiểu *"Bỏ 100k thu về ..."*.
6. **Kế hoạch hành động (Action Plan)**:
   - **Làm ngay (trong 24h)**: Tắt nhóm đỏ, bơm tiền nhóm xanh, vá lỗi tracking nếu rò rỉ SubID.
   - **Trong tuần (7 ngày)**: Quay thêm 3-5 biến thể Hook cho sản phẩm thắng, kiểm tra tỷ lệ hủy của các shop đang chạy.
   - **Trong tháng (30 ngày)**: Chuẩn hóa quy trình mở rộng ngân sách, chốt đối soát thực nhận từ kỳ thanh toán Shopee.
7. **Rủi ro và độ tin cậy của số liệu**:
   - **Độ trễ ghi nhận Shopee**: Đơn hàng thường cập nhật trễ 24-48h so với tiền tiêu Meta Ads.
   - **Tỷ lệ đơn chờ duyệt (`Pending`)**: Ghi rõ % hoa hồng đang ở trạng thái chờ duyệt và mức dự phòng hoàn đang khấu trừ (mặc định 15%).
   - **Tỷ lệ đơn trống SubID**: Ghi rõ % hoa hồng chưa gắn mã (cảnh báo nếu > 15%).
   - **Tỷ lệ hủy đơn thực tế**: Cảnh báo nếu > 22%.
8. **Từ điển thuật ngữ (Mỗi từ 1 câu)**:
   - ROAS, ROI, CPC, EPC, CPA, CTR, CVR, SubID, Đơn chờ duyệt (Pending), Đơn gián tiếp (Indirect).

### Khác biệt nhỏ giữa Báo cáo Ngày / Tuần / Tháng
- **Báo cáo Ngày**: Bắt buộc gắn nhãn `SỐ LIỆU SƠ BỘ (CHƯA ĐỦ ĐƠN TRỄ 24-48H)`, không khuyến nghị tắt vội nhóm mới chạy dưới 48h trừ khi CPC quá đắt.
- **Báo cáo Tuần**: Thêm 1 dòng so sánh với tuần trước (Chi phí, Lãi ròng, ROAS) và cập nhật vào một **tab mới** trên file Google Docs tổng.
- **Báo cáo Tháng**: Tách thêm cột **Đã chốt sổ (Completed)** so với **Còn chờ duyệt cuối tháng** để đối chiếu trực tiếp với tiền Shopee chuyển về tài khoản ngân hàng.

---

## 3. Mẫu 2 - Báo Cáo Test Sản Phẩm (Product Testing Report)

Dùng khi nối dữ liệu từ `shopee-product-research` + đợt chạy test ngân sách nhỏ (200k-500k/sản phẩm):

1. **Tóm tắt nhanh**: Đã test bao nhiêu sản phẩm, tìm được bao nhiêu sản phẩm thắng (🟢), tổng chi phí test và doanh thu hoa hồng thu về.
2. **Đèn tín hiệu danh mục test**: 🟢 Sản phẩm thắng (đủ điều kiện scale) / 🟡 Có đơn nhưng cần tối ưu video / 🔴 Không ra đơn, loại bỏ.
3. **Bảng chỉ số tổng đợt test**: Tổng tiền test, Tổng lượt bấm, Số sản phẩm đạt chuẩn, Chi phí tìm ra 1 sản phẩm thắng.
4. **Bảng chi tiết từng sản phẩm**: Tên sản phẩm | Hoa hồng % | Điểm tiềm năng | Chi phí test | Lượt bấm | Số đơn | ROAS ròng | Kết luận (tô màu).
5. **Giải thích cho Sếp**: Giải thích ngắn gọn vì sao sản phẩm A thắng (khách bấm rẻ, tỷ lệ chốt cao, hoặc kéo đơn gián tiếp tốt) và vì sao sản phẩm B dừng.
6. **Kế hoạch hành động**: Làm ngay (lên 3-5 biến thể video cho sản phẩm thắng) / Trong tuần (test lứa sản phẩm mới) / Trong tháng (xây bộ sản phẩm chủ lực).
7. **Rủi ro & độ tin cậy**: Mẫu test còn nhỏ (< 100 click/SP), rủi ro shop giảm % hoa hồng đột ngột hoặc hết hàng.
8. **Từ điển thuật ngữ**: Giữ nguyên bộ thuật ngữ cốt lõi + giải thích nhanh *Điểm hòa vốn (Breakeven CPC)* và *Đơn chéo shop (Halo Effect)*.

---

## 4. Mẫu 3 - Báo Cáo Kiểm Tra Quảng Cáo (Ads Audit Report)

Dùng khi nối dữ liệu từ `fb-ads-shopee-aff` (Health Score & 46 check):

1. **Tóm tắt nhanh**: Điểm sức khỏe tài khoản quảng cáo (`X/100`), tình trạng tuân thủ chính sách Meta, 3 lỗi lớn nhất đang gây thất thoát tiền và mức cải thiện kỳ vọng sau khi sửa.
2. **Đèn tín hiệu sức khỏe tài khoản**: 🟢 Khỏe (`>= 80/100`) / 🟡 Cần tối ưu (`60-79/100`) / 🔴 Nguy cơ đốt tiền hoặc hạn chế tài khoản (`< 60/100`).
3. **Bảng chỉ số chính**: Điểm Health Score, Điểm chất lượng đo lường (EMQ Pixel/CAPI), Tỷ lệ Hook 3s, CTR, Tần suất lặp quảng cáo (Frequency).
4. **Bảng chi tiết các hạng mục kiểm tra**: Nhóm hạng mục (Tracking, Cấu trúc chiến dịch, Creative/Video, Chính sách Meta) | Tình trạng | Mức độ ảnh hưởng | Trạng thái (tô màu Xanh/Vàng/Đỏ).
5. **Giải thích cho Sếp**: Dịch từng lỗi kỹ thuật sang tác động tiền thật (ví dụ: *"Thiếu CAPI khiến Facebook mất khoảng 20-30% dữ liệu chuyển đổi, máy học phân phối kém chính xác hơn"*).
6. **Kế hoạch hành động**: Làm ngay (vá lỗi đỏ chặn khóa tài khoản / mất tracking) / Trong tuần (thay video bị mệt mỏi quảng cáo) / Trong tháng (tái cấu trúc chiến dịch scale).
7. **Rủi ro & độ tin cậy**: Nguy cơ khóa Fanpage/TKQC nếu vi phạm chính sách, độ trễ cập nhật dữ liệu Pixel.
8. **Từ điển thuật ngữ**: Health Score, Pixel/CAPI, EMQ, Hook Rate, Ad Fatigue (Mệt mỏi quảng cáo), Frequency.
