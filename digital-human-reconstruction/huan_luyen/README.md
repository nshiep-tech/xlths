# Huấn luyện chuyển động có vật lý

- Bộ mô phỏng: MuJoCo 4.2.0 + MJX (Apache-2.0), chạy trên GPU Kaggle. Cách học: bắt chước mẫu người thật bằng PPO (kiểu DeepMimic).
- Mẫu: CMU Mocap (mocap.cs.cmu.edu, NSF EIA-0196217) gồm đi, đổi hướng, chạy, chạy vòng, dừng, chạy nhảy, nhảy cao, nhảy tại chỗ + 50 giây đi tự do sinh từ `dong.js`.
- Mô hình vật lý `nguoi.xml`: 26 khớp truyền động, 54 kg, khối lượng từng đoạn là ước lượng, chưa có va chạm tay với thân.

| Tệp | Việc |
|---|---|
| `mau.py` | Chuyển mocap sang khớp của nhân vật, sinh `mau.npz`, `nguoi.xml` |
| `train.py` | Huấn luyện, tự kiểm tra có học so với không học |
| `dong_goi.py` | Gói thành một notebook Kaggle |

Thử trên CPU: `THU=2 N=16 RA=out python train.py` (chỉ kiểm mã chạy thông, không phải kết quả học).
Không có chính sách học, nhân vật vật lý ngã sau 0,4 - 1,1 giây ở mọi đoạn mẫu.

## Kết quả lần 1 (Kaggle T4, 3 giờ, 291 triệu bước)
- Có học: 9/9 đoạn giữ thăng bằng tới hết, lệch khớp 1,3 - 3,1 độ. Không học: ngã sau 0,4 - 1,1 giây.
- Cả 9 đoạn đều là đoạn đã dùng để học, chưa thử trên động tác lạ.
- Trang web phát lại đoạn đã học (`ra_web.py` → `viewer_dong/dien.json`), chưa chạy vật lý trực tiếp trên trình duyệt.
