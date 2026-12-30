# Đo lường (Tracking), Pixel/CAPI, Bài toán Hòa vốn & Phân bổ Ngân sách cho AFF Shopee

Tài liệu chuyên sâu giải quyết vấn đề lớn nhất của người mới chạy **Shopee Affiliate qua Facebook Ads**: làm sao đo lường chuẩn, không bị mù số liệu, không đốt tiền vô ích, và biết chính xác khi nào nên tăng/giảm ngân sách.

---

## 1. Hai mô hình Tracking cho Shopee Affiliate

Vì bạn **không sở hữu website `shopee.vn`**, bạn không thể gắn trực tiếp Meta Pixel lên trang cảm ơn mua hàng của Shopee (trừ khi hợp tác CPAS trực tiếp với nhãn hàng/Shop Mall). Do đó có **2 mô hình chuẩn**:

### Mô hình 1: Direct Link Shopee (Phù hợp người mới test sản phẩm tuần đầu, vốn nhỏ)
- **Cách chạy**:
  - Chạy `OUTCOME_TRAFFIC` (`LINK_CLICKS`) gắn link rút gọn Shopee Affiliate trực tiếp, **HOẶC**
  - Chạy `OUTCOME_ENGAGEMENT` (Tương tác bài viết / Tin nhắn) kết hợp bình luận ghim link hoặc chatbot gửi link Shopee tự động khi khách comment/inbox.
- **Bắt buộc gắn Shopee SubID** trong Shopee Affiliate Portal để biết **chính xác bài quảng cáo nào ra đơn**:
  - `sub_id1`: Mã chiến dịch (VD: `fb_giadung_t12`)
  - `sub_id2`: Mã nhóm quảng cáo / tệp (VD: `broad_nu22_40`)
  - `sub_id3`: Mã Creative / Video (VD: `vid01_hook_dau_lung`)
  - `sub_id4`: Kênh/Vị trí (VD: `reels`)
- **Giới hạn cần hiểu rõ**:
  - Không đo được chuyển đổi tự động trên Ads Manager → thuật toán Meta chỉ tối ưu lượt click (dễ dính click tò mò/click nhầm nếu nội dung không lọc khách).
  - Bắt buộc đối chiếu thủ công hàng ngày giữa **Chi phí Ads Manager** và **Báo cáo chuyển đổi theo SubID trên Shopee Affiliate**.

### Mô hình 2: Bridge Page / Pre-lander (Khuyến nghị mạnh để Scale bền vững)
- **Cách chạy**: Facebook Ad → **Trang đệm của riêng bạn** (Landing Page 1 màn hình: tóm tắt review/video + bảng giá + nút lớn *"Săn mã & Mua trên Shopee"* — dùng tên miền riêng) → chuyển sang Link Shopee Affiliate (mang theo đầy đủ `sub_id`).
- **Lợi ích cực lớn**:
  1. Gắn được **Meta Pixel + Conversions API (CAPI) song song** trên tên miền riêng của bạn.
  2. Chạy mục tiêu `OUTCOME_SALES` hoặc `OUTCOME_LEADS` tối ưu sự kiện **`InitiateCheckout`** (hoặc **`ViewContent` / `OutboundClick_Shopee`**) khi khách thật sự bấm nút mua sang Shopee → **lọc sạch click rác**, Meta AI tự tìm đúng người hay mua hàng Shopee!
  3. Tạo được **Custom Audience** (người đã vào trang xem sản phẩm) để **Retargeting** hoặc tạo **Lookalike 1–3%**.
  4. Giảm rủi ro Facebook đánh giá thấp link rút gọn/redirect affiliate trực tiếp.

---

## 2. Chuẩn kiểm tra Pixel, CAPI & Event Match Quality (EMQ)

Khi dùng Bridge Page (hoặc khi audit tài khoản có Website/Landing Page), kiểm tra đủ 5 lớp:

1. **Chạy song song Browser Pixel + Server CAPI**:
   - Chỉ chạy Pixel trình duyệt mất **30–40% sự kiện** do iOS ATT, trình chặn quảng cáo và trình duyệt trong app.
   - Cách dễ nhất cho người mới: dùng **Meta Conversions API Gateway** hoặc **Server-side GTM / Cloudflare Zaraz / Stape** trên **subdomain bên thứ nhất** (VD: `track.tenmiencuaban.com`).
2. **Chống trùng lặp (`event_id` Deduplication)**:
   - Cả Pixel và CAPI phải gửi **cùng một `event_id` duy nhất** (VD: UUID) và **cùng `event_name`** trong cửa sổ **48 giờ**.
   - Kiểm tra tại **Events Manager → Overview → Event Deduplication**: tỷ lệ trùng khớp (dedup rate) phải đạt **≥90%**. Nếu thiếu `event_id`, Meta sẽ đếm gấp đôi chuyển đổi làm sai lệch CPA/ROAS.
3. **Điểm chất lượng khớp sự kiện (Event Match Quality — EMQ)**:
   - **Đạt chuẩn**: `EMQ ≥ 8.0` cho sự kiện tối ưu chính (`Purchase`, `Lead`, `InitiateCheckout`).
   - **Cảnh báo**: `6.0 – 7.9`. **Nguy cấp (Critical)**: `< 6.0`.
   - **Cách kéo EMQ lên ≥ 8.0**:
     - Luôn gửi `fbp` (cookie `_fbp`) và `fbc` (tạo từ tham số `fbclid` trên URL khi khách bấm từ Facebook).
     - Gửi `client_ip_address`, `client_user_agent`, và `external_id` (mã định danh khách truy cập).
     - Nếu có form nhận mã giảm giá/mini-lead: băm **SHA-256** (sau khi chuẩn hóa chữ thường, bỏ khoảng trắng) cho `em` (email), `ph` (điện thoại chuẩn E.164, VN là `84xxxxxxxxx`), `fn`, `ln`.
4. **Domain Verification & AEM**:
   - Xác minh tên miền trong **Business Settings → Brand Safety & Suitability → Domains**.
   - Sắp xếp thứ tự ưu tiên sự kiện trong **Aggregated Event Measurement (AEM)** (tối đa 8 sự kiện chuẩn).
5. **Quản trị UTM đồng bộ**:
   - Gắn mẫu UTM vào mọi URL quảng cáo (qua MCP thì nối thẳng vào `link_url`):
     `?utm_source=facebook&utm_medium=paid&utm_campaign={{campaign.name}}&utm_content={{ad.name}}`
   - Nếu qua Bridge Page, truyền tiếp `utm_campaign` / `utm_content` vào `sub_id1` / `sub_id3` của link nút bấm Shopee để đối khớp 100%.

---

## 3. Công thức Bài toán Hòa vốn (Unit Economics) cho AFF Shopee

**Luôn tính các con số này TRƯỚC khi bấm chạy chiến dịch:**

```text
1. Hoa hồng gộp / đơn = Giá bán sản phẩm (AOV) × (% Hoa hồng cơ bản + % Hoa hồng XTRA)
2. Tỷ lệ duyệt đơn thực tế = 1 - Tỷ lệ hủy/hoàn hàng (nên dự phòng 10%–20%, tức lấy hệ số 0.80–0.85)
3. Hoa hồng ròng / đơn (Break-even CPA) = Hoa hồng gộp / đơn × 0.85
4. Break-even CPC (hoặc Cost/Outbound Click) = Break-even CPA × Tỷ lệ chuyển đổi trên Shopee (CVR)
5. ROAS thực tế AFF = Tổng hoa hồng Shopee ước tính / Tổng chi phí quảng cáo
```

### Ví dụ minh họa thực tế (người mới dễ hình dung)
- Sản phẩm gia dụng thông minh giá **250.000đ**, tổng hoa hồng Shopee + XTRA = **12%** → Hoa hồng gộp = **30.000đ/đơn**.
- Trừ 15% dự phòng hủy/hoàn → **Break-even CPA ≈ 25.500đ/đơn**.
- Giả sử khách bấm sang Shopee có tỷ lệ mua **CVR = 4%** (25 click ra 1 đơn):
  - **Break-even CPC tối đa** = `25.500đ × 4% = 1.020đ / click`.
  - **Mục tiêu có lãi an toàn (ROAS AFF ≥ 1.8x)**: CPC mục tiêu nên giữ ở **≤ 550đ – 650đ / click** (hoặc Cost/Outbound Click trên Bridge Page ≤ 800đ vì CVR từ Bridge Page thường cao hơn, đạt 6–10%).

### Mẹo chọn sản phẩm AFF Shopee dễ có lãi khi chạy FB Ads
- Ưu tiên sản phẩm có **Hoa hồng ròng ≥ 20.000đ–40.000đ/đơn** (giá 150k–500k + hoa hồng XTRA 10%–20%, hoặc hàng giá cao 500k–2tr với hoa hồng 5%–10%). Sản phẩm giá 30k hoa hồng 2.000đ rất khó hòa vốn khi chạy Ads trả phí!
- Ưu tiên **Shop Mall / Shop Yêu Thích+** (đánh giá ≥4.8★, đã bán nhiều, còn sẵn hàng, có voucher/freeship) để giữ tỷ lệ chuyển đổi (CVR) cao.
- Có **hiệu ứng thị giác "wow" trong 3 giây đầu** để quay video ngắn dễ giữ chân người xem.

---

## 4. Quy tắc Phân bổ Ngân sách: CBO vs ABO & Chống Learning Limited

### Khi nào chọn ABO vs CBO?

| Tình huống | Chọn | Lý do |
|---|---|---|
| **Test nhiều sản phẩm hoặc nhiều tệp khác nhau** với ngân sách nhỏ (100k–500k/ngày) | **ABO** (ngân sách cấp Nhóm QC) | Đảm bảo mỗi sản phẩm/tệp nhận đủ tiền test công bằng, không bị Meta dồn hết tiền vào 1 nhóm sớm. |
| **Test 3–5 video/ảnh cho CÙNG 1 sản phẩm** trong **1 Ad Set duy nhất** | **CBO** (hoặc 1 Ad Set ABO đều tương đương) | Gọn cấu trúc, tập trung dữ liệu máy học, Meta tự dồn tiền cho Creative có CTR/CVR tốt nhất — cách test rẻ nhất cho người mới. |
| **Scale nhóm thắng** (ngân sách >1tr–10tr+/ngày hoặc nhiều nhóm đã chứng minh lãi) | **CBO** (Advantage+ Campaign Budget) | Meta tự phân bổ tiền sang nhóm rẻ nhất theo thời gian thực. |

### Quy tắc vàng về ngân sách & máy học
1. **Không xé lẻ ngân sách**: Nếu chỉ có **200.000đ/ngày**, hãy chạy **1 Campaign → 1 Ad Set → 3 Creative**, tuyệt đối **KHÔNG** chia thành 4 Ad Set × 50.000đ/ngày (chắc chắn kẹt **Learning Limited**).
2. **Ngưỡng thoát Learning Phase**: ~50 sự kiện tối ưu/ad set/7 ngày. Ngân sách ngày/ad set lý tưởng **≥ 5× Target CPA**. Nếu ngân sách nhỏ chưa đủ 50 `Purchase`/tuần, tối ưu ở sự kiện tầng trên có khối lượng lớn hơn (như `InitiateCheckout` / `OutboundClick` trên Bridge Page).
3. **Không tăng ngân sách sốc**: Khi thấy bài thắng, tăng từ từ **20–30% mỗi 48–72 giờ** để tránh reset máy học. Muốn đẩy nhanh hơn, nhân bản sang chiến dịch Scale riêng thay vì sửa mạnh chiến dịch đang ổn định.
4. **Quy tắc cắt lỗ (Kill Rule) cho người mới**:
   - Chưa tiêu đủ tối thiểu **1×–1.5× Break-even CPA** (hoặc chưa đạt ~1.000–2.000 impressions) → **KHÔNG tắt vội** vì chưa đủ cỡ mẫu.
   - Đã chi tiêu đủ mẫu nhưng **Hook Rate <20%**, **CTR <0.7%**, **CPC vượt xa Break-even CPC** → Tắt Ad đó và nạp Creative mới (đổi concept/hook).
   - **Cảnh báo đọc bảng điểm sớm**: Meta thường dồn tiền rất nhanh vào 1–2 creative đầu tiên; một creative chi ít tiền nhưng CTR cao có thể mới đang bị "bỏ đói" (under-tested) chứ chưa chắc kém — đừng vội xóa trước khi cho đủ cơ hội hoặc tách ra test riêng.
