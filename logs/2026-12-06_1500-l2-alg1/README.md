# Thuật toán 1 của layer 2: mô tả chi tiết và bản cải tiến thử (chatlog mục 482)

Mục đích: dựng lại dữ liệu layer 2 trong phiên này, giải thích mảnh liền và bài MILP của thuật toán chọn AI cell, thử bản cải tiến theo đề
xuất của P0-DEV mục 9.7 và so với bản cũ. Báo cáo: `paper/j1/P0-DEV-vi.md` mục 9.8.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `01-build.md`, `build.sh` | dựng 12 bản đồ gần đều (`forest_map.py --place disc`), dựng cell (`p0_cells.py`, seed 1), chọn CH phân tán (`p0_ch.py`) | 94 s | 12 bản đồ |
| `02-try-kego200.md` | bản thử `p0_aicells2.py` trên Kẻ Gỗ 200, thêm tối đa 2 AI cell | 34 s | 6/7/8 AI cell: 16,5/13,0/10,7 kJ |
| `03-old-kego200.md`, `04-eval-old-kego200.md` | bản cũ trên cùng bản đồ, chấm cùng cách (`evalset.py`) | 6 s | 6 AI cell, 16,1 kJ |
| `05-compare.md`, `compare.sh` | cũ và mới trên 12 bản đồ, mới thêm tối đa 4 AI cell, ngân sách 10 kJ/năm ở ρ = 5 | 1 113 s | bảng ở P0-DEV 9.8 |
| `06-pieces.md`, `pieces.py` | số mảnh của đồ thị cặp CGW, cỡ bài phủ tập | vài giây | mỗi bản đồ một mảnh; 119–904 biến |
| `07-hotspot.txt`, `hotspot.py` | node tốn nhất nằm ở đâu, hai bản đồ | vài giây | đều trong AI cell (AI node hay CGW) |

Đầu ra không commit, trong scratchpad của phiên `forest/` (`pl-*`, `c-s1`, `a1-s1`, `a2-s1`). Mã mới: `paper/j1/analysis/p0_aicells2.py`;
script đánh giá trong thư mục log này. Còn dang dở: bản thử tiếp theo (P0-DEV 9.8, đề xuất), chờ người dùng đồng ý và chốt ngân sách.
