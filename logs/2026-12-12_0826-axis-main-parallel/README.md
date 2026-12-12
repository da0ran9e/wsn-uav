---
status: current
updated: 2026-12-12
---
# Một trục chính, các lượt quay về theo dải khoảng cách ưu tiên (chatlog mục 514–517)

Mục đích: dựng đường bay giả định theo hình bạn vẽ (mục 514): một trục chính trên bản đồ đã làm mịn, chỗ rộng thì ép sang một bên và thêm
trục phụ song song; không ép quá sát biên, khoảng cách lớn nhất ở đầu đường bay, giảm dần khi UAV quay lại (mục 515), không nhỏ hơn tầm phủ
của UAV, kể cả ở đầu mút (mục 516); các trục cách nhau theo cùng khoảng cách, khoảng cách là ưu tiên (mục 517). Cài trong
`paper/j1/analysis/p0_smooth.py` (`step4a`, `step5a`, `bend_to_cover`), gọi qua `p0_axis.py --route parallel`. Kết quả ở
[REVIEW](../../paper/j1/REVIEW-vi.md) mục 4.14.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `cover.md`, `cover.py` | khoảng cách thẳng từ tâm cell tới lượt bay gần nhất so với số chặng, ba bản đồ, bản không uốn | vài giây | cell cách không quá khoảng lệch tối đa trừ nửa cell đều trong số chặng cho phép; dùng để chọn khoảng cách của lượt chính (tầm với ngang trừ một cell) và ngưỡng của bước uốn |
| `compare.md`, `compare.json` | `compare_parallel.py`: cũ, men biên, làm mịn, bản mới khi chưa có bước uốn, bản khoảng cách không giảm | khoảng 3 phút | bản mới 373 km, nhưng 56 cell vượt số chặng, 41 vi phạm cụm; dẫn tới bước uốn |
| `compare-final.md`, `compare-final.json` | như trên, bản mới có bước uốn, thêm `--bend 0` và `--edge-min 10` | khoảng 3 phút | cộng 12 bản đồ: quãng bay 610 / 411 / 392 / 382 km, cua gắt 997 / 839 / 215 / 122, quay đầu 51 / 18 / 34 / 7, cell vượt số chặng 0 / 0 / 0 / 5, vi phạm cụm 9 / 8 / 5 / 13 |
| `tables.md`, `tables.py` | bảng cho REVIEW mục 4.14 | tức thì | hai bảng |
| `fig.md` | `fig_axis_1212.py --what=parallel` trên Kẻ Gỗ 200, Bàu Sấu 816, Algonquin 816, Kẻ Gỗ 816 và 12 bản đồ | khoảng 1 phút | `paper/j1/figures/axis517-*.png` và bản `-labelled` |

Kiểm thêm trong phiên: bản cũ (`--route trunk`, mặc định) vẫn ra 36 tệp giống từng byte bản đã commit. Trong lúc làm có ba bản trung gian chạy
thử trên ba bản đồ, không ghi log: lượt chính đặt đúng ở tầm với ngang (16, 57, 55 cell vượt số chặng trên Kẻ Gỗ 200, Bàu Sấu 816, Algonquin
816), lùi một cell (2, 21, 6), rồi lượt quay về theo dải (bản của `compare.md`).

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/` như log 2026-12-11_1300-axis-parallel.

Còn dang dở: chờ bạn xác nhận hai cách hiểu (tầm phủ của UAV là tầm phủ A2G 200 m; hai lượt kề nhau cách nhau gấp đôi khoảng cách ưu tiên),
chọn giữ bước uốn hay không, và có dùng bản này làm mặc định, chuyển sang C++ không.
