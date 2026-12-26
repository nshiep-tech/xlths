# T1: nắn khối khuôn mặt theo ảnh mẫu

Ngày: 26/12/2026. Đầu vào: hai ảnh do ChatGPT tạo (chính diện, nghiêng trái). Không tóc, không chiếu ảnh lên mặt. Màu môi, lông mày, viền mắt là màu vẽ phẳng.

## Kết quả

Sai số tính theo phần trăm khoảng cách hai mắt. "Trước" là mặt trung bình của mô hình.

| Phép đo | Trước | Sau | Mục tiêu P2 |
|---|---|---|---|
| Vị trí 442 mốc mặt chính diện, trung bình | 2,5 | 0,9 | dưới 3 |
| Viền hàm | 4,4 | 1,3 | - |
| Đường nghiêng, trung bình | 0,55 | 0,46 | dưới 4 |
| Đường nghiêng, chỗ lệch nhất | 5,8 | 2,2 | - |
| SFace so với ảnh chính diện (ngưỡng cùng người 0,363) | 0,09 | 0,17 | chỉ tham khảo |

Các phép đo này dùng chính hai ảnh đã khớp, nên không chứng minh độ đúng ở góc khác. SFace vẫn dưới ngưỡng. SFace không được huấn luyện cho đầu trọc, da phẳng, nên chưa thể tách phần do hình khối và phần do thiếu tóc, da.

## Phát hiện

1. Thông số mặt của MPFB2 khi ép khớp cho ra nét méo (mũi bị bóp, trán gồ), nên không dùng cho mặt.
2. ICT-FaceKit Light (MIT, 100 thành phần từ dữ liệu quét) khớp ổn định. Mô hình này có sẵn 53 biểu cảm kiểu ARKit, dùng được cho chớp mắt và khẩu hình.
3. Hệ quả kiến trúc: dùng đầu ICT ghép vào thân MPFB2 ở cổ. Việc ghép này chưa thử.

## Hạn chế

- Mắt ảnh mẫu to và mềm hơn, đầu mũi tròn hơn, môi dưới đầy hơn, má đầy hơn.
- Góc chếch chưa có ảnh đối chiếu.
- Sọ không khớp theo ảnh vì bị tóc che.
- Góc máy của ảnh nghiêng (86 độ) là giả định, không phải kết quả đo.

## Chạy lại

Đặt biến `ICT`, `T1_WORK`, `FLM`, `SFACE`, `YUNET`, `FONT`, rồi chạy `base_ict.py $T1_WORK/ict.npz`, `RID=10 NA=8 NB=8 fit.py`, `report.py` trong `t1_face/`. `base.py` là nhánh MPFB2, chỉ cần khi chạy với `BASE=base`.
