---
status: current
updated: 2026-12-06
---
# Layer 2 của pha 0: chọn AI cell, gán cell phụ thuộc, chi phí hợp tác (chatlog mục 473)

Mục đích: kiểm lại bước chọn AI node trên cụm mới của mục 467, rồi tách layer 2 thành ba thuật toán riêng (chọn tập AI cell, gán cell phụ
thuộc cho AI cell, ước lượng chi phí hợp tác) và cải tiến, ưu tiên hai thuật toán đầu. Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 9;
tóm tắt hai thuật toán layer 1 ở mục 8.12.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `recheck.sh`, `recheck.md` | `p0_ai.py --cells` nguyên trạng trên cụm và CH của `p0_ch.py`, 12 bản đồ × 5 seed ở H = 5, thêm H = 3 và 8 ở seed 1 | 84 s | 168 lần chạy, mọi bài phủ tối ưu, mọi cell trong H chặng; gán cả vùng 15–19, 9–12, 5–7, 3–4 AI cell như trước, gán theo cụm cần nhiều hơn vì có 15–16 cụm |
| `limits.py`, `limits.md`, `limits.json` | giới hạn của cách cũ, seed 1, H = 5: tải AI cell, gán tốt nhất cùng bộ AI cell, cell cách đúng H, mất một cặp CGW hay một AI node, CGW của AI cell, vùng đứt | 43 s | AI cell bận nhất nhận hơn trung bình 6–45 % (gán tốt nhất: 0–20 %); mất một AI node làm 29–64 cell ra ngoài H; vùng luôn liền |
| `compare.py`, `compare.md`, `compare.json` | ba thuật toán mới so với `p0_ai.py`: hai bộ AI cell × ba cách gán (gần nhất, cân tải, theo chi phí) × đường thẳng nhất hay chia đều, 12 bản đồ × 5 seed, H = 5, ρ = 5 | 762 s | node tốn năng lượng nhất giảm còn 0,76–0,81 lần, AI node tốn nhất 0,84–0,93 lần, chặng gần như giữ nguyên, vùng luôn liền |
| `tables.py`, `compare_table.md` | bảng theo mật độ từ `compare.json` | tức thì | bảng của P0-DEV mục 9.4 |
| `cases_l2.py`, `cases_l2.md`, `cases_l2.json` | H = 3, 5, 8 và cắt 10, 20, 30 % cặp CGW (3 lần rút) với cả ba thuật toán, dồn thiết bị vào 5 % cell (3 lần rút) và 10 đồ thị dựng tay với thuật toán 1–2; seed 1, 12 bản đồ, 4 điểm xuất phát | 978 s | 189/190 đạt; Bàu Sấu 816/km² ở H = 3 quá 600 s vì bài phủ có chi phí nâng chậm |
| `slow_h3.py`, `slow_h3.md` | ca quá giờ chạy lại sau khi bài phủ có chi phí nâng bị giới hạn 60 s mỗi mảnh | 249 s | đạt mọi phép kiểm, 32 AI cell bằng lời giải phủ tập; bài phủ không nhiễu 25 s, ba bài có nhiễu chạm trần 60 s nhưng vẫn đủ 32 AI cell |
| `cover_times.py`, `cover_times.md` | thời gian mọi bài phủ tập ở H = 5, 60 bản đồ, 8 điểm xuất phát | vài phút | lâu nhất 14,5 s, nên trần 60 s không đổi kết quả của `compare.py` |
| `fig.md` | `fig_ai_l2_1206.py` trên Kẻ Gỗ 200/km², seed 1 | vài giây | `paper/j1/figures/n14-ai-l2.png` và bản `-labelled` |

Các thử trong lúc phát triển, chạy trong phiên, số ghi ở P0-DEV mục 9: tìm kiếm đổi chỗ chỉ một điểm xuất phát dừng ở cận cân tải 1589 ở Bàu
Sấu 816/km² (8 điểm: 1389); "phễu" trong cell, tức tỉ lệ cell có mọi CGW nối thẳng tới CL (79 % ở 816/km², 6 % ở 100/km²); vòng theo chi phí
không làm mềm trọng số thì dao động; sai số MILP 0,2 % làm bài gán có ràng buộc liền vùng chạm trần 60 s ở 816/km², 1 % thì vài giây.

Đầu ra không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/`: `ai468-s<seed>/` (kết quả `p0_ai.py`), `c467ch-s<seed>/`
(cell, CGW, bảng định tuyến, cụm, CH của mục 467).

Mã mới: `paper/j1/analysis/p0_aicells.py` (thuật toán 1), `p0_aiassign.py` (thuật toán 2), `p0_aicost.py` (thuật toán 3),
`fig_ai_l2_1206.py`. `p0_ai.py` giữ nguyên vì `p0_energy.py` và `p0_tsch.py` còn dùng. Còn dang dở: phủ kép khi mất AI node (chờ bạn quyết),
phần còn lại của đỉnh năng lượng ở cửa AI cell thuộc layer 3, ρ trong rừng, bộ nhớ B_a, tầm LoRa.
