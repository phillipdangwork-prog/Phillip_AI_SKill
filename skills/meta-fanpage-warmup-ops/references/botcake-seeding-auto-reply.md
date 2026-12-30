# Playbook Cài Đặt Botcake.io (Free) & Kịch Bản Seeding Chốt Đơn AFF Shopee

Hướng dẫn thực chiến từng bước thiết lập **Botcake.io** (Gói Starter Free 500.000 tin tự động/tháng) để vừa chốt khách tự động 24/7, vừa bảo vệ Fanpage khỏi bộ lọc Spam của Meta và nạn đối thủ cướp khách.

---

## 1. Hướng Dẫn Cài Đặt Botcake.io Trong 10 Phút (Chuẩn AFF Shopee)

### Bước 1 — Kết nối Fanpage & Cấp đủ quyền chuẩn Meta
1. Đăng nhập `https://botcake.io/vi` bằng tài khoản Facebook có quyền Quản trị Fanpage.
2. Chọn Fanpage cần kích hoạt → Đồng ý cấp đầy đủ quyền quản lý tin nhắn và bình luận từ popup chính thức của Facebook *(không tắt bớt quyền kẻo lỗi không gửi được tin nhắn từ bình luận)*.
3. Trên Fanpage Facebook: vào **Cài đặt Trang → Nhắn tin nâng cao (Advanced Messaging)**, kiểm tra `Botcake` đã nằm ở mục **Connected Apps (Ứng dụng đã kết nối)**.

### Bước 2 — Cài đặt "Tự Động Trả Lời Bình Luận & Gửi Inbox" (`Comment Growth Tool / Luật Bình Luận`)
Vào menu **Công cụ tăng trưởng (Growth Tools) / Cài đặt bình luận** trên Botcake.io và tạo quy tắc mới:

1. **Phạm vi áp dụng**:
   - Nếu chạy **1 sản phẩm chuyên biệt trên 1 bài Post ID**: Chọn **Bài viết cụ thể** (nhập đúng Post ID của bài chạy Ads để gửi đúng link sản phẩm đó!).
   - Nếu chạy bài tổng hợp / Mini-store: Có thể cài quy tắc chung cho toàn Page dẫn về trang Mini-store.
2. **Bộ lọc điều kiện kích hoạt**:
   - Bật: *"Không trả lời bình luận của chính Trang"* và *"Chỉ tự động inbox tối đa 1 lần / khách / bài viết"* (tránh làm phiền khi khách tag nhiều bạn bè).
   - Loại trừ bình luận tiêu cực: Không gửi link mua hàng tự động nếu bình luận chứa từ khóa phàn nàn (*"lừa đảo", "hỏng", "kém", "tệ", "bom"*) → để người thật vào xử lý khéo léo.
3. **Cấu hình Trả lời Bình luận Công khai (Bắt buộc nhập ≥ 5–6 mẫu xoay vòng, KHÔNG CHỨA LINK)**:
   Nhập 6 câu khác nhau để Botcake bốc ngẫu nhiên mỗi lần trả lời:
   - *Mẫu 1*: `"Dạ chào {{full_name}}, mình vừa gửi thông tin chi tiết kèm ưu đãi chính hãng vào tin nhắn riêng cho bạn rồi ạ, bạn mở Messenger xem nhé!"`
   - *Mẫu 2*: `"{{full_name}} ơi, Page đã nhắn link gian hàng chuẩn kèm mã freeship vào hộp thư cho mình rồi nha, bạn kiểm tra giúp Page nhé!"`
   - *Mẫu 3*: `"Cảm ơn {{full_name}} đã quan tâm ạ! Mình gửi sẵn thông tin sản phẩm và chỗ lấy voucher trong Messenger của bạn rồi đó ạ."`
   - *Mẫu 4*: `"Dạ {{full_name}} check tin nhắn chờ / hộp thư Messenger nha, Page vừa gửi đúng link gian hàng chính hãng sang cho bạn rồi ạ!"`
   - *Mẫu 5*: `"Mình nhắn chi tiết ưu đãi hôm nay qua inbox cho {{full_name}} rồi nhé, cần hỏi thêm gì bạn cứ nhắn lại trong khung chat nha!"`
   - *Mẫu 6*: `"Dạ có ngay ạ! {{full_name}} mở tin nhắn Messenger giúp Page nhé, mình gửi sẵn thông tin chi tiết ở trỏng rồi ạ."`

4. **Cấu hình Tin nhắn Tự động gửi vào Inbox (`Private Reply` — Kèm Nút bấm gắn SubID)**:
   > **Lưu ý kỹ thuật Meta API**: Với tin nhắn đầu tiên bắn tự động từ sự kiện khách bình luận (`Private Reply`), Meta cho phép gửi văn bản hoặc thẻ có **Nút bấm (Button)**. Khi khách bấm nút URL hoặc nhắn lại 1 câu, cửa sổ 24h mở hoàn toàn!
   - **Nội dung tin nhắn Inbox mẫu (Gọn, rõ quyền lợi, không rườm rà)**:
     ```text
     Chào {{full_name}} 👋 Cảm ơn bạn đã hỏi thông tin [Tên Sản Phẩm]!

     ✅ Hàng chuẩn gian hàng [Tên Shop - Shopee Mall / Yêu Thích+] ([4.9★])
     🎁 Giá ưu đãi hôm nay chỉ khoảng [Giá bán]đ (nhớ bấm lưu mã Freeship & Voucher giảm thêm trước khi đặt nhé).

     👇 Bấm nút bên dưới để xem chi tiết & mở thẳng gian hàng chính hãng trên Shopee ạ:
     ```
   - **Cấu hình Nút bấm (Button — Mở trang web)**:
     - Nhãn nút: `👉 Xem ưu đãi trên Shopee Mall` (hoặc `👉 Xem chi tiết & lấy Voucher`)
     - URL đích *(ưu tiên số 1 là Bridge Page để bắn thêm sự kiện Pixel+CAPI; nếu chưa có Bridge Page thì dùng link Shopee `an_redir`)*:
       `https://<ten-mien-bridge-page>/?utm_source=fb_inbox&utm_medium=botcake&utm_campaign=<ten_chien_dich>&utm_term=auto_reply&utm_content=<ma_bai_post>`

### Bước 3 — Cài đặt "Tự Động Ẩn Bình Luận" (Chống Cướp Khách & Chống Rác)
Trên Botcake.io (mục **Tự động ẩn bình luận**):
- [ ] **Tự động ẩn bình luận chứa Số điện thoại**: **BẬT** *(tránh đối thủ quét SĐT khách của bạn gọi lừa giao hàng COD giả!)*.
- [ ] **Tự động ẩn bình luận chứa Link / Từ khóa đối thủ**: **BẬT** cho danh sách từ khóa:
  `http`, `https`, `shopee.vn`, `s.shopee`, `shp.ee`, `lazada`, `tiktok.com`, `bit.ly`, `tinyurl`, `ib mình có hàng rẻ hơn`, `liên hệ zalo`.
  *(Hệ thống Botcake chỉ ẩn bình luận của người lạ đối với khách khác, người viết bình luận đó vẫn tưởng bình luận đang hiện nên họ không biết để đổi nick khác phá tiếp!).*

---

## 2. Công Thức 6 Bình Luận Seeding Mở Hàng Tự Nhiên (Gom Social Proof Theo Post ID)

Trước khi đẩy ngân sách lớn cho một bài quảng cáo mới, hãy dùng **1 bài đăng/quảng cáo gốc (`Use Existing Post / Post ID`)** và thả 4–6 bình luận đối thoại thật đời thường (cách nhau vài chục phút, giọng văn tự nhiên, **không khen giả trân kiểu văn mẫu**):

1. **Bình luận 1 (Khách hỏi đúng băn khoăn lớn nhất về chất lượng)**:
   - *Nick khách A*: `"Cái này khớp xoay có chắc không shop hay dùng vài bữa lại lỏng lẻo như mấy loại nhựa rẻ ngoài chợ vậy?"`
   - *Page trả lời tay*: `"Dạ bản này khớp nối làm bằng inox 304 dày dặn kèm khóa chốt đôi của gian hàng chính hãng [Tên hãng], bảo hành 12 tháng nên đầm tay lắm ạ. Mình gửi video quay cận khớp nối kèm link gian hàng Mall trong inbox bạn xem thử nha!"`
2. **Bình luận 2 (Người đã mua chia sẻ trải nghiệm thật — có 1 chi tiết đời thường)**:
   - *Nick khách B*: `"Mình mới đặt đợt sale tuần trước giao về Hà Nội mất 2 ngày. Khá bất ngờ vì cầm nặng tay phết, vắt kiệt nước thật, mỗi tội thùng hơi gọn nên phòng rộng trên 80m2 thì thay nước 2 lần nhé."` *(Khen thật kèm 1 chi tiết nhỏ vô hại làm độ tin cậy tăng gấp 3 lần!)*
3. **Bình luận 3 (Khách hỏi xin link / hỏi giá — tạo hiệu ứng đám đông đang mua)**:
   - *Nick khách C*: `"Cho mình xin link đặt chính hãng với, nãy tìm trên sàn thấy nhiều shop nhái quá chả biết đâu là shop chuẩn."`
   - *Page trả lời*: `"Dạ mình gửi đúng link gian hàng Shopee Mall chính hãng qua Messenger cho bạn rồi ạ, bạn bấm từ đó vào là chuẩn 100% không sợ nhầm shop nhái nhé!"`
4. **Bình luận 4 (Tag người thân — kích thích thuật toán Meta đánh giá bài viết hấp dẫn)**:
   - *Nick khách D*: `"@Tên_Người_Quen nhìn gọn chưa này, mua 1 bộ để ban công đỡ phải vắt tay đau lưng."`

> **Mẹo vàng gom Social Proof (`Post ID`)**:
> Khi nhân nhóm quảng cáo mới hoặc sang chiến dịch Scale bên `fb-ads-shopee-aff`, luôn chọn **Sử dụng bài viết có sẵn (Nhập ID bài viết)** thay vì tạo bài mới tinh từ đầu — toàn bộ lượt Like, Bình luận Seeding và Bình luận khách thật sẽ được cộng dồn, giúp **CTR tăng 15%–30% và CPM rẻ hơn rõ rệt**!
