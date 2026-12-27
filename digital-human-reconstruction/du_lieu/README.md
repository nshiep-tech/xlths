# Dữ liệu trung gian để dựng lại mô hình

| Tệp | Là gì | Sinh ra bởi |
|---|---|---|
| `nen.npz` | Thân nền MPFB2 (CC0) | `body/nen.py` (cần mã nguồn MPFB2) |
| `than.npz` | Thân đã nắn theo bóng ảnh | `body/than.py` |
| `m_*.png` | Bóng người của 3 góc ảnh | tách nền, làm một lần |
| `dl.npz` | Dữ liệu cho `tinh_chinh/nan.py` | `tinh_chinh/du_lieu.py` |
| `t1/fit3.npz` | Khuôn mặt đã khớp 3 ảnh | `t1_face/fit.py` |
| `t1/ict.npz` | Lưới mặt ICT (MIT). **`D` đã thay bằng 0 cho nhẹ**: đủ cho `kiem.py`, KHÔNG đủ để khớp lại mặt; muốn khớp lại thì chạy `t1_face/base_ict.py` | `t1_face/base_ict.py` |
| `t1/bieu_cam.npz` | 53 hình biểu cảm FACS của ICT-FaceKit Light (MIT, USC-ICT), ghi thưa, 1/200 mm, đánh số theo đỉnh ICT | `t1_face/lay_bieu_cam.py` |
| `ict/generic_neutral_mesh.obj` | Lưới gốc ICT-FaceKit Light (MIT, USC-ICT) | tải về |
| `mpfb/.../mpfb_fingernails.jpg` | Mặt nạ móng tay (CC0) | MPFB2 |
| `yunet.onnx` | Bộ dò khuôn mặt YuNet (MIT, OpenCV Zoo), để sẵn vì có môi trường không tải được | opencv_zoo |
