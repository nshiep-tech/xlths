# Báo cáo thẩm định kiến trúc nhân vật 3D

Ngày kiểm tra: 26/12/2026. Trạng thái: chờ phê duyệt, chưa dựng nhân vật.

Nhãn dùng trong báo cáo:
- **[ĐÃ CHẠY]**: em đã chạy trên máy này.
- **[NGUỒN]**: đọc từ repo hoặc tài liệu chính thức.
- **[SUY LUẬN]**: chưa được chứng minh.

Thử nghiệm nằm trong thư mục tạm, chỉ tải thêm mã nguồn MPFB2 (108 MB) và gltf-validator. Không tải checkpoint, không sửa mô hình cũ.

## A. Kết luận

- **Kiến trúc chính:** cơ thể, đầu và xương từ MPFB2 trên Blender 5.3.1; tóc, kính, áo, legging, giày là mesh riêng; xuất GLB cho Three.js. MPFB2 đã chạy hoàn toàn bằng script trên máy này.
- **Kiến trúc dự phòng:** giữ nguyên thân, xương và trang phục, chỉ thuê họa sĩ nắn **cái đầu trên đúng lưới MPFB2** (không đổi số đỉnh). Cách này giữ được xương, chớp mắt và khẩu hình. Em chọn nó thay cho phương án mua nhân vật có sẵn, vì khuôn mặt là phần rủi ro nhất và nhân vật mua sẵn vẫn phải làm lại đúng phần đó.
- **Nói thẳng:** cách này xử lý được lỗi dính, thiếu ngón tay, kính đôi và màu loang. Nó **chưa chứng minh được** khuôn mặt sẽ giống ảnh mẫu. Đây là điểm quyết định, nên phải thử trước (mục H, thử nghiệm T1).

## B. Công cụ và khả năng chạy

| Công cụ | Phiên bản | Kết quả trên máy này |
|---|---|---|
| Blender `bpy` | 5.3.1, Python 3.13 | [ĐÃ CHẠY] Đủ dùng, không cần hạ cấp. PyPI có 4.2.x và 4.5.x nếu cần môi trường riêng |
| MPFB2 | 2.0.18, commit `30c159e` ngày 20/12/2026 | [ĐÃ CHẠY] Xem bảng dưới. Manifest yêu cầu Blender từ 4.2. Tài liệu nhắc tới kiểm tra trên 5.1 và 5.2, không thấy nêu 5.3 |
| MediaPipe | 1.5.0 | [ĐÃ CHẠY] Dò được mặt trước và mặt chếch, **không dò được mặt nghiêng 90 độ** |
| gltf-validator | 2.0.0-dev.3.10 | [ĐÃ CHẠY] |
| Three.js | 0.188.0 | [NGUỒN] Bản mới nhất trên npm; viewer mới chưa làm |
| ICT-FaceKit Light | repo chính thức | [NGUỒN] 100 thành phần hình dạng mặt từ dữ liệu quét, 53 biểu cảm kiểu ARKit. Chưa chạy |
| FLAME 2023 Open | - | [NGUỒN] Có thể dùng thương mại, chưa chạy. Để dự bị |

### MPFB2 trên Blender 5.3.1 [ĐÃ CHẠY]

| Phép thử | Kết quả |
|---|---|
| Bật add-on bằng script, không GUI | Đạt |
| Tạo người | Đạt: 19.158 đỉnh, 18.486 mặt, 100% tứ giác, có UV (tính cả lưới phụ trợ đang ẩn) |
| Chỉnh giới tính, tuổi, nét châu Á | Đạt, mẫu nữ mặc định cao khoảng 1,50 m, còn phải chỉnh theo tỷ lệ ảnh |
| Chỉnh mũi, cằm, mí mắt | Đạt, dịch tối đa 5,4 mm với 4 thông số ở mức 0,7 |
| Gắn xương | Đạt: 163 xương, có ngón tay, mắt, hàm, lưỡi |
| Nhắm một mắt bằng shape key | Đạt, có ảnh render |
| Gập hông, gối và đưa tay ra trước | Không rách khi nhìn bằng mắt; có nếp gập nhọn ở gối. Mới xoay xương trực tiếp, chưa phải động tác squat có giữ chân |
| Xuất GLB có xương và shape key | Đạt: 0 lỗi, 1 cảnh báo, 2,36 MB, 36.972 tam giác. Mỗi đỉnh bị giới hạn 4 xương |

Hạn chế:
- Tài liệu MPFB2 ghi một số hàm đọc animation và chọn xương **hỏng từ Blender 5.0**. Ta tránh được bằng cách viết animation trực tiếp qua `bpy`.
- Bản tải về **không kèm** mắt, răng, tóc và quần áo. Chúng nằm trong gói tài sản tại `static.makehumancommunity.org`, hiện bị mạng của môi trường chặn.
- Bản này có sẵn mã tạo hair cards và nướng texture tóc (ghi ngày 19/10/2026). Chưa thử, và còn mới nên có thể có lỗi.
- `bpy` trên máy này thiếu thư viện nén Draco và Meshopt. Việc nén phải dùng công cụ khác, dự kiến glTF-Transform.

### Ba phát hiện về ảnh mẫu và phép đo [ĐÃ CHẠY]

1. **Ảnh "chếch 45 độ" thực ra chếch ít hơn.** MediaPipe đo 22,6 độ. Công cụ này đo hụt (mô hình đặt đúng 45 độ chỉ đọc ra 32,6), nên góc thật có thể khoảng 30 độ [SUY LUẬN]. Vì vậy phải ước lượng góc máy, không được mặc định 45.
2. **Mặt trước và mặt chếch chưa thấy mâu thuẫn hình học.** Sai lệch giữa hai ảnh là 0,0059, ngang với sai lệch 0,0060 khi đo cùng một mô hình ở hai góc. Riêng mặt nghiêng chưa kết luận được.
3. **Tọa độ 3D của MediaPipe không đủ nhạy để chấm độ giống.** Một khuôn mặt MPFB2 chưa hề chỉnh cũng chỉ lệch ảnh mẫu 0,0036, thấp hơn cả mức nhiễu trên. Phải đo bằng vị trí mốc 2D sau khi chiếu, đường viền và mắt người.

## C. Giấy phép

| Thành phần | Công cụ | Phiên bản | Giấy phép | Thương mại | Nguồn |
|---|---|---|---|---|---|
| Mã dựng người | MPFB2 | 2.0.18 | GPL-3.0-or-later | Được. Không nhúng mã này vào ứng dụng | [LICENSE](https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md) |
| Lưới, thông số, xương, texture đi kèm | MPFB2 assets | 2.0.18 | CC0 | Được. Dự án tuyên bố không giới hạn sản phẩm xuất ra | [LICENSE.ASSETS](https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.ASSETS.md) |
| Mắt, răng, biểu cảm, khẩu hình | Gói MakeHuman | Chưa tải | CC0 theo trang dự án | Được. **Kiểm từng gói**, vì cộng đồng có cả tài sản CC-BY | [Asset packs](https://static.makehumancommunity.org/assets/assetpacks.html) |
| Dựng và render | Blender `bpy` | 5.3.1 | GPL | Được, không nhúng vào ứng dụng | [PyPI](https://pypi.org/project/bpy/) |
| Mã dò mặt | MediaPipe | 1.5.0 | Apache-2.0 | Được | [LICENSE](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE) |
| Trọng số mốc mặt | Face Mesh V2 | Model card | Apache-2.0 | Được | [Model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20MediaPipe%20Face%20Mesh%20V2.pdf) |
| Trọng số biểu cảm | Blendshape V2 | Model card | Apache-2.0 | Được | [Model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Blendshape%20V2.pdf) |
| Gói `face_landmarker.task` | MediaPipe | - | Chưa thấy tuyên bố chính thức cho cả gói | Chỉ dùng nội bộ, không phát hành kèm | [Câu hỏi còn mở](https://discuss.ai.google.dev/t/mediapipe-face-landmarker-license-coverage-and-third-party-hosting-clarification/197824) |
| Mặt mẫu bổ sung | ICT-FaceKit Light | - | MIT | Được | [LICENSE](https://github.com/USC-ICT/ICT-FaceKit/blob/master/LICENSE) |
| Mặt mẫu dự bị | FLAME 2023 Open | 2023 Open | CC-BY-4.0 | Được, phải ghi công. Các bản FLAME khác và texture FLAME là phi thương mại | [License](https://flame.is.tue.mpg.de/modellicense.html) |
| Tách nền | IS-Net (DIS) | - | Mã Apache-2.0; dữ liệu huấn luyện chưa kiểm | Chỉ dùng nội bộ | [LICENSE](https://github.com/xuebinqin/DIS/blob/main/LICENSE.md) |
| Chấm mặt | SFace | - | Apache-2.0; dữ liệu huấn luyện chưa kiểm | Chỉ dùng nội bộ | [LICENSE](https://github.com/opencv/opencv_zoo/blob/main/models/face_recognition_sface/LICENSE) |
| Hiển thị web | Three.js | 0.188.0 | MIT | Được | [npm](https://www.npmjs.com/package/three) |
| Nén GLB | glTF-Transform | 4.5.1 | MIT | Được | [npm](https://www.npmjs.com/package/@gltf-transform/cli) |
| Kiểm GLB | gltf-validator | 2.0.0-dev.3.10 | Apache-2.0 | Được | [npm](https://www.npmjs.com/package/gltf-validator) |
| Ảnh mẫu | Ảnh ChatGPT | - | Chưa kiểm điều khoản OpenAI | Cần kiểm trước khi bán | - |

Loại khỏi kiến trúc mới: Hunyuan3D-2mv (giới hạn lãnh thổ), SMPL-X, LHM và HumanLift (vướng điều khoản phi thương mại), Basel Face Model (phi thương mại). Bảng này không thay thế tư vấn pháp lý.

## D. Xử lý bảy lỗi

| Lỗi | Đã xác nhận | Còn là giả thuyết | Cách xử lý | Kiểm tra đạt |
|---|---|---|---|---|
| 1. Tay dính đùi | Lưới cũ liền khối, đã phải cắt 788 mặt nối | - | Lưới MPFB2 có tay tách rời sẵn | Không có mặt nối tay với thân; dang tay 90 độ không hở |
| 2. Tóc mảng cứng | Tóc là khối đặc trong cùng lưới | - | Mũ da đầu, búi tóc riêng, hair cards có alpha | Nhìn 8 góc không hở da đầu; mái nhìn xuyên được |
| 3. Mặt sai khi nghiêng | Khối mặt sai, màu chỉ được chiếu lên | Ảnh nghiêng có thể khác khuôn mặt | Tối ưu hình khối theo nhiều ảnh (mục E1) | Đo trên bản **không màu**: mốc 2D và đường viền |
| 4. Kính đôi | Kính vừa ở khối mặt, vừa ở ảnh | - | Dựng kính riêng; không chiếu ảnh có kính lên da | Tắt kính thì mặt không còn vết gọng |
| 5. Màu loang | Có vết loang trên render | Do ảnh lệch lưới, các góc ảnh không khớp | Mỗi món có mesh, UV và vật liệu riêng; không chiếu ảnh | Render từng món, không có màu của món khác |
| 6. Bóng chết trong màu | Lấy màu từ ảnh đã có bóng | - | Màu nền phẳng ước lượng, vải tạo bằng texture lặp | Xoay đèn 180 độ, vùng tối phải đổi theo |
| 7. Thiếu cử động | Rig cũ 17 xương, không có biểu cảm | - | Rig MPFB2 và shape keys | Co từng ngón, chớp mắt, há miệng trong Three.js |

Chẩn đoán cũ còn thiếu một nguyên nhân: **ảnh mẫu quá nhỏ** (mặt cận khoảng 250 pixel). Không quy trình nào lấy ra được lỗ chân lông hay sợi tóc thật từ đó; chi tiết này chỉ có thể tạo mới.

## E. Cách làm từng phần

### E1. Khuôn mặt
Mốc mặt không phải đỉnh lưới. Bộ 478 mốc gồm 468 điểm bề mặt và 10 điểm mống mắt. Cách ánh xạ:
1. Render đầu MPFB2 từ góc biết trước, chạy MediaPipe lên ảnh render.
2. Bắn tia từ mỗi mốc 2D vào lưới, lưu **mặt tam giác và tọa độ trọng tâm** của điểm trúng. Chỉ làm một lần, vì thứ tự đỉnh không đổi.
3. Bỏ mốc bị che, mốc ở đường viền trượt theo góc nhìn và mốc không ổn định giữa các góc.
4. Giải đồng thời góc máy của từng ảnh và khoảng 40 đến 80 thông số mặt, có ràng buộc để mặt không méo. Các shape key cộng tuyến tính nên bài toán nhỏ, dự kiến đủ chạy trên CPU [SUY LUẬN].
5. Ảnh nghiêng 90 độ: MediaPipe không dùng được. Dùng đường viền trán, mũi, môi, cằm và vị trí tai.
6. Nếu thông số MPFB2 không đủ linh hoạt, khớp ICT-FaceKit rồi chuyển hình dạng sang lưới MPFB2.

Khi các ảnh mâu thuẫn: lấy ảnh cận chính diện làm chuẩn, ảnh chếch có trọng số thấp hơn, ảnh nghiêng chỉ dùng cho độ nhô của mũi và cằm. Góc nào vẫn lệch nhiều thì báo cáo, không ép khớp.

Có hai cảnh báo:
- Mắt, lông mày, môi và màu da tạo cảm giác giống không kém hình khối, nên phải chấm cả bản có màu lẫn không màu.
- Kính che vùng mắt, làm mốc ở đó kém tin cậy.

### E2. Tóc
- **Cấu trúc:** mũ da đầu bám sọ, búi tóc là lưới riêng, các lớp dải tóc phủ từ ngôi về búi, mái thưa, hai lọn ôm mặt, tóc con.
- **Số dải ban đầu:** 150 đến 300, tối đa khoảng 15.000 tam giác. Đây là mục tiêu để thử, chưa đo.
- **Xuất file:** glTF không chứa Curves hay Geometry Nodes, nên phải đổi hết sang mesh.
- **Alpha:** đồng ý ưu tiên MASK, nhưng MASK làm sợi mảnh **biến mất khi ra xa** do mipmap. Cần giữ độ phủ alpha khi tạo mipmap và thử `alphaToCoverage`. Thiết lập này nằm ở mã Three.js, không lưu trong GLB, và phải thử trên iPhone thật.

### E3. Trang phục
- Lấy vùng lưới thân, đẩy ra ngoài, làm độ dày ở viền, nên áo đi theo cơ thể ngay từ đầu.
- Chuyển trọng số xương từ thân sang áo, **xóa phần thân bị che**. Không còn da bên trong thì da không thể xuyên qua áo.
- Shape key sửa dáng cho háng, mông, gối, nách. Trình điều khiển (driver) của Blender không đi theo GLB, nên giá trị phải ghi thẳng vào animation hoặc điều khiển bằng JavaScript.
- Chạm giữa hai món khác nhau (đùi với bụng, tay với thân) vẫn có thể xảy ra khi squat sâu.
- Không dùng mô phỏng vải: đồ bó không cần, và chạy trên iPhone tốn kém.

### E4. Xương và cử động
- Rig 163 xương có nhiều xương ngón chân và cơ mặt. Dự kiến lược còn 60 đến 80, giữ đủ ngón tay.
- Dùng 6 đến 15 biểu cảm cần thiết thay vì nạp toàn bộ, vì mỗi shape key làm GLB nặng thêm.
- Dùng IK trong Blender để giữ bàn chân trên sàn và tay trên thanh tạ, rồi ghi thành keyframe trước khi xuất.

### E5. Vật liệu
- Phân vùng da, tóc, áo, quần, giày. Trong mỗi vùng bỏ phần quá sáng và quá tối, lấy trung vị trong không gian màu tuyến tính, chỉnh tay nếu cần.
- Đây là màu **ước lượng**, không phải albedo thật.
- Kiểm UV chồng lấn, viền đệm (tối thiểu 8 pixel ở 2048), base color là sRGB, normal và roughness là dữ liệu tuyến tính.

### Mức giống thực tế khi không có họa sĩ

| Tự động tốt | Tự động một phần | Có nguy cơ không đạt |
|---|---|---|
| Tỷ lệ cơ thể, ngón tay, xương, kính, tách trang phục, màu vải | Áo và legging khi squat sâu, giày, búi tóc, mắt và da, animation | Khuôn mặt nhận ra đúng nhân vật ở mọi góc; mái thưa và tóc con tự nhiên; da như ảnh chụp |

Dự kiến kết quả ở mức nhân vật game gọn gàng, **không phải ảnh chụp**.

Thứ tự nên thuê nếu cần: (1) đầu và khuôn mặt, (2) tóc. Chưa có lý do thuê rigging hay toàn bộ nhân vật. Yêu cầu khi thuê: giữ nguyên số đỉnh và thứ tự đỉnh, giao file `.blend`, chuyển giao quyền thương mại bằng văn bản. Nếu mua tóc hoặc giày: giấy phép cho phép nhúng trong ứng dụng web và chỉnh sửa, có texture alpha, dưới 20.000 tam giác.

## F. Rủi ro chưa giải quyết

1. **Khuôn mặt không giống (cao).** Chưa có phép thử nào chứng minh thông số MPFB2 đạt được khuôn mặt này.
2. **Tóc trông giả (cao).** Tạo tóc bằng script không có mắt nghệ sĩ.
3. **Safari iPhone (trung bình).** Em không có iPhone. Chromium giả lập **không** thay thế được, nên anh phải mở link thử trên máy thật.
4. **Ảnh mẫu (trung bình).** Nhỏ, mặt bị kính che, chưa rõ góc nghiêng có cùng khuôn mặt.
5. **Phép đo độ giống (trung bình).** Không có chỉ số tự động đủ tin cậy. Người duyệt cuối cùng là anh.
6. **Gói tài sản bị chặn mạng (thấp).** Mắt và răng có thể lấy từ ICT-FaceKit hoặc tự dựng nếu không mở được.
7. **Sửa dáng khi squat sâu (trung bình).** Giới hạn 4 xương mỗi đỉnh có thể làm mông và háng méo nhẹ.

## G. Kế hoạch P0 đến P8

Em đề nghị **hai thay đổi** so với chỉ thị:
- Gắn xương thân ngay ở P1 thay vì P5, vì trang phục cần xương để chuyển trọng số và thử squat. P5 chỉ còn tinh chỉnh, bàn tay và mặt.
- Thử trên iPhone ngay từ P1 và P3, không đợi tới P8.

Công cụ chung: Blender 5.3.1 và MPFB2 2.0.18. Mỗi giai đoạn lưu một file `.blend`, một GLB và một báo cáo. Các ngưỡng là **mục tiêu ban đầu**, chưa phải kết quả.

| GĐ | Đầu vào | Script | Đầu ra | Điều kiện đạt | Dừng khi |
|---|---|---|---|---|---|
| P0 | Báo cáo này | `p0_env_check.py` | File khóa phiên bản và giấy phép | Chạy lại từ đầu cho cùng kết quả | Thiếu tài sản mà không có nguồn thay thế hợp lệ |
| P1 | Tỷ lệ đo từ ảnh | `p1_body.py` | Thân có xương | Tỷ lệ vai, hông, chân lệch dưới 5% so với ảnh; GLB 0 lỗi; mở được trên iPhone | Lệch trên 10% sau 3 lần chỉnh |
| P2 | Ảnh mặt | `p2_landmark_map.py`, `p2_fit_head.py` | Đầu không màu ở 0, 30, 90 độ | Sai số mốc 2D dưới 3% khoảng cách hai mắt; viền nghiêng dưới 4%; **anh duyệt** | Anh thấy không giống sau 3 vòng: chuyển sang phương án dự phòng |
| P3 | Đầu đã duyệt | `p3_hair.py`, `p3_glasses.py` | Tóc, kính | 8 góc không hở da đầu; kính không chạm mặt; xem được trên iPhone; anh duyệt | Không đạt sau 3 vòng: mua hoặc thuê phần tóc |
| P4 | Thân có xương | `p4_clothes.py`, `p4_shoes.py` | Áo, legging, giày | 6 tư thế thử không thấy da xuyên qua vải | Còn xuyên sau khi đã xóa thân bị che và sửa dáng |
| P5 | P2 đến P4 | `p5_rig.py` | Rig rút gọn, bàn tay, mặt | Từng ngón co được; nhắm mắt kín; tối đa 4 xương mỗi đỉnh | Biểu cảm phá hình dạng mặt đã duyệt |
| P6 | Rig | `p6_anim.py` | Squat, giơ tay, nâng tạ | Bàn chân trượt dưới 1 cm; tay cách thanh tạ dưới 1 cm; vòng lặp không giật | Lỗi biến dạng phải quay về P4 hoặc P5 |
| P7 | Toàn bộ mesh | `p7_materials.py` | Texture, UV | UV không chồng ngoài ý muốn; phép xoay đèn đạt | Còn màu loang hoặc bóng chết |
| P8 | Tất cả | `p8_export.py`, viewer | GLB, trang thử | Bảng dưới đây | Không đạt ngưỡng sau khi tối ưu |

Ngưỡng P8, đo trên iPhone và Chrome thật:

| Chỉ số | Mục tiêu |
|---|---|
| Kích thước GLB | Dưới 12 MB |
| Tam giác | Dưới 80.000 |
| Draw calls của nhân vật | Tối đa 12 |
| Bộ nhớ texture trên GPU | Dưới 100 MB |
| Tốc độ khung hình | Từ 30 fps, hướng tới 60 |
| Thời gian tải trên 4G | Dưới 8 giây |
| gltf-validator | 0 lỗi |

## H. Thử nghiệm nhỏ trước khi triển khai

| # | Câu hỏi | Cách làm | Đạt khi | Nếu không đạt |
|---|---|---|---|---|
| **T1** | MPFB2 có nắn được thành khuôn mặt này không? | Khớp mốc và đường viền từ ảnh hiện có, render không màu cạnh ảnh mẫu | Sai số giảm rõ so với mặt mặc định **và anh thấy nhận ra được** | Thử ICT-FaceKit; vẫn không được thì thuê họa sĩ làm đầu |
| T2 | Tóc dải có hiển thị đúng trên iPhone không? | Đầu mẫu, khoảng 40 dải tóc, một trang so MASK, `alphaToCoverage` và BLEND | Anh mở bằng iPhone, mái không nhấp nháy, không biến mất | Tăng bề rộng sợi hoặc dùng BLEND cho riêng mái |
| T3 | Legging có chịu được squat sâu không? | Tạo legging từ thân, xóa da bên dưới, squat có IK | Không lộ da, háng và gối không gãy | Thêm shape key sửa dáng |

Ba phép thử đều chạy trên CPU, không cần Kaggle hay ZeroGPU. T1 làm trước vì nó quyết định có cần họa sĩ hay không.

## I. Nội dung cần anh quyết định

1. **Duyệt kiến trúc chính** (MPFB2 và lắp từng phần)? Em đề nghị duyệt.
2. **Cho chạy T1, T2, T3** trước khi vào P0 đến P8? Em đề nghị có.
3. **Chấp nhận mức nhân vật game** thay vì giống ảnh chụp? Nếu không, nên dừng ở đây, vì điều kiện hiện tại không cho phép đạt mức ảnh chụp.
4. **Nếu T1 thất bại, có thuê họa sĩ làm riêng cái đầu không?** Có thể quyết sau khi xem T1.
5. **Mở mạng tới `static.makehumancommunity.org`** để lấy mắt, răng và biểu cảm CC0? Em đề nghị có. Máy chủ chứa file tải có thể là địa chỉ khác, khi đó em sẽ báo.
6. **Cho tạo ảnh mẫu mới?** T1 dùng ảnh hiện có được. Trước P2 nên có ảnh mặt không kính, đủ hai bên nghiêng, độ phân giải cao.
7. **Ứng dụng có hiện khẩu hình theo giọng nói không**, hay chỉ cần chớp mắt và cười? Nếu không cần nói, bỏ khẩu hình sẽ giảm đáng kể việc.
