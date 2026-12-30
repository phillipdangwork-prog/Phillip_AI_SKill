# Kiểm toán Meta Ads (46 Tiêu chí & Hệ thống Chấm điểm 0–100)

Tổng hợp từ `dgtldept/claude-marketing` (`CHECKS.md`, `SCORING.md`) và `kostja94/marketing-skills` (`meta-ads`), chuẩn hóa thêm quy tắc áp dụng cho **Shopee Affiliate (AFF Shopee)**.

---

## 1. Hệ thống chấm điểm Health Score (0–100)

### Công thức tính điểm có trọng số

```text
S_total = Σ(C_pass × W_sev × W_cat) / Σ(C_total × W_sev × W_cat) × 100
```

- **`C_pass`**: `PASS = 1.0`, `WARNING = 0.5`, `FAIL = 0.0`.
- **`UNKNOWN`**: Thiếu dữ liệu để đánh giá → loại khỏi tử số & mẫu số, nhưng **tính vào Evidence Coverage**. **Tuyệt đối không** tự chấm `FAIL`, tự đoán `PASS`, hay thay bằng số trung bình.
- **`N/A`**: Không áp dụng cho mô hình tài khoản (ví dụ: Catalog/ASC cho tài khoản AFF không có shop riêng; hoặc các check Pixel `M-PX1..M-PX8` khi chạy Direct Link Shopee không qua Bridge Page) → loại khỏi điểm số và Coverage.

### Độ phủ bằng chứng (Evidence Coverage)

```text
Coverage = Σ(W_sev × W_cat) của các check đã quyết định (PASS, WARNING, FAIL)
         / Σ(W_sev × W_cat) của các check áp dụng (tất cả trừ N/A) × 100
```

- **Coverage ≥ 60%**: Báo cáo đầy đủ Điểm + Xếp hạng (Grade A–F) kèm % Coverage.
- **Coverage < 60%**: **Không gắn hạng A–F**. Báo điểm tạm tính (*Provisional Score*), nêu rõ % Coverage và liệt kê ngay các báo cáo/dữ liệu cần bổ sung ở đầu kết quả.
- Trụ cột nào chưa có check nào được chấm thì ghi **"Chưa đánh giá (Not assessed)"**, không ghi 0 điểm.

### Hệ số mức độ nghiêm trọng (`W_sev`)

| Mức độ | Hệ số (`W_sev`) | Ý nghĩa | Thời hạn xử lý |
|---|---:|---|---|
| **Critical** | 5.0 | Rủi ro mất tiền trực tiếp hoặc mất dữ liệu nặng | Xử lý ngay |
| **High** | 2.5 | Ảnh hưởng lớn tới hiệu suất hoặc vi phạm chính sách | Trong 7 ngày |
| **Medium** | 1.5 | Cơ hội tối ưu có tác động rõ rệt | Trong 30 ngày |
| **Low** | 0.5 | Thực hành tốt (best practice) | Khi có thời gian |

### Thang xếp hạng (Grade)

| Hạng | Điểm | Nhãn | Hành động |
|---|---|---|---|
| **A** | 90–100 | Xuất sắc (Excellent) | Chỉ tối ưu nhỏ |
| **B** | 75–89 | Tốt (Good) | Cải thiện có trọng điểm |
| **C** | 60–74 | Cần cải thiện (Needs Improvement) | Có vấn đề đáng kể ảnh hưởng hiệu quả |
| **D** | 40–59 | Yếu (Poor) | Cần can thiệp mạnh |
| **F** | <40 | Nguy cấp (Critical) | Khẩn cấp sửa trước khi tiếp tục chi tiền |

### Trọng số 4 trụ cột (`W_cat`)

| Trụ cột | Trọng số | Số check | Mã check |
|---|---:|---:|---|
| 1. Đo lường & Dữ liệu (Pixel / CAPI Health) | 30% | 10 | `M-PX1` – `M-PX10` |
| 2. Hiệu suất Creative & Ad Fatigue | 30% | 12 | `M-CR1` – `M-CR12` |
| 3. Cấu trúc tài khoản & Ngân sách | 20% | 18 | `M-ST1` – `M-ST18` |
| 4. Tệp khách hàng & Targeting | 20% | 6 | `M-AU1` – `M-AU6` |

### Quy tắc Quick Wins
Gắn cờ **Quick Win** nếu `(Severity == Critical hoặc High)` **VÀ** `thời gian sửa ≤ 15 phút`. Sắp xếp theo `W_sev × tác động ước tính` giảm dần và đưa lên đầu báo cáo.

---

## 2. Bộ 46 tiêu chí kiểm toán Meta Ads

### Trụ cột 1: Đo lường & Dữ liệu — Pixel / CAPI Health (30%)

> **Ghi chú cho AFF Shopee**:
> - Nếu chạy qua **Bridge Page / Landing Page riêng**: Chấm đầy đủ `M-PX1`–`M-PX10` (sự kiện chính thường là `ViewContent`, `InitiateCheckout` hoặc `OutboundClick` sang Shopee).
> - Nếu chạy **Direct Link Shopee**: Chấm `N/A` cho `M-PX1`–`M-PX8` & `M-PX10`, nhưng **bắt buộc** kiểm tra gắn **Shopee SubID + UTM** (`M-ST15`) và đề xuất lộ trình nâng cấp lên Bridge Page khi muốn scale.

| Mã | Hạng mục | Mức độ (W) | Pass (1.0) | Warning (0.5) | Fail (0.0) | Quick Win |
|---|---|---|---|---|---|---|
| `M-PX1` | Meta Pixel cài đặt | Critical (5.0) | Bắn trên toàn bộ trang (Events Manager xác nhận) | Bắn >90% trang | Không bắn | Không |
| `M-PX2` | Conversions API (CAPI) song song | Critical (5.0) | CAPI chạy song song với Pixel | Đang lên kế hoạch, chưa chạy | Không có CAPI (mất 30–40% dữ liệu sau iOS 14.5) | Có (15p — CAPI Gateway) |
| `M-PX3` | Chống trùng lặp (Event Deduplication) | Critical (5.0) | Khớp `event_id` + `event_name` trong 48h, tỷ lệ dedup ≥90% | Có `event_id` nhưng dedup <90% | Thiếu `event_id` (đếm trùng chuyển đổi, ảo ROAS) | Không |
| `M-PX4` | Điểm chất lượng khớp sự kiện (EMQ) | Critical (5.0) | EMQ ≥ 8.0 ở sự kiện chính (`Purchase`/`Lead`/`InitiateCheckout`) | EMQ 6.0–7.9 | EMQ < 6.0 | Không |
| `M-PX5` | Xác minh tên miền (Domain Verification) | High (2.5) | Đã xác minh trong Business Manager | — | Chưa xác minh | Có (5p) |
| `M-PX6` | Aggregated Event Measurement (AEM) | High (2.5) | Đã cấu hình & xếp ưu tiên tối đa 8 sự kiện web | Có cấu hình nhưng sai thứ tự ưu tiên | Chưa cấu hình | Có (10p) |
| `M-PX7` | Sự kiện chuẩn vs Tùy chỉnh | High (2.5) | Dùng Standard Events (`ViewContent`, `InitiateCheckout`, `Purchase`…) | Kết hợp chuẩn + tùy chỉnh | Thay thế hoàn toàn bằng Custom Events | Không |
| `M-PX8` | CAPI Gateway | Medium (1.5) | Đã triển khai CAPI Gateway | Tích hợp CAPI trực tiếp (chạy được nhưng tốn công bảo trì) | — | Không |
| `M-PX9` | Cửa sổ phân bổ (Attribution Window) | High (2.5) | Thiết lập 7-day click / 1-day view chuẩn | Chỉ 1-day click | Chưa cấu hình hoặc sai mô hình | Có (2p) |
| `M-PX10` | Độ tươi dữ liệu (Data Freshness) | Medium (1.5) | Bắn real-time (độ trễ ≤1 giờ) | Trễ <4 giờ | Trễ >4 giờ hoặc chập chờn | Không |

### Trụ cột 2: Hiệu suất Creative & Ad Fatigue (30%)

| Mã | Hạng mục | Mức độ (W) | Pass (1.0) | Warning (0.5) | Fail (0.0) | Quick Win |
|---|---|---|---|---|---|---|
| `M-CR1` | Đa dạng định dạng Creative | Critical (5.0) | ≥3 định dạng (Video 9:16, Ảnh tĩnh, Carousel) | 2 định dạng | Chỉ 1 định dạng | Có (15p) |
| `M-CR2` | Số lượng Creative mỗi Ad Set | High (2.5) | 5–8 creative khác concept/ad set (tối ưu cho Andromeda) | 3–4 creative | <3 creative | Không |
| `M-CR3` | Tỷ lệ khung hình Video 9:16 | High (2.5) | Có video dọc 9:16 cho Reels/Stories | Chỉ có video 1:1 hoặc 4:5 | Không có video | Không |
| `M-CR4` | Phát hiện Ad Fatigue (Mệt mỏi QC) | Critical (5.0) | Không có ad nào CTR giảm >20% trong 14 ngày | Một số ad giảm 10–20% CTR | CTR giảm >20% kèm Frequency >3.0 | Không |
| `M-CR5` | Tỷ lệ giữ chân 3 giây đầu (Hook Rate) | High (2.5) | Tỷ lệ bỏ qua 3s đầu <50% (tức Hook Rate ≥30–50%) | Bỏ qua 50–70% | Bỏ qua >70% (Hook yếu) | Không |
| `M-CR6` | Tận dụng bài organic tốt (Social Proof) | Medium (1.5) | Đẩy bài Reels/Post organic tương tác cao làm Ads | Có đẩy một phần | Không tận dụng organic | Có (10p) |
| `M-CR7` | Tỷ lệ nội dung UGC / Tự nhiên | High (2.5) | ≥30% creative là UGC / quay tự nhiên (review, unboxing) | 10–30% UGC | <10% UGC (quá bóng bẩy/công nghiệp) | Không |
| `M-CR8` | Advantage+ Creative Enhancements | Medium (1.5) | Đã test & kiểm soát (không để auto-crop che chữ/sản phẩm) | — | Chưa kiểm tra/test | Có (5p) |
| `M-CR9` | Độ mới của Creative | High (2.5) | Có test creative mới trong 30 ngày gần nhất | 30–60 ngày trước | >60 ngày không có creative mới | Không |
| `M-CR10` | Frequency — Prospecting (7 ngày) | High (2.5) | Frequency < 3.0 | 3.0–5.0 | > 5.0 (cạn tệp) | Không |
| `M-CR11` | Frequency — Retargeting (7 ngày) | Medium (1.5) | Frequency < 8.0 | 8.0–12.0 | > 12.0 | Không |
| `M-CR12` | Chuẩn CTR (Link/Outbound) | High (2.5) | CTR ≥ 1.0% | CTR 0.5–1.0% | CTR < 0.5% | Không |

### Trụ cột 3: Cấu trúc tài khoản & Ngân sách (20%)

| Mã | Hạng mục | Mức độ (W) | Pass (1.0) | Warning (0.5) | Fail (0.0) | Quick Win |
|---|---|---|---|---|---|---|
| `M-ST1` | Số lượng chiến dịch đang chạy | High (2.5) | ≤5 chiến dịch/phân khúc (niche/phễu) | 6–8 chiến dịch | >8 chiến dịch (xé nhỏ dữ liệu máy học) | Không |
| `M-ST2` | Phù hợp CBO vs ABO | High (2.5) | ABO cho test nhỏ từng nhóm độc lập; CBO cho scale hoặc gom nhóm lớn | Lệch nhưng vẫn chạy ổn | Dùng CBO sai khi ngân sách quá nhỏ chia nhiều nhóm, hoặc ABO thủ công ở ngân sách rất lớn | Có (5p) |
| `M-ST3` | Tỷ lệ Learning Limited | Critical (5.0) | <30% ad set bị Learning Limited | 30–50% Learning Limited | >50% Learning Limited | Không |
| `M-ST4` | Độ ổn định giai đoạn máy học | High (2.5) | Không sửa vặt gây reset learning | 1–2 lần reset nhỏ | Thường xuyên sửa khiến máy học reset liên tục | Không |
| `M-ST5` | Advantage+ Sales Campaign (ASC) | Medium (1.5) | Đã test ASC nếu có catalog (chấm `N/A` cho AFF không có catalog) | Đã test nhưng tạm dừng | Có catalog nhưng chưa test | Không |
| `M-ST6` | Gộp nhóm tránh tự đấu giá | High (2.5) | Không có nhóm trùng lặp cùng tệp | Trùng nhẹ (<20%) | Trùng lặp lớn (>30%) | Không |
| `M-ST7` | Ngân sách tối thiểu mỗi Ad Set | High (2.5) | Đủ ngưỡng tối ưu (VN tối thiểu ~100k–250k VND/ngày; US ≥$10/ngày) | Hơi sát ngưỡng tối thiểu | Quá nhỏ (<$5/ngày hoặc <50k VND/ngày chia nhiều ad) | Có (5p) |
| `M-ST8` | Đúng mục tiêu chiến dịch (ODAX) | High (2.5) | Đúng mục tiêu kinh doanh (VD: Sales/Conversions khi có Pixel; Traffic/Engagement khi Direct Link AFF) | — | Chọn sai mục tiêu (VD: chạy Awareness khi cần đơn) | Không |
| `M-ST9` | Vị trí hiển thị (Advantage+ Placements) | Medium (1.5) | Bật Advantage+ Placements | Chọn tay có lý do rõ ràng (VD: chỉ Reels cho video 9:16) | Chọn tay làm bóp phân phối không lý do | Có (2p) |
| `M-ST10` | Rà soát hiệu quả theo vị trí (Placement) | Medium (1.5) | Rà soát hàng tháng, loại trừ vị trí kém | Hàng quý | Chưa từng rà soát | Có (10p) |
| `M-ST11` | Nhất quán Attribution Window | High (2.5) | Nhất quán 7d click / 1d view giữa các chiến dịch | Chỉ 1d click | Lộn xộn giữa các chiến dịch | Có (2p) |
| `M-ST12` | Chiến lược giá thầu (Bid Strategy) | High (2.5) | Lowest Cost cho test/volume; Cost Cap khi cần bảo vệ biên hoa hồng | — | Đặt Bid Cap thấp hơn CPA lịch sử làm không cắn tiền | Có (5p) |
| `M-ST13` | Tần suất cấp Chiến dịch (7 ngày) | High (2.5) | Frequency < 4.0 | 4.0–6.0 | > 6.0 | Không |
| `M-ST14` | Báo cáo phân tách (Breakdown) | Medium (1.5) | Rà soát tuổi, giới tính, vị trí hàng tháng | Hàng quý | Chưa từng xem | Có (10p) |
| `M-ST15` | Gắn UTM & Shopee SubID | Medium (1.5) | 100% link quảng cáo có UTM (và Shopee SubID cho AFF) | Gắn không đầy đủ | Không gắn (mù dữ liệu ra đơn) | Có (5p) |
| `M-ST16` | A/B Testing có hệ thống | Medium (1.5) | Đang có ít nhất 1 thử nghiệm có kiểm soát | Đã lên kế hoạch | Chạy cảm tính, không test | Không |
| `M-ST17` | Độ đủ ngân sách so với CPA mục tiêu | High (2.5) | Ngân sách ngày/ad set ≥ 5× Target CPA | 2–5× Target CPA | < 2× Target CPA (không thể thoát máy học) | Có (5p) |
| `M-ST18` | Tỷ lệ tiêu hết ngân sách (Utilization) | Medium (1.5) | Tiêu >80% ngân sách ngày | 60–80% | <60% (tệp quá hẹp hoặc giá thầu quá thấp) | Không |

### Trụ cột 4: Tệp khách hàng & Targeting (20%)

| Mã | Hạng mục | Mức độ (W) | Pass (1.0) | Warning (0.5) | Fail (0.0) | Quick Win |
|---|---|---|---|---|---|---|
| `M-AU1` | Chồng chéo tệp (Audience Overlap) | High (2.5) | <20% chồng chéo giữa các ad set đang chạy | 20–40% | >40% (tự đấu giá đẩy CPM) | Không |
| `M-AU2` | Độ mới Custom Audience | High (2.5) | Cập nhật trong 180 ngày | 180–365 ngày | >365 ngày hoặc chưa tạo | Không |
| `M-AU3` | Chất lượng nguồn Lookalike (LAL) | Medium (1.5) | Tệp gốc ≥1.000 người từ sự kiện giá trị cao | 500–1.000 người | <500 người hoặc sự kiện kém chất lượng | Không |
| `M-AU4` | Thử nghiệm Advantage+ Audience | Medium (1.5) | Đã test Advantage+ Audience vs target thủ công | — | Chưa test | Có (5p) |
| `M-AU5` | Loại trừ người đã chuyển đổi/mua | High (2.5) | Đã loại trừ khách đã mua/chuyển đổi khỏi chiến dịch Prospecting | Loại trừ một phần | Không loại trừ (lãng phí tiền) | Có (10p) |
| `M-AU6` | Dữ liệu bên thứ nhất (First-Party Data) | High (2.5) | Có danh sách khách hàng tải lên & làm mới trong 90 ngày (`N/A` nếu AFF mới bắt đầu chưa có list) | Có tải nhưng cũ | Không dùng dù đã có data | Không |

> **Cập nhật nền tảng (2025–2026)**:
> - **Loại trừ Detailed Targeting đã bị Meta gỡ bỏ hoàn toàn (01/2026)**: Hãy dùng loại trừ bằng **Custom Audience** hoặc để **Advantage+ Audience** tối ưu.
> - **Financial Products là Special Ad Category bắt buộc từ 01/2025** (tương tự Housing, Employment, Credit).

---

## 3. Mẫu định dạng báo cáo Audit đầu ra

```markdown
## Account Health Score: [ĐIỂM]/100 (Hạng [GRADE] — [NHÃN])
Độ phủ bằng chứng (Evidence Coverage): [XX]% ([N]/[M] tiêu chí áp dụng đã có dữ liệu)

### Quick Wins (Sửa trong ≤15 phút, tác động cao)
1. [Mức độ] Mã check — Mô tả vấn đề & cách sửa (thời gian ước tính)

### Bảng điểm theo 4 trụ cột
| Trụ cột | Trọng số | Điểm | Hạng | Vấn đề lớn nhất |
|---|---:|---:|---|---|
| Đo lường (Pixel/CAPI/SubID) | 30% | XX | X | ... |
| Creative & Ad Fatigue | 30% | XX | X | ... |
| Cấu trúc & Ngân sách | 20% | XX | X | ... |
| Tệp khách hàng & Targeting | 20% | XX | X | ... |

### Chẩn đoán chi tiết (Observed vs. Inferred)
- [Liệt kê theo từng trụ cột, ghi rõ PASS / WARNING / FAIL kèm số liệu quan sát]

### Hạng mục chưa đủ dữ liệu (UNKNOWN — Cần bổ sung)
- [Mã check]: Cần báo cáo/thiết lập gì để chấm điểm

### Kế hoạch hành động ưu tiên (Proposed)
- **Ngay lập tức (24h)**: ...
- **Tuần này (7 ngày)**: ...
- **Tháng này (30 ngày)**: ...
```
