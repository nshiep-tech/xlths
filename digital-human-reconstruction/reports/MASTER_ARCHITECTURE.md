# Kiến trúc tổng thể

## Ý tưởng
Mỗi bước chỉ làm một việc, ghi kết quả ra file, bước sau chỉ chạy khi bước trước có báo cáo. Nhờ vậy khi kết quả xấu có thể biết lỗi sinh ra ở bước nào.

    Ảnh tham chiếu (khóa SHA-256)
      -> [2] Tách nền, chuẩn hóa góc nhìn
      -> [1] Đo đặc điểm khuôn mặt, cơ thể
      -> [3] Tạo hình khối: thân (3 góc) + đầu (2 góc)
      -> [4] Ghép đầu, trải UV, chiếu màu từ ảnh
      -> [5] Render 7 góc, chấm điểm
      -> [6] Sửa theo báo cáo, quay lại [3] hoặc [4]
      -> [7] Gắn xương, hoạt hình, xuất GLB -> trình xem Three.js

## Vai trò từng agent

| Agent | File | Đầu ra |
|---|---|---|
| Master | `agents/orchestrator.py`, `configs/pipeline.json` | `outputs/state.json`, `outputs/logs/` |
| Image Analysis | `scripts/analyze_reference.py` | `outputs/comparison/reference_analysis.json` |
| Multi-view | `scripts/prepare_views.py`, `scripts/prepare_head.py` | `assets/generated_views/` |
| Reconstruction | `pipelines/run_hunyuan3d_mv_cpu.py` (tại chỗ), `pipelines/run_space.py` (PSHuman, TRELLIS.2, LHM++ trên GPU miễn phí) | `outputs/<model>/`, `outputs/runs.jsonl` |
| Blender | `pipelines/merge_head.py`, `pipelines/texture_from_views.py`, `blender/rig_and_export.py` | `outputs/final/` |
| Quality Control | `blender/render_views.py`, `scripts/quality_check.py` | `outputs/comparison/` |

Các "agent" là chương trình xác định, không phải nhiều phiên LLM. Claude Code là người đọc báo cáo và quyết định bước sửa (Stage 6).

## Cơ chế an toàn đã kiểm tra
- Khóa ảnh gốc: thêm một file lạ vào `assets/reference`, hệ thống dừng ngay.
- Cổng báo cáo: stage sau bị từ chối nếu stage trước thiếu báo cáo.
- Nhật ký ghi cả lần chạy lỗi, không ghi kết quả giả.
- Đã chạy lại qua bộ điều phối: stage 4, 5, 7 (139 giây, 35 giây, 5 giây). Stage 1, 2, 3 mới chạy bằng lệnh trực tiếp.
