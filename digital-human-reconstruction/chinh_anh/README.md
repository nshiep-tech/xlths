# Chỉnh đầu nhân vật cho khớp ảnh mẫu (PyTorch)

Thứ tự: `goi_du_lieu.py` gom lưới, góc máy ảnh, ảnh, mặt nạ da -> `chinh.py` giải -> `ket_qua/` -> `t1_face/grid.py` và `bake.py` tự lấy dùng (tắt bằng `KHONG_CHINH=1`).

`chinh.py` chỉnh cùng lúc góc máy ảnh, khối mặt, ánh sáng từng ảnh; sau đó ghép màu ba ảnh theo độ dốc màu (Poisson). 10% ô ảnh giữ lại để chấm điểm. Mỗi nút dịch tối đa 7 mm, có phạt giãn da. Không có khoá này thì chạy lâu làm cằm bị kéo tới 28 mm dù điểm vẫn đẹp.

`dong_goi.py` gói thành notebook Kaggle. Notebook 4,3 MB bị Kaggle trả lỗi 400, bản 0,87 MB thì nhận, nên ảnh mẫu được tải từ kho này.

Mắt, môi, mũi giữ màu lấy thẳng từ ảnh trước: thay cả vùng này làm giảm điểm nhận dạng. Đo bằng `kiem/giong.py` (trung bình 25 biến thể, sai số khoảng 0,03).

Kết quả đang dùng: chạy lại trên máy ảo CPU (41 giây, `TOI_MM=2.5 IT=200 CFG=1`) sau khi sửa độ cong mặt; dựng `bake.py` với `KHONG_CHINH=1` trước khi gom dữ liệu. Lệch màu trước / sau: 11,9 / 10,3 (trước), 14,3 / 8,5 (chếch), 19,7 / 10,1 (nghiêng).

Kết quả cũ, không còn dùng: lượt Kaggle 2026-12-27, 24 bộ thông số, chọn bộ có điểm thấp nhất (28,5). `deu_ma()` trong `bake.py` làm đều sáng tối hai má sau đó, vì ảnh mẫu để lại một dải xám.
