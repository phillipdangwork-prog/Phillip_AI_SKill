---
name: shopee-product-research
description: >-
  Nghiên cứu, lọc, chấm điểm và chọn sản phẩm thắng trên Shopee cho Shopee
  Affiliate (AFF Shopee) ở cả 2 chế độ Paid Ads (Facebook Ads) và Organic
  (Reels / Shopee Video tự nhiên) — kết hợp khai thác dữ liệu từ
  ShopeeAnalytics.com (Product Trends, vị thế giá 90 ngày, phân tích thị trường
  & từ khóa, xuất CSV), bộ lọc loại thẳng (chống buff đơn ảo, lọc Shop Mall /
  Yêu Thích+, đánh giá sao, rủi ro chính sách Meta), chấm điểm hiệu ứng hình ảnh
  3 giây đầu để quay video 9:16, tính sẵn biên hòa vốn (Break-even CPA/CPC, trần
  hoa hồng Shopee, ROAS mục tiêu) bằng script Python hỗ trợ, và xuất Product
  Brief bàn giao thẳng sang skill fb-ads-shopee-aff. Dùng skill này khi người
  dùng muốn tìm sản phẩm bán chạy trên Shopee, săn sản phẩm hoa hồng XTRA cao,
  thẩm định 1 link sản phẩm Shopee, xếp hạng danh sách sản phẩm hoặc phân tích
  CSV từ ShopeeAnalytics / Shopee Affiliate Portal.
metadata:
  version: 1.0.0
  category: product-research
  domain: shopee-affiliate-product-research
  language: vi
  sources: "shopeeanalytics.com, Phillip_AI_SKill/fb-ads-shopee-aff"
---

# Nghiên cứu & Chọn Sản Phẩm Thắng Shopee Affiliate (Paid Ads · Organic · ShopeeAnalytics)

Skill chuyên biệt giúp bạn đi từ **ngành hàng mục tiêu → săn & lọc dữ liệu ShopeeAnalytics.com → chấm điểm Winning Product (0–100) → tính sẵn Biên hòa vốn (Paid Ads) / Tiềm năng Viral (Organic) → bàn giao Product Brief thẳng sang `fb-ads-shopee-aff`**.

## Nguyên tắc cốt lõi (Hard Rules — Không bao giờ vi phạm)

1. **Luôn hỏi ngành hàng trước (Mandatory Niche Check)**:
   - Nếu người dùng **chưa nêu rõ ngành hàng / ngách muốn làm** (đặc biệt ở luồng săn tìm sản phẩm mới), **BẮT BUỘC hỏi người dùng trước** về:
     1. **Ngành hàng / ngách ưu tiên** (VD: *Nhà cửa & Đời sống, Thiết bị điện gia dụng, Sắc đẹp, Mẹ & Bé, Thực phẩm & Đồ uống, Phụ kiện điện thoại, Thời trang, Sức khỏe, Chăm sóc thú cưng...* hoặc để AI gợi ý so sánh 2–3 ngành đang tăng tốc trên ShopeeAnalytics rồi người dùng chọn).
     2. **Chế độ triển khai**: **Paid Ads (Facebook Ads)**, **Organic (Reels / Shopee Video tự nhiên)**, hay **Cả hai**.
   - **Không tự ý mặc định** một ngành hàng cố định khi người dùng chưa xác nhận.
2. **Tách bạch dữ liệu thật và giả định**:
   - Luôn phân rõ **Dữ liệu quan sát được (Observed)** từ ShopeeAnalytics / Shopee / CSV của người dùng và **Giả định ước tính (Estimated)** như CVR, tỷ lệ hủy/hoàn đơn.
   - **Cảnh báo hoa hồng XTRA & Trần hoa hồng**: Phần trăm hoa hồng hiển thị trên ShopeeAnalytics là mức tham khảo và có độ trễ. **Bắt buộc nhắc người dùng xác minh lại % hoa hồng XTRA đang hoạt động và mức trần hoa hồng tối đa/đơn** ngay trong **Shopee Affiliate Portal** trước khi quay video hoặc chi tiền quảng cáo.
   - Thiếu số liệu nào ghi rõ `UNKNOWN` — không tự bịa số đơn, số sao hay % hoa hồng.
3. **Phân luồng nghiêm ngặt giữa Paid Ads và Organic**:
   - **Paid Ads (FB Ads)**: Bắt buộc đủ biên gánh chi phí click. Sản phẩm có **hoa hồng ròng dự kiến < 15.000đ/đơn** (giá thấp + % hoa hồng thấp) phải gắn cờ **`NO-GO CHO PAID ADS`** (ưu tiên ≥ 20.000đ–40.000đ/đơn).
   - **Organic (Reels / Shopee Video tự nhiên)**: Cho phép sản phẩm giá mềm (40.000đ–150.000đ) nếu sức mua bốc đồng cực cao, hiệu ứng hình ảnh mạnh, dễ kéo bình luận/chia sẻ và hoa hồng đủ bù công sản xuất video.
   - Nếu sản phẩm bị loại ở chế độ Paid Ads vì biên mỏng nhưng điểm Visual & Trend cao, hãy **chủ động gợi ý chuyển sang chế độ Organic** thay vì bỏ phí ý tưởng.
4. **Chống bẫy "Buff đơn ảo" & Rủi ro chính sách Meta**:
   - Không chọn sản phẩm chỉ vì thấy `+lượt bán 24h` tăng vọt mà không kiểm tra tỷ lệ đánh giá thật, lịch sử bán 30 ngày, Shop Mall/Yêu Thích+ và vị thế giá 90 ngày.
   - Ở chế độ Paid Ads, **loại sớm** sản phẩm dính bản quyền/hàng nhái, thực phẩm chức năng/thuốc cam kết chữa bệnh, hoặc sản phẩm phụ thuộc ảnh **Before–After cơ thể nhạy cảm** (rất dễ bị Meta từ chối hoặc khóa tài khoản).
5. **Dùng script cho bài toán hàng loạt**:
   - Khi cần chấm điểm từ **≥ 3 sản phẩm trở lên** hoặc xử lý file CSV/JSON xuất từ ShopeeAnalytics / Shopee Affiliate Portal, **ưu tiên chạy `scripts/score_products.py`** để đảm bảo tính chính xác tuyệt đối cho Biên hòa vốn, Trần hoa hồng và Xếp hạng.

---

## Khi nào đọc file tham chiếu nào? (Progressive Disclosure)

Chỉ mở đúng tài liệu trong `references/` khi bước hiện tại cần đến:

| Nhu cầu / Bước làm việc | Tài liệu cần đọc |
|---|---|
| Khai thác dữ liệu live hoặc xuất CSV từ **ShopeeAnalytics.com** (Product Trends, Vị thế giá 90 ngày, Phân tích thị trường, Từ khóa, Shop, Mã giảm giá) | [references/shopeeanalytics-playbook.md](references/shopeeanalytics-playbook.md) |
| Chấm điểm Winning Product (0–100), bộ lọc loại thẳng (Hard Kill), khác biệt trọng số giữa **Paid Ads** và **Organic**, chấm điểm hiệu ứng hình ảnh quay Video 9:16 | [references/scoring-and-filters.md](references/scoring-and-filters.md) |
| Tính chi tiết Biên hòa vốn (Unit Economics), xử lý trần hoa hồng Shopee, tỷ lệ hủy/hoàn theo ngành, bảng nhạy cảm CVR/CPC và chọn Direct Link vs Bridge Page | [references/breakeven-unit-economics.md](references/breakeven-unit-economics.md) |
| Chấm điểm & tính biên hòa vốn tự động hàng loạt từ CSV/JSON hoặc dòng lệnh | `scripts/score_products.py` |

---

## Quy trình 4 chế độ làm việc (Workflow Router)

Xác định đúng nhu cầu của người dùng và chạy theo luồng tương ứng:

### Luồng A — Săn & Lọc sản phẩm thắng theo ngành (Discovery)

1. **Hỏi đầu vào tối thiểu trước khi chạy** (gọn trong 1 lượt nếu người dùng chưa nêu):
   - **Ngành hàng / ngách ưu tiên** muốn săn *(bắt buộc hỏi nếu chưa nói)*.
   - **Chế độ**: `Paid Ads (FB Ads)`, `Organic (Reels / Shopee Video)`, hay `Cả hai`.
   - *(Tùy chọn)* Ngân sách test dự kiến (nếu Paid Ads) hoặc điều kiện quay video tại nhà (có quay mặt hay quay POV tay/bàn).
2. **Thu thập dữ liệu nguồn** theo [references/shopeeanalytics-playbook.md](references/shopeeanalytics-playbook.md):
   - Quét trực tiếp `https://www.shopeeanalytics.com/vn/search/trends` (hoặc yêu cầu/nhận file CSV xuất từ ShopeeAnalytics / Shopee Affiliate Portal nếu người dùng đã tải sẵn).
   - Kết hợp tra **Phân tích từ khóa** (`/vn/search/keyword`), **Phân tích thị trường** và **Vị thế giá 90 ngày** để lọc nhiễu.
3. **Áp dụng Bộ lọc loại thẳng & Chấm điểm (0–100)** theo [references/scoring-and-filters.md](references/scoring-and-filters.md) (dùng `scripts/score_products.py` cho danh sách nhiều sản phẩm).
4. **Tính sẵn Biên hòa vốn** (cho Paid Ads) hoặc **Ước tính thu nhập/1.000 lượt bấm** (cho Organic) theo [references/breakeven-unit-economics.md](references/breakeven-unit-economics.md).
5. **Trả kết quả Top 3–5 sản phẩm thắng**: Bảng so sánh điểm, biên hòa vốn, lý do chọn, cảnh báo cần kiểm tra lại trong Shopee Affiliate Portal và gợi ý 1 câu Hook 0–3s cho từng món.

### Luồng B — Thẩm định sâu 1 sản phẩm / 1 link Shopee (Deep-Dive Audit)

Khi người dùng đưa tên, thông số hoặc link 1 sản phẩm Shopee cụ thể:
1. Nếu người dùng chưa nói mục tiêu chạy **Paid Ads** hay **Organic**, hỏi nhanh hoặc đánh giá **song song cả 2 chế độ** (`--mode both`).
2. Thu thập đủ các chỉ số quan sát được: Giá bán, % giảm & Vị thế giá 90 ngày, % hoa hồng cơ bản + XTRA (và trần hoa hồng nếu có), Loại shop (Mall / Yêu Thích+ / Thường), Số sao & tổng đánh giá, Lượt bán 30 ngày / 24h, Có video sẵn không, Voucher hiện có.
3. Chạy kiểm tra **Hard Kill Filters** + chấm điểm 5 trụ cột theo [references/scoring-and-filters.md](references/scoring-and-filters.md).
4. Tính bảng **Biên hòa vốn & Độ nhạy CVR/CPC** bằng `scripts/score_products.py --single ...` hoặc theo [references/breakeven-unit-economics.md](references/breakeven-unit-economics.md).
5. Kết luận dứt khoát:
   - **`GO`** (≥ 75 điểm, không dính Hard Kill)
   - **`TEST THẬN TRỌNG`** (60–74 điểm, nêu rõ điều kiện cần tối ưu)
   - **`NO-GO`** (< 60 điểm hoặc dính Hard Kill — ghi rõ có nên chuyển sang Organic không nếu bị loại ở Paid Ads).

### Luồng C — Xếp hạng danh sách sản phẩm / Phân tích file CSV (Shortlist Ranking)

Khi người dùng dán bảng hoặc tải lên file CSV từ ShopeeAnalytics / Shopee Affiliate Portal:
1. Xác nhận chế độ lọc (`paid`, `organic`, hoặc `both`) và ngành hàng nếu file gồm nhiều ngành.
2. Chạy script tự động:
   ```bash
   python3 skills/shopee-product-research/scripts/score_products.py \
     --input <duong_dan_file.csv> \
     --mode both \
     --top 10
   ```
3. Đánh giá bổ sung **Điểm Visual/Video 9:16** và **Rủi ro chính sách Meta** cho nhóm Top ứng viên (những yếu tố ngữ nghĩa mà CSV chưa chấm hết được).
4. Xuất bảng xếp hạng cuối cùng: **Top N sản phẩm nên test trước**, **Nhóm nên đẩy Organic**, và **Danh sách loại thẳng kèm lý do**.

### Luồng D — Đóng gói Product Brief bàn giao sang `fb-ads-shopee-aff` (Handoff)

Ngay khi người dùng chốt 1 sản phẩm để triển khai, xuất gọn **Product Brief chuẩn** để dùng tiếp với skill `fb-ads-shopee-aff` (hoặc quay video Organic):

```markdown
## Product Brief — Bàn giao triển khai
- **Sản phẩm**: [Tên sản phẩm] | **Ngành**: [Ngành] | **Chế độ**: [Paid Ads / Organic]
- **Shop**: [Tên shop] ([Shop Mall / Yêu Thích+]) | **Đánh giá**: [★] | **Đã bán 30 ngày**: [Số]
- **Link sản phẩm / Nguồn**: [URL] *(nhớ tạo link AFF có gắn `sub_id1..4`)*
- **Kinh tế đơn hàng (Unit Economics)**:
  - Giá bán (AOV): [X]đ | Vị thế giá 90 ngày: [Thấp/Trung bình/Cao]
  - Tổng hoa hồng dự kiến: [Y]% (Trần hoa hồng: [Nếu có / Cần kiểm tra trong Portal])
  - Hoa hồng ròng / đơn (Break-even CPA): [Z]đ (đã trừ [R]% dự phòng hủy/hoàn)
  - Break-even CPC (CVR 3% / 5%): [A]đ / [B]đ
  - Target CPC an toàn (ROAS AFF ≥ 1.8x): [C]đ – [D]đ
- **Mô hình Tracking gợi ý**: [Direct Link + SubID (test đầu) / Bridge Page + Pixel & CAPI (scale)]
- **3 góc Hook 0–3s gợi ý để tự quay Video 9:16**:
  1. [Hook Vấn đề → Giải pháp]
  2. [Hook Demo trực quan / "Wow" 3 giây đầu]
  3. [Hook Review thử thật / Săn deal Mall]
- **Lưu ý chính sách Meta**: [AN TOÀN / CẦN TRÁNH TỪ NGỮ...]
```

---

## Bảng tiêu chuẩn nhanh: Paid Ads vs Organic

| Tiêu chí | Chế độ Paid Ads (FB Ads) | Chế độ Organic (Reels / Shopee Video) |
|---|---|---|
| **Khoảng giá ngọt (AOV)** | **150.000đ – 500.000đ+** (hoặc combo) | **40.000đ – 250.000đ** (mua bốc đồng cực cao) |
| **Hoa hồng ròng / đơn** | **≥ 20.000đ** (tối thiểu ≥ 15.000đ; < 15.000đ là cờ đỏ) | **≥ 5.000đ – 15.000đ+** (ăn theo khối lượng view & đơn) |
| **Tổng % hoa hồng (Cơ bản + XTRA)** | Ưu tiên **≥ 10% – 20%** (hoặc 5–8% nếu giá > 400k) | Ưu tiên **≥ 8% – 15%** (kèm voucher sàn/video) |
| **Loại Shop & Đánh giá** | Bắt buộc ưu tiên **Shop Mall / Yêu Thích+**, **≥ 4.8★** | **Shop Mall / Yêu Thích+**, **≥ 4.7★** |
| **Hiệu ứng hình ảnh (Visual 0–3s)** | Quan trọng cao (quyết định Hook Rate ≥ 35% & CPC rẻ) | **Cực kỳ quan trọng** (quyết định phân phối tự nhiên & comment/share) |
| **Chính sách nền tảng** | Khắt khe (Meta Ads Policy — không Before–After nhạy cảm, không thuộc tính cá nhân) | Tuân thủ chính sách Shopee Video / Facebook Reels (tránh bản quyền âm thanh/hình ảnh, không spam link) |
| **Chỉ số quyết định** | **Break-even CPA**, **Target CPC (ROAS ≥ 1.8x)** | **RPM/EPC ước tính (Thu nhập/1.000 click)**, **Tốc độ trend**, **Sức bật bình luận** |

---

## Sử dụng nhanh script hỗ trợ (`scripts/score_products.py`)

```bash
# 1. Thẩm định nhanh 1 sản phẩm ở cả 2 chế độ Paid Ads & Organic
python3 skills/shopee-product-research/scripts/score_products.py \
  --single \
  --name "Cây lau nhà tự vắt Kitimop" \
  --category "Nhà cửa & Đời sống" \
  --price 249000 \
  --commission 12 \
  --shop-type mall \
  --rating 4.9 \
  --sold-30d 8000 \
  --sold-24h 120 \
  --has-video \
  --visual-score 5 \
  --policy-risk low \
  --mode both

# 2. Chấm điểm & xếp hạng hàng loạt từ file CSV xuất trên ShopeeAnalytics
python3 skills/shopee-product-research/scripts/score_products.py \
  --input products_trends.csv \
  --mode paid \
  --min-net-commission 20000 \
  --top 10
```
