---
status: current
updated: 2026-12-07
---
# Chạy lại các thuật toán còn lại của pha 0, hình từng bước (chatlog mục 493)

Mục đích: chạy lại bằng mã đã cài, không đổi thuật toán, bốn thuật toán pha 0 chưa có hình từng bước (dựng cell, chọn CH phân tán ở layer 1;
gán cell phụ thuộc, chi phí hợp tác ở layer 2), mỗi bước một hình. Kết quả ghi ở [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 10.

Mã thêm, chỉ để ghi lại kết quả từng bước: `p0_cells.py --dump`, `p0_aiassign.assign(trace=...)`, `p0_aicost.cost(tree=...)`; hình:
`fig_cells_1207.py`, `fig_ch_1207.py`, `fig_ai23_1207.py`.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `cells.md` | `p0_cells.py` mặc định, Kẻ Gỗ 200, seed kênh 1, `--dump` | 9 s | cell, CGW, bảng định tuyến, node giống từng byte với `c467ch-s1` |
| `cells-fig.md` | `fig_cells_1207.py` | 3 s | `paper/j1/figures/cb-s1-cell-kego200.png` tới `cb-s6-routes-kego200.png` và bản `-labelled` |
| `ch.md` | `p0_ch.py` mặc định trên cell vừa dựng | 1 s | cụm và CH giống từng byte với `c467ch-s1`; 18 cụm 13–15 cell |
| `ch-fig.md` | `fig_ch_1207.py` (chạy lại `choose` có `trace`) | 3 s | `ch-s1-zones-kego200.png` tới `ch-s7-ch-kego200.png` và bản `-labelled` |
| `aiassign.md` | `p0_aiassign.py` mặc định trên 9 AI cell của `p0_aicells3.py` bản bộ giải (mục 487) | 30 s | cận cân tải 577 thiết bị; giữ vòng 4, node tốn nhất 0,76 lần vòng đầu |
| `aicost.md` | `p0_aicost.py` mặc định trên phép gán đó | 1 s | node tốn nhất 9,66 kJ một năm ở ρ = 5 (AI node của cell (6, −14)); kênh bận nhất 1,6 % |
| `ai23-fig.md` | `fig_ai23_1207.py` (chạy lại `assign` có `trace`, kiểm bằng phép gán đã ghi) | 33 s | `as-s1-options-kego200.png` tới `as-s4-rounds-kego200.png`, `co-s1-rates-kego200.png` tới `co-s4-energy-kego200.png` và bản `-labelled` |

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/`: `forest/pl-kego-200-disc/` (bản đồ và node của `forest_map.py`),
`ai487/pl-kego-200-disc-aicells3-solver.csv` (AI cell, chép sang `steps493/pl-kego-200-disc-aicells.csv`). Đầu ra trong `steps493/`: kết quả của
bốn thuật toán và `pl-kego-200-disc-cells-dump.npz` (1,5 MB, kết quả từng bước của dựng cell).

Còn dang dở: hình mới vẽ cho Kẻ Gỗ 200; các bản đồ khác chạy được bằng cùng lệnh.
