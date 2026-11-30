---
status: history
updated: 2026-11-30
---
# Khảo sát rừng có hồ, đầm cho bản đồ S1 (chatlog mục 445)

Mục đích: cửa sổ Cát Tiên cũ không có mặt nước, nên tìm các khu rừng, vườn quốc gia, khu bảo tồn khác trên thế giới có hồ và đầm làm vùng
đặt mạng lồi lõm, theo S1 của [SIM-PLAN](../../paper/j1/SIM-PLAN-vi.md).

Script `paper/j1/analysis/osm_park.py` được mở rộng ở lần này:
- bước 0 `--find KM`: dò cửa sổ 10 km nhiều bờ nước nhất trong hộp KM × KM, trên lớp phủ ESA WorldCover 2021 (đọc thẳng các tệp COG trên
  S3 bằng rasterio, khoảng 3 s mỗi cửa sổ);
- lớp phủ WorldCover 10 m cho từng cell (cây gỗ, đất trống, khu dân cư, mặt nước, đầm lầy cỏ); đầm lầy OSM (`natural=wetland`);
- `--R` cho bán kính cell; lỗ, độ lồi, cụm lỗ, đất liền lớn nhất, mật độ bờ, độ vòng của đường nhiều chặng; tệp `cells.csv`;
- hình vẽ lớp phủ WorldCover thay lớp rừng OSM (lớp rừng OSM không dùng được, xem INDEX cũ).

Lệnh: `bash logs/2026-11-30_1225-forest-wet-scan/run.sh [KHU ...]`, mỗi khu một bước `<khu>.md` (tâm và ranh giới tra bằng Nominatim,
`--find 30`). Chạy cả 15 khu một lượt (khoảng 14 phút, phần lớn là tải tile OSM), rồi đổi quy tắc đầm lầy OSM (chỉ tính là lỗ khi
WorldCover thấy dưới nửa cell có cây, vì OSM ở Białowieża gắn thẻ rừng ngập là `wetland` không ghi `swamp`) và chạy lại 12 khu đầu từ
cache (khoảng 1,5 phút). Hai dòng "command not found" cuối lượt đầu là do sửa `run.sh` lúc nó đang chạy, không ảnh hưởng kết quả.
`table.md`: bảng tổng hợp (`table.py`).

Đầu vào: OSM API (map call, ODbL), Terrarium z13, WorldCover v200 tải 2026-11-30; cache thô ở
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/wet/` (không commit). Đã bỏ Spreewald (nhiều ruộng) và
Vodlozersky (ranh giới quá lớn); Boundary Waters, Kinabatangan, Sundarbans không tra được trên Nominatim.

Đầu ra: `paper/j1/maps-forest/<khu>/{summary.md, stats.json, cells.csv, trails.geojson, streams.geojson}`, bảng ở
[maps-forest/INDEX](../../paper/j1/maps-forest/INDEX.md), 30 hình `paper/j1/figures/park-<khu>[-labelled].png`.

Kết quả chính: sáu khu có 17–35 % cell là lỗ (Algonquin, Quetico, Hossa, Müritz, Kẻ Gỗ, Đồng Nai ven hồ Trị An); Kẻ Gỗ có độ vòng p90 lớn
nhất (2,37), Algonquin có nhiều đất tách rời nhất (đất liền lớn nhất 94,5 %). Rừng kín (Chitwan, Białowieża, Okefenokee, Tanjung Puting,
Bàu Sấu) gần như không có lỗ ở cỡ 10 km. Đề xuất bản đồ S1: Kẻ Gỗ, Algonquin, đối chứng Bàu Sấu.

Còn dở: chưa chuyển `cells.csv` sang định dạng bản đồ của `mission.py`; chưa cắt vùng con 15–25 cụm cho chiến dịch.
