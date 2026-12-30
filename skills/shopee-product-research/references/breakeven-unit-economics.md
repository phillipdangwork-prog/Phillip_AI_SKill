# Tính Biên Hòa Vốn (Unit Economics) cho Shopee Affiliate

Tài liệu đồng bộ 100% công thức với [`fb-ads-shopee-aff/references/shopee-aff-tracking.md`](../../fb-ads-shopee-aff/references/shopee-aff-tracking.md) và bổ sung các yếu tố thực chiến cần tính **ngay từ bước chọn sản phẩm**: trần hoa hồng Shopee, tỷ lệ hủy/hoàn theo ngành, bảng nhạy cảm CVR/CPC cho **Paid Ads**, và ước tính **EPC/RPM** cho **Organic**.

---

## 1. Công thức chuẩn cho Paid Ads (Facebook Ads)

```text
1. Hoa hồng gộp lý thuyết / đơn = Giá bán (AOV) × (% Hoa hồng cơ bản + % Hoa hồng XTRA)
2. Hoa hồng gộp thực tế / đơn  = min(Hoa hồng gộp lý thuyết, Trần hoa hồng tối đa/đơn)  [nếu có trần]
3. Tỷ lệ duyệt đơn thực tế      = 1 - Tỷ lệ hủy/hoàn dự phòng (r)
4. Hoa hồng ròng / đơn (Break-even CPA) = Hoa hồng gộp thực tế / đơn × (1 - r)
5. Break-even CPC               = Break-even CPA × CVR_Shopee
6. Target CPC (có lãi an toàn)  = Break-even CPC / Target_ROAS_AFF   (mặc định Target_ROAS_AFF = 1.8x)
7. Ngân sách test tối thiểu/ngày = 5 × Target CPA  (hoặc tối thiểu 1.5×–2× Break-even CPA để đánh giá 1 Creative)
```

> **Lưu ý về Trần hoa hồng Shopee (Commission Cap)**:
> Nhiều chương trình hoa hồng cơ bản của Shopee áp dụng **mức trần tối đa trên mỗi đơn hàng** (trong khi Hoa hồng XTRA do người bán thiết lập thường tính riêng và có/không có trần tùy chiến dịch). Vì vậy:
> - **Không nhân mù `Giá × %`** với sản phẩm giá cao (> 500.000đ – 2.000.000đ) mà không kiểm tra trần hoa hồng trong **Shopee Affiliate Portal**.
> - Khi dùng `scripts/score_products.py`, truyền thêm `--cap <so_tien_vnd>` nếu sản phẩm có mức trần để ra con số chuẩn xác.

---

## 2. Tỷ lệ dự phòng hủy/hoàn đơn (`r`) theo nhóm ngành

Thay vì lấy cứng một con số cho mọi ngành, hãy dùng mức dự phòng sát thực tế Việt Nam (có thể tùy chỉnh khi đã có số liệu thật từ Shopee Affiliate Portal):

| Nhóm ngành hàng | Tỷ lệ hủy/hoàn dự phòng (`r`) | Hệ số duyệt đơn (`1 - r`) | Ghi chú vận hành |
|---|---|---|---|
| **Thực phẩm & Đồ uống, Mẹ & Bé (tã/sữa), Văn phòng phẩm** | **10%** | `0.90` | Ít sai lệch size/màu, khách mua theo nhu cầu cụ thể |
| **Nhà cửa & Đời sống, Gia dụng thông minh, Sắc đẹp, Sức khỏe, Phụ kiện điện thoại** | **15%** *(mặc định chuẩn)* | `0.85` | Mức an toàn chung, đồng bộ với `fb-ads-shopee-aff` |
| **Thiết bị điện tử giá cao, Hàng dễ vỡ** | **18%** | `0.82` | Rủi ro đổi trả do lỗi kỹ thuật hoặc vận chuyển |
| **Thời trang Nam/Nữ, Giày dép** | **22% – 25%** | `0.75 – 0.78` | Tỷ lệ hoàn cao nhất do lệch size, lệch form, đổi ý |

---

## 3. Bảng nhạy cảm Break-even CPC & Target CPC (ROAS AFF ≥ 1.8x)

Khi thẩm định sản phẩm cho **Paid Ads**, luôn xuất đủ **4 kịch bản CVR trên Shopee** để thấy rõ biên an toàn:

| Kịch bản CVR trên Shopee | Ý nghĩa thực tế | Công thức Break-even CPC | Công thức Target CPC (ROAS 1.8x) |
|---|---|---|---|
| **2% (Thận trọng / Cold Traffic Direct Link)** | 50 click ra 1 đơn — traffic lạnh, trang SP bình thường | `Break-even CPA × 0.02` | `Break-even CPC / 1.8` |
| **3% (Trung bình Direct Link tốt)** | ~33 click ra 1 đơn — Shop Mall, video rõ giá/công dụng | `Break-even CPA × 0.03` | `Break-even CPC / 1.8` |
| **5% (Tốt — Direct Link cực hợp hoặc Bridge Page)** | 20 click ra 1 đơn — đúng nỗi đau, giá cạnh tranh, có voucher | `Break-even CPA × 0.05` | `Break-even CPC / 1.8` |
| **8% (Xuất sắc — Bridge Page đã lọc khách / Retargeting)** | 12–13 click ra 1 đơn — khách đã đọc review/giá trước khi sang Shopee | `Break-even CPA × 0.08` | `Break-even CPC / 1.8` |

### Ngưỡng CPC thực tế tại thị trường Việt Nam (để đối chiếu nhanh)
- **FB Ads Reels / Traffic (`LINK_CLICKS`)**: thường dao động `400đ – 1.500đ / outbound click` tùy độ cuốn của Video 9:16 (Hook Rate ≥ 35% và CTR ≥ 2% giúp kéo CPC xuống vùng thấp).
- **FB Ads qua Bridge Page (`InitiateCheckout` / `OutboundClick`)**: Cost per Outbound Click thường cao hơn (`800đ – 2.500đ`) nhưng **CVR sang Shopee cao gấp 1.5x–2.5x** vì đã lọc sạch click tò mò.
- **Quy tắc đọc nhanh tính khả thi**:
  - Nếu **Target CPC ở CVR 3% ≥ 500đ** → **Khả thi tốt** để chạy Paid Ads Direct Link hoặc Bridge Page.
  - Nếu **Target CPC ở CVR 3% từ 350đ – 499đ** → **Biên mỏng**, chỉ nên chạy nếu Video 9:16 cực mạnh (Visual ≥ 4/5) hoặc kéo sang **Bridge Page** để nâng CVR lên ≥ 5%.
  - Nếu **Target CPC ở CVR 3% < 350đ** → **Rất khó có lãi trên FB Ads**, nên chuyển sang chế độ **Organic** hoặc chọn combo/AOV cao hơn.

---

## 4. Gợi ý Mô hình Tracking ngay từ bước chọn sản phẩm

| Đặc điểm sản phẩm thắng | Mô hình đề xuất khi bàn giao sang `fb-ads-shopee-aff` |
|---|---|
| Hoa hồng ròng **20.000đ – 35.000đ/đơn**, mới test tuần đầu, ngân sách nhỏ (150k–300k/ngày) | **Direct Link Shopee + SubID bắt buộc** (`OUTCOME_TRAFFIC` hoặc `OUTCOME_ENGAGEMENT` kéo comment/inbox gửi link) để kiểm chứng nhu cầu nhanh |
| Hoa hồng ròng **≥ 35.000đ/đơn** (giá 300k–1tr+) HOẶC sản phẩm đã có đơn đều muốn **Scale** | **Bridge Page / Pre-lander + Meta Pixel & CAPI song song** tối ưu `InitiateCheckout` / `OutboundClick_Shopee` để lọc click rác và tối ưu đúng tệp hay mua hàng |

---

## 5. Công thức ước tính Hiệu quả cho Chế độ Organic (Reels / Shopee Video)

Với **Organic**, chi phí quảng cáo = `0đ`, tài nguyên đắt nhất là **thời gian quay/dựng video** và **lượt xem phân phối tự nhiên**. Do đó đánh giá bằng **Thu nhập kỳ vọng trên mỗi 1.000 lượt bấm vào giỏ hàng/link (EPC × 1.000)** và **Thu nhập kỳ vọng trên 10.000 lượt xem video**:

```text
1. Hoa hồng ròng / đơn = Hoa hồng gộp thực tế × (1 - r)
2. EPC (Thu nhập mỗi lượt bấm link/giỏ hàng) = Hoa hồng ròng / đơn × CVR_Shopee
3. Thu nhập / 1.000 click = EPC × 1.000
4. Thu nhập ước tính / 10.000 lượt xem (giả sử CTR vào giỏ/link = 3% → 300 click):
   = 300 × EPC = 300 × Hoa hồng ròng / đơn × CVR_Shopee
```

### Ví dụ so sánh Paid Ads vs Organic
- **Sản phẩm A**: Giá `64.000đ`, Hoa hồng `13%` (Shop Mall, đồ ăn/xốt chấm, Visual 5/5)
  - Hoa hồng ròng (trừ 10% hoàn) = `64.000 × 13% × 0.90 = 7.488đ/đơn`.
  - **Paid Ads**: Break-even CPC ở CVR 3% chỉ là `225đ`, Target CPC (ROAS 1.8x) = `125đ` → **`NO-GO` cho Paid Ads** (không thể mua click FB 125đ đều đặn).
  - **Organic**: Nếu 1 video lên 50.000 view, CTR giỏ hàng 4% (2.000 click), CVR Shopee 6% (120 đơn) → thu về **~900.000đ** từ 1 video tự nhiên (chưa kể hoa hồng đơn mua kèm cùng giỏ hàng Shopee!) → **`GO` cực mạnh cho Organic**.
- **Sản phẩm B**: Giá `269.000đ`, Hoa hồng `14%` (Shop Mall, gia dụng thông minh, Visual 5/5)
  - Hoa hồng ròng (trừ 15% hoàn) = `269.000 × 14% × 0.85 = 32.011đ/đơn`.
  - **Paid Ads**: Break-even CPC ở CVR 3% = `960đ` (Target CPC = `533đ`); ở CVR 5% = `1.601đ` (Target CPC = `889đ`) → **`GO` rất sáng cho cả Paid Ads lẫn Organic**.
