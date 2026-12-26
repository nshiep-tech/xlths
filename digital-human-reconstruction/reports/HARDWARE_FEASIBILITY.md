# Khả năng chạy trên phần cứng hiện có

| Hạng mục | Đo được |
|---|---|
| CPU | 4 nhân Intel Xeon 2,1 GHz, có AMX-BF16 |
| RAM | 15 GB, không swap |
| GPU, VRAM | Không có |
| Đĩa trống | 60 GB |
| Python | 3.13; Blender 5.3.1 dạng `bpy` |

Đây là máy cloud của phiên làm việc, không phải máy tính cá nhân của anh.

## Chi phí thực đo trên CPU (Hunyuan3D-2mv turbo, 5 bước)

| Bước | Thân | Đầu |
|---|---|---|
| Khử nhiễu | 126 giây | 97 giây |
| Giải mã | 166 giây (380³) | 226 giây (256³) |

Lần giải mã đầu ở 380³ bị dừng chủ động sau nhiều phút vì quá chậm so với lợi ích.

## Vì sao CPU chạy được
Bản turbo chỉ cần 5 bước, và AMX tăng tốc phép nhân ma trận bf16. CPU không có AMX sẽ chậm hơn nhiều. PSHuman (40 bước, 7 góc, trên 40 GB) không khả thi trên máy này.

## Phương án GPU miễn phí

| Phương án | Tình trạng |
|---|---|
| Hugging Face ZeroGPU, không đăng nhập | Đã thử: hết lượt; PSHuman xin 140 giây, vượt trần |
| ZeroGPU, tài khoản miễn phí | Khoảng 5 phút mỗi ngày theo kết quả tra cứu (nguồn cũ ghi 3,5 phút). Đủ thử PSHuman, TRELLIS.2 |
| Kaggle Notebook | Khoảng 30 giờ mỗi tuần theo tài liệu Kaggle. T4 16 GB hợp LHM++; không đủ cho PSHuman, TRELLIS.2 nguyên bản |
| Google Colab | Chưa kiểm tra được, mạng của phiên chặn |

HumanLift dùng nền 14 tỷ tham số. Tác giả không công bố VRAM, và chưa chạy thử nên không kết luận.
