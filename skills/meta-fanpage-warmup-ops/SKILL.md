---
name: meta-fanpage-warmup-ops
description: >-
  Quy trình lập, định vị và nuôi ấm Fanpage 7 ngày an toàn cho Shopee Affiliate
  (Paid Ads & Reels Organic), quản trị bình luận Seeding chốt đơn tự nhiên,
  thiết lập kịch bản Chatbot miễn phí trên Botcake.io (Tự động trả lời comment
  xoay vòng chống spam + Tự động nhắn Inbox thẻ nút bấm gửi link Bridge
  Page/Shopee gắn SubID riêng + Tự động ẩn bình luận đối thủ cướp khách), và kỷ
  luật vệ sinh 3 tầng (Via/Profile × Fanpage × BM/TKQC) phòng tránh hạn chế
  quảng cáo cho người mới lẫn khi scale. Dùng skill này khi người dùng muốn tạo
  hoặc nuôi Fanpage chạy AFF Shopee, viết comment seeding bài Ads, cài auto-reply
  comment/inbox trên Botcake.io, ẩn comment bẩn hoặc kiểm tra an toàn chống khóa
  Page/tài khoản Meta.
metadata:
  version: 1.0.0
  category: social-ops-automation
  domain: meta-fanpage-botcake-shopee-affiliate
  language: vi
  sources: "Phillip_AI_SKill/fb-ads-shopee-aff, Phillip_AI_SKill/bridge-page-builder, botcake.io"
---

# Meta Fanpage Warmup & Botcake Ops cho Shopee Affiliate (Nuôi Page · Seeding · Auto-Inbox · Anti-Ban)

Skill vận hành hạ tầng Fanpage giúp bạn **giữ Page sống khỏe khi cắn tiền Ads, khóa chặt tệp khách bình luận không để lọt vào tay đối thủ, và tự động hóa 100% khâu gửi link Shopee qua Botcake.io (gói Free 500k tin/tháng)** mà không dính bộ lọc Spam của Meta.

## Nguyên tắc cốt lõi (Hard Rules — Không bao giờ vi phạm)

1. **Định vị đúng vai trò — Tuyệt đối không mạo danh Shopee hoặc Nhãn hàng**:
   - **Cấm** đặt tên Fanpage có chữ *"Shopee"*, *"Shopee Mall"*, hoặc nhái tên Official Store của hãng; **cấm** dùng logo Shopee/hãng làm Avatar Page (vi phạm *Impersonation / Brand Infringement* → khóa Page vĩnh viễn không kháng được).
   - Luôn định vị Page theo 1 trong 3 mô hình an toàn, chuyển đổi cao: **KOC/Reviewer chia sẻ trải nghiệm thật**, **Chuyên trang Mẹo & Chọn đồ tốt theo ngách** (VD: *Góc Nhà Gọn*, *Bếp Nhàn Tênh*), hoặc **Tạp chí Săn Deal Chính Hãng**.
2. **Không cắm Ads chuyển đổi ngay trên Fanpage trắng vừa tạo được 5 phút**:
   - Fanpage mới lập phải hoàn thiện **100% hồ sơ nhận diện**, phân quyền tách biệt và chạy **lộ trình làm ấm (Warmup)** có bài đăng/Reels tự nhiên trước khi đẩy ngân sách Paid Ads lớn.
3. **Chống bộ lọc Spam Link bằng Botcake.io + Bridge Page**:
   - **Tuyệt đối không** cho Page trả lời hàng chục comment liên tiếp bằng cùng 1 câu giống hệt kèm link rút gọn `s.shopee.vn` trần — thuật toán *Community Standards Spam* của Meta sẽ xóa bình luận, bóp phân phối Ads hoặc chặn tính năng nhắn tin của Page.
   - **Chuẩn bắt buộc trên Botcake.io**:
     - Ở ngoài **Comment công khai**: Xoay vòng ngẫu nhiên **≥ 5 mẫu câu trả lời khác nhau ( không chứa link trần )**, nhẹ nhàng báo khách kiểm tra tin nhắn chờ/Messenger.
     - Ở trong **Inbox (Private Reply)**: Gửi **Thẻ Nút Bấm (Button Card)** dẫn sang **Bridge Page domain riêng** (ưu tiên số 1) hoặc link Shopee chuẩn đã gắn **`sub_id4=fb_inbox`** để khách chạm nút mở mượt mà.
4. **Tách riêng `SubID` cho luồng Comment/Inbox để đo đúng tiền**:
   - Link gắn trong Botcake Inbox bắt buộc mang `utm_source=fb_inbox` (hoặc `sub_id4=fb_inbox`, `sub_id3=<ma_bai_post>`), còn link ghim ở bình luận đầu tiên của Page (nếu có) mang `utm_source=fb_cmt` (`sub_id4=fb_cmt`). Nhờ vậy, `shopee-aff-pnl-tracker` sẽ bóc tách chính xác bao nhiêu đơn đến từ nút CTA quảng cáo và bao nhiêu đơn được Botcake "vớt" thêm từ bình luận!
5. **Cách ly rủi ro Quản trị viên (Admin Role Isolation)**:
   - Luôn có ít nhất **2 tài khoản Facebook thật (bật bảo mật 2 lớp 2FA)** giữ quyền Admin tối cao của Fanpage/BM: 1 **Via/Profile gốc sạch (Backup Admin — tuyệt đối không trực tiếp bấm thẻ/lên cam)** và 1 tài khoản vận hành quảng cáo hàng ngày. Nếu tài khoản lên cam bị checkpoint/hạn chế, Fanpage vẫn an toàn 100%.

---

## Khi nào đọc file tham chiếu nào? (Progressive Disclosure)

Chỉ mở file liên quan trong `references/` đúng bước đang thực hiện:

| Nhu cầu / Bước làm việc | Tài liệu cần đọc |
|---|---|
| Chọn mô hình Fanpage theo ngách, checklist tối ưu hồ sơ Page uy tín 100% & lịch trình nuôi ấm 7 ngày trước khi chạy Ads | [references/fanpage-setup-7day-warmup.md](references/fanpage-setup-7day-warmup.md) |
| Hướng dẫn cài đặt **Botcake.io** (Free) từng bước: Auto-reply comment xoay vòng, Auto-Inbox thẻ nút bấm gắn `SubID`, bộ từ khóa ẩn comment đối thủ & công thức 6 bình luận Seeding mở hàng | [references/botcake-seeding-auto-reply.md](references/botcake-seeding-auto-reply.md) |
| Vệ sinh an toàn 3 tầng (Via/Profile × Fanpage × BM/TKQC & Thẻ), nhịp tăng ngân sách an toàn & quy trình xử lý/kháng nghị khi bị hạn chế | [references/account-hygiene-anti-ban.md](references/account-hygiene-anti-ban.md) |

---

## Quy trình 4 chế độ làm việc (Workflow Router)

Xác định đúng giai đoạn của người dùng và chạy luồng tương ứng:

### Luồng A — Lập mới & Lên kế hoạch nuôi ấm Fanpage 7 ngày theo ngách

1. **Thu thập đầu vào nhanh** (nếu đã có ngách từ `shopee-product-research` thì kế thừa luôn):
   - Ngách sản phẩm chủ lực (VD: *Gia dụng & Nhà cửa*, *Làm đẹp & Chăm sóc cá nhân*, *Mẹ & Bé*, *Đồ công nghệ/Bàn làm việc*...).
   - Phong cách mong muốn: **Nhân vật KOC Review cá nhân** hay **Chuyên trang Mẹo & Đồ dùng thông minh**.
   - Fanpage đang là **Page mới lập 100%** hay **Page cũ mua lại / đổi tên**.
2. **Đọc [references/fanpage-setup-7day-warmup.md](references/fanpage-setup-7day-warmup.md)** và xuất trọn gói:
   - **3–5 gợi ý Tên Fanpage + Username (`@handle`) + Bio 150 ký tự** chuẩn uy tín, không dính bản quyền.
   - **Checklist thiết lập ban đầu + Phân quyền Admin dự phòng an toàn**.
   - **Bảng lịch trình 7 ngày làm ấm Page cụ thể theo đúng ngách đó** (mỗi ngày đăng bài/Reels gì, tương tác thế nào, ngày mấy bắt đầu mồi camp tương tác nhẹ 30k–50k/ngày, ngày mấy sẵn sàng lên chiến dịch chuyển đổi).

### Luồng B — Trọn bộ Seeding + Cài Botcake.io Auto-Reply/Inbox cho 1 Chiến dịch cụ thể

Khi người dùng chuẩn bị lên cam 1 sản phẩm (đã có *Product Brief* hoặc *Bridge Page*):
1. **Đọc [references/botcake-seeding-auto-reply.md](references/botcake-seeding-auto-reply.md)**.
2. Xuất **Bộ thực thi sẵn sàng Copy-Paste** cho đúng sản phẩm đó gồm 4 phần:
   - **Phần 1 — Bình luận ghim đầu bài của Page ( tùy chọn ) & 6 kịch bản Seeding đối thoại tự nhiên** (Hỏi độ bền/chất liệu → Người dùng cũ xác nhận → Hỏi chỗ lấy mã freeship → Page hướng dẫn nhẹ nhàng).
   - **Phần 2 — Cấu hình Luật Bình Luận trên Botcake.io**:
     - **6 câu trả lời Comment xoay vòng ngẫu nhiên** (có biến `{{full_name}}`, không trùng lặp, không chứa link trần).
     - **Nội dung tin nhắn Private Reply (Auto-Inbox)** kèm tiêu đề thẻ, mô tả ngắn ưu đãi và **Nút bấm mở URL** đã gắn sẵn `?utm_source=fb_inbox&utm_medium=botcake&utm_campaign=...&utm_content=...` để tự chuyển thành `sub_id1..4`.
   - **Phần 3 — Kịch bản tin nhắn nhắc nhẹ trong cửa sổ 24h** (nếu khách đã mở khung chat nhưng chưa bấm sang Shopee — tuân thủ chuẩn chính sách Messenger 24h).
   - **Phần 4 — Bộ từ khóa ẩn bình luận tự động trên Botcake.io** (chặn link `shopee.vn`, `s.shopee`, `lazada`, SĐT rác, từ khóa đối thủ cướp khách).

### Luồng C — Kiểm toán An toàn Page & Hạ tầng Tài khoản trước khi chạy / Scale (Pre-Launch Hygiene Audit)

Khi người dùng chuẩn bị cắm thẻ lên chiến dịch đầu tiên hoặc chuẩn bị đẩy ngân sách mùa Mega Sale:
1. Đọc [references/account-hygiene-anti-ban.md](references/account-hygiene-anti-ban.md).
2. Rà soát 12 điểm trọng yếu ở 3 tầng (**Via/Profile quản trị**, **Độ sạch & chất lượng Fanpage**, **BM / TKQC / Thẻ thanh toán / Xác minh tên miền Bridge Page**).
3. Xuất kết luận **`AN TOÀN LÊN CAM`** hoặc **`CẦN KHẮC PHỤC TRƯỚC KHI BẬT ADS`** kèm các bước sửa cụ thể trong 15 phút.

### Luồng D — Gỡ rối sự cố Fanpage (Bóp tương tác · Lỗi Botcake không bắn Inbox · Hạn chế quảng cáo)

Khi người dùng báo Page bị mất tương tác, Botcake trả lời comment nhưng không gửi được inbox, hoặc Page bị gắn cờ đỏ trong *Chất lượng tài khoản (Account Quality)*:
1. Tra cứu đúng nguyên nhân trong [references/botcake-seeding-auto-reply.md](references/botcake-seeding-auto-reply.md) (quyền *Advanced Messaging*, lỗi vượt giới hạn tần suất hoặc khách khóa nhận tin nhắn từ Page) và [references/account-hygiene-anti-ban.md](references/account-hygiene-anti-ban.md).
2. Hướng dẫn từng bước kiểm tra và kháng nghị chính thống, tuyệt đối không xúi dùng tut/trick vi phạm chính sách làm hỏng vĩnh viễn tài sản Page.

---

## Gói bàn giao chuẩn sang `fb-ads-shopee-aff` (Fanpage & Botcake Ready Handoff)

Sau khi thiết lập xong Page & Botcake cho chiến dịch, xuất khối tóm tắt này để nối mượt sang `fb-ads-shopee-aff`:

```markdown
## Fanpage & Botcake Ops Handoff — Sẵn sàng chạy chiến dịch
- **Fanpage sử dụng**: [Tên Page] | **Trạng thái chất lượng Page**: [Xanh / Không vi phạm] | **Admin dự phòng 2FA**: [Đã tách quyền]
- **Công cụ tự động hóa**: **Botcake.io (Gói Free)** — Đã bật *Auto-reply Comment xoay vòng (6 mẫu)* + *Auto-Inbox Button Card* + *Auto-hide link đối thủ/SĐT*
- **Link gắn trong Nút bấm Botcake Inbox (tách riêng SubID kênh Inbox)**:
  `https://<bridge-page-domain>/?utm_source=fb_inbox&utm_medium=botcake&utm_campaign=<ten_camp>&utm_content=<ma_post>`
  *(Ánh xạ tự động: `sub_id4 = fb_inbox` — đối soát riêng trên `shopee-aff-pnl-tracker`)*
- **Trạng thái Seeding bài Post ID**: Đã chuẩn bị 6 bình luận mở hàng tự nhiên (dùng Post ID có sẵn tương tác khi lên nhiều Ad Set để gom Social Proof).
```

---

## Bảng so sánh nhanh: Gửi Link Ở Đâu Tối Ưu & An Toàn Nhất?

| Vị trí đặt Link | Độ an toàn với Meta | Tỷ lệ chuyển đổi | Quy tắc bắt buộc |
|---|---|---|---|
| **1. Nút CTA chính của Quảng cáo (`Tìm hiểu thêm`) → Bridge Page** | 🟢 **Cao nhất** (Tên miền riêng đã xác minh) | 🟢 **Chủ lực (70–85% đơn)** | Dùng URL Parameters động của Meta truyền thẳng sang `sub_id1..5`. |
| **2. Nút bấm trong Tin nhắn Botcake Auto-Inbox → Bridge Page** | 🟢 **Rất an toàn** (Không lộ URL trần, gửi dạng `Private Reply` hợp lệ 1 lần) | 🟢 **Nguồn đơn vớt thêm +15–25%** | Gắn `utm_source=fb_inbox` (`sub_id4=fb_inbox`); chỉ gửi cho người vừa bình luận. |
| **3. Bình luận ghim đầu tiên của Page (1 lần duy nhất)** | 🟡 **Trung bình** (Tránh sửa đi sửa lại nhiều lần khi bài đang cắn tiền) | 🟡 **Hỗ trợ khách ngại mở Inbox** | Chỉ ghim **link Bridge Page** (không ghim link `s.shopee.vn` trần), gắn `utm_source=fb_cmt`. |
| **4. Bot trả lời link Shopee trần vào MỌI bình luận của khách** | 🔴 **Rất nguy hiểm** (Dễ dính Spam, xóa comment, chặn tính năng Page) | 🔴 **Kém & dễ mất Page** | **CẤM TUYỆT ĐỐI** — chỉ trả lời text xoay vòng mời khách mở hộp thư Messenger. |
