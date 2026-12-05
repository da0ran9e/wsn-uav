---
status: current
updated: 2026-12-05
---
# Thuật toán 1 tách riêng: dựng cấu trúc cell (chatlog mục 467, phần 1)

Mục đích: tách hai thuật toán của pha 0 (mục 467). Phần này chỉ xử lý thuật toán 1: bỏ bước chọn cụm và CH khỏi `p0_cells.py`; ưu tiên node
mạnh làm CL (cửa sổ ε_m riêng); rút gọn bản tin hàng xóm (giữ m láng giềng mỗi cell kề). Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6
(thuật toán 1) và 8.10.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `regress1.sh`, `regress1.md` | `p0_cells.py` tách riêng với ε_m = 0,1 và bản tin đủ, seed 1, có và không có mất khung; so với `c466-s1`, `c466L-s1` của [log 0312](../2026-12-05_0312-p0-cases/README.md) | 59 s | 12/12 và 12/12 bản đồ giống: cặp CGW, CL, bảng định tuyến ngoài cell tâm |
| `grid1.sh`, `grid1.md` | ε_m = 0,1; 0,2; 0,3; 0,5 (không mất khung) và bản tin giữ mọi, 2, 3 láng giềng mỗi cell kề (có mất khung), seed 1 | 173 s | chọn ε_m = 0,3 (CL mạnh ở 75–100 % cell có node mạnh, chi phí gom +3 % trung vị) và m = 2 (tổng khung −13 % ở 816/km², không mất CGW) |
| `cases_cells.sh`, `cases_cells.md`, `cells/` | mặc định mới, seed kênh 1–5 × 12 bản đồ, không và có mất khung | 226 s | 120 tóm tắt trong `cells/` |
| `cases_cells.py`, `cases_cells_table.md` | bảng theo mật độ | tức thì | không cell nào bị chia, không node nào mất đường, không lệch CL hay CGW; 23–29 khung mỗi node khi có mất khung |

Đầu ra không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/`: `c467r*/`, `g467-*/`, `c467-s<seed>/`, `c467L-s<seed>/`.

Mã sửa: `paper/j1/analysis/p0_cells.py` (bỏ bước chọn cụm và CH, `--near-strong` mặc định 0,3, `--report-best` mặc định 2, `best_m`).
Từ đây `p0_cells.py` không ghi `<map>-clusters.csv`, `<map>-ch.csv`; các tệp này sẽ do thuật toán 2 (`p0_ch.py`, phần 2) ghi, nên
`p0_ai.py --cells` cần chạy sau thuật toán 2.
