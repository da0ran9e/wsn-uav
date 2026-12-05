---
status: current
updated: 2026-12-05
---
# Cải tiến tiếp và kiểm các trường hợp của hai thuật toán đầu pha 0 (chatlog mục 466)

Mục đích: cải tiến hai thuật toán (dựng cấu trúc cell, chọn CH) tới khi chạy ổn và kiểm các trường hợp có thể xảy ra. Báo cáo:
[P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6 (luồng hoạt động, mô tả hiện hành) và 8.9 (bảng trường hợp, insight, hình 19).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `cases_ch.py`, `cases_ch_before.md`, `cases_ch_before.json` | các trường hợp của thuật toán chọn CH trên mã của commit 6513b460, cặp CGW của `cells-465` | 358 s | seed 120/120, K 24/24, node mạnh thưa 96/144, đồ thị cắt 33/108; 68 lỗi KeyError hay treo, đều khi đồ thị đứt |
| `cases_ch_after.md`, `.json` | sau khi sửa `partition.py` (chạy từng mảnh, K không vượt số ứng viên, giữ cell ứng viên cuối, tìm chuỗi khác) | 291 s | 383/396 đạt, không lỗi; 13 lần lệch kích thước |
| `regress_ch.sh`, `regress_ch.md` | dựng lại mọi bản đồ, so với log 0256; `p0_cells.py` so với `cells-465` | 125 s | chế độ cũ của `forest_map.py` giống từng byte; 4 trên 24 bản đồ có ứng viên CH đổi cách chia tệp, kéo theo kênh của dựng cell: lý do đánh số node theo cell |
| `cases_cells.sh`, `cases_cells.md`, `cells/` | `p0_cells.py` (node đánh số theo cell) trên 12 bản đồ, seed kênh 1–5, không và có `--loss` | 238 s | 120 tóm tắt trong `cells/` |
| `cases_cells.py`, `cases_cells_table.md` | bảng theo mật độ | tức thì | không cell nào bị chia, không node nào mất đường; có mất khung: 20–30 % liên kết yếu bị loại, không node nào thiếu bản tin, không lệch CL hay CGW |
| `ablation.sh`, `ablation.md` | `--loss` với bản tin hàng xóm 1 hay 2 lần, 0 hay 3 vòng vá, seed 1 | 102 s | một lần: 44–62 % liên kết bị loại, 1–3 cell bị chia; không vá: tới 10 % node thiếu bản tin, 31 % cell lệch CL ở 816/km²; hai lần và vá: không sai lệch |
| `cases_ch_final.md`, `.json` | các trường hợp chọn CH trên cặp CGW của `c466-s1` | 287 s | 380/396 đạt; 16 lệch kích thước, đều ở node mạnh 0,1–1 % hay đồ thị cắt 10–30 % |
| `ai.sh`, `ai.md` | `p0_ai.py --cells` trên `c466-s1`, H = 5 | 67 s | 19, 18, 15 / 12, 10, 9 / 6, 7, 5 / 3, 4, 3 AI cell (816 / 400 / 200 / 100 node/km²) |
| `unit_cases.py`, `unit_cases.md` | trường hợp nhỏ dựng tay cho hai thuật toán | 1 s | 11/11 đúng |
| `figs.md` | `fig_p0_frames_1205.py cells/` | 1 s | `paper/j1/figures/n12-p0-frames.png` và bản `-labelled` |

Đầu ra không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/`: `c466-s<seed>/`, `c466L-s<seed>/` (dựng cell, mỗi thư mục
khoảng 30 MB), `abl-*/`, `cells-466a/`, `ai-466/`, `chk-*` (bản đồ dựng lại để so).

Mã sửa: `uav-l2/tools/partition.py` (`by_piece`, `balance`, `gives`, `move`; `shift` nhận tập ứng viên; bỏ `lift` của mục 463, nay nằm trong
`balance`), `paper/j1/analysis/p0_cells.py` (node đánh số theo cell, `--loss`, `--reports`, `--repair`, `flood_lossy`, `elect`, số đo
khi node hỏng, `<map>-nodes.csv`, đồ thị cặp CGW nhiều mảnh); mã mới `paper/j1/analysis/fig_p0_frames_1205.py`.

Còn dang dở: đường báo từ cell về trạm gốc trước khi có cụm chưa mô phỏng (chờ quyết định LoRa); cân bằng kích thước có thể hụt trong túi
(muốn đạt cần dời cả khối cell); xung đột kênh lúc chào chưa mô hình.
