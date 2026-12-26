# Thân có xương

- Ảnh mẫu: `t1_face/ref/body.png` (ảnh AI tạo, 3 góc). Ba góc không khớp nhau tuyệt đối về hàng, đã bù theo mốc viền áo, cạp quần, gấu quần, sàn.
- Thân nền: MPFB2 (lưới và xương game_engine, 53 xương). `body/nen.py` xuất, `body/than.py` nắn theo bóng dáng, `body/xuat.py` phủ màu, dựng giày, nối đầu, ghi GLB.
- Bề mặt vùng mặc đồ được làm phẳng như vải, áo quần liền với thân, chưa phải lớp vải riêng.
- Suy diễn, không có trong ảnh: tạ, lòng bàn tay, mặt trong đùi và nách, bên phải (soi gương bên trái).
- Giới hạn: ánh sáng in sẵn trong màu; chưa có mô phỏng vải; chưa đo tốc độ trên iPhone thật.

## Máy tự đối chiếu và lần sửa theo góp ý (mông, tay, tai, da, tóc trước mặt)

- `kiem/kiem.py`: dựng GLB đúng góc máy của ảnh mẫu, chấm từng vùng, xuất bản đồ lệch. `kiem/kiem_p3d.py`: kiểm chéo bóng dáng bằng PyTorch3D 0.7.9 (BSD), biên dịch trên CPU với cờ C++20.
- Kết quả trước và sau nằm ở `kiem/truoc`, `kiem/sau`. Tổng số mục chưa đạt là 13 ở cả hai lần: điểm tổng không giảm.
- Tốt lên: bán kính cong của mông 78 thành 111 mm (ảnh 125 mm); lệch tai 10,9 thành 7,6; loang mặt bên trái 18,3 thành 14,3; trùng bóng góc nghiêng 0,928 thành 0,961; viền 95% mặt trước 13,1 thành 10,2 mm.
- Xấu đi theo số: loang mặt trước 4,0 thành 10,7, góc chếch 6,7 thành 15,6 (da được lấp đều, bỏ bóng đổ của tóc có trong ảnh); điểm nhận dạng góc nghiêng 0,346 thành 0,115 (lọn tóc che mặt, ảnh nghiêng không có lọn này).
- Còn thiếu: lọn tóc hơi đặc, móng tay mờ, khớp khuỷu và nách khi giơ tay còn gấp, tay cầm tạ chưa khít.
- Kiểm chéo bằng PyTorch3D (thu nhỏ 1/4): độ trùng bóng với ảnh 0,922 / 0,953 / 0,899, còn kiem.py cho 0,924 / 0,961 / 0,901.
