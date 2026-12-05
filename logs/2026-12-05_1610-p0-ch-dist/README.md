---
status: current
updated: 2026-12-05
---
# Thuật toán 2 tách riêng: chọn CH phân tán, không qua trạm gốc (chatlog mục 467, phần 2)

Mục đích: chọn cụm và CH mà không gom dữ liệu về trạm gốc (mục 467). Mỗi cell hành động qua CL, chỉ nhắn cell kề qua cặp CGW; CH không bắt
buộc là CL. Thuật toán chạy riêng sau thuật toán 1. Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6 (thuật toán 2) và 8.11.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `cells.sh`, `cells.md` | `p0_cells.py` mặc định, seed kênh 1–5 × 12 bản đồ gần đều, thêm cột `ch_pick` | 93 s | 60/60 lần giống phần 1 từng byte, trừ cột mới |
| `ch.sh`, `ch.md`, `ch/` | `p0_ch.py` mặc định trên 60 bộ cell; đầu ra ghi cạnh đầu ra của thuật toán 1, tóm tắt chép vào `ch/` | 37 s | 15–16 cụm mỗi bản đồ, 3,8–4,6 khung mỗi node, CH trùng CL ở 72–100 % cụm |
| `compare.py`, `compare.md`, `compare.json` | so với `partition.partition` (cùng ứng viên, cùng cặp thiếu CGW, cùng K và K = ⌈n/S⌉); biến thể `--iters` 0, 1, 3 và `--small` 0,3, 0,5, 0,7 | 59 s | cùng K thì chặng trung bình tới CH cao hơn 1–9 %, CV kích thước 0,03–0,09 so với 0,01–0,03; dời seed 1 lần bớt 5 % chặng ở 816/km², thêm 37 % khung |
| `tables.py`, `compare_table.md` | bảng theo mật độ từ `compare.json` và `ch/` | tức thì | bảng của P0-DEV mục 8.11 |
| `cases_dist.py`, `cases_dist.md`, `cases_dist.json` | 336 trường hợp trên bản đồ (seed kênh, S × 0,5 và × 2, node mạnh rút lại 0,1–10 %, cắt 10–30 % cặp CGW) và 14 đồ thị dựng tay | 26 s | 350/350 đạt mọi kiểm tra, lần chậm nhất 0,79 s |
| `fig.md` | `fig_ch_dist_1205.py` trên Kẻ Gỗ 200/km², seed 1 | 1 s | `paper/j1/figures/n13-ch-dist-steps.png` và bản `-labelled` |

Các thử trong lúc phát triển không có lệnh riêng (chạy trong phiên, ghi lại ở P0-DEV mục 8.11): bản đầu với mọi cell biên báo kích thước
lên seed và chuyển từng cell tốn khoảng 42 khung mỗi node ở Kẻ Gỗ 816/km²; ưu tiên cell xa seed khi cân bằng làm cụm thành dải dài; chuyển
từng cell tốn 6,6 khung mỗi node ở 816/km², gấp 1,4 lần chuyển nhiều cell một lượt; bầu seed không có trễ tốn gấp 1,4–2 lần số tin.

Đầu ra không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s<seed>/` (cell, CGW, bảng định tuyến, cụm, CH).

Mã mới và sửa: `paper/j1/analysis/p0_ch.py` (mới), `paper/j1/analysis/p0_cells.py` (cột `ch_pick`), `paper/j1/analysis/fig_ch_dist_1205.py`
(mới). Còn dang dở: chọn AI node (mục 464) chưa chạy lại trên cụm mới; tầm LoRa từ CH tới trạm gốc chờ bạn chọn.
