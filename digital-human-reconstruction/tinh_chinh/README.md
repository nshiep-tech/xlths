# Tự nắn mô hình theo ảnh

`du_lieu.py` gom dữ liệu, `nan.py` giải ngược có đạo hàm (PyTorch), `dong_goi.py` gói cho Kaggle. `body/xuat.py` tự lấy `nan.npz`.

Sai lệch viền trung bình trên 20% viền giữ lại (mm), trước → sau: trước 3,79 → 2,19; nghiêng 1,42 → 1,00; sau 6,73 → 1,99; tay nghiêng 3,43 → 1,91. Đo khi cho tư thế riêng từng ảnh. Đo bằng `kiem.py` với một tư thế chung thì gần như không đổi.

Bản Kaggle đầu tiên (14 cấu hình, chưa phạt giãn da) khớp viền nhưng làm méo ngón tay và ngực nên không dùng. Bản đang dùng chạy trên CPU 200 vòng, có phạt giãn da và giữ nguyên ngón tay.
