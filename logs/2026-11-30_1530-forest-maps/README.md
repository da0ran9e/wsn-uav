---
status: history
updated: 2026-11-30
---
# Bản đồ rừng cho mission.py, R theo kênh và mật độ, cờ kênh và đo liên kết cho river-bin (chatlog mục 445–447)

Mục đích: ba bước đầu ở mục 4 của [P0-INSIGHTS](../../paper/j1/P0-INSIGHTS-vi.md), với R chọn theo kênh và mật độ node (mục 447).

Mã mới hoặc sửa:
- `uav-l2/tools/g2g_forest.py` (mới): kênh rừng Azevedo cộng suy hao lắp đặt ΔL, quy tắc R = max(R_L, R_ρ), khoảng cách tới nền nhiễu;
- `uav-l2/tools/map_gen.py`: R đọc từ biến môi trường `SIGDROP_R` (mặc định 100), để 41 tệp dùng `map_gen` không phải sửa;
- `paper/j1/analysis/osm_park.py --mask`: lưu lớp phủ 10 m, AOI, mặt nước và đầm lầy OSM (`maps-forest/<khu>/mask.npz`, 19–46 KB);
- `uav-l2/tools/forest_map.py` (mới): lưới lục giác đỉnh nhọn ở R bất kỳ từ mask, chọn hộp có nhiều bờ hồ nhất, phần đất liền lớn nhất,
  chia cụm tối đa 2,08 km², đặt node trên điểm ảnh đất, ghi các tệp bản đồ của `mission.py` và hình;
- `uav-l2/tools/mission.py --forest DIR --box KM --vd --dl --probe`: dùng bản đồ rừng, truyền `--radius` cho deploy-bin, `--g2gPl0
  --g2gExp --g2gSigma --pairSep` và `--probe` cho river-bin; bản đồ tổng hợp không thêm cờ nào;
- `uav-coop2/examples/coop2-river.cc`: các cờ trên, mặc định bằng hằng cũ; `--probe=K` lập kế hoạch (cặp gateway, đường ETX trong cell)
  trên ước lượng (s + 1/2)/(2K + 1) từ 2K beacon.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `radius.md` | `g2g_forest.py` | dưới 1 s | VD 1,5, ΔL 10 dB: R_L 106 m; R = 105 m ở 816/km², 140 m ở 400, 170 m ở 280 |
| `mask-<khu>.md` | `osm_park.py ... --find 30 --mask` (Kẻ Gỗ, Algonquin, Bàu Sấu, dữ liệu đã cache) | 4–9 s mỗi khu | mask.npz; các tệp khác không đổi |
| `build.md`, `build2.md` | `cmake --build cmake-cache --target uav-coop2-river` | 28 s, 18 s | không cảnh báo; lần 2 chỉ sửa dòng log in khoảng cách cặp gateway |
| `regress-run.md` | `mission.py` k8, r100, seed 1, chỉ River (`rf`), binary mới, mọi cờ mặc định | 742 s | |
| `regress-compare.md` | `compare.sh` | 1 s | 24/24 tệp giống bản S0 (runs.csv mọi cột trừ wallS; crit.csv, energy.csv từng byte) |
| `flags.md` | `flags.sh`: river-bin cụm 1 của k8 với kênh rừng, và với `--probe=10` | 541 s | kiểm đường mã, không phải kết quả (bitmap lượt bay của kênh phố) |
| `geometry.md` | `geometry.sh`: ba bản đồ rừng qua `mission.py --geometry` (bản đồ, deploy, tour) và hình | 38 s | xem dưới |

Kết quả `flags.md`, cụm 1 của k8: kênh rừng xong 5/5 critical cell sau 100,5 s mô phỏng (kênh phố 89,9 s), số chặng 294 752 so với
375 909, MAC bỏ cuộc 22 197 so với 16 774; `--probe=10` trên kênh phố xong sau 88,4 s, 356 063 chặng.

Ba bản đồ rừng (R = 105 m, VD 1,5, ΔL 10 dB, node cách 35 m, seed 1), hình `paper/j1/figures/forest-<khu>-R105.png`:

| Khu | Hộp | Cell đất | Cell hồ | Lỗ | Độ vòng p90 | Node | Cụm | Tour |
|---|---|---|---|---|---|---|---|---|
| Kẻ Gỗ | 6 km | 919 | 304 | 25 % | 2,43 | 20 587 | 13 | 50,1 km, 1 002 s |
| Algonquin | 6 km | 907 | 342 | 27 % | 1,10 | 20 420 | 13 | 49,7 km, 994 s |
| Bàu Sấu (đối chứng) | 5,3 km | 913 | 44 | 4,6 % | 1,09 | 21 211 | 13 | 45,5 km, 910 s |

Dữ liệu chạy (không commit): `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/NEWBIN-S1` (binary
mới, river-bin sha256 bf4b6f2b…), `…/k9/S1REG`, `…/k9/S1FLAG`, `…/scratchpad/forest/`.

Còn dở: chưa chạy lượt bay và River trên bản đồ rừng (ước khoảng 40–45 phút máy mỗi bản đồ, chờ người dùng đồng ý); chưa có mô hình
năng lượng (bước 4).
