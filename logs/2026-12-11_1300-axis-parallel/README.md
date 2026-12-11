---
status: current
updated: 2026-12-11
---
# Đường men biên thay cho thân chính có nhánh trong chia cụm theo trục (chatlog mục 512)

Mục đích: bạn chỉ ra rằng bước 4 của thuật toán chia cụm theo trục ([REVIEW](../../paper/j1/REVIEW-vi.md) mục 4.9–4.10) lấy trục rồi rẽ
nhánh và thêm làn để phủ đủ, trong khi trục là ước lượng đường bay; đề xuất ép trục chính sang một bên và dựng trục phụ song song ở đoạn rộng.
Log này đo vì sao bản cũ sinh nhánh, cài thử biến thể đường men biên (`paper/j1/analysis/p0_axis.py --route passes`) và so với bản cũ trên
12 bản đồ. Kết quả và cách làm ghi ở REVIEW mục 4.12.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `why-branch.md`, `why_branch.py`, `why_branch.json` | đo bước 3–5 của bản cũ: độ sâu dọc thân chính so với tầm phủ một lượt, cell vượt khoảng lệch trước khi thêm làn, từng nhánh và làn | vài giây mỗi bản đồ | cell vượt đều do xa trục theo lưới, không do thiếu cặp CGW; 9 bản đồ có dải rộng hơn tầm phủ một lượt, Kẻ Gỗ 200 và Algonquin 100 sinh làn vì thùy hẹp cụt |
| `compare-slack.md`, `compare-slack.json` | `compare_routes.py --slack=0,1,2`: bản đầu của biến thể (vòng ngoài lùi về phía mép 0, 1, 2 cell) | khoảng 2 phút | mới ngắn hơn cũ ở mọi bản đồ, nhưng ở Algonquin 400 khoảng lùi sinh hai vòng sát nhau (vòng ngoài không còn với tới giữa dải) |
| `compare-slack2.md`, `compare-slack2.json` | như trên sau khi sửa: chỉ lùi khi một vòng vẫn với tới giữa dải | khoảng 2 phút | khoảng lùi 2 tốt nhất hoặc ngang trên gần hết bản đồ, chọn làm mặc định |
| `check-walk.md`, `check_walk.py` | kiểm đường đi vòng: khép kín, số chỗ nhảy không quá hai lần số vòng nối vào, mọi cell trong khoảng lệch tối đa, đường chỉ đi trên vùng có mạng | khoảng 15 s | đạt cả 12 bản đồ (sau khi thêm luật chỉ nối vòng khi phủ thêm cell) |
| `compare-final.md`, `compare-final.json` | `compare_routes.py --slack=2 --ablation`: bản cũ, đường men biên, và đường khép vòng không có lượt song song (`--side-passes 0`) | khoảng 2 phút | quãng bay tính cả đoạn từ BS và về BS: 411 so với 610 km cộng 12 bản đồ (32,5 %), 57 % phần giảm nhờ lượt song song; phủ 90 % cell sớm hơn ở mọi bản đồ; vi phạm hình dạng 8 so với 9 |
| `tables.md`, `tables.py` | bảng markdown cho REVIEW mục 4.12 từ hai tệp json | tức thì | ba bảng của mục 4.12 |
| `fig.md` | `fig_axis_1211.py` trên Bàu Sấu 816 (vùng đặt lượt bay, đường bay, cụm), Kẻ Gỗ 200 (đường bay, cụm), Algonquin 816 (đường bay), 12 bản đồ | khoảng 1 phút | `paper/j1/figures/axis512-*.png` và bản `-labelled` (hình 29–33 của REVIEW) |
| `fig-extra.md` | như trên: vùng đặt lượt bay ở Algonquin 400, Kẻ Gỗ 816, Algonquin 100 và cụm Algonquin 100, vẽ lại bằng mã cuối các hình đã dùng khi dò lỗi | vài giây | `axis512-passes-algonquin400.png`, `axis512-passes-kego816.png`, `axis512-passes-algonquin100.png`, `axis512-clusters-algonquin100.png` và bản `-labelled` |

Kiểm thêm, chạy trong phiên, không có tệp log riêng: tách phần dựng chặng bay và làm trơn của bước 5 thành hàm `fly` rồi chạy lại bản cũ trên
12 bản đồ, so với bản đã commit (`git show HEAD:paper/j1/analysis/p0_axis.py`): 36 tệp đầu ra giống từng byte; sau khi thêm biến thể, kiểm lại
với `--route trunk` mặc định, vẫn giống từng byte, nên bản C++ trong `wsn-p0` (đã khớp từng byte với bản cũ) không bị ảnh hưởng.

Hình dò lỗi trong lúc làm (Bàu Sấu 816 bản thử đầu với vòng ngoài ở độ sâu 5 và nhiều làn vuông góc, Algonquin 400 có hai vòng sát nhau, Kẻ
Gỗ 816 có vòng thừa quanh hồ nhỏ) không giữ được: hình cùng tên đã vẽ lại bằng mã cuối, riêng bản thử `axis512-clusters-algonquin400.png` bị
xoá trước lần vẽ cuối. Mã của các bản thử không còn; số của chúng nằm trong `compare-slack.md`.

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/`: bản đồ `pl-<miền>-<mật độ>-disc/` và `c467ch-s1/` (cell, CGW,
node của mục 467), như log 2026-12-06_0411-clusters-axis.

Còn dang dở: chờ bạn quyết có dùng đường men biên làm mặc định và chuyển sang C++ không; thùy hẹp cụt vẫn phải bay vào rồi ra; bước 8 và 10
còn chuyển cell nằm trên đường bay (một cụm ở Algonquin 100 bị tour vào hai lần); vấn đề mở khác ở REVIEW mục 4.12.
