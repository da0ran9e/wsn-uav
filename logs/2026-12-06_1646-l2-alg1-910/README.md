---
status: current
updated: 2026-12-06
---
# Cài đặt thuật toán 1 của layer 2 (chọn AI cell) theo P0-DEV mục 9.10 (chatlog mục 487)

Mục đích: cài lại thuật toán chọn AI cell theo bản phát biểu hai phiên bản (heuristic và bộ giải) của
[P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 9.10, báo cáo từng bước kèm hình. Kết quả ghi ở P0-DEV mục 9.11.

Mã: `paper/j1/analysis/p0_aicells3.py` (mới), `p0_aicost.py` (thêm tham số `trace`), `fig_ai_alg1_1206.py` (hình).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `step2.py`, `step2.md`, `step2.json` | bước 2 của hai bản trên 12 bản đồ, seed 1 | 40 s | bản bộ giải ra số AI cell tối thiểu ở cả 12 bản đồ (≤ 12,6 s); bản heuristic thừa 1 AI cell ở 5 bản đồ (≤ 2 s) |
| `cases2.py`, `cases2.md`, `cases2.json` | bước 2 của hai bản trên bộ trường hợp của P0-DEV mục 9.5 (9 đồ thị dựng tay; 12 bản đồ ở H = 3, 5, 8; cắt 10, 20, 30 % cặp CGW, 3 lần rút), mỗi bản chạy hai lần | 900 s, 4 tiến trình | 152/153 đạt; ca hỏng: bản bộ giải ở Bàu Sấu 816, H = 3 chạy lần hai ra bộ khác vì chạm trần thời gian khi máy bận; heuristic thừa 1–5 AI cell ở 40 ca |
| `determinism.py`, `determinism.md` | ca hỏng chạy lại 4 bản cùng lúc sau khi đặt trần 5000 nút làm mặc định | 145 s | cả 4 bản ra cùng các bộ |
| `kego200-solver.md`, `kego200-heuristic.md` | `p0_aicells3.py` trọn thuật toán, Kẻ Gỗ 200, hai bản, ngân sách 10 kJ, thêm tối đa 4 AI cell | 568 s và 788 s (máy bận) | bản bộ giải đạt ngân sách ở 9 AI cell (9,66 kJ), bản heuristic ở 10 AI cell (8,63 kJ) |
| `fig.md` | `fig_ai_alg1_1206.py` trên Kẻ Gỗ 200 | 15 s | `paper/j1/figures/ai1-s1-ranges-kego200.png` tới `ai1-s7-final-kego200.png` và bản `-labelled` |

Tệp kết quả của lần chạy trọn trên Kẻ Gỗ 200: `pl-kego-200-disc-aicells3-<bản>.json` (bộ phủ, bảng theo số AI cell, từng lần đổi và thêm) và
`.csv` (AI cell). Các tệp `first-try-*` là lần chạy đầu, trước khi sửa bước 6 (ứng viên xếp theo luồng của riêng từng cell nguồn, thực chất
theo số thiết bị): bản bộ giải khi đó đạt ngân sách ở 10 AI cell (9,13 kJ) trong 222 s, bản heuristic ở 10 AI cell (9,36 kJ) trong 373 s, máy
rảnh. Lần chạy này nằm ngoài `runlog.py`; lệnh giống `kego200-*.md`.

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/`: `c467ch-s1/` (cell, CGW, bảng định tuyến, cụm của mục 8,
seed 1) và bản đồ `pl-<miền>-<mật độ>-disc/`.

Còn dang dở: chạy trọn hai bản trên 12 bản đồ và so với thuật toán cũ (ước chừng một giờ với 4 tiến trình, chờ bạn đồng ý); chốt ngân sách
năng lượng, số AI cell thêm tối đa, độ dư, có thêm `highspy` hay không.
