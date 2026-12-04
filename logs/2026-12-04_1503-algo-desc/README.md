---
status: current
updated: 2026-12-04
---
# Mô tả lại hai thuật toán của bước rải mạng (chatlog mục 461)

Mục đích: viết lại thuật toán dựng cấu trúc cell và thuật toán chọn CH cân bằng tải cho rõ từng bước, đối chiếu với mã và kiểm các tính
chất sẽ ghi. Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `ch_check.py`, `ch_check.md` | chạy lại `partition.partition(cand)` trên 12 bản đồ gần đều của [log 1105](../2026-12-04_1105-deploy-new/README.md), so với `clusters.csv` | vài giây | trùng tệp ở cả 12; tâm luôn ở cell ứng viên; không cụm nào vượt cap; hội tụ sau 3–14 vòng, riêng Bàu Sấu 200/km² dao động tới trần 100 vòng |

Đầu vào: bản đồ `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/pl-<khu>-<mật độ>-disc/` (không
commit, dựng lại được). Hai việc còn dở ở đây (dừng thuật toán chọn CH khi bộ tâm lặp lại, xuất chặng tới CGW) đã sửa ở [log 1523](../2026-12-04_1523-small-fixes/README.md).
