---
status: current
updated: 2026-12-04
---
# Chọn AI cell trên dữ liệu đo (chatlog mục 464)

Mục đích: làm theo bốn quyết định của mục 464. Trạm gốc chọn AI cell sau khi đã dựng cell và cụm, trên dữ liệu đo: cặp CGW có thật, ETX từng
cell thay hằng số tải. AI node kiêm CH khi AI cell trùng cell tâm. H giữ theo chặng cell. Báo cáo: [REVIEW](../../paper/j1/REVIEW-vi.md)
mục 3.4.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `same_legacy.sh`, `same_legacy.md` | `p0_ai.py` đã sửa, không `--cells`, trên 3 bản đồ; so với kết quả của [log 1558](../2026-12-04_1558-ai-review/README.md) | 18 s | 39 tệp giống từng byte |
| `ai.sh`, `ai.md` | `p0_ai.py --cells` trên 12 bản đồ, H = 3, 4, 5, 6, 8, 10 | 45 s | xem bảng ở REVIEW mục 3.4 |
| `compare.py`, `compare.md` | so trước và sau ở H = 5; phủ trên đồ thị CGW; cụm đứt trên đồ thị CGW | 1 s | phủ đủ ở cả 12 bản đồ; Kẻ Gỗ 100/km² cần 4 AI cell thay vì 3; bận kênh tối đa 3,1 %; cụm 10 và 15 của Kẻ Gỗ 100/km² đứt đôi trên đồ thị CGW |

Đầu vào: bản đồ `pl-*-disc` và `cells-priorauto/` của [log 1538](../2026-12-04_1538-algo-improve/README.md), kết quả cũ `ai463/` của log
1558, trong `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/`. Đầu ra không commit: `forest/ai464/`
và `forest/ai-legacy/`.

Mã sửa: `paper/j1/analysis/p0_ai.py` (tuỳ chọn `--cells`). Còn dang dở: chọn CH trên đồ thị CGW thay cho cell kề hình học (chờ bạn quyết);
lưu lượng mỗi cell vẫn tính từ số thiết bị.
