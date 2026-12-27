# Digital Human Reconstruction (prototype độc lập)

NGUYỄN SỸ HIỆP - Trường Đại học Công nghệ Thông tin và Truyền thông, Đại học Thái Nguyên

**Bản hiện tại:** `viewer_nguoi/` (tập gym), `viewer_dong/` (đi, chạy, nhảy). Hướng dẫn dựng lại và sửa: `../.claude/skills/nhan-vat-3d/SKILL.md`. Phần dưới là bản cũ, giữ để đối chiếu.

Tái tạo nhân vật 3D từ bộ ảnh tham chiếu do AI tạo. Đã chạy thật trên CPU, không cần GPU. Không đụng tới DSP Lab hay Interactive 3D Campus.

- Kết quả: `outputs/final/character_rigged.glb` (có xương, 2 hoạt hình), `outputs/final/character_static.glb`
- Bảng so sánh với ảnh: `outputs/comparison/board.jpg`
- Bắt đầu đọc: `reports/QUALITY_REPORT.md`, sau đó `reports/MASTER_ARCHITECTURE.md`
- Trạng thái: `python agents/orchestrator.py status`

Giới hạn quan trọng nhất: chưa có `assets/reference/face_identity_original.png`, nên độ giống ảnh GỐC chưa đo được.
