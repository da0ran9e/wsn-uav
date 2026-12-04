---
status: current
updated: 2026-12-04
---
# Sửa hai việc nhỏ của bước rải mạng (chatlog mục 462)

Mục đích: thuật toán chọn CH dừng khi bộ tâm lặp lại một bộ đã gặp (trước đó tâm dao động thì chạy tới trần 100 vòng); bảng định tuyến
xuất đủ dòng tới CL và tới từng CGW. Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.3 và 8.6.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `before.md5` | md5 của `clusters.csv`, `ch.csv` của 24 bản đồ trước khi dựng lại | tức thì | mốc so sánh |
| `regress.md` | `regress.sh` của [log 1105](../2026-12-04_1105-deploy-new/README.md): chế độ cũ của `forest_map.py` | 16 s | ba bản đồ hộp và ba bản đồ miền giống từng byte |
| `levels.sh`, `levels.md` | dựng lại 24 bản đồ có ứng viên CH, rồi `p0_place.py` | 60 s | chỉ `pl-bausau-200-disc/ch.csv` đổi (`changed.txt`); kiểm mesh như cũ |
| `cells.sh`, `cells.md` | `p0_cells.py` trên 12 bản đồ gần đều, bảng định tuyến dạng mới | 37 s | mọi node tới được CL và mọi CGW của cell; tới CGW tối đa 2 / 2 / 3 / 3–4 chặng ở 816 / 400 / 200 / 100 node/km²; tóm tắt ở `cells/` |
| `ch_check.md` | `ch_check.py` của [log 1503](../2026-12-04_1503-algo-desc/README.md) | vài giây | cả 12 bản đồ dừng sau 3–14 vòng; Bàu Sấu 200/km² dừng ở vòng 4 |
| `cycle_diff.py`, `cycle_diff.md` | bản `partition.py` trước khi sửa (lấy từ git) và bản mới trên Bàu Sấu 200/km² | vài giây | cùng cụm; tâm cụm 4 dời từ cell (7, −2) sang cell kề (7, −1) |
| `figs.md` | `fig_deploy_1204.py` (đọc bảng định tuyến dạng mới) | 2 s | hình n5–n8 giống từng byte bản trước (`figs-before.md5`) |

Mã sửa: `uav-l2/tools/partition.py` (dừng khi bộ tâm lặp lại), `paper/j1/analysis/p0_cells.py` (bảng định tuyến tới CL và từng CGW, thống kê
chặng tới CGW), `paper/j1/analysis/fig_deploy_1204.py` (đọc bảng mới). Dữ liệu không commit: bản đồ và đầu ra dựng cell trong
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/`.
