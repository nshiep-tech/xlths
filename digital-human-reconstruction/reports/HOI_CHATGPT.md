# Yêu cầu tư vấn: tái tạo nhân vật 3D giống ảnh mẫu

Gửi ChatGPT: hãy đóng vai kỹ sư trưởng về nhân vật 3D thời gian thực (Blender, glTF, Three.js) và phản biện kỹ thuật. Câu trả lời của bạn sẽ được đưa cho Claude Code để thực thi, nên cần cụ thể tới mức chạy được. Trả lời bằng tiếng Việt.

Hai ảnh đính kèm:
- Ảnh 1 `1_anh_mau.png`: bộ ảnh mẫu nhiều góc do ChatGPT tạo.
- Ảnh 2 `2_anh_chi_loi.jpg`: kết quả 3D hiện tại, các ô A đến H chỉ từng lỗi.

## 1. Mục tiêu
- Một nhân vật nữ trưởng thành, hư cấu, mặc đồ tập, làm người hướng dẫn trong ứng dụng phòng gym 3D chạy trên trình duyệt.
- Phải giống ảnh mẫu: khuôn mặt, tóc đen búi thấp có mái và hai lọn ôm mặt, kính tròn gọng mảnh, áo dài tay màu lavender, legging xám, giày trắng.
- Phải xoay 360 độ và tập được (squat, giơ tay, nâng tạ) mà không rách hay kéo giãn lưới.
- Chạy được trên Safari iPhone và Chrome.

## 2. Đã làm gì
1. Cắt ảnh mẫu, tách nền, đưa về cùng tỷ lệ.
2. Hunyuan3D-2mv turbo (5 bước, chạy CPU) tạo thân từ 3 góc: trước, trái, sau.
3. Chạy lại mô hình đó cho riêng đầu từ 2 ảnh cận: trước, trái. Ghép vào thân ở cổ.
4. Trải UV bằng xatlas, chiếu màu từ ảnh mẫu lên lưới, texture 4096.
5. Gắn 17 xương trong Blender, trọng số tính theo khoảng cách. Xuất GLB 146.757 tam giác, 9,8 MB.

## 3. Các lỗi

| # | Lỗi | Ô | Nguyên nhân | Độ chắc chắn |
|---|---|---|---|---|
| 1 | Tay dính đùi; cắt ra thì hở và lộ mép | F, G, H | Mô hình tạo một khối liền; trong ảnh mẫu tay áp sát đùi | Đã xác nhận: phải cắt 788 mặt nối |
| 2 | Tóc thành mảng cứng, viền lởm chởm | B, C | Tóc bị tạo thành khối đặc, không phải dải tóc trong suốt | Đã xác nhận |
| 3 | Mặt không giống khi lệch góc nhìn | B, C | Hình khối mặt sai, ảnh mặt chỉ được chiếu lên | Đã đo, xem mục 4 |
| 4 | Gọng kính bị đôi | B | Kính nằm trong khối mặt và nằm cả trong ảnh, hai cái lệch nhau | Đã xác nhận |
| 5 | Màu loang ở tay áo và dọc chân | E | Ảnh và lưới lệch vài pixel; các góc ảnh không khớp nhau hoàn toàn | Phần lớn là suy luận |
| 6 | Ánh sáng nằm chết trong màu da, áo | B, E | Lấy màu thẳng từ ảnh đã có bóng | Đã xác nhận |
| 7 | Không có ngón tay cử động, chớp mắt, khẩu hình | - | Lưới không có cấu trúc giải phẫu | Đã xác nhận |

## 4. Số liệu
- Khớp hình bóng với ảnh mẫu (IoU, tối đa 1): trước 0,90; sau 0,90; nghiêng trái 0,75.
- Giống khuôn mặt (SFace, ngưỡng cùng người 0,363): chính diện có màu 0,66; chếch trái 0,30; chếch phải 0,40; bỏ màu 0,17. Điểm chính diện cao chủ yếu do ảnh được chiếu lên. SFace không được huấn luyện cho ảnh không màu, và điểm dao động khoảng 0,1 do nhiễu render.
- Ngay trong ảnh mẫu, mặt chính diện so với mặt nghiêng chỉ 0,18. Có thể các góc không cùng một khuôn mặt, hoặc phép đo yếu ở góc 90 độ.
- Bề mặt màu: 63% thấy trong ảnh, 10% lấy đối xứng, 27% nội suy.
- Độ phân giải: cả bộ ảnh mẫu chỉ 1536 x 1024. Người đứng cao khoảng 664 pixel, mặt trong ảnh toàn thân khoảng 70 pixel, ảnh cận mặt khoảng 250 pixel bề ngang.

## 5. Điều kiện thực tế
- Máy chạy: Linux cloud, 4 nhân CPU có AMX, RAM 15 GB, KHÔNG có GPU. Có Blender 5.3.1 dạng `bpy`, PyTorch CPU.
- GPU miễn phí có thể dùng: Kaggle T4 16 GB (khoảng 30 giờ mỗi tuần), Hugging Face ZeroGPU khi đăng nhập (vài phút mỗi ngày).
- Claude Code viết mã và chạy Blender bằng script, xem được ảnh render, nhưng KHÔNG điêu khắc bằng tay như họa sĩ.
- Ưu tiên miễn phí, mã nguồn mở. Ứng dụng có thể thương mại hóa, nên phải nêu giấy phép của cả mã, trọng số và dữ liệu.
- Đã biết: HumanLift cần nền Wan2.1-14B khoảng 65,6 GB; PSHuman cần trên 40 GB VRAM; TRELLIS.2 cần từ 24 GB; LHM++ cần 8 GB nhưng trọng số phi thương mại; SMPL-X phi thương mại.
- Chưa có ảnh gốc khuôn mặt, chỉ có bộ ảnh AI.

## 6. Hướng Claude đang đề xuất, hãy phản biện
Bỏ cách đúc liền khối, lắp từ các phần riêng:
1. Cơ thể: mẫu người có sẵn topology sạch, ngón tay, mắt, miệng, xương (ứng viên: MPFB2/MakeHuman, chưa kiểm chứng trên máy này), chỉnh theo tỷ lệ đo từ ảnh.
2. Khuôn mặt: nắn mẫu theo 478 điểm mốc của ảnh cận mặt, sau đó mới phủ màu.
3. Tóc: hair cards có alpha. Kính, áo, quần, giày: vật thể riêng.

Lo ngại chính: nhân vật sẽ sạch và cử động tốt nhưng trông như nhân vật game, khuôn mặt có thể vẫn không giống ảnh mẫu.

## 7. Câu hỏi cần trả lời
1. Hướng ở mục 6 có đúng không? Nếu không, hướng nào tốt hơn trong đúng điều kiện ở mục 5? Chọn MỘT hướng chính và một hướng dự phòng.
2. Làm sao để khuôn mặt giống ảnh mẫu ở mọi góc, không chỉ chính diện? Nêu công cụ, mô hình nền, giấy phép và cách khớp.
3. Tạo tóc búi, mái thưa và hai lọn ôm mặt bằng script Blender như thế nào? Số dải tóc, texture alpha, cách tránh lỗi trong suốt trên iPhone?
4. Làm áo và legging tách khỏi cơ thể mà không xuyên nhau khi squat bằng cách nào?
5. Lấy màu da và vải không dính bóng từ ảnh bằng cách nào?
6. Nguyên nhân nào ở mục 3 bị chẩn đoán sai hoặc còn thiếu?
7. Mức giống nào là thực tế khi không có họa sĩ 3D? Nói thẳng, kể cả khi mục tiêu không đạt được. Nếu nên mua mẫu sẵn hoặc thuê họa sĩ cho một phần, hãy chỉ rõ phần nào.

## 8. Cách trả lời
- Đoạn đầu: kết luận và hướng chọn, tối đa 5 câu.
- Bảng các bước: việc làm, công cụ và phiên bản, đầu vào, đầu ra, tiêu chí đạt có thể đo hoặc nhìn thấy, điểm dừng nếu thất bại.
- Với mỗi lỗi 1 đến 7: cách xử lý cụ thể.
- Bảng giấy phép kèm liên kết chính thức.
- Ghi rõ điều nào chắc chắn, điều nào suy đoán. Không bịa tên công cụ, liên kết hay thông số. Không khẳng định "giống 95%".
- Không đề nghị vá tiếp mô hình hiện tại, trừ khi chứng minh được là tốt hơn làm lại.

## 9. Sau khi tư vấn: tạo lại bộ ảnh mẫu
Giữ đúng nhân vật trong Ảnh 1. Mỗi góc là MỘT ảnh riêng, độ phân giải cao nhất có thể, không ghép, không chữ.

Yêu cầu chung: cùng một khuôn mặt, kiểu tóc và trang phục ở mọi ảnh; nền xám trơn; ánh sáng phẳng, không bóng đổ; máy ảnh ngang tầm, ít méo phối cảnh; biểu cảm trung tính, miệng khép.

- Toàn thân, tư thế chữ A: tay dang khoảng 45 độ, ngón tay xòe nhẹ, hai chân cách nhau bằng vai. Các góc: trước, sau, nghiêng trái, nghiêng phải.
- Cận mặt KHÔNG đeo kính, tóc vén khỏi mặt: trước, chếch trái 45, chếch phải 45, nghiêng trái, nghiêng phải.
- Cận tóc: trước, nghiêng, sau, trên xuống.
- Riêng từng món: kính nhìn trước và nghiêng; giày nhìn nghiêng và trước.

Tạo ảnh cận mặt chính diện trước, chờ duyệt, rồi dùng chính ảnh đó làm chuẩn cho các ảnh còn lại.
