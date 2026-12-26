# Nhật ký thử nghiệm (26/12/2026, giờ Việt Nam)

Bản máy đọc: `outputs/runs.jsonl`, gồm cả lần lỗi.

| # | Thử nghiệm | Kết quả | Bài học |
|---|---|---|---|
| 1 | PSHuman, ZeroGPU ẩn danh | Lỗi: xin 140 giây GPU, vượt trần | Cần tài khoản Hugging Face |
| 2 | TRELLIS.2, ZeroGPU ẩn danh | Lỗi: hết lượt | Như trên |
| 3 | Hunyuan3D-2mv, ZeroGPU ẩn danh | Lỗi: hết lượt | Chuyển sang CPU |
| 4 | LHM++, ZeroGPU ẩn danh | Lỗi trong script của mình: file chuyển động mẫu nằm trên máy chủ. CHƯA SỬA | Cần tải file chuyển động về trước |
| 5 | Hunyuan3D CPU, transformers 5.x | Lỗi tên trọng số | Dùng 4.57.1 |
| 6 | Hunyuan3D CPU, giải mã bf16 | Lỗi ở bước dựng lưới | Giải mã bằng float32 |
| 7 | Hunyuan3D CPU, thân 380³ | Thành công: 220.234 mặt, lưới kín | Tuyến không cần GPU khả thi |
| 8 | Chiếu màu bản 1 | Màu quần lem vào tay áo; mặt không có khối | Mặt quá nhỏ trong ảnh toàn thân |
| 9 | Đầu riêng từ ảnh cận, 256³ | Thành công: có kính, mũi, môi, lọn tóc | Tạo riêng đầu là cải tiến lớn nhất |
| 10 | Ghép đầu, màu theo bộ phận | 4 vòng sửa mới liền cổ | Ảnh đầu dính vai tạo vành thừa |
| 11 | Gắn xương bản 1 | Hỏng: tay dính đùi, kéo giãn cả hông | Luôn phải thử tư thế, đứng yên không lộ lỗi |
| 12 | Cắt 788 mặt nối, vá hai bên | Tay, chân cử động độc lập | Lần sau dùng ảnh tư thế chữ A |

HumanLift: chưa chạy. Đề bài yêu cầu thử trước, nhưng không có GPU và trọng số khoảng 65,6 GB, nên đã đổi thứ tự.
