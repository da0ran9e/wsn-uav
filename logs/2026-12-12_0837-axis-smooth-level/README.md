---
status: current
updated: 2026-12-12
---
# Lượt bay ngắn không thành cụm: mức làm mịn và ngưỡng độ dài (chatlog mục 518)

Mục đích: đường bay của mục 514–517 còn nhiều lượt quay về ngắn, không đủ dài để thành một cụm; bạn đề xuất loại chúng bằng cách chỉnh mức làm
mịn ranh giới đất liền. Quét `--smooth` cho `p0_axis.py --route parallel`, rồi thử thêm `--min-pass` (mới, bỏ lượt quay về ngắn hơn quãng
bay của một cụm, cell của chúng do bước uốn phủ). Kết quả ở [REVIEW](../../paper/j1/REVIEW-vi.md) mục 4.15.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `sweep-crash.md` | `compare_level.py`, mức làm mịn 1; 1,5; 2; 2,5; 3 | khoảng 1 phút | dừng ở Algonquin 100 mức 3: bước 7 không chia được cụm, bước 8 lỗi (lỗi có từ trước); script được sửa để ghi bản đồ đó là không chạy được |
| `sweep.md`, `sweep.json` | như trên, chạy lại | khoảng 3 phút | lượt ngắn cộng 12 bản đồ 18 / 16 / 11 / 7 / 11, cell vượt số chặng 5 / 5 / 16 / 27 / 63, vi phạm cụm 13 / 14 / 21 / 29 / 32 |
| `minpass.md`, `minpass.json` | `compare_level.py`: làm mịn 1 và 1,5; thêm `--min-pass 1` với làm mịn 1; 1,5; 2 | khoảng 3 phút | làm mịn 1,5 và bỏ lượt ngắn: 0 lượt ngắn, quãng bay 347 km (mặc định 382), quãng chuyển 25 km (61), cell vượt số chặng 5, vi phạm cụm 17 (13), chỗ uốn 145 (51); làm mịn 1 bỏ lượt ngắn không chia được cụm ở Kẻ Gỗ 400 |
| `tables.md`, `tables.py` | bảng cho REVIEW mục 4.15 | tức thì | ba bảng |
| `fig.md` | `fig_axis_1212.py --what=parallel --smooth=1.5 --min-pass=1` trên Kẻ Gỗ 200, Kẻ Gỗ 816, Bàu Sấu 816, Algonquin 816 và 12 bản đồ | khoảng 1 phút | `paper/j1/figures/axis517-*-smooth1.5-min-pass1*.png` |

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/` như log 2026-12-11_1300-axis-parallel.

Còn dang dở: chờ bạn chọn mặc định (làm mịn 1,5 và bỏ lượt ngắn, hay chọn mức làm mịn riêng từng bản đồ); lượt chính vẫn đi vào thùy lớn ở
biên bên ép (Algonquin 816) và cuộn lại ở Kẻ Gỗ 200; bước 8 lỗi khi bước 7 không chia được cụm chưa sửa.
