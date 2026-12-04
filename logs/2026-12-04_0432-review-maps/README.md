---
status: history
updated: 2026-12-04
---
# Soát phần bản đồ rừng, và bản thử miền theo lưu vực con (chatlog mục 455–456)

Mục đích: bước 1 của việc kiểm lại từng phần (mục 455): soát ba bản đồ rừng đang dùng ở pha 0; sau nhận xét của bạn (mục 456) thêm bản
thử miền nhiệm vụ theo ranh giới thật thay cho hộp vuông. Báo cáo: [REVIEW](../../paper/j1/REVIEW-vi.md) mục 1.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `rebuild.md` | `forest_map.py` dựng lại ba bản đồ từ `maps-forest/<khu>/mask.npz` (hộp 6 / 6 / 5,3 km, seed 1), so với `p0b-<khu>` | vài giây mỗi khu | `map.json`, `clusters.csv`, `domain-cells.csv`, `sky.csv` và 13 tệp node giống từng byte |
| `boxes.md` | bản quét hộp thử trong scratchpad (`review/boxes.py`): độ vòng p90 của cả cửa sổ và mọi vị trí hộp | khoảng 1 phút | Algonquin: hộp đang dùng 1,10, cả cửa sổ 1,40, hộp cùng quy tắc tối đa 1,21 |
| `review.md` | `review_maps_1204.py`: kiểm và hình rv1, rv2 (chạy ba lần: lần hai đổi màu hồ sang xám để không lẫn với bậc thiết bị thấp nhất, lần ba sửa chú thích) | 15 s | `results/maps.json`, `results/boxes-<khu>.json`; 0 thiết bị trên nước; cụm đều liền |
| `units.md` | `domain_units_1204.py`: lưu vực con từ độ cao và miền thử 25 km² (chạy hai lần: lần hai sửa phần đất đổ thẳng ra hồ, bỏ lưu vực bị biên cửa sổ cắt, giữ mảnh liền lớn nhất) | dưới 1 phút | `results/units.json`; miền thử 20,8 / 21,5 / 27,8 km² đất |

Hình: `paper/j1/figures/rv1-maps`, `rv2-boxes`, `rv3-units`, mỗi hình bản không chữ và bản `-labelled`. Lưới lưu vực con 25 m
(`units-<khu>.npz`, 0,3–0,6 MB mỗi khu, không commit):
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/units/`.

Kết quả chính: ba bản đồ dựng đúng như mô tả; điểm cần quyết là miền hình vuông (mục 456), Algonquin ít đường vòng, địa hình chưa có trong
kênh, khoảng cách LoRa từ trạm gốc tới CH (6,6–7,4 km). Còn dở: chờ bạn chọn cách lấy miền (đề xuất theo lưu vực con), rồi dựng lại bản đồ
và chạy lại các bước sau.
