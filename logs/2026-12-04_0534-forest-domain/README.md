---
status: current
updated: 2026-12-04
---
# Ba bản đồ rừng trên miền theo lưu vực con (chatlog mục 457)

Mục đích: dựng lại ba bản đồ rừng với miền nhiệm vụ theo ranh giới địa hình (cách A bạn chọn), khoảng 25 km² đất, ưu tiên hồ lớn rõ rệt.
Báo cáo: [REVIEW](../../paper/j1/REVIEW-vi.md) mục 1.5.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `domain.md` | `forest_domain.py` bản đầu trên ba cửa sổ 10 km | 15 s | Kẻ Gỗ và Algonquin không có ứng viên gần 25 km² (mảnh đất liền lớn nhất 20,8 và 21,5 km²); Bàu Sấu chọn được |
| `mask-kego-w20.md`, `mask-algonquin-w20.md` | `osm_park.py --size 20 --mask` quanh tâm cũ, tải thêm lớp phủ, OSM, độ cao | 98 và 134 s | `maps-forest/kego-w20`, `algonquin-w20`; vùng xét 242,8 và 400 km² |
| `domain-kego-w20.md`, `domain-algonquin-w20.md` | `forest_domain.py --prefer lakes` trên cửa sổ 20 km | 8 s mỗi khu | chọn theo bờ hồ rõ rệt dài nhất; về sau bị thay |
| `regress-box.sh`, `regress-box.md` | dựng lại ba bản đồ hộp sau khi thêm `--domain`, so với `p0b-<khu>` | vài giây | 31 tệp mỗi khu giống từng byte |
| `build-maps.sh`, `build-maps.md` | `forest_map.py --domain` trên ba miền đầu | vài giây | Kẻ Gỗ độ vòng p90 1,15 (hộp cũ 2,44) |
| `scratch.md` | phân tích tạm: độ vòng mọi ứng viên, đất hai bờ nhánh hồ | 18 s | không ứng viên Kẻ Gỗ nào vòng vì nước hẹp ở đầu nhánh hồ chặn đất ở lưới 25 m |
| `domain2-<khu>.md` | `forest_domain.py` sau khi sửa: nước hẹp dưới 100 m không chặn, chọn theo độ vòng trong số miền có từ 80 % bờ trên hồ rõ rệt | 3–8 s mỗi khu | Kẻ Gỗ seed 328, Algonquin seed 141, Bàu Sấu seed 43 (đối chứng, ít bờ nhất) |
| `build-maps2.md`, `build-maps3.md` | `forest_map.py --domain` trên miền mới; lần ba chỉ đổi màu hình (cụm kề nhau khác màu) | vài giây | 895 / 904 / 886 cell đất, 13 cụm mỗi khu, độ vòng p90 2,04 / 1,42 / 1,00 |
| `review.md` | `review_domain_1204.py`: kiểm như REVIEW mục 1.2 và hình rv4 | 3 s | `domain-maps.json`; 0 thiết bị trên nước, cụm đều liền, trạm gốc cách cell xa nhất 7,3–8,3 km |

Mã mới hoặc sửa: `uav-l2/tools/forest_domain.py` (mới), `uav-l2/tools/forest_map.py` (`--domain`, tô cụm kề nhau khác màu),
`uav-l2/tools/mission.py` (`--domain`), `paper/j1/analysis/review_domain_1204.py` (mới).

Dữ liệu: `paper/j1/maps-forest/{kego-w20,algonquin-w20}/` (mask, độ cao 25 m `dem.npz` 2,2 và 1,4 MB, miền `domain.npz`),
`paper/j1/maps-forest/bausau/{dem,domain}.npz`, được commit. Bản đồ cell (không commit, dựng lại được từ mask, miền và seed):
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/dom-<khu>/`. Hình: `paper/j1/figures/park-*-w20`,
`fd-<khu>-domain`, `fd-<khu>-map`, `rv4-domain-maps`.

Còn dở: chưa chạy lại deploy, chọn AI node, lịch và năng lượng trên bản đồ mới; chờ bước 2 của việc kiểm lại (rải mạng cảm biến).
