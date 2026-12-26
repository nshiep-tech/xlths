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

Xem cuối tài liệu. Biến môi trường: `ICT`, `T1_WORK`, `FLM`, `SFACE`, `YUNET`, `FONT`. Tham số khớp: `RID=10 NA=8 NB=8`.

---

# T1b: khớp 3 ảnh, thêm da và tóc

Các số và ảnh của phần T1 ở trên là lần chạy 2 ảnh, đã được thay bằng phần này. Tệp `report.py` của lần đó đã bỏ.

## Lỗi đã sửa
- Vùng "tai" trong `base_ict.py` trước đây trỏ nhầm vào mép vai, làm sai tai, gáy và cổ. Kết quả T1 (2 ảnh) có lỗi này.

## Kiểm tra trên góc chưa từng thấy
Mô hình 2 ảnh, giữ nguyên hình dạng, chỉ giải vị trí máy ảnh theo ảnh chếch mới: lệch mốc trung bình 1,6 đến 1,9%, viền hàm khoảng 4 đến 5%. Sau khi khớp cả 3 ảnh: 1,2% và 3,0% (ảnh chếch lúc này đã là dữ liệu khớp). Ảnh "45 độ" được ước lượng chỉ khoảng 22 đến 26 độ.

## Điểm SFace (ngưỡng cùng người 0,363)

| Cặp so sánh | Điểm |
|---|---|
| 3D trước ~ ảnh trước | 0,555 |
| 3D chếch ~ ảnh chếch | 0,440 |
| 3D chếch phải 40 độ (góc mới) ~ ảnh trước | 0,488 |
| 3D chếch trái 55 độ (góc mới) ~ ảnh chếch | 0,393 |
| Mốc: ảnh trước ~ ảnh chếch | 0,793 |

Màu da lấy từ chính ba ảnh mẫu, nên điểm này đo cả màu lẫn khối và cao hơn nếu chỉ xét khối. Khoảng 31% texture mặt không có ảnh phủ, đã nội suy.

## Còn lỗi
Khoảng trống tóc ở thái dương, tóc phồng hai bên quá mức, búi tóc chưa có múi, lòng trắng mắt quá sáng, vệt nối trên má phải và cổ. Tóc là sợi cho Cycles, chưa phải hair cards cho web. Chưa ghép thân, chưa thử biểu cảm.

## Chạy lại
`base_ict.py`, `fit.py`, `skin.py`, `look.py front,quarter,left,-40,55 700 40`, `final.py`.

---

# T1c: lưới cho cả đầu và tóc, lấy màu trực tiếp từ ảnh

Theo góp ý của anh Hiệp. `grid.py` dựng khối tóc từ bóng ảnh trước và nghiêng (lưới khoảng 58.000 đỉnh cả đầu), `grid_render.py` cho từng điểm lấy màu từ ảnh mẫu có góc gần nhất, `grid_check.py` chấm điểm. Bản tóc sợi T1b không dùng tiếp.

| So sánh (SFace, ngưỡng 0,363) | Điểm |
|---|---|
| Giấu ảnh chếch khi lấy màu, dựng lại góc đó ~ ảnh chếch thật | 0,636 |
| Góc mới trái 45 độ ~ ảnh chếch | 0,648 |
| Góc mới phải 30 độ ~ ảnh trước | 0,597 |
| Góc mới trái 12 độ ~ ảnh trước | 0,737 |
| Mốc: ảnh trước ~ ảnh chếch | 0,793 |

Lưu ý: ảnh chếch vẫn được dùng khi khớp hình khối, chỉ bị giấu ở bước lấy màu. Góc trùng ảnh mẫu gần như chiếu lại ảnh, nên không dùng làm bằng chứng.

Giới hạn: má phải và tóc bên phải là ảnh trái lật gương; chưa có ảnh sau gáy và đỉnh đầu; ánh sáng dính sẵn trong ảnh; hai lọn tóc dài bị cắt cụt; còn viền trắng quanh tai và gáy; chưa ghép thân, chưa thử biểu cảm, chưa chạy trên web.

---

# T1d: GLB một lớp màu cố định và trang xem 3D

`bake.py` gộp ba ảnh thành một bộ texture (hòa nhiều tầng), xuất `viewer_dau/dau.glb` (3,5 MB, 91.092 tam giác). `viewer_dau/index.html` là trang xem. Đã mở bằng Chromium ở khổ máy tính và 390 px; ảnh các góc ở `out/web_cac_goc.png`. Chưa thử trên iPhone thật.

Còn lỗi: phía sau đầu và mặt sau búi tóc là vân tóc soi gương, chưa có ảnh thật; búi tóc là khối bầu dục; tóc mai tách nhẹ khi nhìn nghiêng; khe hở nhỏ ở mép trán phía xa; dây chuyền in trên da; ánh sáng dính sẵn trong ảnh. Chưa có biểu cảm, chưa ghép thân.

---

# T1e: sửa tóc mái, gáy, búi tóc; thêm ảnh sau gáy

Anh Hiệp phát hiện phần trán khác ảnh mẫu. Đo theo đường viền nghiêng: tóc mái thụt vào tới 20,5 mm, do bước ép lưới sát da trong `grid.py`. Sau sửa: lệch 0 đến 2 mm ở phần tóc mái phía trên lông mày. Gáy được đẩy ra theo viền ảnh, búi tóc theo đường múi trong ảnh. Ảnh `ref/back_right.png` (sau gáy) dùng làm màu cho tóc sau, búi tóc và gáy.

Nửa nghiêng phải của ảnh đó chưa dùng: búi tóc nhỏ và cao hơn ảnh nghiêng trái, và có nốt ruồi ở má phải trong khi các ảnh khác chỉ có ở má trái. iPhone thật: 30 hình/giây (ảnh chụp của anh Hiệp, pin 9%).

---

# T1f: chốt tóc mái vuốt gọn (theo ảnh chếch), thêm biểu cảm

Anh Hiệp chọn kiểu tóc mái theo ảnh chếch. GLB có thêm răng, nướu, lưỡi (ICT-FaceKit, màu phẳng) và 9 hình biểu cảm: chớp hai mắt, mở miệng, cười, funnel, pucker, stretch, close, nhướng mày. Ảnh ở `out/bieu_cam.png`. "Nói thử" là cử động lặp ngẫu nhiên, chưa khớp âm thanh. Khi nhắm mắt, lông mi in trên mí nên trông như vệt.
