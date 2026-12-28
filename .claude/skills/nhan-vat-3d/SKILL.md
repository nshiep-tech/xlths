---
name: nhan-vat-3d
description: Quy trình, công cụ và lỗi đã gặp khi dựng, sửa, làm động nhân vật 3D (đầu, tóc, thân, tay, xương, đi, chạy, squat) trong digital-human-reconstruction/. Dùng mỗi khi tạo nhân vật mới từ ảnh, sửa hình dáng, khớp, màu, động tác, trang xem, hoặc huấn luyện trên Kaggle cho nhân vật.
---

# Dựng và sửa nhân vật 3D từ ảnh

## Bắt đầu (máy mới)
```
cd digital-human-reconstruction
bash cong_cu/cai_dat.sh      # vài phút, chỉ CPU
bash cong_cu/dung_lai.sh     # khoảng 2 phút: dựng, chấm điểm, chụp ảnh soi
```
Khi chưa sửa gì, `~/.nhan-vat/b/sk.glb` phải giống hệt `viewer_nguoi/nguoi.glb` (`cmp`). Khác nghĩa là môi trường sai, sửa trước đã. `CHOT=1` mới chép kết quả vào hai trang xem.

## Vòng làm việc, theo đúng thứ tự
1. **Tái hiện lỗi** ở đúng tư thế, góc nhìn người dùng chụp. Cận cảnh, không chỉ toàn thân.
2. **Đặt cạnh ảnh mẫu** cùng tỉ lệ. Đọc mốc bằng `cong_cu/soi_anh.py` (lưới pixel, 1 px = 1,45 mm).
3. **Tìm nguyên nhân** thuộc loại nào: hình khối, trọng số xương, màu chiếu, hay trang xem. Sửa nhầm loại thì lỗi chỉ dời chỗ.
4. Sửa trong mã sinh ra mô hình, không vá tay tệp GLB.
5. `dung_lai.sh`, rồi **xem bằng mắt** cả `can.png`, `nguoi.png`, `dong.png`: chỗ vừa sửa và các tư thế khác.
6. Ổn mới `CHOT=1`, commit, cập nhật trang. Báo cả chỗ chưa đạt.

Điểm số không thay được mắt: `kiem.py` giữ 13 mục chưa đạt dù tay, nách, squat đã tốt lên nhiều; ngược lại bản tự nắn điểm cao nhất lại méo ngón tay.

## Bản đồ
| Việc | Tệp |
|---|---|
| Đầu, tóc, biểu cảm | `t1_face/` -> `viewer_dau/dau.glb` (`DAU=1 bash cong_cu/dung_lai.sh`) |
| Mí mắt, môi khớp mốc ảnh; chân tóc, lỗ mũi | `t1_face/mat_mieng.py`, `t1_face/mep_toc.py` |
| Chỉnh khối, màu da theo ảnh bằng PyTorch, Kaggle | `chinh_anh/` (đọc README ở đó) |
| Lông mi 3D | `t1_face/long_mi.py` |
| Đo giống khuôn mặt, ổn định | `kiem/giong.py` |
| Chụp cận cảnh đầu, thân | `cong_cu/can_dau.js` (`LOAI=than` cho thân) |
| Thân theo bóng ảnh | `body/nen.py`, `body/than.py` |
| Bàn tay theo mốc khớp ngón | `body/ban_tay.py` |
| Màu, giày, nối cổ, ghi GLB | `body/xuat.py` |
| Xương phụ, trọng số hông, nách | `chuyen_dong/xuong_phu.py` |
| Hình sửa nách khi giơ tay | `chuyen_dong/sua_khop.py` |
| Tóc mềm theo chuyển động: gắn xương, chạy lò xo, thử | `chuyen_dong/xuong_toc.py`, `viewer_dau/toc.js` (chép y hệt sang hai trang kia), `cong_cu/thu_toc.js` |
| Tự nắn thân theo viền ảnh | `tinh_chinh/` |
| Đi, dừng, quay | `viewer_dong/dong.js`, `chuyen_dong/clip.py` |
| Chạy, nhảy học bằng vật lý | `huan_luyen/`, `ra_web.py` -> `viewer_dong/dien.json` |
| Dữ liệu trung gian, nguồn gốc | `du_lieu/README.md` |

Trục: Python x = trái nhân vật, y < 0 là phía trước, z lên. GLB: y lên, z ra trước. Ba góc trong ảnh lệch hàng nhau, luôn đổi qua `z2r/r2z`.

## Lỗi đã gặp: dấu hiệu -> nguyên nhân -> cách đã hiệu quả
| Dấu hiệu | Nguyên nhân | Cách sửa |
|---|---|---|
| Mặt không ra người trong ảnh | Dùng mô hình sinh 3D từ một ảnh (Hunyuan3D), hoặc tham số mặt MPFB2 | Khớp lưới ICT vào nhiều ảnh, lấy màu thẳng từ ảnh |
| Trán, tóc mái thụt | Lưới tóc bị ép sát da | Đo theo đường viền nghiêng, đẩy ra |
| Mông, gối, khuỷu nhọn khi gập | Khớp quay làm mất thể tích, hoặc trang xem quên điều khiển xương `*_half` | Xương phụ quay nửa góc, phóng 1/cos(a/4); mọi trang phải cập nhật |
| Khe vuông giữa mông khi squat | Trọng số hông sang đùi nhảy đột ngột ở đáy quần | Khuếch tán trọng số (`lan`, 0,2 m). Hình sửa khớp ở hông làm lệch mông, đã bỏ |
| Màng tím ở nách | Mặt trong bắp tay phồng, dính màu áo | `gon_tay`, ép lớp màu, hình sửa `vai_*` |
| Tay bẹt, ngón xoè | Xoay cả ngón như một khối | Đặt từng khớp ngón theo mốc ảnh trước + nghiêng |
| Bản nắn tự động méo ngón, ngực | Chỉ tối ưu viền, không phạt giãn da | Phạt giãn và lật mặt, khoá ngón tay, giữ 20% viền để chấm |
| Tay chìm vào đùi | Thân to ra nhưng góc tay ở trang xem giữ nguyên | Sau khi đổi dáng, soi lại mọi động tác |
| Hở khoé mắt, tròng mắt dính lên mí | Cầu mắt nhỏ hơn khe mí, mí dưới bị gập khi khớp | Dựng lại mí từ lưới gốc, đặt vòng mí trùng mốc ảnh, cầu mắt bầu dục |
| Vệt sáng giữa hai môi | Môi hở khoảng 1 mm, lộ răng | Khép môi trên và dưới theo đường giữa |
| Chân tóc rách, trán như đội mũ | Mép lấy thẳng từ độ tối ảnh | Làm mượt mép, tô da mờ dần theo chiều sợi. Gắn thẻ sợi ngắn trông như lông mi giả, đã bỏ |
| Cạp quần, gấu áo răng cưa | Ranh vải theo điểm ảnh | `mep_vai`: đường cong mượt quanh eo |
| Vệt tối dưới hàm, ranh da ở má | Chỗ lấy từ ảnh, chỗ tô bù, sáng tối khác nhau | Ghép màu theo Poisson (`chinh_anh/`) |
| Lông mi in bẹt khi nhìn từ trên | Lông mi nằm trong màu da mí | Làm nhạt phần in, thêm sợi 3D đi theo mí |
| Hai lớp da chồng ở cổ | Dịch cả vùng nối đầu với thân | `grid.py` tắt dần phép dịch trước chỗ nối |
| Lòng bàn tay nâu | Nhân hai lớp bóng | Giảm bóng trong `xuat.py` |
| Mắt méo khi nhìn nghiêng | Khoé ngoài mắt nằm quá gần mặt phẳng trước (3 mm, ảnh nghiêng đo được 14,5 mm) | `mat_mieng.py`: cầu mắt gần tròn, lùi khoé ngoài và thái dương (`LUI`, `RONG`) |
| Mặt bẹt, vuông như hộp khi nhìn chếch | Ba ảnh không cho biết độ sâu gò má; mặt cắt ngang gần thẳng rồi gập ở x = 60 mm | `khoi_mat.cong_ma`: lấy độ cong ngang của khuôn trung bình ICT, giữ bề rộng. Vẽ mặt cắt ngang để kiểm, đừng chỉ nhìn chính diện |
| Bầu mí xám nhoè, nếp mí đứt | Xoá lông mi in bằng phép đóng hình thái làm nhoè cả nếp | `long_mi.xoa_in`: trải da sạch, vẽ lại nếp theo toạ độ đọc từ ảnh (`NEP`), kẻ mí mảnh, 44 sợi mi dài ngắn khác nhau |
| Vệt nhợt ở viền môi trong | Đường khép môi của khối thấp hơn trong ảnh tới 2 mm ở hai bên | `mat_mieng.moi`: khép đúng đường giữa mốc môi trong ảnh |
| Vệt đen trên má | Lớp màu hiệu chỉnh tính trên khối cũ | Đổi khối mặt thì phải chạy lại `goi_du_lieu.py` + `chinh.py` |
| Ánh mắt dại, không có hồn | Nhãn cầu là ảnh in cả da, tâm đặt lệch: hai mắt toả ra ngoài và ngước 8 độ, lại đứng im | `nhan_cau.py`: tròng đen tròn đủ ở giữa cầu, bóng mi và đốm sáng ở lớp `mat_bong` đứng yên; `mat_mieng.cau` dời tâm; mắt đảo, chớp, tụ vào người xem trong `bieu_cam.js` |
| Mí chui vào mắt khi nheo, chớp nửa chừng | Hình biểu cảm đi theo đường thẳng, mắt là mặt cong | `mi_mat.sua`: đẩy mí ra mặt cầu, thêm hình phụ `eyeBlinkHalf`. Không áp phép đẩy cho hình cười (da trong mí trồi ra) |
| Vệt xám trên trán khi cau mày | `toi_da` tô chân tóc lên da theo cả phần mảng tóc chìm dưới da; bình thường bị che, cau mày thì lộ | `bake.trong_da` bỏ phần tóc chìm, `toi_da` không tô vùng trán. Dùng `AN=toc,soi` của `can_dau.js` để ẩn từng phần mà tìm |
| Mảng da khác tông sau tai, vệt dọc ở gáy | Hai mảnh UV `mat`, `gay` tô bù riêng vì ảnh không thấy | `mep_toc.sau_tai`: nội suy màu theo vị trí 3D, chung cho hai mảnh, lấy mẫu đối xứng hai bên |
| Cánh mũi tan vào má khi nhìn chếch | Khối ICT thiếu rãnh cánh mũi | `khoi_mat.ranh_canh`, ranh đọc từ ảnh bằng cách chiếu lưới mm lên ảnh trước |
| Đốm đen mép môi khi há, cười | Bóng khoé in trong ảnh bị kéo dãn; răng hàm màu xám | `mep_toc.khoe_moi`, màu răng tối dần về màu khoang miệng |
| Tóc chui vào má khi lắc đầu | Vật cản là quả cầu gần đúng, lại bị thu nhỏ | `toc.js` `truongDa`: bán kính da thật quanh trục đầu; `dayRa` đẩy nốt. Đo bằng `cong_cu/thu_va_cham.js` (tối đa 3,0% đỉnh chìm còn 0,4%). Phải bỏ vành tai khỏi trường, nếu không lọn tóc bị hất ngang |
| Lỗ mũi thành mảng phẳng | Bóng lỗ mũi in trong ảnh lệch với lỗ thật | `lo_mui`: xoá bóng in, tô tối theo độ kín của khối |
| Răng, vạch tối in trên môi khi há miệng | Khe môi trong ảnh bị chiếu lên môi | `vet_moi`: lấy vân môi thật phản chiếu qua mép |
| Tóc xoắn, bay ngược khi đi, chạy | Lực lò xo yếu so với quán tính, clip có giật nhỏ giữa khung hình | `toc.js`: khung tham chiếu bám đầu có trễ, tăng cản, giới hạn góc từng đốt (`VRMSpringBoneLimitCone`) |
| Loang da, cổ lệch màu | Bóng đổ in trong ảnh, mỗi ảnh một tông | Cân tông theo từng lớp da, áo, quần |

## Kaggle
- Đáng dùng cho: học vận động (3 giờ T4, 9/9 đoạn giữ thăng bằng). Không cần cho: nắn hình (CPU 5 phút), sửa tay, nách, squat.
- Chạy thử vài vòng trên CPU trước khi đẩy lên. Mã đẩy lên phải là bản mới nhất: từng phí một lượt GPU vì gửi bản cũ chưa có phạt giãn.
- Khoá Kaggle nằm trong secret của kho chạy huấn luyện, không in ra, không chép vào đây.

## Quy định của dự án
- Không tự đổi khuôn mặt, tóc, màu đồ. Không gọi phần suy diễn là sự thật. Không nói "giống 95%" khi không đo được.
- Không dùng dịch vụ trả phí khi chưa được duyệt; chỉ tài sản dùng được cho sản phẩm thương mại (không LaFAN1, AMASS, nvdiffrast). Thư viện tóc @pixiv/three-vrm-springbone 3.7.0 (MIT). Ghi công CMU Mocap (NSF EIA-0196217).
- Không sửa ảnh gốc `t1_face/ref/`. Không đụng các bài DSP Lab ở gốc kho.
- Trang xem: nền sáng, tên NGUYỄN SỸ HIỆP và tên trường ở đầu trang, chạy tốt trên Safari iPhone và máy tính.

## Làm nhân vật mới
Xin đủ ảnh ngay từ đầu, cùng người, cùng ánh sáng phẳng, nền trơn: mặt trước, nghiêng, chếch, sau gáy; toàn thân trước, nghiêng, sau, tay hơi dang; **thêm cận cảnh bàn tay và giày** (nhân vật này thiếu nên tay chỉ cao khoảng 100 px). Thứ tự: đầu -> thân -> tay -> màu -> xương phụ -> soi squat, giơ tay, cầm tạ -> động tác. Các toạ độ mốc trong `than.py`, `ban_tay.py`, `xuat.py` là riêng của nhân vật này, phải đọc lại từ ảnh mới; chưa tự động hoá phần này.

## Còn tồn
Lòng mũi còn một màu, viền gắt khi nhìn sát từ dưới; nón giới hạn làm đuôi tóc hay chạm mức 22 độ khi chạy; mái và búi tóc không động; tóc giữa hai bên đầu và búi là vẽ, không có trong ảnh; mũi giày hơi rách; ngón tay chạm hông khi chạy vòng; khuỷu hơi gãy khi giơ tay; ánh sáng in sẵn trong màu; 177.808 tam giác, iPhone khoảng 30 hình/giây, chưa có bản nhẹ. Chưa làm: đi tới bàn, kéo ghế, ngồi, cầm cốc uống nước; bộ não hiểu câu lệnh.

## Biểu cảm khuôn mặt

- Hình: `du_lieu/t1/bieu_cam.npz` (53 hình FACS của ICT-FaceKit Light, MIT), làm lại bằng `t1_face/lay_bieu_cam.py`. Trong GLB ghi thưa, xem cuối `chuyen_dong/xuong_toc.py`; đọc lại bằng `acc()` của `body/xuat.py`.
- Điều khiển: `viewer_dau/bieu_cam.js` (chép y hệt sang `viewer_nguoi`, `viewer_dong`). Bảng 16 trạng thái là `CAM_XUC`; `taoMat(T, canh, { cam, chong })`, `chong: true` khi thân đã đặt tư thế đầu. `mat.camXuc.dat('vui', 1, { giay })`, `mat.noi.doc('...')`, `mat.nghe = 1`, `mat.nhin.khoa = [ngang, doc]`.
- Da không nhận đèn nên nếp nhăn phải tự tính: bóng theo hình (`bong`) và nếp mảnh vẽ trong bộ đổ bóng (`nhan`).
- Kiểm: `node cong_cu/thu_mat.js <thư mục> cam_xuc|mat|chuyen|trang|nguoi|dong [góc] [0|1]`. Luôn chụp `mat` (soi gần) với cười, giận: lỗi mí chỉ thấy khi soi gần.
- Phản ứng: `viewer_dau/hanh_vi.js` (chép sang hai trang kia). `VUNG`: chạm vùng nào ra cảm xúc gì; `SU_KIEN`: chuỗi cảm xúc, lời, gật/lắc; `hieu(cau)`: luật từ khoá tiếng Việt, thay hàm này để gắn mô hình ngôn ngữ. Thử: `node cong_cu/thu_cham.js <thư mục> dau|nguoi|dong [rộng] [cao]` (bấm thật lên trang).
- Giao diện: một thanh mục ở đáy (`#thanh`), mỗi mục mở một dải nút `.dai` nổi trên khung hình; thêm nút thì cho vào dải, đừng xếp thêm hàng dưới khung. Chụp kiểm: `node cong_cu/thu_gon.js <thư mục> dau|nguoi|dong [rộng] [cao]`.
- `mat.muc` 0/1/2: nhân vật xa tính thưa hơn. Mới giảm phần tính biểu cảm, lưới vẫn đủ tam giác.
- Chưa có: tay đỡ cằm, che miệng theo bảng mẫu; khẩu hình đoán từ chữ, chưa theo tiếng thật; chưa có bản nhẹ cho cảnh đông nhân vật.
