# Báo cáo chất lượng

Kết luận: prototype dùng được để thử tích hợp và xem từ xa. CHƯA đạt mức chân thực khi nhìn gần. Độ giống ảnh gốc CHƯA đo được vì thiếu ảnh gốc.

![Bảng so sánh](../outputs/comparison/board.jpg)

## Bảng đánh giá 10 tiêu chí

| Tiêu chí | Kết quả | Loại đánh giá |
|---|---|---|
| 1. Giống khuôn mặt | Chính diện 0,66; chếch trái 0,30; chếch phải 0,40; chỉ hình khối 0,17 (ngưỡng 0,363) | Mô hình AI (SFace), so với ảnh AI |
| 2. Hình học khuôn mặt | Có khối mắt, mũi, môi, kính; đầu mũi gồ ghề | Bằng mắt |
| 3. Tóc | Đúng kiểu; sợi thành mảng cứng, viền lởm chởm | Bằng mắt |
| 4. Tỷ lệ cơ thể | Chồng khớp hình bóng: trước 0,90; sau 0,90; nghiêng 0,75 | Định lượng (IoU) |
| 5. Trang phục | Lệch màu trung vị ΔE 3,0 / 3,0 / 4,5 | Định lượng |
| 6. Nhất quán đa góc | Một mesh nên xoay không đổi hình; có vệt chuyển màu giữa các ảnh | Bằng mắt |
| 7. Chất lượng lưới | Lưới gốc kín; bản cuối là 2 mảnh chồng ở cổ, không còn kín, topology chưa sạch | Hình học |
| 8. Texture | 4096 px; 62,9% thấy trong ảnh, 10,3% lấy đối xứng, 26,8% nội suy | Định lượng |
| 9. Sẵn sàng hoạt hình | 17 xương, 2 clip; chưa có ngón tay, biểu cảm; sườn và hông lộ mép vá khi giơ tay | Bằng mắt |
| 10. Trình duyệt | 146.757 tam giác, 9,8 MB, không lỗi. 4 đến 8 hình/giây trên máy KHÔNG có GPU; chưa đo điện thoại thật | Định lượng |

## Đọc số liệu cho đúng
- Điểm khuôn mặt chính diện cao chủ yếu vì ảnh cận mặt được chiếu thẳng lên bề mặt. Điểm "chỉ hình khối" 0,17 mới phản ánh hình học, và nó thấp. SFace cũng không được huấn luyện cho ảnh không màu.
- Điểm khuôn mặt dao động tới khoảng 0,1 giữa các lần chạy gần giống nhau, vì nhiễu render. Không dùng để kết luận khác biệt nhỏ.
- So với bản 1 (chỉ thân): điểm chính diện giảm từ 0,80 xuống 0,66 và khớp hình bóng nghiêng giảm từ 0,78 xuống 0,75, đổi lại khuôn mặt có khối thật. Bản 1 chỉ là ảnh dán lên mặt phẳng.

## Lỗi còn lại, theo thứ tự nên sửa
1. Gọng kính bị đôi: kính 3D lệch vài pixel so với kính trong ảnh. Nên dựng kính thành vật thể riêng.
2. Tóc lởm chởm: thay bằng dải tóc (hair cards) trong Blender.
3. Mảng sáng ở tay áo trái, vệt màu dọc chân.
4. Tay dính thân từ đầu vào: cần ảnh tư thế chữ A, hai tay tách khỏi người.
5. Chưa retopology, chưa có vật liệu da PBR.

## Bước tiếp theo có tác động lớn nhất
1. Bổ sung ảnh gốc `face_identity_original.png`.
2. Tạo lại bộ ảnh: tư thế chữ A, mỗi góc một file từ 1024 px, KHÔNG đeo kính, có góc nghiêng phải.
3. Chạy PSHuman, TRELLIS.2 bằng tài khoản Hugging Face miễn phí để đối chứng.
