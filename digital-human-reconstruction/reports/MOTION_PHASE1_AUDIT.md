# Hệ chuyển động và hành vi - Giai đoạn 1: kiểm tra và kế hoạch

Ngày 26/12/2026. Chưa viết mã chuyển động nào ở giai đoạn này. Số liệu do `chuyen_dong/kiem_xuong.py` đo trực tiếp trên `viewer_nguoi/nguoi.glb`; bản đầy đủ ở `chuyen_dong/kiem_xuong.json`.

## 1. Đã có gì, dùng lại được gì

- GLB, 53 xương, tên theo kiểu Unreal (pelvis, spine_01, upperarm_l...). Trái phải đối xứng tuyệt đối. Mọi khớp ở tư thế nghỉ có góc xoay bằng 0 nên dễ chuyển động tác từ bộ xương khác sang.
- Có khớp Root riêng, không kéo lưới: dùng được cho di chuyển trong không gian.
- Mỗi bàn tay đủ 5 ngón, mỗi ngón 3 khớp. Bàn chân có khớp mũi chân.
- 9 biểu cảm mặt. Hai nhãn cầu là lưới riêng nên làm được hướng nhìn, nhưng chưa có xương mắt.
- Trọng số da hợp lệ (tổng bằng 1), không đỉnh nào mồ côi.
- Clip chuyển động: 0. Squat, giơ tay, nâng tạ hiện nay là công thức viết tay trong trang xem, không thay được cho hệ chuyển động.

## 2. Số đo cơ thể

Cao 165,5 cm; đùi 38,2; cẳng chân 37,3; cánh tay 23,9; cẳng tay 21,8; hông cao 84,8; vai cao 129,1 cm. Từ đó, ghế thử nghiệm nên cao khoảng 43-45 cm, mặt bàn khoảng 70-72 cm (suy ra từ số đo, sẽ chỉnh khi thử).

## 3. Độ biến dạng khi gập khớp

"Giữ bề dày" là bề dày quanh khớp so với lúc đứng, 1,00 là nguyên vẹn. Đây là thước đo gần đúng.

- Tốt: cổ 0,99; đầu quay 60 độ 1,00; lưng cúi 30 độ 0,97; cổ tay 0,97; cổ chân 1,00.
- Tạm: vai đưa trước 90 độ 0,80; khuỷu 90 độ 0,84; vặn cẳng tay 80 độ 0,82; hông 90 độ 0,80; gối 90 độ 0,82.
- Kém: khuỷu 140 độ 0,73; gối 130 độ 0,73; hông 120 độ 0,69; vai giơ 150 độ có chỗ da bị kéo giãn 6,6 lần.

Chuỗi "ngồi ghế, uống nước" cần hông và gối khoảng 90 độ, khuỷu khoảng 120-140 độ, vặn cẳng tay: rơi đúng vào nhóm tạm và kém.

## 4. Sửa tối thiểu đề xuất (không đổi mặt, tóc, dáng, trang phục)

1. Thêm xương vặn cho cẳng tay và cánh tay.
2. Thêm xương phụ giữ thể tích ở khuỷu, gối, hông; chỉnh trọng số vùng nách.
3. Thêm hai xương mắt để nhìn theo vật.
4. Bản nhẹ cho nhân vật ở xa: hiện 176.800 tam giác một nhân vật, riêng khối tóc 55.600. iPhone trước đây đo 28-30 hình/giây với một nhân vật cỡ 170.000 tam giác (pin 4%), nên nhiều nhân vật cùng lúc chắc chắn cần bản nhẹ.

## 5. Kiến trúc đề xuất

Bốn tầng tách rời, mỗi tầng một mô-đun JavaScript, không phụ thuộc giao diện:

1. Hành vi: nhận mục tiêu ("uống nước"), chọn chuỗi hành động bằng cây hành vi. AI chỉ gọi ở tầng này.
2. Hành động: mỗi hành động là một tệp khai báo riêng (điều kiện trước, đích, pha, điều kiện xong, cách ngắt, cách xử lý lỗi). Thêm hành động mới không sửa động cơ.
3. Chuyển động: trộn clip, bước chân theo quãng đường thật, IK tay và chân, nhìn theo vật, giữ thăng bằng.
4. Hiển thị: Three.js, GLB, bản nhẹ.

Ngắt được ở mọi thời điểm: tầng chuyển động luôn trộn từ tư thế hiện tại, không nhảy về tư thế đứng.

## 6. Nguồn động tác và giấy phép

- Chọn: Quaternius Universal Animation Library, CC0, có đi 8 hướng và ngồi, có glTF. Chưa thấy ghi có động tác nhặt đồ. Bản miễn phí là một phần của bộ đầy đủ.
- Dự phòng: CMU Mocap. Bên chuyển đổi BVH ghi dùng thương mại được; chưa đọc được điều khoản trên trang gốc.
- Không dùng: LaFAN1 (CC BY-NC-ND, cấm thương mại và phái sinh), AMASS (cấm thương mại).
- Chưa kết luận: 100STYLE, SMPL-X, Mixamo, MMPose, MotionBERT (mã nguồn và trọng số cần xét riêng; dữ liệu Human3.6M chỉ cho học thuật). Chuỗi đầu tiên không cần các gói này.
- Motion matching: chưa làm. Cần kho động tác lớn, chưa cần cho chuỗi đầu.
- Vật lý: chưa đưa bộ mô phỏng vào; chuỗi đầu chỉ cần va chạm đơn giản và gắn, thả vật.

## 7. Mốc chứng minh

Một chuỗi liền mạch: đi đến bàn, kéo ghế, ngồi, cầm cốc, uống, đặt cốc, đứng dậy, đi tiếp. Bấm dừng hoặc đổi mục tiêu giữa chừng, nhân vật phải phản ứng mà không giật.

Ngưỡng đề xuất, đo bằng PyTorch trên khung xương xuất từ trang:

- Chân trụ trượt dưới 1 cm mỗi bước.
- Tay cách điểm cầm dưới 1 cm lúc nắm; cốc không xuyên tay hay mặt quá 0,5 cm.
- Khớp không vượt giới hạn giải phẫu; không có khung nào nhảy góc quá ngưỡng.
- Trọng tâm nằm trong vùng chân đỡ khi đứng và khi chuyển từ ngồi sang đứng ở pha cuối.
- Quay phim chuỗi, xem bằng mắt cạnh động tác thật. Điểm số đẹp không đủ để kết luận tự nhiên.

## 8. Thứ tự làm

1. Sửa xương (mục 4, ý 1-3), đo lại bảng mục 3.
2. Nhập clip CC0, chuyển sang xương của mình; đi, dừng, quay không trượt chân.
3. IK tay chân, nhìn theo vật, gắn và thả vật.
4. Khung hành động và cây hành vi; ghép chuỗi mục 7, thử ngắt.
5. Bộ đo PyTorch, lặp chỉnh. Thử trên iPhone thật.

Các hành động khác (chạy, mở cửa, bắt tay, nhiều nhân vật) chỉ làm sau khi chuỗi này đạt.
