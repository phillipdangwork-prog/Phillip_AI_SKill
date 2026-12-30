---
name: fb-ads-shopee-aff
description: >-
  Tạo, kiểm toán (audit), tối ưu và triển khai chiến dịch quảng cáo Facebook/Meta
  Ads chuyên biệt cho Shopee Affiliate (AFF Shopee) kiếm hoa hồng — bao gồm đo
  lường Pixel/CAPI/EMQ & Shopee SubID, cấu trúc tài khoản chống Learning Limited
  & Audience Overlap, đánh giá hiệu suất Creative (Hook Rate, Thumb-Stop Rate,
  CTR, Frequency, Ad Fatigue), tính Break-even CPA/ROAS & CBO/ABO, viết Ad Copy
  + kịch bản Video/Visual + kiểm tra chính sách Meta, và thao tác tạo/quản lý
  chiến dịch trực tiếp trên Ads Manager qua Meta Ads MCP (mcp.facebook.com/ads).
  Dùng skill này khi người dùng muốn chạy quảng cáo Facebook, lên cam AFF Shopee,
  audit tài khoản Meta Ads, viết content/kịch bản video chạy ads, kiểm tra chính
  sách Meta, hoặc thao tác Ads Manager qua MCP.
metadata:
  version: 1.0.0
  category: paid-media
  domain: meta-ads-shopee-affiliate
  language: vi
  sources:
    - kostja94/marketing-skills (meta-ads)
    - dgtldept/claude-marketing (facebook-ads)
    - sepivip/meta-ads-skill (meta-ads-mcp)
---

# Facebook Ads cho Shopee Affiliate (Audit · Creative · Policy · MCP Launch)

Skill toàn diện giúp bạn đi từ **ý tưởng sản phẩm Shopee Affiliate → Ad Copy & Kịch bản Video → Kiểm tra chính sách Meta → Đo lường chuẩn → Tạo chiến dịch trực tiếp lên Ads Manager qua MCP → Kiểm toán & Tối ưu ngân sách**.

## Nguyên tắc cốt lõi (Hard Rules — Không bao giờ vi phạm)

1. **An toàn ngân sách & MCP (Safe-by-Default)**: Mọi chiến dịch/nhóm/quảng cáo tạo qua MCP đều để trạng thái **PAUSED**. **Tuyệt đối không** gọi `ads_activate_entity` hay sửa ngân sách/giá thầu đang chạy nếu chưa có xác nhận rõ ràng của người dùng sau khi xem trước (`preview_url`).
2. **Tách bạch dữ liệu**: Luôn phân tách rõ **Dữ liệu quan sát được (Observed)**, **Giả thuyết chẩn đoán (Inferred)** và **Đề xuất hành động (Proposed)**. Khi audit, thiếu dữ liệu thì ghi `UNKNOWN` — **không bao giờ đoán mò hay tự chấm Fail/Pass**.
3. **Đo lường chuẩn (Tracking)**:
   - Nếu có **Bridge Page / Landing Page** (khuyến nghị để scale): bắt buộc chạy **Pixel + CAPI song song**, có `event_id` deduplication (≥90%), hướng tới **EMQ ≥ 8.0** (dưới 6.0 là Critical), và gắn **UTM + Shopee SubID**.
   - Nếu chạy **Direct Link Shopee** (test nhanh giai đoạn đầu): không thể gắn Pixel của mình lên trang checkout Shopee → dùng `OUTCOME_TRAFFIC` (`LINK_CLICKS`) hoặc `OUTCOME_ENGAGEMENT` (kéo inbox/comment gửi link) kết hợp **Shopee SubID** bắt buộc để truy vết đơn hàng.
4. **Cấu trúc & Máy học**: Không chia nhỏ ngân sách gây **Learning Limited** (>30% ad set bị kẹt là phải gộp) và **Audience Overlap** (>40% là tự đấu giá với chính mình). Ngân sách tối thiểu nên đạt **≥5× target CPA/ngày/ad set** (hoặc đủ lượng click/sự kiện tối ưu). Không chỉnh sửa lớn khi đang trong giai đoạn máy học (~50 sự kiện/tuần).
5. **Kỷ luật Creative (Andromeda)**: Meta đã bỏ giới hạn <20% chữ trên ảnh, nhưng Creative là đòn bẩy target mạnh nhất. Không nhân bản ảnh đổi màu nhỏ; hãy đa dạng hóa theo **Concept tâm lý × Định dạng (Video 9:16 Reels, 4:5 Feed, Ảnh/Carousel)**. Nếu **CTR giảm >20% trong 14 ngày kèm Frequency >3.0** → Ad Fatigue, thay creative ngay.
6. **Tuân thủ chính sách Meta trước khi lên cam**: Mọi bài viết, kịch bản video, hình ảnh và link đích đều phải qua bước kiểm tra chính sách (không cam kết quá đà, không "Before–After" nhạy cảm, không nhắm trực tiếp vào khuyết điểm cá nhân, không vi phạm bản quyền/logo, khai báo Special Ad Category nếu liên quan).

---

## Khi nào đọc file tham chiếu nào? (Progressive Disclosure)

Chỉ mở file liên quan trong `references/` đúng lúc cần để tiết kiệm ngữ cảnh:

| Nhu cầu người dùng | File tham chiếu cần đọc |
|---|---|
| Audit tài khoản, chấm Health Score (0–100), kiểm tra 46 hạng mục (Pixel/CAPI, Creative, Structure, Audience) | [references/audit-checks-scoring.md](references/audit-checks-scoring.md) |
| Đo lường AFF Shopee (Bridge Page vs Direct Link, Pixel + CAPI + EMQ, Shopee SubID, công thức Break-even CPA/ROAS & CBO/ABO) | [references/shopee-aff-tracking.md](references/shopee-aff-tracking.md) |
| Viết Ad Copy, lên kịch bản Video 9:16 (Hook 0–3s), gợi ý Visual/Carousel & kiểm tra chính sách Meta | [references/copy-creative-policy.md](references/copy-creative-policy.md) |
| Thao tác tạo chiến dịch, tải ảnh, lấy preview, kéo báo cáo, sửa lỗi trực tiếp qua Meta Ads MCP | [references/mcp-playbook.md](references/mcp-playbook.md) |

---

## Quy trình 5 chế độ làm việc (Workflow Router)

Xác định người dùng đang ở bước nào và chạy đúng luồng:

### Luồng A — Lên chiến dịch AFF Shopee mới từ đầu (End-to-End)

1. **Thu thập đầu vào tối thiểu** (nếu thiếu thì hỏi gọn trong 1 lượt):
   - Sản phẩm Shopee (tên, giá bán, % hoa hồng dự kiến — hoa hồng cơ bản + XTRA, USP nổi bật).
   - Loại link đích: **Link Shopee trực tiếp** (kèm SubID) hay **Bridge Page / Landing Page** có gắn Pixel.
   - Ngân sách test dự kiến (tổng hoặc mỗi ngày, đơn vị tiền tệ tài khoản) & khu vực chạy (mặc định: Việt Nam `VN`).
   - Tài nguyên đã có: Video tự quay / ảnh sản phẩm / Fanpage.
2. **Tính bài toán hòa vốn (Unit Economics)** theo [references/shopee-aff-tracking.md](references/shopee-aff-tracking.md):
   - Tính `Hoa hồng/đơn`, `Break-even CPA`, `Break-even CPC (Cost/Outbound Click)` ở các mức CVR Shopee giả định (2%, 3%, 5%) để người mới biết ngưỡng dừng lỗ trước khi tiêu tiền.
3. **Thiết kế cấu trúc chiến dịch (ODAX)** & chọn **CBO vs ABO**:
   - Đặt tên chuẩn: `META_[Objective]_[SanPham/Niche]_[Audience]_[Geo]_[YYYYMM]`.
   - Khuyến nghị người mới: **1 Campaign + 1 Ad Set (Broad / Advantage+ hoặc tệp rộng VN 18–45+) + 3–5 Creative khác concept** để Meta tự dồn tiền cho video/ảnh thắng mà không bị xé nhỏ ngân sách gây Learning Limited.
   - Quy tắc **ABO vs CBO**: Dùng **ABO** khi muốn ép tiền test đều từng nhóm đối tượng/sản phẩm khác nhau ở ngân sách nhỏ; dùng **CBO** khi gom nhiều creative vào 1 nhóm hoặc khi đã có nhóm thắng cần scale.
4. **Sáng tạo Ad Copy + Kịch bản Video/Visual + Lọc chính sách Meta** theo [references/copy-creative-policy.md](references/copy-creative-policy.md):
   - Viết 2–3 góc tiếp cận khác nhau (Nỗi đau/Giải pháp, Review chân thực/Unboxing, Săn deal/So sánh giá trị).
   - Nếu người dùng tự quay video: xuất kịch bản **9:16 (15–30s)** chia rõ mốc `0–3s Hook`, `3–15s Demo`, `15–25s Bằng chứng`, `25–30s CTA` + lưu ý text overlay & vùng an toàn Reels.
   - Chạy **Checklist chính sách Meta** và cảnh báo/sửa ngay các từ ngữ hoặc khung hình có nguy cơ bị từ chối.
5. **Triển khai trực tiếp qua Meta Ads MCP** theo [references/mcp-playbook.md](references/mcp-playbook.md):
   - Kiểm tra tài khoản (`ads_get_ad_accounts`: xác minh `is_ads_mcp_enabled`, `is_queryable`, `has_payment_method`, `currency`, `min_daily_budget_cents`) và Fanpage (`ads_get_ad_account_pages`).
   - **PAUSE 1 (Xác nhận trước khi tạo)**: Tóm tắt Tài khoản, Fanpage, Ngân sách (quy đổi đúng đơn vị tiền tệ tài khoản), Targeting, Link đích (đã gắn UTM/SubID), Ad Copy, CTA để người dùng chốt.
   - Tạo lần lượt: Upload media (`ads_creative_upload_image` bằng public URL) → `ads_create_campaign` (`buying_type: "AUCTION"`) → `ads_create_ad_set` (`targeting` là JSON string) → `ads_create_creative` (tham số phẳng) → `ads_create_ad` (`creative` là JSON string) → `ads_get_ad_preview`.
   - **PAUSE 2 (Xác nhận trước khi chạy thật)**: Gửi link `preview_url` + bảng tổng kết. Chỉ khi người dùng nói đồng ý chạy mới gọi `ads_activate_entity` theo thứ tự từ trên xuống: `campaign` → `ad_set` (có dấu gạch dưới) → từng `ad`.

### Luồng B — Kiểm toán (Audit) tài khoản & chấm điểm Health Score

Khi người dùng yêu cầu kiểm tra, audit hoặc chẩn đoán tụt hiệu quả:
1. Đọc **cả hai phần** chấm điểm và 46 tiêu chí trong [references/audit-checks-scoring.md](references/audit-checks-scoring.md).
2. Nếu có kết nối Meta Ads MCP, chủ động kéo dữ liệu thật qua `ads_get_ad_entities` (dùng đúng tên trường hợp lệ trong `references/mcp-playbook.md`, như `amount_spent`, `actions:link_click`, `video_play_actions`, `video_thruplay_watched_actions`, `frequency`, `ctr`, `cpc`, `cpm`, `purchase_roas`).
3. Đánh giá 4 trụ cột theo trọng số:
   - **Đo lường & Dữ liệu — Pixel/CAPI/EMQ (30%)** *(điều chỉnh `N/A` hợp lý nếu chạy Direct Link AFF Shopee, nhưng bắt buộc kiểm tra SubID/UTM và khuyến nghị lộ trình Bridge Page)*.
   - **Hiệu suất Creative & Ad Fatigue (30%)**: Hook Rate (3s), Thumb-Stop Rate, CTR, Frequency, độ đa dạng định dạng & UGC/Video 9:16.
   - **Cấu trúc tài khoản & Ngân sách (20%)**: Learning Limited (<30%), độ mảnh ngân sách, CBO/ABO, mục tiêu ODAX, phân bổ ngân sách so với CPA mục tiêu.
   - **Tệp khách hàng & Targeting (20%)**: Audience Overlap (<20% tốt, >40% lỗi), loại trừ người đã mua/chuyển đổi, độ mới Custom Audience & Broad/Advantage+.
4. Xuất báo cáo chuẩn: **Account Health Score (0–100)** + **Evidence Coverage (%)** (<60% ghi *Provisional*, không gắn hạng A–F) + **Quick Wins (≤15 phút)** + **Bảng điểm 4 trụ cột** + **Danh sách `UNKNOWN` cần bổ sung** + **Kế hoạch hành động (Ngay lập tức / Tuần này / Tháng này)**.

### Luồng C — Phân tích hiệu suất Creative & Tối ưu ngân sách (Daily/Weekly Check)

1. Kéo bảng điểm từng quảng cáo (`level: "ad"`, `sort: "amount_spent_descending"`, `date_preset: "last_7d"` hoặc `"last_14d"`).
2. Chẩn đoán nhanh theo cây quyết định:
   - **Hook Rate <25% hoặc Thumb-Stop Rate <20%**: 3 giây đầu yếu → thay Hook hình ảnh + tiêu đề mở đầu (giữ nguyên phần thân video nếu Hold Rate tốt).
   - **Hook Rate tốt (≥30%) nhưng CTR Link <0.8%**: Nội dung cuốn nhưng lời kêu gọi / ưu đãi / tính liên quan sản phẩm yếu → sửa phần giữa video, tăng bằng chứng sản phẩm & CTA rõ lợi ích.
   - **CTR tốt (≥1.5–2%) nhưng không ra đơn Shopee / ROAS thấp**: Kiểm tra trang sản phẩm Shopee (giá, đánh giá sao, phí ship, mã giảm giá, tồn kho), tốc độ tải Bridge Page, hoặc kiểm tra xem traffic có phải click rác không (chuyển từ `LINK_CLICKS` sang `LANDING_PAGE_VIEWS`/Bridge Page Conversion).
   - **Frequency >3.0 (prospecting) và CTR giảm >20% trong 14 ngày**: Xác nhận **Ad Fatigue** → thêm concept mới, không chỉnh sửa vặt bài đang chạy.
3. Đối chiếu **CPA / Cost per Outbound Click / ROAS hoa hồng thực tế** với mức Break-even đã tính. Chỉ tắt ad thua lỗ rõ ràng (ăn nhiều ngân sách + CTR thấp nhất + CPC cao nhất sau khi đã có đủ mẫu hiển thị/click); không tắt vội ad mới chi ít tiền.

### Luồng D — Chỉ viết Ad Copy + Kịch bản Video/Visual + Duyệt chính sách

Đọc [references/copy-creative-policy.md](references/copy-creative-policy.md) và trả ra trọn bộ sẵn sàng quay/dựng/đăng, kèm báo cáo lọc chính sách Meta.

### Luồng E — Gỡ lỗi Meta Ads MCP / Tài khoản / Payment / Review

Đọc phần Troubleshooting trong [references/mcp-playbook.md](references/mcp-playbook.md) (lỗi socket, lỗi INTERNAL không retry mù, lỗi VALIDATION field name, upload ảnh cục bộ, tài khoản bị hạn chế quảng cáo, chưa có phương thức thanh toán).

---

## Bảng chuẩn chỉ số nhanh (Benchmarks tham khảo)

| Chỉ số | Tốt (Good) | Xuất sắc (Great) | Cảnh báo (Warning/Action) |
|---|---|---|---|
| **Hook Rate (3s Video Views / Impressions)** | 30–40% | ≥50% | <25% (Sửa 3 giây đầu) |
| **Thumb-Stop Rate** | 25–35% | ≥40% | <20% |
| **CTR (Link / Outbound Clicks)** | 1–2% | ≥3% | <0.8% |
| **Frequency (Prospecting — 7 ngày)** | 1.5–2.5 | 1.0–1.5 | >3.0–3.5 (Nguy cơ Ad Fatigue) |
| **Frequency (Retargeting — 7 ngày)** | 3.0–6.0 | 2.0–3.0 | >8.0–10.0 |
| **Event Match Quality (EMQ — khi dùng Bridge Page)** | ≥8.0 | ≥9.0 | <6.0 (Critical) |
| **Event Deduplication (Pixel + CAPI)** | ≥90% | ≥95% | <90% hoặc thiếu `event_id` |
| **Learning Limited (% Ad Sets)** | <20% | 0% | ≥30% (Phải gộp nhóm) |
| **Audience Overlap** | <20% | <10% | >30–40% (Tự cạnh tranh) |
| **ROAS thực tế AFF Shopee (Hoa hồng / Chi phí Ads)** | 1.5x–2.5x | ≥3.0x | <1.2x (Rủi ro lỗ sau hủy/hoàn đơn) |

> **Lưu ý thị trường Việt Nam**: CPM và CPC tại Việt Nam thường thấp hơn nhiều so với thị trường US/EU (mức tham khảo $8–$15 CPM trong tài liệu gốc áp dụng cho US/EU). Vì vậy với AFF Shopee tại VN, **luôn lấy Break-even CPC & ROAS hoa hồng thực tế của chính sản phẩm làm chuẩn quyết định**, thay vì áp cứng mốc USD.
