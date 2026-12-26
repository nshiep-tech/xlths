# Giai đoạn 2: sửa xương, đi, dừng, quay người

## Xương phụ (`chuyen_dong/xuong_phu.py`)
Thêm 12 xương (65 tất cả): nửa góc ở khuỷu, gối, hông, vai; vặn cẳng tay; hai mắt. Tư thế đứng không đổi. Độ giữ bề dày trước và sau: khuỷu 140 độ 0,73 thành 1,06; gối 130 độ 0,73 thành 1,07; hông 120 độ 0,69 thành 0,98; vặn cẳng tay 0,82 thành 0,99. Chưa hết: da nách vẫn giãn 6,7 lần khi giơ tay 150 độ.

## Động tác (`chuyen_dong/bvh.py`, `clip.py`)
Nguồn CMU Mocap đoạn 82_08, bản lọc trên Hugging Face `EntVista/metrixel-cmu-mocap-clean`. Dùng được trong sản phẩm thương mại; không được bán lại chính dữ liệu động tác. Ghi công: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

## Động cơ (`viewer_dong/dong.js`)
Không phụ thuộc Three.js, chạy cả trong trình duyệt và Node. Bước theo quãng đường thật, khoá mũi chân khi chạm đất, bước bù khi dừng hoặc quay tại chỗ, đầu và thân quay trước theo hướng đi, đổi đích giữa chừng được.

## Đo bằng PyTorch (`chay_thu.mjs`, `do.py`), kịch bản 19 giây, 36 lần đặt chân
- Chân trụ trượt lớn nhất 0,07 cm (ngưỡng 1 cm). Gối gập 3,6 đến 74,7 độ.
- Tốc độ góc lớn nhất 885 độ/giây ở cẳng chân lúc đổi hướng gấp, vẫn cao, cần làm mềm.
- Khi dừng, trọng tâm ước lượng lệch tâm hai bàn chân tối đa 12,4 cm, cần xem lại. Trọng tâm này ước từ vài khớp, chưa phải khối lượng thật.
- Chưa so với đoạn quay người và dừng thật; chưa đo trên iPhone.
