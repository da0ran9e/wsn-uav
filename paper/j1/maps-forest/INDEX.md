---
status: current
updated: 2026-12-04
---
# Bản đồ mẫu rừng và khu bảo tồn (J1 bối cảnh v2, chatlog mục 410)

Mỗi khu một cửa sổ 10 × 10 km (cỡ một chuyến bay), cắt theo ranh giới khu bảo vệ trong OSM. Sinh bằng `paper/j1/analysis/osm_park.py`,
log `logs/2026-11-26_1500-park-maps/`, hình `paper/j1/figures/park-<khu>[-labelled].png`. Dữ liệu (c) OpenStreetMap contributors,
ODbL; độ cao từ Terrarium tiles z13 (SRTM và nguồn khác), lấy mẫu lưới 25 m.

Xếp từ phẳng tới dốc. Chênh cao cell là hiệu độ cao lớn nhất và nhỏ nhất trong bán kính 100 m quanh tâm cell R = 100 m (trung vị /
phân vị 90). Cell sát tuyến là cell có tâm cách đường mòn hoặc đường xe không quá 100 m.

| Khu | Địa hình | Vùng xét (km²) | Độ cao (m) | Độ dốc trung vị (°) | Diện tích dốc > 30° | Chênh cao cell (m) | Đường mòn (km/km²) | Cell sát tuyến | Suối (km) | Toà nhà |
|---|---|---|---|---|---|---|---|---|---|---|
| [VQG Cát Tiên (Đồng Nai)](cattien/summary.md) | rừng đất thấp, phẳng | 92.2 | 83–247 | 4.2 | 0 % | 14 / 26 | 0.44 | 8 % | 9.8 | 31 |
| [NP Bayerischer Wald (Đức)](bayerwald/summary.md) | núi thấp, thoải | 59.4 | 764–1440 | 10.1 | 0 % | 44 / 79 | 2.64 | 44 % | 178.4 | 281 |
| [VQG Cúc Phương (Ninh Bình)](cucphuong/summary.md) | núi đá vôi karst | 87.8 | 20–600 | 22.9 | 27 % | 92 / 140 | 0.29 | 8 % | 0.0 | 12 |
| [Yosemite NP (Mỹ)](yosemite/summary.md) | núi granit, thung lũng sâu | 100.0 | 1203–2766 | 20.3 | 29 % | 91 / 295 | 1.66 | 27 % | 82.4 | 1246 |
| [VQG Bạch Mã (Huế)](bachma/summary.md) | núi ven biển | 81.0 | 32–1455 | 27.5 | 40 % | 126 / 185 | 0.09 | 4 % | 28.5 | 16 |
| [Great Smoky Mountains NP (Mỹ)](smokies/summary.md) | núi rừng, suối dày | 100.0 | 730–2025 | 28.6 | 42 % | 118 / 157 | 0.72 | 19 % | 169.6 | 16 |
| [Kinabalu Park (Malaysia)](kinabalu/summary.md) | núi cao, đỉnh 4 095 m | 87.6 | 1002–4057 | 30.8 | 52 % | 152 / 296 | 0.23 | 4 % | 24.0 | 136 |
| [VQG Hoàng Liên (Lào Cai)](hoanglien/summary.md) | núi cao, Fansipan | 70.1 | 1180–3117 | 32.4 | 58 % | 156 / 227 | 0.25 | 5 % | 10.9 | 316 |

Lưu ý dữ liệu:
- Lớp rừng của OSM không dùng được: đa giác rừng lớn bị cắt ở biên cửa sổ nên nhiều khu ra gần 0 % dù thực tế là rừng kín.
- Đường mòn và suối ở các vườn Việt Nam trên OSM có thể thưa hơn thực tế nhiều (Cúc Phương không có suối nào trong OSM; vùng karst cũng ít
  suối mặt). Mật độ đường mòn vì vậy là cận dưới, nhất là với Việt Nam.
- Kinabalu: vùng quanh đỉnh bị nhoè do dữ liệu SRTM thiếu và được nội suy. Cát Tiên: địa hình phẳng nên bóng đổ chủ yếu là nhiễu tán
  rừng trong SRTM.
- Bayerischer Wald: nửa phía đông cửa sổ nằm ngoài ranh giới (bên Séc), nên vùng xét chỉ 59 km².
- Yosemite, Kinabalu và Hoàng Liên có nhiều toà nhà vì cửa sổ chứa thung lũng Yosemite, khu trụ sở vườn Kinabalu và rìa thị xã Sa Pa.

## Khảo sát rừng có hồ, đầm (chatlog mục 445)

Cửa sổ 10 × 10 km, R = 100 m, sinh bằng `osm_park.py --find 30`: trong hộp 30 × 30 km quanh điểm tra từ Nominatim, chọn cửa sổ có nhiều
bờ nhất trên mỗi km² đất (cạnh giữa đất và mặt nước hay đầm lầy cỏ, trên lưới WorldCover khoảng 110 m), trong số các cửa sổ nằm ít nhất
80 % trong khu bảo vệ, có từ 60 % cây gỗ trên đất và 5–35 % nước hay đầm; không cửa sổ nào đạt thì giữ tâm cũ. Lỗ là cell có từ nửa diện
tích là nước hoặc đầm lầy cỏ theo WorldCover, hoặc có tâm trong mặt nước OSM, hoặc trong đầm lầy không cây của OSM mà WorldCover thấy dưới
nửa cell có cây. Log `logs/2026-11-30_1225-forest-wet-scan/`, hình `paper/j1/figures/park-<khu>[-labelled].png`, lớp phủ từng cell ở
`<khu>/cells.csv`. Lớp phủ (c) ESA WorldCover project 2021, CC BY 4.0.

Cột: độ lồi là số cell đất chia số cell của lưới nằm trong bao lồi các cell đất; cụm lỗ trong là cụm lỗ không chạm biên vùng xét; đất liền
lớn nhất là tỉ lệ cell đất thuộc thành phần liên thông lớn nhất; độ vòng p90 là phân vị 90 của tỉ số chặng qua cell đất trên chặng qua lưới
đầy đủ, cho các cặp cell cách nhau từ 1 km.

| Khu | Cửa sổ đạt / xét | Vùng xét km² | Cây gỗ % | Đất trống % | Nước % | Đầm cỏ % | Cell lỗ % (WC / OSM) | Cây gỗ trên đất % | Độ lồi | Cụm lỗ trong (≥ 3 cell) | Đất liền lớn nhất | Cặp bờ / cell đất | Độ vòng p90 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Cát Tiên, Bàu Sấu (VN)](bausau/summary.md) | 0 / 420 | 98.6 | 88 | 12 | 0.0 | 0.0 | 1.2 (0.1 / 1.2) | 89 | 0.976 | 3 (3) | 1.0 | 0.031 | 1.0 |
| [KBT Đồng Nai, hồ Trị An (VN)](dongnai/summary.md) | 39 / 420 | 99.8 | 52 | 14 | 34.2 | 0.0 | 34.6 (34.1 / 2.5) | 79 | 0.732 | 7 (1) | 0.996 | 0.226 | 1.095 |
| [U Minh Thượng (VN)](uminhthuong/summary.md) | 0 / 420 | 67.8 | 54 | 45 | 0.1 | 0.6 | 1.5 (0.4 / 1.5) | 55 | 0.985 | 8 (6) | 1.0 | 0.055 | 1.0 |
| [Ba Bể (VN)](babe/summary.md) | 0 / 400 | 73.6 | 91 | 4 | 4.2 | 0.0 | 5.3 (3.8 / 5.2) | 95 | 0.795 | 3 (2) | 1.0 | 0.112 | 1.452 |
| [KBT Kẻ Gỗ (VN)](kego/summary.md) | 75 / 420 | 80.7 | 73 | 5 | 21.7 | 0.0 | 21.5 (21.5 / 0.0) | 92 | 0.697 | 10 (3) | 0.999 | 0.275 | 2.372 |
| [Chitwan (Nepal)](chitwan/summary.md) | 0 / 420 | 99.3 | 99 | 1 | 0.2 | 0.0 | 0.4 (0.1 / 0.3) | 99 | 0.991 | 2 (0) | 1.0 | 0.014 | 1.0 |
| [Kaziranga (Ấn Độ)](kaziranga/summary.md) | 0 / 420 | 97.0 | 65 | 32 | 2.7 | 0.2 | 7.6 (2.2 / 7.5) | 68 | 0.922 | 86 (16) | 0.999 | 0.318 | 1.04 |
| [Tanjung Puting (Indonesia)](tanjungputing/summary.md) | 0 / 420 | 100.0 | 86 | 14 | 0.0 | 0.1 | 0.0 (0.0 / 0.0) | 86 | 1.0 | 0 (0) | 1.0 | 0.0 | 1.0 |
| [Białowieża (Ba Lan)](bialowieza/summary.md) | 0 / 400 | 90.0 | 97 | 2 | 0.0 | 0.4 | 1.7 (0.1 / 1.7) | 99 | 0.955 | 10 (4) | 1.0 | 0.053 | 1.0 |
| [Hossa (Phần Lan)](hossa/summary.md) | 2 / 400 | 80.7 | 80 | 5 | 12.6 | 2.3 | 19.0 (13.3 / 18.3) | 93 | 0.73 | 62 (24) | 0.993 | 0.623 | 1.286 |
| [Müritz (Đức)](muritz/summary.md) | 72 / 420 | 85.5 | 72 | 12 | 14.6 | 1.3 | 17.0 (15.5 / 16.4) | 84 | 0.752 | 24 (9) | 0.971 | 0.346 | 1.095 |
| [Plitvice (Croatia)](plitvice/summary.md) | 0 / 400 | 100.0 | 94 | 4 | 1.7 | 0.0 | 1.9 (1.6 / 1.8) | 96 | 0.981 | 5 (3) | 1.0 | 0.055 | 1.042 |
| [Algonquin (Canada)](algonquin/summary.md) | 352 / 400 | 100.0 | 73 | 1 | 23.5 | 2.3 | 28.2 (25.3 / 25.3) | 96 | 0.72 | 32 (9) | 0.945 | 0.509 | 1.574 |
| [Quetico (Canada)](quetico/summary.md) | 400 / 400 | 100.0 | 78 | 1 | 21.8 | 0.0 | 23.9 (21.3 / 18.6) | 95 | 0.762 | 61 (28) | 0.984 | 0.776 | 1.446 |
| [Okefenokee (Mỹ)](okefenokee/summary.md) | 0 / 420 | 100.0 | 98 | 2 | 0.0 | 0.2 | 0.1 (0.1 / 0.0) | 98 | 0.999 | 3 (0) | 1.0 | 0.007 | 1.0 |

Nhận xét:
- Sáu khu có lỗ đáng kể: Algonquin, Quetico (hồ băng hà), Hossa (hồ và đầm lầy than bùn), Müritz (hồ), Kẻ Gỗ và Đồng Nai (hồ chứa). Kẻ Gỗ
  có độ vòng lớn nhất (2,37) vì lòng hồ cắt chéo cửa sổ; Algonquin có nhiều đất tách rời nhất (đất liền lớn nhất 94,5 %).
- Ở cỡ 10 km, các khu rừng kín không có mặt nước đáng kể: Bàu Sấu (các bàu chỉ khoảng 1 % số cell), Chitwan, Tanjung Puting, Białowieża,
  Okefenokee (đầm lầy có cây bách, WorldCover tính là cây gỗ), Plitvice (hồ nhỏ và hẹp).
- Kaziranga là đồng cỏ ngập xen rừng (32 % đất trống), U Minh Thượng là rừng tràm có nhiều đất trống; cả hai không phải rừng có hồ.
- Ba Bể và Hossa nhỏ hơn cửa sổ nên ít hoặc không cửa sổ nào nằm 80 % trong khu bảo vệ.
- WorldCover và OSM bù cho nhau: hồ chứa lớn (Trị An, Kẻ Gỗ) là quan hệ OSM lớn bị cắt ở biên cửa sổ nên OSM bỏ sót; các bàu ở Bàu Sấu
  và nhiều bãi đầm ở Kaziranga thì WorldCover xếp vào đồng cỏ.
- Đề xuất cho S1: Kẻ Gỗ và Algonquin, đối chứng là Bàu Sấu ([P0-INSIGHTS](../P0-INSIGHTS-vi.md) mục 5).

## Cửa sổ 20 km cho miền theo lưu vực con (chatlog mục 457)

[kego-w20](kego-w20/summary.md) và [algonquin-w20](algonquin-w20/summary.md) cùng tâm với kego và algonquin, cửa sổ 20 km để lưu vực
con quanh hồ không bị biên cửa sổ cắt. Hai thư mục này và bausau có thêm `dem.npz` (độ cao lưới 25 m) và `domain.npz` (miền nhiệm vụ của
`uav-l2/tools/forest_domain.py`, dùng qua `forest_map.py --domain`). Xem [REVIEW](../REVIEW-vi.md) mục 1.5.
