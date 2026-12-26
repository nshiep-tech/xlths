# So sánh công nghệ

Nguồn: README, LICENSE và mã nguồn đọc trực tiếp ngày 26/12/2026.

| | HumanLift | PSHuman | TRELLIS.2 | LHM++ | Hunyuan3D-2mv |
|---|---|---|---|---|---|
| Commit đã đọc | f898ee3 | f2a6351 | 75fbf01 | bản mới nhất | bản mới nhất |
| Đầu vào | 1 ảnh | 1 ảnh | 1 ảnh | 1 đến 8 ảnh | 1 đến 4 góc |
| Đầu ra | Gaussian | Mesh có màu | Mesh PBR, GLB | Gaussian, có hoạt hình | Mesh (không màu) |
| VRAM do tác giả nêu | Không nêu | Trên 40 GB | Ít nhất 24 GB | 8 GB với 8 ảnh | Không cần GPU: đã chạy CPU, RAM đỉnh 13,7 GB |
| Trọng số | Wan2.1-14B (khoảng 65,6 GB) cộng bản tinh chỉnh | Khoảng 4,0 GB | Khoảng 16 GB | Có trên Hugging Face | 4,9 GB |
| Giấy phép mã | Apache-2.0 | MIT | MIT | Apache-2.0 | Tencent Community |
| Vướng khi thương mại | SMPL-X và 3DGS: phi thương mại | Trọng số CC-BY-4.0; tùy chọn SMPL-X phi thương mại | Cần kiểm tra thêm giấy phép nvdiffrast, nvdiffrec | Trọng số CC-BY-NC | Không dùng ở EU, Anh, Hàn Quốc; trên 1 triệu người dùng/tháng phải xin phép |
| Đã chạy ở đây | Không | Thử, bị từ chối | Thử, hết lượt | Thử, lỗi gọi API | **Có** |

## Gaussian và mesh khác nhau thế nào
- Gaussian Splatting: hàng chục nghìn đốm màu mờ. Rất giống ảnh, nhất là tóc, nhưng không có bề mặt.
- Mesh: lưới tam giác có texture. Gắn xương, va chạm, chiếu sáng và xuất GLB được.
- Hai loại KHÔNG đổi trực tiếp cho nhau. Phòng gym và Campus cần tương tác nên chọn mesh làm chính, Gaussian dùng để đối chiếu độ giống.

## Phát hiện cần lưu ý
- HumanLift: kho Hugging Face `jie123/HumanLift` chỉ có README. Trọng số nằm ở CST Drive (chưa kiểm chứng còn tải được). Quy trình hoạt hình phụ còn yêu cầu căn ảnh thủ công bằng Photoshop, nên chưa tự động hoàn toàn được.
- LHM++ là ứng viên Gaussian tốt nhất cho GPU miễn phí, vì nhận nhiều ảnh và chỉ cần 8 GB. Nhưng trọng số phi thương mại.

## Đề xuất
1. Tuyến chính: Hunyuan3D-2mv tạo hình khối, chiếu màu từ ảnh, Blender gắn xương.
2. Đối chứng: PSHuman (mesh chuyên cho người) khi có GPU 48 GB hoặc lượt ZeroGPU đăng nhập.
3. Nghiên cứu độ giống: LHM++ trên Kaggle T4.
4. HumanLift để sau cùng, vì nặng nhất và khó tự động nhất.

Nếu phòng gym là sản phẩm thu phí, tránh SMPL-X, LHM, HumanLift, 3DGS của Inria. Phần này là đọc giấy phép, không phải tư vấn pháp lý.
