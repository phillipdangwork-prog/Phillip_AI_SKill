# Kỷ Luật Vệ Sinh 3 Tầng (Via · Fanpage · BM/TKQC) & Xử Lý Sự Cố Hạn Chế

Tài liệu tham chiếu giúp vận hành tài khoản quảng cáo bền vững, hạn chế tối đa tình trạng chết Page, khóa tính năng nhắn tin hoặc bất thường thanh toán.

---

## 1. Kiến Trúc Phòng Hộ 3 Tầng (3-Layer Asset Hygiene)

```text
[Tầng 1: Via / Profile Giữ Tài Sản (Backup Admin)]
   ├── Bật 2FA (App Authenticator), thông tin chính chủ, IP/Trình duyệt sạch cố định
   ├── Giữ quyền Full Admin của Business Portfolio (BM), Fanpage & Pixel
   └── TUYỆT ĐỐI KHÔNG trực tiếp bấm thêm thẻ thanh toán hay bấm Publish chiến dịch!
          │
          ▼ (Phân quyền sang)
[Tầng 2: Via / Profile Vận Hành Quảng Cáo Hàng Ngày (Operator)]
   ├── Giữ quyền Nhà quảng cáo / Biên tập trên Fanpage & Tài khoản quảng cáo
   ├── Thực hiện lên cam, chỉnh ngân sách, kết nối Botcake.io
   └── Nếu chẳng may dính Checkpoint / Hạn chế quyền QC -> Gỡ ra thay Via khác trong 2 phút, Page & Pixel vẫn nguyên vẹn!
          │
          ▼ (Đổ traffic về)
[Tầng 3: Tên Miền Bridge Page Đã Xác Minh + Botcake.io Đối Tác Chính Thức Meta]
   └── Tránh sạch lỗi rải link rút gọn Affiliate trực tiếp trên nền tảng Meta
```

---

## 2. Checklist 10 Điểm An Toàn Trước Khi Cắm Thẻ & Bật Chiến Dịch Mới

1. **Bảo mật 2 lớp (2FA)**: Toàn bộ tài khoản quản trị BM và Fanpage bắt buộc bật 2FA — thiếu 2FA rất dễ bị Meta khóa quyền chạy quảng cáo bất ngờ.
2. **Môi trường đăng nhập ổn định**: Không đăng nhập 1 nick lên cam trên nhiều IP lạ / VPN nước ngoài đổi liên tục trong ngày; nếu vừa đăng nhập thiết bị mới, ngâm tương tác tự nhiên **24–48h** trước khi bấm vào Trình quản lý quảng cáo hoặc thêm thẻ ngân hàng.
3. **Thẻ thanh toán sạch & đủ số dư**: Dùng thẻ Visa/Mastercard vật lý hoặc thẻ doanh nghiệp chính thống chưa từng gắn vào tài khoản nợ cước (bùng tiền); luôn để sẵn số dư lớn hơn ngưỡng thanh toán đầu tiên (40.000đ → 160.000đ → 550.000đ...) để không bị lỗi *Payment Failed* liên tiếp lúc đầu đời tài khoản.
4. **Nhịp tăng ngân sách từ tốn (Pacing)**:
   - Tài khoản mới / Fanpage mới: Ngày đầu chạy **100.000đ – 300.000đ/ngày**, thanh toán thành công 2–3 hóa đơn đầu rồi mới nâng dần **+25%–40%/lần mỗi 24–48h**. Không thốc thẳng từ 100k lên 5 triệu/ngày trong 1 cú sửa.
5. **Không tắt/bật hoặc sửa bài quảng cáo liên hoàn**: Gom mọi chỉnh sửa vào 1 lần trong ngày; tránh sửa URL đích của bài đang Active (muốn đổi link thì nhân bản Ad mới rồi tắt Ad cũ).
6. **Không gửi Broadcast Spam qua Botcake ngoài cửa sổ 24h**:
   - Luật vàng của Messenger: Chỉ tự động nhắn cho khách **vừa bình luận hoặc vừa nhắn tin trong vòng 24 giờ qua**. Tuyệt đối không dùng tính năng gửi tin hàng loạt (Broadcast) bắn link khuyến mãi trái phép cho danh sách khách cũ quá 24h nếu khách chưa bấm đăng ký nhận *Recurring Notifications (Thông báo định kỳ / Marketing Messages)* — vi phạm điều này là nguyên nhân số 1 khiến Fanpage bị khóa tính năng nhắn tin 7–30 ngày!

---

## 3. Bảng Chẩn Đoán & Gỡ Rối Nhanh Các Sự Cố Thường Gặp

| Sự cố gặp phải | Nguyên nhân phổ biến nhất | Cách khắc phục chuẩn |
|---|---|---|
| **Khách bình luận nhưng Botcake chỉ trả lời comment, KHÔNG bắn được Inbox** | 1) Quên cấp đủ quyền `pages_messaging` khi login Botcake; hoặc 2) Khách bình luận bằng **tài khoản Fanpage khác** (Meta không cho phép gửi Private Reply tới Page); hoặc 3) Bình luận chỉ có mỗi 1 nhãn dán (Sticker) ở một số định dạng Reels. | Vào Botcake bấm **Làm mới quyền (Refresh Permissions)**; kiểm tra `Cài đặt Trang → Nhắn tin nâng cao`; trong mẫu câu trả lời comment luôn kèm chữ *"nếu chưa thấy tin nhắn bạn chấm nhẹ 1 cái vào hộp thư Page nhé"*. |
| **Bấm link trong Messenger trên iPhone/Android bị mở trình duyệt lửng, không nhảy sang App Shopee** | Facebook Messenger In-App Browser đôi khi chặn deep-link trực tiếp `shopee://` nếu link không có chuẩn Universal Link. | Cho nút bấm trong Botcake dẫn sang **Bridge Page (`bridge-page-builder`)** hoặc dùng chuẩn link **`https://s.shopee.vn/an_redir?...`** — cả hai đều tương thích mượt với iOS/Android WebView. |
| **Fanpage vừa lên cam bị báo "Trang bị hạn chế quảng cáo" (`Page Restricted`)** | Hệ thống AI tự động quét nhầm Page mới lập lên cam gấp, hoặc Via cầm Page chưa xác minh danh tính. | Vào **Chất lượng tài khoản (`business.facebook.com/accountquality`)**: nếu nút **Yêu cầu xem xét lại** yêu cầu xác minh danh tính (CCCD/Hộ chiếu trùng tên/ngày sinh nick chính chủ), tải ảnh rõ nét 4 góc và gửi kháng nghị một lần gọn gàng (tỷ lệ về cho Page review sạch không vi phạm bản quyền rất cao, thường 24–72h). |
| **Bài Ads đang chạy ngon tự nhiên CPM vọt gấp đôi, bình luận tiêu cực xuất hiện** | Có khách phàn nàn giao chậm của vận chuyển hoặc đối thủ thả phẫn nộ/comment phá dưới bài Post ID. | Vào kiểm tra bình luận thật dưới bài: trả lời lịch sự giải đáp thắc mắc hợp lý, ẩn bình luận spam link bẩn qua Botcake; tuyệt đối không cãi tay đôi với khách dưới bài Ads. |
