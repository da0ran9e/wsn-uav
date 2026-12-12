---
status: current
updated: 2026-12-12
---
# Kiểm lại từng phần của mô phỏng J1 bản rừng

Theo chatlog mục 455: kiểm lại từng phần trước khi làm tiếp, mỗi phần một mục, bắt đầu từ bản đồ. Hình trong tài liệu này là bản
không chữ (mục 63, 456); chú thích dưới hình giải thích màu và nét, bản có nhãn cùng tên thêm `-labelled`.

## 1. Bản đồ (04/12, mục 455–456)

Log: [logs/2026-12-04_0432-review-maps](../../logs/2026-12-04_0432-review-maps/README.md). Mã soát:
[`review_maps_1204.py`](analysis/review_maps_1204.py), [`domain_units_1204.py`](analysis/domain_units_1204.py).

### 1.1 Cách dựng hiện nay

`osm_park.py` cắt cửa sổ 10 km quanh mỗi khu: lớp phủ ESA WorldCover 2021 (10 m), mặt nước và đầm lầy từ OSM, ranh giới khu bảo tồn
từ OSM, độ cao Terrarium. `forest_map.py` đặt lưới lục giác R = 105 m; cell là hồ khi từ nửa số điểm ảnh trở lên là nước hay đầm lầy
cỏ. Miền nhiệm vụ là phần đất liền lớn nhất trong một hộp vuông 6 km (Bàu Sấu 5,3 km), hộp đặt ở chỗ có nhiều cạnh đất–hồ nhất trong số
các vị trí có 10–35 % cell hồ. Miền chia 13 cụm, mỗi cụm tối đa 72 cell (2,08 km²). Thiết bị rải đều trên điểm ảnh đất, 816 thiết bị/km²;
trạm gốc đặt 1 km phía nam miền.

![Hình 1. Ba bản đồ đang dùng](figures/rv1-maps.png)

Hình 1, từ trái sang phải Kẻ Gỗ, Algonquin, Bàu Sấu: cell tô theo số thiết bị (xanh nhạt nhất dưới 10, đậm nhất 35–45), viền đen là
ranh giới cụm, ô xám là hồ, tam giác đen là trạm gốc.

### 1.2 Những gì đã kiểm và đúng

| Kiểm | Kẻ Gỗ | Algonquin | Bàu Sấu |
|---|---|---|---|
| Dựng lại từ mask, so với bản đồ pha 0 đang dùng | giống từng byte | giống từng byte | giống từng byte |
| Thiết bị nằm trên điểm ảnh nước hay đầm lầy cỏ | 0 | 0 | 0 |
| Thiết bị mỗi cell: trung vị, nhỏ nhất; số cell dưới 10 thiết bị | 23, 8; 9 | 22, 6; 5 | 23, 9; 2 |
| Cell ven hồ (đất dưới 80 % diện tích) | 87 | 73 | 16 |
| Cụm: số cell; cụm nào cũng liền | 62–72; có | 53–72; có | 63–72; có |
| Lớp phủ dưới thiết bị: cây / cỏ / cây trồng | 92,6 / 6,4 / 0,8 % | 99,8 / 0,2 / 0 % | 84,9 / 13,8 / 1,3 % |
| Khoảng cách từ cell tới trạm gốc | 1,0–7,4 km | 1,0–7,4 km | 1,0–6,6 km |

Kênh tính lại khớp tệp `map.json`: PL(1 m) 47,31 dB, số mũ 2,6126, tầm tin cậy R_L 106 m, nên R = 105 m. Số liệu bản đồ trong
[REPORT-2026-12-01](REPORT-2026-12-01-vi.md) mục 10 và [P0-MODEL](P0-MODEL-vi.md) khớp với tệp.

### 1.3 Điểm cần sửa hoặc cần bạn quyết

1. Miền nhiệm vụ không khớp mô tả bài toán (nhận xét của bạn, mục 456). Biên ngoài là hộp vuông, chỉ hồ làm miền không lồi; Bàu Sấu gần
   như lồi, đất chiếm 0,97 diện tích bao lồi. Bản thử miền theo ranh giới thật ở mục 1.4.
2. Algonquin gần như không có đường vòng. Hộp đang dùng có độ vòng p90 là 1,10, ngang Bàu Sấu (1,09), trong khi cả cửa sổ 10 km là 1,40.
   Trong các vị trí hộp 6 km có 10–35 % hồ và từ 850 cell đất, không hộp nào vượt 1,21; hộp vòng nhất (2,93) có hồ chiếm 47 % và chỉ 641
   cell đất (hình 2). Quy tắc chọn hộp đếm cạnh đất–hồ, mà bờ hồ dài không có nghĩa là đường phải vòng.
3. Địa hình chưa có trong kênh mặt đất. Chênh cao trong phạm vi một cell: Kẻ Gỗ trung vị 37 m, p90 75 m; Bàu Sấu 23 và 65 m; Algonquin
   14 và 32 m. Thiết bị gắn cao 1–1,5 m, nên ở Kẻ Gỗ đồi có thể chắn liên kết giữa hai sườn.
4. Trạm gốc đặt 1 km phía nam là quy ước, cell xa nhất cách 6,6–7,4 km. Trạm gốc liên lạc với CH bằng LoRa; ở khoảng cách này trong rừng
   cần kiểm lại ở bước deploy (repo ghi một case study của Semtech: LoRa 400–500 m trong rừng, [SIM-G2G-RADIO](SIM-G2G-RADIO-vi.md) mục 3).
5. Mật độ 816 thiết bị/km² đã chốt là giả định hướng tới tương lai (mục 409); cách rải, đều hay dọc tuyến, vẫn mở
   ([CONTEXT](CONTEXT-vi.md) mục 4 dòng b). OSM gần như không có đường mòn trong cửa sổ Kẻ Gỗ (0,4 km), Algonquin có 29 km, Bàu Sấu 19 km,
   nên rải theo tuyến hiện chỉ làm được ở hai khu sau.
6. Cả ba khu dùng một bộ kênh (VD 1,5) dù kiểu rừng khác nhau. Cỏ và đất trồng trong miền (tới 15 % ở Bàu Sấu) suy hao ít hơn rừng, nên ở
   đó kênh đang tính nặng hơn thực tế.

![Hình 2. Algonquin: hộp đang dùng và mọi vị trí hộp](figures/rv2-boxes.png)

Hình 2. Trái: cửa sổ 10 km của Algonquin, cell đất xanh lá, hồ xám, khung đen là hộp đang dùng, khung đỏ là hộp có độ vòng lớn nhất. Phải:
mỗi điểm là một vị trí hộp, trục ngang là phần cell hồ trong hộp (0–65 %), trục dọc là độ vòng p90 (1,0–3,0); cam là Kẻ Gỗ, xanh dương
Algonquin, xanh lá Bàu Sấu; vòng tròn là hộp đang dùng; dải xám là khoảng 10–35 % hồ mà quy tắc chọn hộp yêu cầu.

### 1.4 Miền theo ranh giới thật: bản thử theo lưu vực con

`domain_units_1204.py` chia mỗi cửa sổ 10 km thành lưu vực con từ độ cao (25 m): lấp chỗ trũng về phía biên cửa sổ và mặt nước, hướng
dòng chảy theo dốc lớn nhất, dòng suối là chỗ thoát nước từ 0,5 km² trở lên, mỗi đoạn suối giữa hai chỗ hợp lưu có một lưu vực con, phần
đất đổ thẳng ra hồ nhập vào lưu vực con gần nhất. Biên lưu vực con là sống núi, bờ hồ và biên cửa sổ. Miền thử bắt đầu từ lưu vực con chứa
tâm hộp đang dùng, ghép dần lưu vực con kề (qua đất, trong khu bảo tồn, bỏ những lưu vực bị biên cửa sổ cắt) tới khi đủ 25 km² đất, rồi
giữ mảnh đất liền lớn nhất.

| Khu | Miền thử: đất, số lưu vực con | Đất / bao lồi: miền thử | Đất / bao lồi: hộp vuông | Biên của miền thử |
|---|---|---|---|---|
| Kẻ Gỗ | 20,8 km², 18 | 0,69 | 0,76 | bờ đông hồ chứa, ranh giới khu bảo tồn ở phía bắc, sống núi |
| Algonquin | 21,5 km², 10 | 0,66 | 0,73 | bờ các hồ, sống núi thấp; có hồ nhỏ bên trong |
| Bàu Sấu | 27,8 km², 29 | 0,79 | 0,97 | sống núi thấp; hai hồ nhỏ bên trong |

![Hình 3. Miền thử theo lưu vực con](figures/rv3-units.png)

Hình 3, từ trái sang phải Kẻ Gỗ, Algonquin, Bàu Sấu: nền là bóng địa hình, xanh nhạt là nước và đầm lầy cỏ, nét xanh dương là dòng
suối tính từ độ cao, nét xám là ranh giới lưu vực con, nét cam là ranh giới khu bảo tồn, khung đứt nét là hộp vuông đang dùng, vùng xanh
ngọc là miền thử.

Ba cách lấy miền theo ranh giới thật:
- A, theo địa hình: ghép lưu vực con như bản thử, ranh giới khu bảo tồn cắt khi đi qua. Làm được cho cả ba khu với dữ liệu đang có. Ở khu
  phẳng như Bàu Sấu, sống núi thấp nên biên khó nhận ra trên thực địa.
- B, theo ranh giới địa lý: ranh giới khu bảo tồn cộng sông và đường lấy từ OSM. Cửa sổ 10 km của Algonquin nằm trọn trong khu bảo tồn,
  Bàu Sấu gần như trọn, nên ở hai khu này phải dựa vào sông và đường, tức phụ thuộc OSM vẽ đủ hay không.
- C, cả một khu bảo tồn nhỏ cỡ 20–40 km² làm miền: biên là ranh giới pháp lý thật, nhưng phải khảo sát chọn khu mới.

Tôi đề xuất A. Làm tiếp gồm: thêm cách lấy miền theo mặt nạ vào `forest_map.py` (cell thuộc miền khi từ nửa diện tích nằm trong miền và
không phải lỗ), dựng lại ba bản đồ, chạy lại deploy, chọn AI node, lịch và mô hình năng lượng, khoảng 15 phút máy, rồi kiểm lại các số đã
báo.

### 1.5 Ba bản đồ trên miền theo lưu vực con (mục 457)

Bạn chọn cách A, giữ khoảng 25 km² đất, ưu tiên miền có hồ lớn rõ rệt hơn miền có nhiều hồ nhỏ rải rác. Log:
[logs/2026-12-04_0534-forest-domain](../../logs/2026-12-04_0534-forest-domain/README.md). Mã: [`forest_domain.py`](../../uav-l2/tools/forest_domain.py)
chọn miền và ghi `maps-forest/<khu>/domain.npz`; `forest_map.py --domain` (qua `mission.py --forest ... --domain`) dựng lưới cell trên
miền đó: cell đất thuộc miền khi từ nửa số điểm ảnh đất của nó nằm trong miền, cell hồ là cell hồ có tâm trong bao lồi của miền. Kiểm và
hình: [`review_domain_1204.py`](analysis/review_domain_1204.py).

So với bản thử ở mục 1.4 có ba thay đổi:
1. Cửa sổ của Kẻ Gỗ và Algonquin mở rộng lên 20 km quanh tâm cũ (`maps-forest/kego-w20`, `algonquin-w20`). Trong cửa sổ 10 km, sau khi bỏ
   lưu vực con bị biên cửa sổ cắt, mảnh đất liền lớn nhất chỉ còn 20,8 và 21,5 km². Bàu Sấu giữ cửa sổ 10 km.
2. Nước hẹp dưới 100 m (suối, kênh, ao nhỏ) không chia cắt đất, vì liên kết với tới R_L = 106 m và cell 105 m phần lớn vẫn là đất ở chỗ
   đó. Trước khi sửa, ở lưới 25 m hai bờ nhánh hồ chứa Kẻ Gỗ chỉ nối với nhau ở thượng nguồn, ngoài phạm vi 25 km², nên không miền nào ôm
   được đầu nhánh hồ.
3. Quy tắc chọn: trong các miền có từ 80 % chiều dài bờ nằm trên hồ rộng từ 0,25 km² (hồ rõ rệt), lấy miền có độ vòng p90 lớn nhất. Lần
   đầu tôi lấy miền có bờ hồ lớn dài nhất, và Kẻ Gỗ ra một miền men theo một bờ hồ chứa với độ vòng p90 chỉ 1,15 (hộp cũ 2,44): bờ dài
   không bắt đường phải vòng, đúng như điểm 2 của mục 1.3.

Bàu Sấu giữ vai đối chứng gần như không có lỗ ([P0-INSIGHTS](P0-INSIGHTS-vi.md) mục 5), nên lấy miền chạm ít bờ hồ nhất (`--prefer none`).

![Hình 4a. Kẻ Gỗ: miền theo lưu vực con trong cửa sổ 20 km](figures/fd-kego-domain.png)

![Hình 4b. Algonquin: miền theo lưu vực con trong cửa sổ 20 km](figures/fd-algonquin-domain.png)

![Hình 4c. Bàu Sấu: miền đối chứng trong cửa sổ 10 km](figures/fd-bausau-domain.png)

Hình 4a–4c: nền là bóng địa hình, xanh dương đậm là hồ rộng từ 0,25 km², xanh nhạt là nước khác (ao nhỏ, suối, kênh), nét xám mảnh là
ranh giới lưu vực con, nét cam là ranh giới khu bảo tồn (cửa sổ Algonquin nằm trọn trong khu nên không có nét cam), vùng xanh ngọc có
viền là miền đã chọn. Ở Kẻ Gỗ miền ôm đầu nhánh đông nam của hồ chứa, nhánh hồ ăn sâu vào giữa miền; ở Algonquin hai nhánh hồ ăn sâu
vào miền, biên đông nam là bờ một hồ lớn.

| Kiểm | Kẻ Gỗ | Algonquin | Bàu Sấu |
|---|---|---|---|
| Cửa sổ; số lưu vực con ghép | 20 km; 16 | 20 km; 15 | 10 km; 29 |
| Cell đất (km²) | 895 (25,6) | 904 (25,9) | 886 (25,4) |
| Cell hồ trong bao lồi của miền | 192 | 189 | 6 |
| Đất / bao lồi: miền mới (hộp cũ) | 0,71 (0,74) | 0,69 (0,77) | 0,80 (0,93) |
| Độ vòng p90: miền mới (hộp cũ) | 2,04 (2,44) | 1,42 (1,10) | 1,00 (1,09) |
| Bờ trên hồ rõ rệt; số ao nhỏ chạm miền | 31 trên 32 km; 4 | 30 trên 36 km; 12 | 0,8 km; 0 |
| Thiết bị; nằm trên điểm ảnh nước hay đầm lầy cỏ | 20 299; 0 | 20 375; 0 | 20 711; 0 |
| Thiết bị mỗi cell: trung vị, nhỏ nhất; số cell dưới 10 thiết bị | 23, 8; 4 | 22, 8; 5 | 23, 11; 0 |
| Cell ven hồ (đất dưới 80 % diện tích) | 67 | 68 | 2 |
| Cụm: số, số cell; cụm nào cũng liền | 13, 51–72; có | 13, 51–72; có | 13, 49–72; có |
| Lớp phủ dưới thiết bị: cây / cỏ / cây trồng | 94,2 / 5,0 / 0,6 % | 99,9 / 0,1 / 0 % | 99,1 / 0,9 / 0 % |
| Trạm gốc 1 km phía nam miền: khoảng cách tới cell | 1,2–7,3 km | 2,3–8,3 km | 1,8–7,7 km |

Độ vòng tính như `forest.json`: số chặng qua cell đất chia cho khoảng cách lục giác, cặp cell cách nhau từ 1 km, 40 nguồn. Ở bước chọn miền,
`forest_domain.py` đo trên ô vuông 175 m, đường đi tám hướng, ra Kẻ Gỗ 1,61 và Algonquin 1,52; tôi chưa tách nguyên nhân chênh với số trên
lưới cell (Kẻ Gỗ 2,04, Algonquin 1,42).

![Hình 5. Ba bản đồ trên miền theo lưu vực con](figures/rv4-domain-maps.png)

Hình 5, từ trái sang phải Kẻ Gỗ, Algonquin, Bàu Sấu, mã màu như hình 1: cell tô theo số thiết bị (xanh nhạt nhất dưới 10, đậm nhất
35–45), viền đen là ranh giới cụm, ô xám là cell hồ trong bao lồi của miền, tam giác đen là trạm gốc.

Các điểm của mục 1.3 sau khi đổi miền:
- Điểm 1 (miền vuông) đã xử lý. Điểm 2: Algonquin có đường vòng, p90 tăng từ 1,10 lên 1,42; Kẻ Gỗ giảm từ 2,44 xuống 2,04 nhưng vẫn vòng
  nhất.
- Điểm 6: cỏ dưới thiết bị ở Bàu Sấu giảm từ 13,8 % còn 0,9 %, vì miền mới tránh vùng trảng cỏ; Kẻ Gỗ còn 5 %.
- Điểm 4 nặng hơn: trạm gốc vẫn đặt theo quy ước 1 km phía nam hộp bao của miền, cell xa nhất cách 7,3–8,3 km. Trạm gốc ở Kẻ Gỗ và
  Algonquin rơi vào rừng trong khu bảo tồn, ở Bàu Sấu rơi ra ngoài cửa sổ 10 km. Vị trí trạm gốc xét cùng bước 2 (rải mạng).
- Điểm 3 (địa hình chưa vào kênh) và điểm 5 (cách rải thiết bị) chưa đổi; điểm 5 là bước 2.

Chưa chạy lại deploy, chọn AI node, lịch và năng lượng trên ba bản đồ mới, vì bước 2 có thể đổi cách rải thiết bị.

## 2. Rải mạng cảm biến (04/12, mục 457)

Log: [logs/2026-12-04_0559-review-deploy](../../logs/2026-12-04_0559-review-deploy/README.md). Mã soát: [`review_deploy_1204.py`](analysis/review_deploy_1204.py), chạy trên ba bản đồ của mục 1.5.

### 2.1 Cách rải hiện nay

| Thành phần | Mô hình | Ở đâu |
|---|---|---|
| Số thiết bị | 816 thiết bị/km² đất (một thiết bị mỗi ô 35 × 35 m), giả định hướng tới tương lai (mục 409) | `forest_map.py` bước 4 |
| Vị trí | mỗi thiết bị rơi vào một điểm ảnh đất 10 m chọn ngẫu nhiên đều, lệch ngẫu nhiên trong điểm ảnh; không xét địa hình, đường mòn, suối | như trên |
| Loại | 30 % có camera (K9-PARAMS mục 5), rút ngẫu nhiên lúc lập kế hoạch; còn lại là cảm biến chuyển tiếp; gắn cao 1–1,5 m, CC2652P +10 dBm, suy hao lắp đặt 10 dB | `p0_tsch.py`, [ENERGY-MODEL](ENERGY-MODEL-vi.md), `g2g_forest.py` |
| AI node | loại b: chạy pin, chip AI bậc MCU, đặt được ở mọi cell; trạm gốc chọn AI cell với H = 5 | `p0_ai.py`, [P0-DEV](P0-DEV-vi.md) |
| CL, CH, cặp gateway | CL theo ETX, CH ở cell tâm cụm, một cặp gateway cho mỗi hai cell kề | `p0_deploy.py` |
| LoRa | CH có thêm LoRa (SX1262) nói thẳng với trạm gốc; trạm gốc phát bản tin đánh thức qua LoRa | [STATEMENT](STATEMENT-vi.md) III.1 ý 5, III.4 |
| Trạm gốc | mô tả: trạm kiểm lâm bìa rừng có LoRa gateway (STATEMENT III.1 ý 7); mã: 1 km phía nam hộp bao của miền | `restructure.bs_point` |

### 2.2 Số kiểm trên ba bản đồ mới

| Kiểm | Kẻ Gỗ | Algonquin | Bàu Sấu |
|---|---|---|---|
| Thiết bị mỗi km² cell đất | 792 | 787 | 816 |
| Khoảng cách tới thiết bị gần nhất: p5, trung vị, p95 | 4,6 / 16,5 / 35 m | 4,7 / 16,6 / 34,7 m | 4,5 / 16,4 / 34,4 m |
| Thiết bị có láng giềng trong 5 m | 5,9 % | 5,9 % | 6,3 % |
| Thiết bị mỗi cell: nhỏ nhất, trung vị, lớn nhất; hệ số biến thiên | 8, 23, 39; 0,23 | 8, 22, 37; 0,23 | 11, 23, 38; 0,21 |
| Khe: khoảng cách từ điểm đất tới thiết bị gần nhất, p99 và lớn nhất | 44 và 80 m | 43 và 94 m | 43 và 105 m |
| Láng giềng trong R_L = 106 m: trung vị, nhỏ nhất | 27, 2 | 27, 3 | 28, 4 |
| Camera mỗi km²; đất trong 12 m của một camera | 240; 10,5 % | 238; 10,5 % | 247; 10,6 % |
| Suối tính từ độ cao (lưu vực từ 0,5 km²); đường mòn OSM, trong miền | 14,2 km; 0 km | 6,6 km; 3,8 km | 24,0 km; 12,1 km |
| Đất trong 50 m của suối; của đường mòn | 6,9 %; 0 % | 3,3 %; 1,4 % | 11,4 %; 4,2 % |
| CH ở tâm cụm tới trạm gốc hiện tại: nhỏ nhất, trung vị, lớn nhất | 1,95 / 4,4 / 6,7 km | 2,7 / 5,4 / 7,5 km | 2,3 / 4,1 / 7,0 km |
| CH trong 2,05 km của trạm gốc hiện tại; nếu trạm gốc đặt trong miền ở chỗ gần mọi CH nhất | 1 trên 13; 4 (xa nhất 3,1 km) | 0; 7 (3,1 km) | 0; 7 (3,1 km) |

Tầm 12 m là tầm hồng ngoại thụ động (PIR) phát hiện người trong ExScal ([ghi chú arora2005](../../research_notes/literature/papers/arora2005-exscal.md)),
tính cả vòng tròn nên 10,5 % là cận trên. Mốc 0,86 và 2,05 km là tầm LoRa (433 và 868 MHz) đo trong rừng rất rậm và rừng thưa hơn,
theo tóm tắt của [Ojo và cộng sự 2021](https://doi.org/10.3390/fi13050115) (từ internet; trang bài chặn tải tự động nên chưa đọc toàn văn,
chưa rõ độ cao ăng-ten và băng tần ứng với từng số).

![Hình 6. Thiết bị trong ô 1 km nhiều đất nhất của mỗi bản đồ](figures/rv5-deploy-zoom.png)

Hình 6, từ trái sang phải Kẻ Gỗ, Algonquin, Bàu Sấu, mỗi ô 1 × 1 km: chấm xám là thiết bị chuyển tiếp, chấm cam là camera, viền xám là
cell, chuỗi ô vuông xanh dương là suối tính từ độ cao, đường chấm nâu là đường mòn OSM (chỉ ô Bàu Sấu có).

![Hình 7. CH và tầm LoRa quanh trạm gốc](figures/rv6-lora-reach.png)

Hình 7, từ trái sang phải Kẻ Gỗ, Algonquin, Bàu Sấu: cell đất xanh nhạt, hồ xám, chấm là CH ở tâm cụm (xanh ngọc nếu trong 2,05 km
của trạm gốc, đen nếu xa hơn), tam giác đen là trạm gốc hiện tại, vòng liền 0,86 km và vòng đứt 2,05 km quanh nó, tam giác trắng là chỗ
đặt trạm gốc trong miền gần mọi CH nhất.

### 2.3 Điểm cần sửa hoặc cần bạn quyết

1. Rải ngẫu nhiên đều tạo cụm và khe: 6 % thiết bị có láng giềng trong 5 m, có chỗ cách thiết bị gần nhất 80–105 m, cell có từ 8 tới 39
   thiết bị. Liên kết thì không thiếu (trung vị 27 láng giềng trong R_L). Triển khai thật đặt theo vị trí định trước: ExScal đặt lưới đều,
   đánh dấu bằng máy toàn đạc, và ghi rằng lệch 5 m vẫn đủ phủ và kết nối; GreenOrbs đặt "đều trên thực địa" (repo,
   [arora2005](../../research_notes/literature/papers/arora2005-exscal.md), [liu2013](../../research_notes/literature/papers/liu2013-greenorbs.md)).
   Phương án: (a) giữ ngẫu nhiên đều; (b) lưới đều 35 m có lệch ngẫu nhiên vài mét, bỏ điểm rơi xuống nước; (c) mỗi cell một số thiết bị
   cố định đặt đều trong cell. Tôi nghiêng về (b): gần cách người ta lắp thật, mật độ giữ nguyên, khe và cụm biến mất. Đã chốt ở mục 459: rải
   ngẫu nhiên giãn cách gần đều, nhiều mức mật độ, không mức nào làm vỡ mesh ([P0-DEV](P0-DEV-vi.md) mục 8).
2. Camera rải như mọi thiết bị nên chỉ khoảng 10 % đất nằm trong tầm 12 m của một camera. Người đi ngang một cell (dây cung trung bình
   143 m) đi qua tầm của trung bình 0,4–0,8 camera (camera nhìn một quạt 60° hay cả vòng), tức $p^{\mathrm d}$ của STATEMENT IV.8 ý 44
   vào khoảng 0,3–0,55 nếu camera nào trong tầm cũng chụp và nhận ra người; con số thật thấp hơn. Theo Koester, người lạc trong hoang dã,
   nhất là người bị thương, thường được tìm thấy gần một tuyến có thể đi theo như suối, đường mòn, đường (internet, lời Koester trong bài
   [Longreads 2024](https://longreads.com/2024/02/16/the-burgeoning-science-of-search-and-rescue/), chưa có số cho người đi bộ đường dài);
   repo có số cho người mất trí: 38 % tìm thấy ở suối và rãnh ([koester1992](../../research_notes/literature/papers/koester1992-alzprofiles.md)).
   Trong ba miền, dải 50 m quanh suối
   và đường mòn chỉ chiếm 3–15 % đất. Phương án: (a) camera đều như nay; (b) dồn một phần camera vào dải quanh suối và đường mòn, phần
   còn lại đều; (c) giữ đều nhưng tăng tỉ lệ camera. Tiên nghiệm vị trí vẫn đều (mục 414) trong cả ba; (b) cần thêm giả định người hay đi
   theo tuyến, tức chạm vào mô hình di chuyển đang mở (IV.8 ý 43).
3. LoRa từ CH tới trạm gốc không đủ tầm. CH cách trạm gốc hiện tại 2–7,5 km, trong khi LoRa đo với nút sát đất trong rừng chỉ đạt 0,86 km
   (rừng rậm) tới 2,05 km (rừng thưa), một nghiên cứu khác của nhóm KU Leuven khoảng 1 km trong rừng (internet,
   [arXiv 1909.08300](https://arxiv.org/pdf/1909.08300), theo đoạn trích tìm kiếm);
   repo chỉ có case study của Semtech ghi 400–500 m ([SIM-G2G-RADIO](SIM-G2G-RADIO-vi.md) mục 3). Chỉ 1 trong 39 CH nằm trong 2,05 km.
   Đặt trạm gốc ngay trong miền thì CH xa nhất vẫn cách 3,1 km. Phương án: (a) gateway LoRa của trạm gốc đặt trên cột cao hay đỉnh đồi
   (repo chưa có số đo cho gateway cao trong rừng, nên đây là giả định cần ghi rõ); (b) thêm vài trạm chuyển tiếp LoRa chạy pin mặt trời ở
   chỗ trống trong miền, như bờ hồ; (c) CH chuyển tiếp LoRa cho nhau; (d) bản tin đi qua mạng 802.15.4 từ CH gần trạm gốc nhất, chậm và
   tốn năng lượng hơn.
4. Vị trí trạm gốc: quy ước 1 km phía nam hộp bao không gắn với chỗ thật nào. STATEMENT đặt nó ở trạm kiểm lâm bìa rừng. OSM ghi 3,4 km
   đường xe bên trong khu bảo tồn trong cửa sổ Kẻ Gỗ, không có ở Algonquin và Bàu Sấu; đường và trạm kiểm lâm ngay ngoài ranh giới thì tôi
   chưa tra. Phương án:
   (i) giữ quy ước; (ii) điểm thật gần miền nhất: cuối đường xe, trạm kiểm lâm, bến thuyền; (iii) chỗ trống ven hồ trong miền. Vị trí trạm
   gốc đổi cả quãng bay của UAV lẫn câu hỏi LoRa ở điểm 3.
5. Thuộc tính obs, cpu, comm của mỗi thiết bị là phần còn lại của bộ sinh bản đồ cũ, chỉ `deploy-bin` dùng để chọn CL; `p0_deploy.py`
   đã chọn CL theo ETX. Khi ghi vai mới vào tệp deploy cho pha 1 thì bỏ được.

Chưa chạy lại deploy, AI node, lịch và năng lượng; chờ bạn chọn ở điểm 1–4.

### 2.4 Cơ chế rải node và chọn CH, từng bước (mục 458)

Log: [logs/2026-12-04_0904-node-ch](../../logs/2026-12-04_0904-node-ch/README.md). Trước khi soát, tôi chạy `deploy-bin` (qua
`mission.py --phase0`) và `p0_deploy.py` trên ba bản đồ của mục 1.5. [`review_nodech_1204.py`](analysis/review_nodech_1204.py) dựng lại
từng bước từ đầu vào của bước đó rồi so với tệp các công cụ đã ghi. Hình vẽ trên Kẻ Gỗ; số ghi theo thứ tự Kẻ Gỗ / Algonquin / Bàu Sấu.

#### Rải node (`forest_map.py`)

1. Phân loại điểm ảnh và cell. Điểm ảnh 10 m là lỗ khi WorldCover xếp nó vào nước hay đầm lầy cỏ, khi nó nằm trong mặt nước OSM, hoặc
   khi nó nằm trong đầm lầy OSM mà WorldCover không xếp là cây. Lưới lục giác R = 105 m phủ cửa sổ. Một cell có từ nửa số điểm ảnh nằm
   trong khu bảo tồn thì là cell đất nếu lỗ chiếm dưới nửa số điểm ảnh đó, ngược lại là cell hồ.
2. Chọn cell của miền. Cell đất thuộc miền khi từ nửa số điểm ảnh đất của nó nằm trong miền theo lưu vực con (`domain.npz`, lưới 25 m);
   giữ mảnh liền lớn nhất. Ranh giới miền vì vậy đi theo cạnh cell. 2,4–4,5 % đất của miền theo lưu vực con (0,6–1,1 km²) rơi vào cell
   hồ hay cell ngoài miền nên không có thiết bị, phần lớn là dải đất ven bờ trong cell hồ (hình 8, ô trái, xanh lá nhạt). Ngược lại, cell
   miền ôm thêm 0,45–0,63 km² đất ngoài miền theo lưu vực con và 0,01–0,94 km² nước.
3. Số thiết bị. N bằng diện tích điểm ảnh đất của các cell miền chia cho 35² m², làm tròn: 24,9 / 25,0 / 25,4 km² đất cho 20 299 / 20 375 /
   20 711 thiết bị, đúng 816,3 thiết bị mỗi km² đất.
4. Vị trí. Lặp tới khi đủ N: rút đều một điểm ảnh đất của các cell miền, rút đều một điểm trong ô 10 m đó, bỏ lượt nếu điểm rơi sang
   cell ngoài miền. Mỗi thiết bị nhận thêm ba số obs, cpu, comm rút đều trong khoảng (0, 1), phần còn lại của bộ sinh bản đồ cũ. Kết quả
   là N điểm độc lập, phân bố đều trên phần đất của miền; không thiết bị nào nằm trên điểm ảnh lỗ.

Kiểm: dựng lại ra đúng từng thiết bị ở cả ba bản đồ. Chỉ 38 / 40 / 22 lượt bị bỏ trên khoảng 20 300 lượt rút, đều ở cell sát cell ngoài
miền. So số thiết bị mỗi cell với kỳ vọng tính từ số điểm ảnh đất của cell, chi bình phương chia bậc tự do là 1,00 / 0,97 / 1,01. Độ phân
tán 8–39 thiết bị mỗi cell ở mục 2.2 vì vậy hoàn toàn do rút ngẫu nhiên độc lập, không do lỗi. Kỳ vọng mỗi cell thấp nhất 11,7 ở cell
ven bờ, trung vị 23,2. Camera (30 %) và AI node không chọn ở bước này: camera rút sau trong `p0_tsch.py`, AI node là CL của AI cell do
`p0_ai.py` chọn.

![Hình 8. Rải node: điểm ảnh, lượt rút và số thiết bị mỗi cell](figures/n1-placement.png)

Hình 8, ô 700 m ở Kẻ Gỗ, chỗ có hồ và nhiều lượt bị bỏ nhất. Trái: điểm ảnh 10 m, xanh lá đậm là đất trong cell miền, xanh lá nhạt là
đất trong cell ngoài miền, xanh dương là lỗ; viền đậm là cell miền, viền mảnh là cell khác. Giữa: như ô trái, thêm thiết bị (chấm đen) và
lượt bị bỏ (dấu x đỏ cam). Phải: mỗi cell miền tô theo số thiết bị trừ kỳ vọng rồi chia căn kỳ vọng, xanh là thiếu, cam là thừa, xám
nhạt là gần kỳ vọng, màu đậm nhất ứng với ±3; cell ngoài miền để trắng.

#### Chia cụm (`partition.py`)

5. Số cụm bằng số cell chia 72 rồi làm tròn lên, 72 là phần nguyên của 2,08 km² chia diện tích một cell; cả ba bản đồ đều 13 cụm.
6. Medoid đầu: một cell rút ngẫu nhiên (seed 1), rồi lần lượt thêm cell xa các medoid đã có nhất, tính theo số chặng qua cell đất.
7. Lan: mọi cụm lan cùng lúc từ medoid của nó theo số chặng; cell về cụm nào tới nó trước khi cụm đó đủ 72 cell. Cell bị các cụm đầy vây
   kín (lượt đầu 33 / 98 / 18 cell) về cụm nhỏ nhất kề nó. Cụm quá 72 cell đẩy cell biên qua chuỗi cụm kề tới cụm còn chỗ, không lấy
   cell nào làm cụm đứt đôi.
8. Medoid mới là cell có tổng số chặng tới các cell khác trong cụm nhỏ nhất. Lặp bước 7–8 tới khi medoid đứng yên: 8 / 8 / 5 vòng.

Kiểm: dựng lại trùng `clusters.csv` ở cả ba bản đồ; cụm 51–72 / 51–72 / 49–72 cell, cụm nào cũng liền.

![Hình 9. Chia cụm: medoid đầu, lượt lan đầu, cụm cuối](figures/n2-clusters.png)

Hình 9, Kẻ Gỗ. Trái: cell miền xanh lá nhạt, hồ xám, chấm đen là 13 medoid đầu. Giữa: sau lượt lan đầu, mỗi cụm một màu, viền đen là
ranh giới cụm, cell xám đậm là cell bị vây chưa thuộc cụm nào. Phải: cụm và medoid sau vòng cuối. Một cụm giữ một màu ở ô giữa và ô
phải; màu lặp lại ở các cụm không kề nhau.

#### Chọn CL (`p0_deploy.py`, quy tắc đang dùng)

9. Liên kết: khi lập kế hoạch, trạm gốc chưa biết che khuất nên dùng suy hao trung bình của kênh bản đồ (PL(1 m) 47,31 dB gồm suy hao
   lắp đặt, số mũ 2,61) và tỉ lệ nhận gói dưới fading Rayleigh, phát +10 dBm, độ nhạy −100 dBm. Liên kết dùng được khi tỉ lệ nhận gói từ
   0,1, tức tới 345 m; chi phí là ETX, nghịch đảo của tỉ lệ nhận gói.
10. CL của mỗi cell là thiết bị tới được nhiều thiết bị trong cell nhất, rồi có tổng ETX nhỏ nhất theo đường ít ETX nhất tới các thiết bị
    đó, rồi có obs × cpu × comm lớn nhất.

Kiểm: cell rộng nhiều nhất 210 m, nên mọi cặp thiết bị trong cell đều là liên kết trực tiếp dùng được, và mọi đường ít ETX nhất đều chỉ
một chặng (100 % ở cả ba bản đồ). Quy tắc vì vậy thu về một câu: CL là thiết bị có tổng ETX liên kết trực tiếp tới các thiết bị khác nhỏ
nhất, tức gần như thiết bị ở giữa cell. CL cách trọng tâm các thiết bị trong cell trung vị 16–17 m, quy tắc cũ 63–64 m; ETX gom trung
bình 1,04 thay vì 1,10; CL đổi ở 853 / 860 / 845 cell. Quy tắc cũ của `deploy-bin` lấy thiết bị có obs × cpu × comm lớn nhất, mà ba số đó
rút ngẫu nhiên, nên thực chất là một thiết bị bất kỳ của cell.

![Hình 10. Chọn CL trong một cell, và khoảng cách CL tới giữa cell](figures/n3-cl.png)

Hình 10. Trái: một cell của Kẻ Gỗ có 23 thiết bị, mỗi chấm tô theo ETX trung bình tới các thiết bị khác (đậm là nhỏ), nét xám là liên
kết trực tiếp từ CL mới, vòng đen là CL mới, vòng cam là CL cũ. Phải: mọi cell của Kẻ Gỗ, phân bố khoảng cách từ CL tới trọng tâm thiết
bị của cell, đen là quy tắc mới, cam là quy tắc cũ; trục ngang 0–100 m, mỗi bậc 5 m, trục dọc là số cell.

#### Chọn CH (`p0_deploy.py`, quy tắc đang dùng)

11. Cell tâm cụm: trong đồ thị cell của cụm (hai cell nối nhau khi chung cạnh, chỉ đi trong cụm), lấy cell có độ lệch tâm nhỏ nhất, tức
    số chặng tới cell xa nhất của cụm nhỏ nhất; hoà thì lấy cell có tổng số chặng nhỏ nhất.
12. CH là CL của cell tâm cụm; CH có thêm LoRa.

Kiểm: 13 trên 13 CH ở cả ba bản đồ nằm đúng cell tâm cụm và là CL của cell đó. Độ lệch tâm trung bình 6,7 / 6,5 / 6,2 chặng, CH của
`deploy-bin` 8,2 / 8,6 / 7,5 chặng. Medoid của bước chia cụm trùng cell tâm cụm ở 6 / 5 / 8 trên 13 cụm, vì medoid tính theo tổng số
chặng còn cell tâm cụm tính theo số chặng tới cell xa nhất. Quy tắc cũ của `deploy-bin` lấy thiết bị có obs × cpu × comm lớn nhất trong
số thiết bị cách biên ngoài của cụm từ 300 m (hồ lọt trong cụm tính là trong cụm; nếu không ai đủ xa thì hạ xuống 200, 100, 0 m), để còn
chỗ cho đường bay qua CH. Ở ba bản đồ mới mọi cụm dùng mức 300 m, và khoảng cách tới biên tôi dựng lại khớp tệp của `deploy-bin`. CH mới
cách CH cũ trung vị 313 / 431 / 362 m, xa nhất 560 / 590 / 525 m. CH mới có thể nằm sát biên ngoài (gần nhất 81 / 77 / 349 m) vì quy tắc
mới không cần chỗ cho đường bay. CH cách trạm gốc 1,95–6,7 / 2,65–7,5 / 2,3–7,0 km, vẫn là vấn đề LoRa ở mục 2.3 điểm 3.

![Hình 11. Chọn CH: một cụm và cả bản đồ](figures/n4-ch.png)

Hình 11. Trái: cụm của Kẻ Gỗ có CH dời xa nhất. Cell tô theo độ lệch tâm (đậm là nhỏ), viền đen là biên ngoài của cụm, cell gạch chéo
trắng là cell cách biên từ 300 m (chỗ quy tắc cũ được đặt CH), viền đen dày là cell tâm cụm, sao đen là CH mới, thoi cam là CH cũ, chấm
trắng là medoid, ô xám là hồ. Phải: cả bản đồ, viền đen là ranh giới cụm, sao đen là CH mới, thoi cam là CH cũ, nét xám nối hai CH của
cùng một cụm, tam giác là trạm gốc.

#### Nhận xét

1. Rải node chạy đúng như mô tả. Độ phân tán số thiết bị mỗi cell là của rút ngẫu nhiên độc lập; muốn đều hơn thì phải đổi cách rải
   (mục 2.3 điểm 1).
2. Ranh giới theo cạnh cell bỏ 2,4–4,5 % đất của miền, chủ yếu dải ven bờ trong cell hồ. Đây là giá của mô hình theo cell, tôi đề xuất
   giữ.
3. Ngưỡng 0,1 không bao giờ ràng buộc trong cell, và bước tìm đường ít ETX nhất là thừa khi lập trên suy hao trung bình. Bước đó chỉ có
   tác dụng khi lập trên liên kết đo được, lúc một số liên kết trực tiếp hỏng vì che khuất. `p0_tsch.py` đã chọn lại cặp gateway trên
   liên kết đo được nhưng vẫn giữ CL, và theo đó CH và AI node, chọn trên suy hao trung bình. Đề xuất: chọn CL trên cùng ước lượng liên kết
   mà pha 0 dùng để định tuyến.
4. Chia cụm và chọn CH dùng hai nghĩa "tâm" khác nhau. Không sai, vì medoid phục vụ việc chia cụm cho gọn, còn cell tâm phục vụ số chặng
   từ CH tới cell xa nhất; ghi lại để khỏi nhầm.
5. Quy tắc CH không xét LoRa. Nếu mục 2.3 điểm 3 chọn gateway cao hay trạm chuyển tiếp thì quy tắc CH giữ nguyên; nếu CH phải tự nói tới
   trạm gốc thì nên chọn CH theo khoảng cách tới trạm gốc hay trạm chuyển tiếp, không theo tâm cụm.
6. Pha 1 vẫn đọc vai từ tệp của `deploy-bin`, tức quy tắc cũ; vai mới chưa ghi vào đó (việc còn dở ở [P0-MODEL](P0-MODEL-vi.md)).

## 3. Chọn AI node (04/12, mục 463)

Kiểm `p0_ai.py` ([P0-DEV](P0-DEV-vi.md) mục 3, chatlog mục 450) trên 12 bản đồ gần đều và cấu trúc cell mới của mục 459–463
([log](../../logs/2026-12-04_1558-ai-review/README.md)).

### 3.1 Cách chọn hiện nay

AI node loại b chạy pin, có chip AI tiết kiệm, đặt được ở mọi cell (mục 449). Cell có AI node là AI cell, và AI node làm CL của AI cell
([P0-MODEL](P0-MODEL-vi.md)). `p0_ai.py` chọn AI cell chỉ từ dữ liệu pha 0, không dùng đường bay:

1. Đồ thị cell gồm các cell đất có thiết bị. Hai cell kề luôn được coi là nối nhau bằng một cặp gateway, kể cả qua biên cụm. Cặp có hai
   thiết bị gần nhau nhất xa hơn R_L = 106 m chỉ được đếm là cặp yếu, vẫn giữ trong đồ thị.
2. Với mỗi H, tìm số AI cell ít nhất sao cho mọi cell cách một AI cell không quá H chặng cell (bài phủ tập, giải đúng bằng MILP). Cách mặc
   định gán mỗi cell cho AI cell gần nhất trên cả vùng; cách theo cụm giải riêng từng cụm.
3. Giữ số AI cell, đổi từng AI cell sang cell khác nếu môi trường bận nhất nhẹ đi; hoà thì xét tổng số chặng có trọng số thiết bị.
4. Mô hình tải lấy từ `bg_load.py` của K9. Bản ghi của một cell đi theo đường cell ngắn nhất tới AI cell. Mỗi gói tốn 1,5 khung ở cell nguồn
   và ở cell đích, 1,7 khung ở mỗi cell trung chuyển, 1 khung trên mỗi cặp gateway, mỗi khung chiếm môi trường 6,5 ms. Hai hằng số 1,5 và
   1,7 được khớp trên vết River với R = 100 m.
5. H mặc định là 5, giữ theo mô hình năng lượng (P0-DEV mục 6).

### 3.2 Số kiểm trên 12 bản đồ mới

Chạy nguyên trạng, mỗi bản đồ vài giây, mọi bài MILP đều giải tới tối ưu.

| Mật độ (node/km²) | R (m) | Một chặng cell (m) | AI cell ở H = 5, cả vùng (Kẻ Gỗ, Algonquin, Bàu Sấu) | Theo cụm | Số cụm |
|---|---|---|---|---|---|
| 816 | 105 | 182 | 19, 18, 15 | 29, 28, 22 | 13 |
| 400 | 140 | 242 | 12, 10, 9 | 17, 19, 16 | 13 |
| 200 | 200 | 346 | 6, 7, 5 | 13, 13, 13 | 13 |
| 100 | 285 | 494 | 3, 4, 3 | 15, 14, 14 | 15, 14, 14 |

Ở 816/km² số AI cell gần bằng bản đồ cũ (19, 17, 15 ở P0-DEV mục 3). Cell lớn dần khi mật độ giảm, nên cùng H = 5 phủ xa hơn, từ 0,9 km ở
816/km² tới 2,5 km ở 100/km², và số AI cell giảm từ 15–19 xuống 3–4. Ở 200 và 100/km² cách theo cụm cho đúng một AI cell mỗi cụm, vì cụm
chỉ còn 18–20 hoặc 8–9 cell. Luồng nền chiếm tối đa 3,9 % thời gian kênh ở ρ = 5 người/giờ với bản ghi vector 528 B, dưới ngưỡng 10 %.
AI node bận nhất nhận bản ghi từ 722–1796 thiết bị khi gán cả vùng.

Ba phép kiểm so với cấu trúc cell mới:

1. Đồ thị cell. Ở 816 và 400/km² mọi cặp cell kề đều có CGW. Ở 200/km² thiếu 0–4 cặp, ở 100/km² thiếu 0–13 cặp trên khoảng 300. Trên đồ
   thị chỉ gồm các cặp CGW có thật, bộ AI cell của H = 5 (cả vùng) vẫn phủ đủ ở 10 bản đồ. Ở Kẻ Gỗ 100/km² có 1 cell cách 6 chặng; ở
   Algonquin 100/km² có 7 cell cách tới 8 chặng, vì một cặp cell kề thiếu CGW cắt nhóm cell phía đông khỏi đường ngắn (hình 17). Số cặp yếu
   mà `p0_ai.py` đếm (30–54 ở 100/km²) không khớp với số cặp thiếu CGW (0–13), vì CGW nhận cả liên kết dài tới 2 R_L miễn đủ beacon. Cách
   theo cụm vẫn phủ đủ ở cả 12 bản đồ.
2. Mô hình tải. Bảng định tuyến của `p0_cells.py` cho số chặng và ETX ước lượng trong một cell (trung bình ba miền):

   | Mật độ | Giữa hai CGW: chặng, ETX | Node tới CGW | CGW tới CL | Liên kết CGW, ETX |
   |---|---|---|---|---|
   | 816 | 1,13, 1,39 | 1,02, 1,21 | 1,01, 1,16 | 1,00 |
   | 400 | 1,30, 1,62 | 1,13, 1,39 | 1,06, 1,29 | 1,01 |
   | 200 | 1,53, 2,00 | 1,33, 1,72 | 1,21, 1,56 | 1,03–1,04 |
   | 100 | 1,8, 2,6 | 1,57, 2,2 | 1,5, 2,0 | 1,07–1,08 |

   So với 1,7 khung ở cell trung chuyển và 1,5 ở cell nguồn, đích, mô hình tải hơi bi quan ở 816/km², khớp ở 400/km², và thấp hơn ETX đo
   được 15–50 % ở 200 và 100/km². Luồng nền còn xa ngưỡng nên sai lệch này chưa đổi số AI cell, nhưng đổi năng lượng ước lượng của luồng nền
   ở mật độ thấp. ETX ở đây là ETX ước lượng dọc đường đã lập, chưa tính va chạm.
3. Vai trong AI cell. AI node làm CL của AI cell, còn từ mục 463 CH làm CL của cell tâm cụm. Với cách cả vùng ở H = 5, 0–2 AI cell trùng cell
   tâm. Với cách theo cụm, số trùng là 2–12, vì ở mật độ thấp AI cell duy nhất của cụm và cell tâm đều là cell giữa cụm.

![Hình 17. AI cell trên đồ thị cặp CGW có thật, ETX trong cell](figures/a1-ai-check.png)

Hình 17. Trái: Algonquin ở 100 node/km², AI cell của H = 5 gán cả vùng (sao trắng viền đen). Cell tô xanh từ đậm tới nhạt theo số chặng
cell 0–5 tới AI cell gần nhất trên đồ thị chỉ gồm các cặp CGW có thật, cell cam xa hơn 5 chặng, ô xám là hồ, nét đen đậm trên cạnh chung là
cặp cell kề không có CGW. Phải: bốn nhóm cột là bốn mức mật độ 816, 400, 200, 100 node/km² từ trái sang; trong mỗi nhóm, cột xanh dương là
ETX giữa hai CGW của một cell, cột xanh lá là ETX từ node tới CGW, cột xám là ETX từ CGW tới CL, trung bình ba miền; đường liền là 1,7
khung mỗi gói và đường đứt là 1,5 khung mỗi gói của mô hình tải; trục dọc từ 0 tới 3, vạch lưới cách 0,5.

### 3.3 Điểm cần sửa hoặc cần bạn quyết

1. Chọn AI cell lúc nào, trên đồ thị nào. Nếu AI node được mang tới cell sau khi mạng đã dựng cell (cùng lúc trạm gốc chọn CH), trạm gốc
   dùng được đồ thị cặp CGW có thật; sửa nhỏ trong `p0_ai.py` là hết phủ hụt ở 100/km². Nếu AI node được rải cùng lượt với node thường theo
   kế hoạch tính trước từ bản đồ thì chưa có liên kết đo được, và cần chừa biên, ví dụ phủ trong H − 1 chặng quanh các cặp cell kề dễ thiếu
   CGW. Tôi đề xuất cách đầu. Đã chốt ở mục 464: chọn sau khi đã dựng cell và cụm, trên dữ liệu đo (mục 3.4).
2. Vai khi AI cell trùng cell tâm. Có ba cách: (a) cấm đặt AI cell ở cell tâm, thêm một ràng buộc vào bài phủ, gần như không tốn thêm AI cell
   với cách cả vùng; (b) AI node làm CL, CH vẫn là node mạnh riêng, bỏ phần gộp của mục 463 ở cell đó; (c) AI node kiêm luôn CH, vì nó đã
   có LoRa để báo kết quả đối sánh. Tôi đề xuất (c) nếu LoRa của AI node đủ tầm về trạm gốc, không thì (a). Đã chốt (c) ở mục 464.
3. Hằng số tải. Thay 1,5 và 1,7 bằng ETX lấy từ bảng định tuyến của từng cell: ở cell trung chuyển là ETX giữa CGW vào và CGW ra, ở cell
   nguồn là từ node tới CGW ra, ở cell đích là từ CGW vào tới AI node. Việc này cần nối `p0_ai.py` với đầu ra của `p0_cells.py`. Đã làm
   theo mục 464 (mục 3.4).
4. Nghĩa của H. H tính bằng chặng cell, nên khi R đổi theo mật độ, cùng H = 5 ứng với 0,9 km và khoảng 13 lần truyền cho một bản ghi đi xa
   nhất ở 816/km², nhưng 2,5 km và khoảng 20 lần truyền ở 100/km². Nếu H là giới hạn trễ hay năng lượng của mỗi bản ghi thì nên tính theo
   ETX hay số chặng node; nếu H chỉ là tham số chỉnh thì giữ nguyên. Mục 464 giữ H theo chặng cell.
5. Vị trí AI node trong cell. AI node được đặt có chủ đích nên đặt được gần giữa cell; khi đó quy tắc bầu CL (năng lực cao nhất trong số
   node gần giữa) tự chọn nó. Cần chốt AI node được ép làm CL hay để quy tắc chung chọn. Hiện giữ như P0-MODEL: AI node đặt gần giữa cell
   và làm CL của AI cell.

### 3.4 Chọn AI cell trên dữ liệu đo (mục 464)

Bạn chốt ở mục 464: trạm gốc chọn AI cell sau khi lưới cell và cụm đã dựng xong và mạng đã chạy một thời gian, nên trạm gốc có dữ liệu đo
được; AI cell trùng cell tâm cụm thì AI node kiêm CH và CL; H giữ theo chặng cell; mô hình tải dùng ETX của từng cell. Tôi hiểu "tập ứng viên
cho AI node" là tập AI cell trạm gốc chọn ra, và mọi cell có thiết bị vẫn là ứng viên vì AI node loại b đặt được ở mọi cell. Lưu lượng của mỗi
cell vẫn tính từ số thiết bị, chưa dùng lưu lượng đo ([log](../../logs/2026-12-04_1611-ai-measured/README.md)).

`p0_ai.py --cells DIR` đọc đầu ra của `p0_cells.py` cho bản đồ đó:

- Đồ thị cell chỉ gồm các cặp CGW có thật.
- Bản ghi của một cell tốn ETX trung bình từ node tới CGW hướng về cell kế tiếp. Luồng đi qua một cell tốn ETX giữa CGW vào và CGW ra. Luồng
  tới AI cell tốn ETX từ CGW vào tới CL, vì AI node đặt gần giữa cell và giữ vai CL. Bản ghi của chính AI cell tốn ETX trung bình từ node tới
  CL. Mỗi cặp gateway tốn ETX của liên kết CGW.
- Tệp kết quả đánh dấu AI cell trùng cell tâm (cột `ch`); AI node ở đó là CH.

Không có `--cells` thì `p0_ai.py` chạy như cũ và ghi lại đúng từng byte kết quả trước, vì `p0_energy.py` và `p0_tsch.py` còn dùng cách cũ.
Bảng dưới so ở H = 5, mỗi ô ghi ba giá trị Kẻ Gỗ, Algonquin, Bàu Sấu; "trước" là cách cũ, "sau" là `--cells`.

| Mật độ (node/km²) | AI cell cả vùng, trước → sau | Bận kênh ở ρ = 5 (%), trước → sau | AI cell trùng cell tâm | AI cell theo cụm, trước → sau | Cell phủ hụt trên đồ thị CGW, trước → sau |
|---|---|---|---|---|---|
| 816 | 19, 18, 15 → không đổi | 2,8, 2,8, 3,9 → 2,1, 2,2, 2,8 | 0, 1, 0 | 29, 28, 22 → không đổi | 0 → 0 |
| 400 | 12, 10, 9 → không đổi | 2,0, 2,7, 2,7 → 1,7, 2,2, 2,3 | 0, 0, 0 | 17, 19, 16 → không đổi | 0 → 0 |
| 200 | 6, 7, 5 → không đổi | 2,6, 1,7, 2,4 → 2,6, 1,8, 2,3 | 0, 1, 0 | 13, 13, 13 → không đổi | 0 → 0 |
| 100 | 3, 4, 3 → 4, 4, 3 | 2,1, 1,6, 2,2 → 1,5, 2,1, 3,1 | 0, 0, 0 | 15, 14, 14 → 17, 14, 14 | 1, 7, 0 → 0 |

Trên đồ thị CGW có thật, H = 5 giờ phủ đủ ở cả 12 bản đồ. Số AI cell chỉ đổi ở Kẻ Gỗ 100/km², nơi 13 cặp cell kề không có CGW: cả vùng cần 4
thay vì 3. Bận kênh giảm ở 816 và 400/km² vì hằng số cũ bi quan, gần như giữ ở 200/km², và tăng ở Algonquin, Bàu Sấu 100/km² (2,1 và 3,1 %),
vẫn xa ngưỡng 10 %. AI cell trùng cell tâm chỉ có 0–1 ở mỗi bản đồ; ở đó AI node làm CH và CL, node mạnh từng giữ CH trở về vai node mạnh
thường.

Phát hiện mới: ở Kẻ Gỗ 100/km², cụm 10 và cụm 15 mỗi cụm đứt thành hai mảnh trên đồ thị CGW, vì thuật toán chọn CH (mục 8.6 của
[P0-DEV](P0-DEV-vi.md), thuật toán 2) chia cụm theo cell kề hình học. Đó là lý do cách theo cụm cần 17 thay vì 15 AI cell. Hai cụm này cũng
phải đi ra ngoài cụm để gom về CH. Trạm gốc chọn CH sau khi cell đã dựng, nên có thể chạy thuật toán 2 trên đồ thị CGW. Muốn vậy phải đổi thứ
tự các bước mô phỏng: rải node, dựng cell (bước 1–5 của thuật toán 1), chọn CH trên đồ thị CGW, rồi bước 6–7. Việc này chờ bạn quyết.
Đã sửa ở mục 465 ([P0-DEV](P0-DEV-vi.md) mục 8.8); chọn AI node làm lại ở mục 3.5.

### 3.5 Chọn AI node sau khi sửa chọn CH (mục 465)

Bạn yêu cầu sửa lỗi chọn CH trước rồi mới sang bước chọn AI node (mục 465). Sau khi trạm gốc chọn CH trên đồ thị cặp CGW (P0-DEV mục 8.8),
`p0_ai.py --cells` chạy lại trên các cụm mới ([log](../../logs/2026-12-05_0256-ch-cgw/README.md)). Ở H = 5, mỗi ô ghi ba giá trị Kẻ Gỗ,
Algonquin, Bàu Sấu:

| Mật độ (node/km²) | AI cell, gán cả vùng | AI cell, gán theo cụm | AI cell trùng cell tâm (cả vùng) | Bận kênh ở ρ = 5 (%) |
|---|---|---|---|---|
| 816 | 19, 18, 15 | 29, 28, 22 | 0, 1, 0 | 2,1, 2,2, 2,8 |
| 400 | 12, 10, 9 | 17, 19, 16 | 0, 0, 0 | 1,7, 2,2, 2,3 |
| 200 | 6, 7, 5 | 13, 13, 13 | 0, 1, 0 | 2,6, 1,8, 2,3 |
| 100 | 4, 4, 3 | 15, 14, 14 | 0, 1, 0 | 1,5, 2,1, 3,1 |

So với mục 3.4, cách gán cả vùng giữ nguyên số AI cell và mức bận kênh. Cách gán theo cụm ở Kẻ Gỗ 100/km² trở lại 15 AI cell (mục 464 cần
17 vì hai cụm bị đứt), vẫn là một AI cell mỗi cụm. Ở Algonquin 100/km² cụm đổi nên một AI cell trùng cell tâm mới; AI node ở đó kiêm CH. Với
H = 3, 5 và 8, mọi cell cách một AI cell không quá H chặng trên đồ thị cặp CGW, ở cả hai cách gán và cả 12 bản đồ; với cách gán theo cụm, đường
đi nằm trong cụm. Không còn lỗi nào khác ở bước chọn AI node trong các phép kiểm này. Còn chờ bạn: tầm LoRa từ CH và AI node về trạm gốc
(mục 2.3 điểm 3), cách đặt camera (mục 2.3 điểm 2); lưu lượng mỗi cell vẫn tính từ số thiết bị.

Sau mục 466 (node đánh số theo cell nên kênh không đổi theo cụm; thuật toán chọn CH bền hơn, [P0-DEV](P0-DEV-vi.md) mục 8.9), chạy lại ở
H = 5: gán cả vùng cần 19, 18, 15 AI cell ở 816/km²; 12, 10, 9 ở 400; 6, 7, 5 ở 200; 3, 4, 3 ở 100. Gán theo cụm giữ như bảng trên. AI cell
trùng cell tâm 0–2 mỗi bản đồ, bận kênh tối đa 2,9 % ([log](../../logs/2026-12-05_0312-p0-cases/README.md)).

Từ mục 473, chọn AI node tách thành ba thuật toán của layer 2 (chọn AI cell, gán cell phụ thuộc, ước lượng chi phí hợp tác), kiểm lại
trên cụm của mục 467 và cải tiến ở [P0-DEV](P0-DEV-vi.md) mục 9.



## 4. Chia cụm tập trung theo đường bay ước lượng (06/12, mục 469–480; cài thử ở mục 4.10; đường men biên ở mục 4.12; ranh giới làm mịn ở mục 4.13; một trục chính và các lượt quay về theo dải ở mục 4.14; lượt ngắn và mức làm mịn ở mục 4.15)

Hướng thứ hai bên cạnh chọn CH phân tán (mục 470). Bản đầu (mục 471) viết ngắn; bản này viết lại theo mục 474: tải LoRa của CH, cách lấy
trục, trục theo địa hình hay theo AI node, và các vấn đề còn mở của từng bước. Nhãn nguồn: [repo], [web] (đã có trong repo từ lần tra
trước), [tính] (tôi tính, kèm giả định), [đề xuất].

### 4.1 Thông tin có ở layer 1 của pha 0

Layer 1 (tổ chức mạng) chạy trước layer 2 (bố trí nhận dạng), nên chưa có AI cell. Theo mục 474, trạm gốc cũng chưa có bản đồ landmark
(hồ, suối, đường mòn). Thứ trạm gốc có:
- vị trí và năng lực của mọi node, kể cả các node làm được AI node và các node có LoRa (ghi lúc lắp đặt);
- lưới cell và đồ thị cặp CGW có thật, cùng ETX đo được, sau khi layer 1 dựng cell xong (mục 464, 465);
- vị trí trạm gốc, tốc độ và bán kính quay của UAV cánh bằng, tầm A2G ước lượng theo chế độ kênh.

Vì không có bản đồ landmark, vùng trống phải suy ra từ chính mạng: cell không có node, hoặc có node nhưng không nối được với cell kề nào,
là vùng trống. Hồ, đầm và phần ngoài miền đều hiện ra như vậy [đề xuất].

### 4.2 CH báo gì về trạm gốc, cỡ bao nhiêu

Một gói LoRa EU868 chở tối đa 222 B ở SF7, 115 B ở SF9, 51 B ở SF12; thời gian phát một gói đầy khoảng 0,35 s ở SF7 và 2,5 s ở SF12 [tính
từ bảng ở `archive/urban-v1/CONTEXT-vi.md` mục 12]. Với chu kỳ phát 1 %, sau mỗi gói phải nghỉ khoảng 99 lần thời gian phát, tức một gói
mỗi khoảng 35 s ở SF7. Bản thảo ICC dùng con số một tin mỗi 40 s [repo, draft-v1].

Cỡ bản tin dưới đây là ước lượng của tôi [tính], giả định: mã node và mã cell 2 B, ETX lượng tử 1 B, điểm số 1 B, thời gian 2 B. Cụm 80 cell,
khoảng 23 node mỗi cell ở 816/km² với R = 105 m [tính từ mật độ và diện tích cell], 1–2 AI cell mỗi cụm (gán cả vùng ở H = 5 cần 15–19 AI
cell cho cả miền, khoảng 13 cụm [repo, mục 3 của file này]).

| Lúc | CH báo gì | Cỡ mỗi cụm | Số gói SF7 / SF12 | Thời gian ở chu kỳ 1 % |
|---|---|---|---|---|
| pha 0, một lần khi dựng hay dựng lại | danh sách cell, CL, cặp CGW và ETX từng cặp (khoảng 34 B mỗi cell) | khoảng 2,7 KB | 13 / 54 | 7,5 phút / 3,7 giờ |
| pha 0, nếu cần cả danh sách node | thêm mã, năng lực, mức pin mỗi node (4 B) | thêm khoảng 7,4 KB | thêm 34 / 145 | thêm 20 phút / 10 giờ |
| vận hành, mỗi ngày | tình trạng cụm: node hỏng, pin thấp nhất, cặp CGW đổi | vài chục byte | 1 / 1 | không đáng kể |
| pha 1, mỗi nhiệm vụ | với mỗi AI cell: mã nhiệm vụ, mã AI node, ba cell điểm cao nhất kèm điểm và lúc ghi (khoảng 18 B) | 20–40 B | 1 / 1 | một lần gửi |
| pha 1, nếu có vá | AI cell nào chưa đủ truy vấn sau hạn (1 bit mỗi AI cell) | vài byte | 1 / 1 | một lần gửi |

Nhận xét:
- Tải trong nhiệm vụ rất nhỏ: một hai gói mỗi cụm. Tải pha 0 lớn hơn nhưng chỉ một lần, và chỉ đáng kể khi phải lùi xuống SF12. Vì vậy tải
  LoRa không phải là thứ giới hạn cỡ cụm như bản đầu (Y3) viết.
- Thứ thật sự giới hạn là tầm LoRa. Đo với nút sát đất trong rừng chỉ được 0,86–2,05 km, trong khi CH cách trạm gốc 2–7,5 km; chỉ 1 trên
  39 CH nằm trong 2,05 km [repo, mục 2 của file này, điểm 3]. Câu chọn phương án (gateway cao, trạm chuyển tiếp, CH chuyển tiếp cho nhau, đi
  qua mạng 802.15.4) vẫn chờ bạn. Phương án nào được chọn sẽ quyết định CH nào "liên lạc được với trạm gốc" ở yêu cầu Y2.
- Cỡ cụm vì vậy nên đặt theo: số node LoRa có đường về trạm gốc (mỗi cụm cần một), tải gom về CH qua 802.15.4 trong pha 0, và cỡ bài lập kế
  hoạch mặt đất trong cụm ở pha 1.

### 4.3 Trục cụm theo địa hình hay theo phân bố AI node

Ở layer 1 chưa có AI cell, vì AI cell được chọn ở layer 2 sau khi đã có cụm (mục 464). Layer 1 chỉ biết vị trí các node làm được AI node.
Với AI node loại b, ứng viên có ở gần như mọi cell (mục 449), nên phân bố ứng viên không chỉ ra được hướng nào. Tôi đề xuất:
- trục cụm đi theo hình dạng của mạng (vùng có node), tức theo địa hình trong phạm vi mạng phủ;
- bảo đảm mọi cell của cụm cách trục không quá $d_{\max}$, nên AI cell nào được chọn sau này cũng nằm gần trục;
- khi ứng viên AI không đều (ví dụ chỉ ở chỗ trống), đánh trọng số cell theo mật độ ứng viên khi tính trục, để trục lệch về phía có nhiều
  ứng viên;
- layer 2 được dùng trục của layer 1: thêm vào mục tiêu chọn AI cell một số hạng ưu tiên cell gần trục. Thứ tự vẫn một chiều, vì layer 2
  chạy sau layer 1.

### 4.4 Yêu cầu, xếp theo mức ưu tiên (sửa từ bản đầu)

| Mức | Yêu cầu | Đo bằng |
|---|---|---|
| cứng | Y1. Mỗi cell thuộc đúng một cụm; cụm liền trên đồ thị cặp CGW có thật | số mảnh của mỗi cụm |
| cứng | Y2. Mỗi cụm có ít nhất một node LoRa có đường về trạm gốc; node đó làm CH | có hay không, theo phương án LoRa được chọn |
| cứng | Y3. Số cell mỗi cụm không quá $A_{\max}$, đặt theo tải gom về CH và cỡ bài lập kế hoạch mặt đất (không theo tải LoRa, mục 4.2) | số cell |
| ưu tiên 1 | Y4a. Cụm không quá ngắn dọc trục: chiều dài đoạn trục trong cụm ít nhất $L_{\min}$, đủ để UAV bay thẳng một quãng, chọn theo bán kính quay (ví dụ $2\rho$, khoảng 500 m ở 50 m/s), không theo cỡ truy vấn | chiều dài đoạn trục |
| ưu tiên 1 | Y4b. Cụm không quá hẹp ngang trục: bề rộng ít nhất $w_{\min}$, cỡ bề ngang dải UAV phủ được trong một lượt | bề rộng nhỏ nhất theo trục |
| ưu tiên 1 | Y4c. Cụm không quá rộng: mọi cell cách trục không quá $d_{\max}$, để vận chuyển mặt đất từ dải dưới đường bay tới AI cell không quá xa | khoảng cách ngang lớn nhất |
| ưu tiên 2 | Y5. Hạn chế bay trên vùng trống: trục nằm trên cell có node; cụm không ôm vùng trống ở giữa; quãng nối giữa hai cụm liên tiếp qua vùng trống ngắn | tỉ lệ trục trên cell có node; diện tích cụm chia diện tích bao lồi; độ dài quãng nối |
| ưu tiên 3 | Y6. Các cụm nối tiếp nhau dọc đường bay ước lượng, không bắt UAV quay lại cụm đã qua | số lần quay lại |
| ưu tiên 4 | Y7. Số cell giữa các cụm gần bằng nhau | độ lệch chuẩn số cell |
| ưu tiên 5 | Y8. Khi node hỏng hay thêm node thì chỉ sửa cục bộ | số cell đổi cụm |

Bản đầu chỉ có "không quá hẹp". Khi viết kỹ thì thấy cần ba ràng buộc hình dạng (Y4a–c), và Y4c là ràng buộc làm thuật toán phức tạp nhất
(mục 4.5 bước 3).

### 4.5 Thuật toán: trục theo độ sâu của mạng, rồi cắt trục bằng quy hoạch động (bản trước, thay bởi mục 4.9)

Tham số: $r_{\mathrm{cov}}$ (bán kính dải UAV phủ), $w_{\min}=2r_{\mathrm{cov}}$, $d_{\max}=r_{\mathrm{cov}}+k\sqrt3R$ (dải phủ cộng $k$ chặng
cell vận chuyển mặt đất), $L_{\min}$, $A_{\max}$, $\rho$, trạm gốc $o$. Giá trị đề xuất ban đầu: $r_{\mathrm{cov}}$ theo chế độ kênh 200 m
dưới tán [repo: bốn chế độ kênh, $R_{50}$ 99 / 199 / 498 / 1016 m], $k=3$, $L_{\min}=2\rho$.

**Bước 1. Vùng có mạng và vùng trống.** Đánh dấu cell "có mạng" nếu có node và có ít nhất một cặp CGW với cell kề. Các cell còn lại và
phần ngoài lưới là vùng trống. Lọc nhiễu: vùng trống nhỏ hơn $A_{\mathrm{void}}$ cell nằm lọt giữa vùng có mạng (thường do rải ngẫu nhiên ở
mật độ thấp) được coi là có mạng, vì UAV bay qua một hai cell trống không sao.
- Vấn đề: chọn $A_{\mathrm{void}}$; ở 100/km² cell trống ngẫu nhiên nhiều hơn, dễ nhầm với hồ nhỏ.

**Bước 2. Độ sâu và trục giữa.** Tính độ sâu $\delta(c)$ của mỗi cell có mạng: số chặng cell ngắn nhất tới vùng trống gần nhất (BFS nhiều
nguồn từ mọi cell trống, $O(|\mathcal C|)$). Trục giữa là tập cell mà độ sâu là cực đại địa phương theo ít nhất một hướng của lưới lục giác.
Làm mảnh tập đó thành đường rộng một cell (làm mảnh hình thái học trên lưới lục giác), nối thành đồ thị trục: đỉnh là chỗ rẽ nhánh và đầu
mút, cạnh là chuỗi cell.
- Đây là bản rời rạc của trục giữa (medial axis) và biến đổi khoảng cách quen dùng trong xử lý ảnh [chung]. Có bản đồ landmark dạng ảnh
  thì làm trên ảnh: biến đổi khoảng cách tới mặt nước, rồi làm mảnh; ở đây không có nên làm trên lưới cell.
- Vấn đề: biên răng cưa sinh nhánh giả. Cắt nhánh có chiều dài dưới $L_{\min}$ hoặc có độ sâu lớn nhất dưới $w_{\min}/2$ (dải đất hẹp hơn
  dải phủ thì UAV bay dọc trục chính đã phủ rồi).
- Vấn đề: vùng rộng bằng phẳng cho dải cực đại dày nhiều cell; làm mảnh phải giữ được tính liền.
- Vùng trống nằm lọt trong mạng (hồ) làm trục có vòng quanh hồ. Vòng đó có ích: UAV bay vòng quanh hồ thay vì bay ngang qua.

**Bước 3. Thêm làn cho vùng rộng.** Ở chỗ độ sâu lớn hơn $d_{\max}/(\sqrt3R)$ chặng, một trục không phủ hết bề ngang (Y4c). Ở đó thêm
các làn song song với trục, cách nhau $2d_{\max}$: lấy các đường đồng độ sâu $\delta=d_{\max},3d_{\max},\dots$ (tính theo chặng), giống
cách quét song song đường biên trong bài phủ vùng [chung].
- Đây là bước khó nhất. Các làn phải nối với nhau thành tour mà không quay đầu quá gấp so với bán kính quay; ở chỗ rẽ nhánh, làn của nhánh
  này cắt làn của nhánh kia.
- Phương án đơn giản hơn để thử trước: chia vùng rộng bằng quét luống kiểu boustrophedon theo hướng dài của vùng, chỉ dùng trục giữa cho
  dải hẹp [đề xuất].

**Bước 4. Đường bay ước lượng.** Nối các cạnh của đồ thị trục và các làn thành một tour từ trạm gốc. Mỗi cạnh nên đi một lần; đồ thị trục
là cây thì phải đi lại một số cạnh, chọn cạnh đi lại sao cho tổng quãng thêm nhỏ nhất (bài Chinese postman trên đồ thị có trọng số [chung]).
Làm trơn chỗ rẽ theo bán kính quay $\rho$.
- Vấn đề: cạnh đi lại thuộc về cụm nào; đề xuất gán cho lượt đi đầu, lượt về chỉ là đường chuyển cụm, không phát.
- Vấn đề: quãng nối qua vùng trống giữa hai thành phần rời của mạng (mạng bị hồ cắt đôi) tính vào Y5.

**Bước 5. Chiếu cell lên tour.** Mỗi cell có mạng được chiếu lên đoạn tour gần nhất theo số chặng trên đồ thị cặp CGW (không theo khoảng
cách thẳng, để cell bên kia hồ không chiếu nhầm sang bờ đối diện). Ghi toạ độ dọc tour $s(c)$ và khoảng cách ngang $d(c)$.
- Vấn đề: cell cách đều hai đoạn tour (giữa hai làn, hay ở chỗ rẽ nhánh) cần luật phá hoà; đề xuất chọn đoạn có $s$ nhỏ hơn rồi để bước 7
  sửa.

**Bước 6. Cắt tour bằng quy hoạch động.** Xếp cell theo $s$; điểm cắt ứng viên là các vị trí trên tour, cách nhau một cell. Với mỗi đoạn
$[s_i,s_j)$, chi phí là:
- vô hạn nếu đoạn không có node LoRa có đường về trạm gốc (Y2) hoặc quá $A_{\max}$ cell (Y3);
- phạt nếu chiều dài dọc tour dưới $L_{\min}$ (Y4a) hoặc bề rộng dưới $w_{\min}$ (Y4b);
- phạt theo phần đoạn bay trên vùng trống và theo diện tích vùng trống bị ôm (Y5);
- phạt độ lệch số cell so với trung bình (Y7).

Điểm cắt được thưởng khi rơi vào chỗ thắt (độ sâu cực tiểu dọc tour), chỗ rẽ nhánh, hay chỗ tour rẽ gấp. Với $n$ điểm cắt ứng viên, quy
hoạch động tìm cách cắt có tổng chi phí nhỏ nhất, $O(n^2)$ nếu không cố định số cụm, $O(n^2K)$ nếu cố định $K$ cụm.
- Vấn đề: trọng số giữa các khoản phạt chưa có cơ sở; cần quét và báo độ nhạy.
- Vấn đề: tour đi lại một cạnh (bước 4) làm $s$ không đơn điệu theo vị trí; quy hoạch động chỉ đúng khi mỗi cell thuộc một đoạn tour.

**Bước 7. Sửa liền và cân lại.** Cell thuộc một cụm nhưng không liền với phần còn lại trên đồ thị cặp CGW thì chuyển sang cụm kề mà nó
nối được. Cụm quá $A_{\max}$ thì đẩy cell biên theo chuỗi cụm sang cụm còn chỗ, không đẩy cell mà việc chuyển làm cụm cũ đứt (như
`partition.rebalance` của lớp 2 [repo]).
- Vấn đề: sửa liền có thể phá Y4c (cell bị đẩy xa trục) và Y5; phải kiểm lại sau bước này.

**Bước 8. Chọn CH.** Trong mỗi cụm, CH là node LoRa có đường về trạm gốc, gần trung điểm đoạn tour của cụm nhất; hoà thì chọn node năng
lực cao hơn.
- Vấn đề: theo mục 464, AI cell trùng cell tâm thì AI node kiêm CH; ở đây CH chọn trước AI cell, nên layer 2 phải biết CH đã đặt ở đâu.

**Bước 9. Kiểm và báo.** Đo mọi chỉ số ở bảng 4.4 cho từng cụm; cụm vi phạm ràng buộc ưu tiên thì đổi cell biên với cụm kề rồi đo lại, tối
đa vài vòng; còn vi phạm thì báo ra, không giấu.

Đầu ra giao cho layer 2 và pha 1: cụm, CH, đồ thị trục, tour ước lượng, thứ tự cụm và đoạn tour qua mỗi cụm.

### 4.6 Các vấn đề cần bàn trước khi cài

1. Phương án LoRa về trạm gốc (mục 2 điểm 3 của file này): quyết định tập CH hợp lệ ở Y2. Đây là việc chặn nhiều nhất.
2. $r_{\mathrm{cov}}$ và $d_{\max}$: pha 0 chưa biết chế độ kênh lúc bay; lấy chế độ xấu (200 m) hay lấy một khoảng.
3. Vùng rộng (bước 3): dùng làn theo đường đồng độ sâu, hay quét luống. Bản đồ lưu vực khoảng 25 km² của mục 457 có nhiều chỗ rộng hơn
   $2d_{\max}$ không thì cần đo trước.
4. Có cho một cụm gồm hai đoạn tour không liền nhau không (khi tour quay lại vùng cũ).
5. Layer 2 có dùng trục của layer 1 trong mục tiêu chọn AI cell không (mục 4.3).
6. So sánh với: chọn CH phân tán hiện có (`p0_ch.py`), k-medoids có sức chứa tại trạm gốc, k-medoids có hướng.

### 4.7 Đường báo cáo cho node ở xa trạm gốc (mục 475, đề xuất)

Mở rộng mục 2 điểm 3 của file này (bốn phương án a–d). Có hai loại lưu lượng với yêu cầu khác nhau, nên không cần một đường cho cả hai:
- báo cáo nhiệm vụ: vài chục byte mỗi cụm, cần tới trạm gốc trong vài giây tới vài chục giây vì nằm trên đường găng của $T^\star$;
- dữ liệu pha 0 và bảo trì: vài KB mỗi cụm, không gấp, chấp nhận trễ hàng giờ.

Quy định chu kỳ phát 1 % tính trung bình trong một giờ, nên một gói lẻ được phát ngay; con số một tin mỗi 40 s là tốc độ duy trì, không phải
độ trễ của một tin [chung, cần đối chiếu ETSI EN 300 220].

| Phương án | Cách làm | Trễ báo cáo nhiệm vụ | Hạ tầng thêm | Ghi chú |
|---|---|---|---|---|
| a. Gateway cao | đặt gateway LoRa của trạm gốc trên cột, chòi canh lửa hay đỉnh đồi | một lượt LoRa, dưới 1 s | một cột | tầm từ nút sát đất lên anten cao trong rừng chưa có số trong repo; là giả định phải ghi rõ |
| b. Trạm chuyển tiếp cố định | vài gateway LoRa chạy pin mặt trời ở chỗ trống (bờ hồ), nối nhau bằng LoRa tầm xa | vài lượt LoRa, vài giây | vài trạm | tiền lệ thật: Dryad nối mesh gateway với border gateway bằng LoRa mesh 2–10 km [repo, `archive/urban-v1/CONTEXT-vi.md`] |
| c. CH chuyển tiếp cho nhau | mạng LoRa nhiều chặng giữa các CH | khoảng 4–5 chặng cho 7,5 km nếu mỗi chặng 1,5–2 km [tính], vài giây | không | CH tiêu thêm năng lượng nghe; cần lịch thức chung cho LoRa |
| d. Qua mạng 802.15.4 | báo cáo đi nhiều chặng 802.15.4 tới CH gần trạm gốc nhất | hàng chục chặng cell, có thể hàng chục giây tới vài phút | không | tốn năng lượng các node trên đường; hợp với dữ liệu pha 0 không gấp |
| e. UAV làm trạm chuyển tiếp | trong nhiệm vụ, một UAV bay ở độ cao 100 m trên tán mang gateway LoRa; sau lượt phát, đội 1 bay vòng ở giữa miền | một lượt LoRa lên UAV rồi xuống trạm gốc, vài giây | không (dùng UAV sẵn có) | nhìn thẳng từ trên cao nên tầm xa hơn hẳn nút sát đất [chung, chưa có số]; chỉ có trong nhiệm vụ, đúng lúc báo cáo cần |
| f. UAV thu dữ liệu | UAV bay qua cụm, nhận dữ liệu bằng 802.15.4 hay LoRa rồi mang về | bằng thời gian bay tới cụm | không | quá chậm cho báo cáo nhiệm vụ; hợp với dữ liệu pha 0 (ghép vào các chuyến bay kiểm tra định kỳ) |
| g. Vệ tinh IoT | gateway trong miền gửi lên vệ tinh (Iridium hay LoRa trực tiếp lên vệ tinh) | vài phút tới hàng giờ tuỳ lượt vệ tinh | gateway vệ tinh | tiền lệ: camera bẫy ảnh ở Gabon gửi LoRa rồi Iridium [repo, CONTEXT mục 1] |
| h. Dời trạm gốc | trạm gốc di động đặt ở cuối đường xe, bến thuyền hay chỗ trống ven hồ gần miền | như a | xe hay trạm tạm | mục 2 điểm 4 của file này; chỉ giảm khoảng cách, CH xa nhất vẫn cách 3,1 km khi đặt trong miền |

Đề xuất kết hợp:
- báo cáo nhiệm vụ đi qua e (UAV làm trạm chuyển tiếp), dự phòng bằng a hoặc b;
- dữ liệu pha 0 và bảo trì đi qua d hoặc f.

Cách này không cần mọi CH có đường LoRa về trạm gốc ở mọi lúc, nên yêu cầu Y2 ở mục 4.4 nới được thành: CH có đường LoRa tới UAV chuyển tiếp
trong nhiệm vụ.

Hệ quả cần ghi lại:
- Bản tin đánh thức từ trạm gốc xuống mạng gặp cùng vấn đề tầm, theo chiều ngược lại. Đánh thức xảy ra trước khi UAV cất cánh, nên e không
  dùng được. Phải dùng a, b, c hoặc lịch nghe LoRa định kỳ của CH rồi CH đánh thức cụm qua 802.15.4.
- Phương án e đặt thêm một việc cho đội 1 sau lượt phát, nên ảnh hưởng tới sức bền và tới đường bay pha 1; phương án b thêm hạ tầng nhưng
  độc lập với UAV.
- Cần số đo tầm LoRa từ nút sát đất lên UAV ở 100 m trên rừng, và lên anten cao. Repo chưa có; nên tra trước khi chọn.

Chốt ở mục 476: dùng a (gateway cao) và h (dời trạm gốc tới điểm thật gần miền), kèm c (CH chuyển tiếp LoRa cho nhau). Mục 477 đính chính: c là LoRa nhiều chặng qua các CH, không gắn thêm gateway hay trạm chuyển tiếp; một số node LoRa vốn đặt ở chỗ cao. Phương án e (UAV
làm trạm chuyển tiếp) không chọn.

### 4.8 Thuật toán gộp: trục A–B theo đường đi trong mạng, đẩy vào giữa theo độ sâu (mục 476, bản trước, thay bởi mục 4.9)

#### So sánh hai ý tưởng

Ý tưởng của người dùng (mục 476): chọn ứng viên CH tốt nhất, lấy cell A xa nó nhất, rồi cell B xa A nhất; nối A–B làm trục chọn hướng cho
cụm. Đây là phép quét xa nhất hai lần, quen dùng để tìm gần đúng đường kính của đồ thị và hướng dài nhất của một vùng [chung].

| | Quét xa nhất hai lần (A–B) | Trục theo độ sâu (mục 4.5) |
|---|---|---|
| Ưu | đơn giản, hai lượt BFS, kết quả ổn định; cho ngay trục chính và hai đầu mút | trục nằm giữa vùng đất, tránh mép hồ; có cả các nhánh |
| Nhược | nếu đo bằng khoảng cách thẳng thì trục là đoạn thẳng, cắt ngang hồ ở miền cong hay hình chữ L; một trục không phủ vùng rộng | phải làm mảnh và cắt nhánh giả; nhiều tham số; khó cài |

Ý gộp: chạy quét xa nhất hai lần trên đồ thị cặp CGW (khoảng cách là số chặng cell, đi vòng hồ), không dùng khoảng cách thẳng. Đường đi
ngắn nhất từ A tới B khi đó tự cong theo hình dạng mạng, chính là thân chính của xương sống mà mục 4.5 phải dựng bằng làm mảnh. Để thân
này nằm giữa vùng thay vì sát mép hồ, tính đường đi với chi phí mỗi chặng giảm theo độ sâu của cell. Vùng còn xa trục thì lặp lại cùng
phép quét trên phần còn lại để ra nhánh. Như vậy bỏ được bước làm mảnh và cắt nhánh giả của mục 4.5, giữ lại hai thứ tốt của nó: độ sâu
và ràng buộc khoảng cách ngang.

#### Đầu vào và tham số

- Toạ độ chính xác và năng lực của mọi node (dữ liệu triển khai, mục 476); tập ứng viên CH $\mathcal L$ là các node có LoRa.
- Lưới cell, đồ thị cặp CGW có thật $G$ và ETX, sau khi layer 1 dựng cell xong.
- Trạm gốc $o$ đặt ở điểm thật gần miền (h), gateway LoRa đặt cao (a).
- $r_{\mathrm{LL}}$: tầm LoRa giữa hai node sát đất trong rừng, 0,86–2,05 km [repo, mục 2 điểm 3]; $r_{\mathrm{LG}}$: tầm từ node sát đất lên
  gateway cao, lớn hơn $r_{\mathrm{LL}}$ nhưng chưa có số đo (giả định phải ghi rõ); $h_{\mathrm L}$: số chặng LoRa tối đa từ một CH tới
  gateway.
- $r_{\mathrm{cov}}$, $d_{\max}=r_{\mathrm{cov}}+k\sqrt3R$, $L_{\min}=2\rho$, $A_{\max}$ như mục 4.5.

#### Các bước

**Bước 1. Ứng viên CH hợp lệ.** Dựng đồ thị LoRa: đỉnh là các node trong $\mathcal L$ và gateway; nối hai node khi cách nhau không quá
$r_{\mathrm{LL}}$, nối node với gateway khi cách không quá $r_{\mathrm{LG}}$. Ứng viên hợp lệ là ứng viên đi tới gateway trong không quá
$h_{\mathrm L}$ chặng. Ghi lại các vùng không có ứng viên hợp lệ; đó là chỗ phải thêm trạm chuyển tiếp hay dời trạm gốc, thuật toán báo ra
chứ không tự xử lý.

**Bước 2. Vùng có mạng, vùng trống, độ sâu.** Như mục 4.5 bước 1–2: vùng trống là cell không có node hoặc không nối được cell kề nào, lọc
vùng trống nhỏ; độ sâu $\delta(c)$ là số chặng tới vùng trống gần nhất (một lượt BFS nhiều nguồn).

**Bước 3. Trục chính bằng quét xa nhất hai lần.**
- Hạt giống $s$: theo ý tưởng gốc là ứng viên CH tốt nhất (hợp lệ, năng lực cao, gần gateway nhất). Một phương án khác là cell gần trạm
  gốc nhất. Hạt giống chỉ ảnh hưởng việc tìm ra đầu mút nào trước, hai đầu mút cuối cùng thường như nhau.
- A là cell xa $s$ nhất theo số chặng trên $G$; B là cell xa A nhất. Hai lượt BFS, $O(|\mathcal C|)$.
- Thân trục là đường đi ngắn nhất từ A tới B trên $G$ với chi phí mỗi chặng $1+\lambda\,(\delta_{\max}-\delta(c))$, để đường đi ưu tiên cell
  sâu, tức nằm giữa vùng (Dijkstra).
- Hướng tour: đầu nào gần trạm gốc hơn là đầu bắt đầu.

**Bước 4. Nhánh cho phần còn xa trục.** Tính khoảng cách chặng từ mọi cell tới trục. Các cell xa hơn $d_{\max}$ tạo thành các vùng còn lại.
Với mỗi vùng còn lại đủ lớn, chạy lại bước 3 bên trong vùng đó để được một nhánh, rồi nối nhánh vào trục bằng đường đi ngắn nhất. Lặp tới
khi mọi cell cách trục hay một nhánh không quá $d_{\max}$. Kết quả là một cây trục.
- Ở vùng rộng, các nhánh sinh ra gần như song song với trục, vì mỗi lần quét lấy hướng dài nhất của dải còn lại.
- Vùng còn lại nhỏ hơn một cụm thì không mở nhánh mà để cụm kề ôm vào, chấp nhận vi phạm $d_{\max}$ và báo ra.

**Bước 5. Tour ước lượng.** Duyệt cây trục theo chiều sâu từ đầu gần trạm gốc: đi dọc trục, gặp chỗ rẽ thì vào nhánh rồi quay ra. Cạnh đi
hai lần chỉ phát ở lượt đi. Làm trơn chỗ rẽ theo bán kính quay $\rho$. Thứ tự rẽ nhánh chọn sao cho tổng quãng quay lại nhỏ nhất.

**Bước 6. Chiếu cell lên cây trục.** Mỗi cell chiếu vào cell trục gần nhất theo số chặng trên $G$; ghi toạ độ dọc $s(c)$ trên cạnh trục đó
và khoảng cách ngang $d(c)$. Cell cách đều hai cạnh trục thì chọn cạnh có $s$ nhỏ hơn.

**Bước 7. Cắt mỗi cạnh trục thành cụm bằng quy hoạch động, kèm chọn CH.** Trạng thái là (vị trí cắt, CH của đoạn vừa cắt). Một đoạn hợp lệ
khi:
- có ứng viên CH hợp lệ trong đoạn, và CH đó cách CH của đoạn trước không quá $r_{\mathrm{LL}}$, hoặc tự tới được gateway; đây là chuỗi
  chuyển tiếp LoRa của phương án c, đi dọc trục về trạm gốc;
- chiều dài dọc trục từ $L_{\min}$ tới $L_{\max}$, với $L_{\max}$ gần bằng $r_{\mathrm{LL}}$ để hai CH liên tiếp còn nghe được nhau;
- số cell không quá $A_{\max}$.

Phạt khi bề rộng nhỏ hơn $w_{\min}$, khi đoạn bay trên vùng trống, khi số cell lệch trung bình; thưởng khi điểm cắt rơi vào chỗ thắt (độ sâu
cực tiểu dọc trục) hay chỗ rẽ nhánh. Số ứng viên CH ít (khoảng 5 % số node), nên số trạng thái nhỏ.

**Bước 8. Sửa liền và cân lại.** Như mục 4.5 bước 7: cell không liền với cụm của nó trên $G$ thì chuyển sang cụm kề nối được; cụm quá
$A_{\max}$ thì đẩy cell biên theo chuỗi cụm. Đổi cụm không được làm đứt chuỗi LoRa của bước 7.

**Bước 9. Kiểm và báo.** Đo các chỉ số ở bảng 4.4 và thêm hai chỉ số: số chặng LoRa của mỗi CH tới gateway, tải chuyển tiếp LoRa lớn nhất
trên một CH. Cụm vi phạm thì đổi cell biên rồi đo lại, tối đa vài vòng; còn vi phạm thì báo ra.

Đầu ra: cụm, CH, cây chuyển tiếp LoRa giữa các CH, cây trục, tour ước lượng, thứ tự cụm và đoạn tour qua mỗi cụm.

#### Hệ quả của việc chọn c

- Cỡ cụm dọc trục có thêm cận trên $L_{\max}\approx r_{\mathrm{LL}}$, vì hai CH liên tiếp phải nghe được nhau. Với $r_{\mathrm{LL}}$ 0,86–2,05 km,
  cụm dài nhất cỡ 1–2 km dọc trục.
- CH gần gateway gánh chuyển tiếp cho cả chuỗi phía sau. Tải báo cáo nhiệm vụ nhỏ (mục 4.2) nên chuyển tiếp ít, nhưng CH phải nghe LoRa
  theo lịch chung, tốn năng lượng nghe; cần đưa vào mô hình năng lượng.
- Bản tin đánh thức đi ngược chuỗi: gateway phát, CH đầu chuỗi nhận rồi phát tiếp, mỗi chặng thêm một gói.

#### Còn mở

1. Số đo $r_{\mathrm{LG}}$ cho gateway cao trong rừng; quyết định có cần phương án c ở mọi cụm hay chỉ ở cụm xa.
2. Vị trí trạm gốc theo h: điểm thật nào gần mỗi miền (mục 2 điểm 4).
3. $\lambda$ trong chi phí đường đi của bước 3 và các trọng số phạt của bước 7: cần quét để xem độ nhạy.
4. Bước 4 có thể sinh nhánh ngắn lắt nhắt ở miền có biên răng cưa; cần ngưỡng cỡ vùng còn lại đủ để mở nhánh.

### 4.9 Thuật toán chia cụm tập trung, bản gộp (mục 477–478, đề xuất; thay mục 4.5 và 4.8; cài thử ở mục 4.10)

Gộp danh sách yêu cầu và các bước người dùng đưa ở mục 477 với ý quét xa nhất hai lần của mục 4.8. Bản này viết theo mục 478: không dùng ký
hiệu toán, dùng BS và các viết tắt quen dùng, khái niệm mới thì giải thích ngay chỗ xuất hiện.

Đường LoRa về BS: báo cáo đi LoRa nhiều chặng qua các CH, không gắn thêm gateway hay trạm chuyển tiếp nào (phương án c, đính chính ở mục
477). Một số node LoRa vốn đặt ở chỗ cao (cây cao, mỏm đồi) nên nghe xa hơn node sát đất. BS đặt ở một điểm thật gần miền (phương án h),
anten LoRa của chính BS đặt cao (phương án a). Các bản trước gọi bộ thu LoRa của BS là "gateway"; từ đây gọi thẳng là BS.

#### Khái niệm mới dùng trong thuật toán

- Vùng trống: cell không có node, hoặc có node nhưng không nối được với cell kề nào, cộng phần ngoài lưới. Hồ, đầm, bìa miền đều hiện ra là
  vùng trống mà không cần bản đồ landmark.
- Độ sâu của một cell: số chặng cell ngắn nhất từ cell đó tới vùng trống gần nhất. Cell giữa dải đất rộng có độ sâu lớn, cell sát mép hồ có
  độ sâu 1.
- Trục giữa: các cell có độ sâu lớn nhất theo bề ngang của dải đất, tức đường chạy dọc giữa vùng có mạng. Đây là bản rời rạc của khái niệm
  trục giữa (medial axis) trong xử lý ảnh.
- Làm mảnh: bóc dần các cell ở rìa của một dải cell cho tới khi chỉ còn đường rộng một cell, không làm đứt đường.
- Nhánh giả: nhánh ngắn của trục do biên miền răng cưa sinh ra, không ứng với dải đất thật.
- Quét xa nhất hai lần: từ một điểm bất kỳ tìm điểm xa nhất A, rồi từ A tìm điểm xa nhất B; đường A–B gần với đường dài nhất của vùng.
- Thân chính: đường A–B trên trục giữa; các phần trục còn lại là nhánh treo vào thân.
- Tour ước lượng: đường bay dự kiến mà BS dựng ở pha 0, chỉ để chia cụm; pha 1 vẫn tính đường bay thật.
- Chuỗi LoRa: dãy CH chuyển tiếp báo cáo cho nhau về BS, mỗi CH nghe được CH kế tiếp.
- Tải chuyển tiếp của một CH: lượng báo cáo của cụm mình cộng mọi cụm phía sau chuỗi gửi qua nó.

#### Đầu vào

- Dữ liệu triển khai trên thực địa: toạ độ chính xác, năng lực của mọi node, node nào có LoRa, node LoRa nào đặt cao.
- Lưới cell và các cặp CGW có thật cùng ETX, sau khi layer 1 dựng cell.
- Vị trí BS.
- Thông số UAV: tốc độ, bán kính quay, tầm phủ A2G theo chế độ kênh giả định.

#### Tham số

| Tham số | Nghĩa | Giá trị đề xuất ban đầu |
|---|---|---|
| tầm LoRa | khoảng cách hai node LoRa nghe được nhau; node đặt cao khác node sát đất | sát đất 0,86–2,05 km [repo, mục 2 điểm 3]; node đặt cao: giả định, cần số đo |
| số chặng LoRa tối đa | số CH tối đa một báo cáo đi qua để về BS | 5 |
| dung lượng LoRa của một CH | số byte một CH phát được trong một cửa sổ báo cáo dưới giới hạn chu kỳ phát 1 % trong một giờ | khoảng 100 gói 222 B mỗi giờ ở SF7, khoảng 14 gói 51 B ở SF12 [tính] |
| byte báo cáo mỗi cell | lượng cần báo cho mỗi cell trong cửa sổ đó | khoảng 34 B mỗi cell cho bảng cell của pha 0 [tính, mục 4.2] |
| bề ngang tối thiểu | bề ngang cụm vuông góc với trục bay | hai lần tầm phủ A2G |
| chiều dài tối thiểu | chiều dài cụm dọc trục bay | hai lần bán kính quay, khoảng 500 m ở 50 m/s |
| khoảng lệch ngang tối đa | khoảng cách lớn nhất từ một cell tới trục | tầm phủ A2G cộng 3 chặng cell |
| cỡ vùng trống nhỏ nhất | vùng trống nhỏ hơn mức này coi là có mạng | 3 cell |
| mức ưu tiên cell sâu | khi tìm đường trên trục, đi qua cell sâu được tính rẻ hơn bao nhiêu | quét |

#### Yêu cầu, theo mức ưu tiên

| Mức | Yêu cầu |
|---|---|
| cứng | Y1. Mỗi cell thuộc đúng một cụm; cụm liền trên đồ thị cặp CGW |
| cứng | Y2. Mỗi cụm có một CH là node LoRa nằm trên một chuỗi LoRa về BS, không quá số chặng LoRa tối đa |
| cứng | Y3. Tải chuyển tiếp của mỗi CH vừa dung lượng LoRa của nó: số cell của cụm mình cộng số cell các cụm phía sau, nhân byte báo cáo mỗi cell, không vượt dung lượng |
| ưu tiên 1 | Y4. Hình dạng: không ngắn hơn chiều dài tối thiểu dọc trục; không hẹp hơn bề ngang tối thiểu; không cell nào lệch ngang quá mức tối đa |
| ưu tiên 2 | Y5. Hạn chế bay trên vùng trống: trục và quãng nối giữa các cụm đi trên cell có mạng; cụm không ôm vùng trống ở giữa |
| ưu tiên 3 | Y6. Các cụm nối tiếp nhau dọc đường bay, UAV không quay lại cụm đã qua |
| ưu tiên 4 | Y7. Số cell giữa các cụm gần bằng nhau |

Y3 có ý nghĩa vì báo cáo đi nhiều chặng qua CH: CH gần BS chuyển tiếp cho cả chuỗi phía sau, nên cụm gần BS phải nhỏ hơn cụm ở cuối chuỗi.
Ví dụ pha 0 với 13 cụm, mỗi cụm 2,7 KB: CH đầu chuỗi chuyển khoảng 35 KB, mất khoảng 1,6 giờ ở SF7 và khoảng hai ngày ở SF12 [tính]. Báo cáo
nhiệm vụ nhỏ hơn hai bậc nên ít khi chạm giới hạn.

#### Các bước

**Bước 1. Ứng viên CH và đồ thị LoRa.** BS lọc các node có LoRa từ dữ liệu triển khai, được tập ứng viên CH. Dựng đồ thị LoRa: mỗi ứng viên và
BS là một đỉnh, nối hai đỉnh khi khoảng cách không vượt tầm LoRa của đỉnh yếu hơn. Node đặt cao có tầm lớn nên thành chỗ nối của nhiều chuỗi.
Tính số chặng LoRa từ mỗi ứng viên về BS bằng một lượt BFS (duyệt theo chiều rộng). Ứng viên vượt số chặng tối đa thì loại; vùng không còn
ứng viên nào thì báo ra, vì chỉ có thể sửa bằng cách đổi chỗ BS hay đặt thêm node LoRa ở chỗ cao.

**Bước 2. Vùng trống và độ sâu.**
- Đánh dấu cell có mạng: có node và có ít nhất một cặp CGW với cell kề. Mọi cell khác là vùng trống.
- Lọc vùng trống nhỏ: vùng trống liền nhau ít hơn 3 cell, nằm lọt trong vùng có mạng, thì đổi thành có mạng, vì đó thường là cell trống do
  rải ngẫu nhiên.
- Tính độ sâu mọi cell bằng một lượt BFS xuất phát đồng thời từ mọi cell trống.

**Bước 3. Trục giữa.**
- Chọn cell trục: cell có độ sâu không nhỏ hơn hai cell kề đối diện nhau theo ít nhất một trong ba hướng của lưới lục giác.
- Làm mảnh tập cell trục thành đường rộng một cell.
- Dựng đồ thị trục: đỉnh là chỗ rẽ nhánh và đầu mút, cạnh là chuỗi cell trục giữa chúng, độ dài cạnh là số cell.
- Cắt nhánh giả: bỏ nhánh cụt ngắn hơn chiều dài tối thiểu, hoặc nằm trong dải đất hẹp hơn bề ngang tối thiểu (dải đó UAV bay dọc trục cha
  đã phủ). Lặp tới khi không còn nhánh nào bị cắt.
- Giữ các vòng trục quanh hồ, để UAV bay vòng quanh hồ thay vì bay ngang qua.

**Bước 4. Thân chính bằng quét xa nhất hai lần.**
- Trên đồ thị trục, từ cell trục gần BS nhất tìm đầu mút A xa nhất, rồi từ A tìm đầu mút B xa nhất; khoảng cách đo dọc trục.
- Đường A–B là thân chính; khi có nhiều đường từ A tới B, chọn đường đi qua cell sâu nhiều hơn. Đầu nào gần BS hơn là đầu bắt đầu tour.
- Phần trục còn lại là nhánh, treo vào thân ở chỗ rẽ nhánh.
- Kiểm khoảng lệch ngang: cell nào cách mọi phần trục quá mức tối đa (vùng quá rộng) thì chạy lại quét xa nhất hai lần trong vùng còn thiếu
  để thêm một làn, rồi nối làn vào trục ở chỗ gần nhất.

**Bước 5. Tour ước lượng.**
- Đi dọc thân chính từ đầu bắt đầu. Tới chỗ rẽ nhánh thì vào nhánh rồi quay ra, hoặc từ đầu nhánh nối sang phần kế tiếp nếu đường nối đi trên
  cell có mạng và ngắn hơn quay lại.
- Vòng quanh hồ đi trọn một lượt.
- Thứ tự vào các nhánh chọn sao cho tổng quãng đi lại ít nhất; cây trục nhỏ nên thử hết các thứ tự được.
- Làm trơn chỗ rẽ bằng cung tròn theo bán kính quay của UAV.
- Đoạn đi lại chỉ là quãng chuyển, không thuộc cụm nào.

**Bước 6. Chiếu cell lên tour.** Mỗi cell có mạng gắn với cell trục gần nhất theo số chặng trên đồ thị cặp CGW. Đo theo chặng, không theo
khoảng cách thẳng, để cell bên kia hồ không bị gắn sang bờ đối diện. Mỗi cell nhận hai số: vị trí dọc tour (vị trí của cell trục đó trên
tour) và độ lệch ngang (số chặng tới cell trục). Cell cách đều hai cell trục thì gắn với cell trục đứng trước trên tour.

**Bước 7. Cắt tour thành cụm bằng quy hoạch động một chiều, chọn CH cùng lúc.**
- Điểm cắt có thể đặt ở mọi cell trục dọc tour. Mỗi đoạn giữa hai điểm cắt liên tiếp là một cụm, gồm các cell gắn vào đoạn đó.
- Một đoạn hợp lệ khi có một ứng viên CH trong đoạn nghe được CH của đoạn kế tiếp về phía BS (hoặc nghe thẳng BS), và tải chuyển tiếp của
  ứng viên đó còn vừa dung lượng LoRa.
- Tải chuyển tiếp phụ thuộc các đoạn phía sau, nên quy hoạch động chạy ngược từ cuối tour về đầu bắt đầu: ở mỗi điểm cắt, nó nhớ CH đã
  chọn cho đoạn vừa xong và tổng số cell đã cắt phía sau.
- Chi phí của một đoạn là tổng các khoản phạt khi: ngắn hơn chiều dài tối thiểu, hẹp hơn bề ngang tối thiểu, có cell lệch quá mức (Y4);
  có phần tour bay trên vùng trống hay ôm vùng trống (Y5); số cell lệch nhiều so với trung bình (Y7).
- Điểm cắt được thưởng khi rơi vào chỗ thắt giữa hai hồ (độ sâu nhỏ nhất dọc tour) hoặc chỗ tour đổi hướng gấp.
- Quy hoạch động chọn cách cắt có tổng chi phí nhỏ nhất. Số ứng viên CH ít (khoảng 5 % số node) nên chạy nhanh. Y6 tự thoả vì cụm là các
  đoạn liên tiếp của tour.

**Bước 8. Sửa liền và cân lại.** Cell thuộc một cụm mà không liền với phần còn lại của cụm trên đồ thị cặp CGW thì chuyển sang cụm kề nó nối
được. Cụm quá lớn thì đẩy cell biên theo chuỗi cụm sang cụm còn chỗ, không đẩy cell nào mà việc chuyển làm cụm cũ đứt (như
`partition.rebalance` của lớp 2 [repo]). Mỗi lần đổi xong thì tính lại tải chuyển tiếp dọc chuỗi LoRa.

**Bước 9. Chốt CH.** Trong mỗi cụm, CH là node LoRa gần giữa đoạn tour của cụm nhất mà vẫn nằm trên chuỗi LoRa về BS. Hoà thì ưu tiên node đặt
cao, rồi node năng lực cao. Bước 7 đã chọn sẵn một CH khả thi; bước này chỉ đổi khi bước 8 làm cụm thay đổi.

**Bước 10. Đo hình dạng và sửa cục bộ.** Đo cho từng cụm: chiều dài dọc trục, bề ngang nhỏ nhất, độ lệch ngang lớn nhất, tỉ lệ diện tích cụm
trên diện tích hình bao lồi của nó (cụm ôm hồ thì tỉ lệ thấp), tải chuyển tiếp của CH, số chặng LoRa về BS. Cụm còn hẹp hoặc ôm hồ thì đổi
cell biên với cụm kề, chỉ nhận lần đổi làm giảm vi phạm mà không phá yêu cầu cứng; tối đa vài vòng. Còn vi phạm thì báo ra.

#### Đầu ra

Cụm; CH của mỗi cụm; chuỗi LoRa giữa các CH; cây trục; tour ước lượng; thứ tự cụm và đoạn tour qua mỗi cụm. Layer 2 dùng các thứ này khi chọn
AI cell; pha 1 dùng làm điểm xuất phát cho đường bay thật.

#### Vấn đề còn mở

1. Tầm LoRa của node đặt cao chưa có số đo; đồ thị LoRa ở bước 1 phụ thuộc vào nó.
2. Byte báo cáo mỗi cell tính theo dữ liệu pha 0 hay báo cáo nhiệm vụ, và cửa sổ báo cáo dài bao lâu.
3. Chuỗi LoRa có thể phải rẽ khỏi tour qua một node đặt cao ở cụm khác; bước 7 hiện chỉ xét chuỗi dọc tour.
4. Làm mảnh trên lưới lục giác mà vẫn giữ đường liền cần cài và kiểm kỹ; vùng rộng phẳng cho dải cell trục dày.
5. Mức ưu tiên cell sâu và trọng số các khoản phạt ở bước 7: quét để xem độ nhạy.
6. So sánh với chọn CH phân tán hiện có (`p0_ch.py`) và k-medoids có sức chứa chạy tại BS.

### 4.10 Cài thử thuật toán của mục 4.9 (mục 480)

Mã: [`analysis/p0_axis.py`](analysis/p0_axis.py), mỗi bước một hàm và giữ kết quả trung gian; hình: [`analysis/fig_axis_1206.py`](analysis/fig_axis_1206.py).
Log: [logs/2026-12-06_0411-clusters-axis](../../logs/2026-12-06_0411-clusters-axis/README.md). Đầu vào là cell, cặp CGW và node của mục 467
(`p0_cells.py`, seed 1) trên 12 bản đồ; BS đặt 1 km về phía nam hộp bao của miền như các bản trước. Hình vẽ trên Kẻ Gỗ 200 node/km². Tham số
ban đầu: tầm LoRa sát đất 1,5 km (giữa khoảng đo 0,86–2,05 km), node đặt cao và BS 5 km (giả định), 20 % node LoRa đặt cao (rút ngẫu nhiên
theo seed), tối đa 5 chặng LoRa, vùng trống dưới 3 cell coi là có mạng, chiều dài tối thiểu 500 m, bề ngang tối thiểu 400 m.

#### Bước 1. Đồ thị LoRa

Node LoRa là node mạnh của mục 460 (năng lực trên 0,5) nằm trong cell có mạng, mỗi bản đồ 126–1038 node. Mọi node LoRa về được BS trong
3 chặng (Bàu Sấu 100: 4 chặng), không node nào bị loại. Với tầm giả định 5 km của node đặt cao thì chuỗi LoRa không phải chỗ khó; vấn đề mở 1
vẫn còn, và nếu node đặt cao chỉ nghe được 2–3 km thì số chặng sẽ tăng, cần thử độ nhạy sau.

![Hình 18. Bước 1: đồ thị LoRa](figures/axis-s1-lora-graph-kego200.png)

Hình 18. Ô vuông đen là BS; chấm tròn là node LoRa sát đất, tam giác viền đen là node LoRa đặt cao; màu theo số chặng LoRa về BS: xanh lá
1, xanh dương 2, cam 3; nét xám là liên kết LoRa có một đầu là BS hay node đặt cao. Nền xám nhạt là cell có mạng, xanh nhạt là hồ (chỉ để
đối chiếu, thuật toán không đọc bản đồ hồ).

#### Bước 2. Vùng trống và độ sâu

Cài đúng như mô tả. Vùng trống lọt trong mạng ít: 0–4 mảnh mỗi bản đồ, phần lớn 1–2 cell nên được lấp; Algonquin 816 còn một mảnh 14 cell
và Kẻ Gỗ 816 một mảnh 4 cell, hai mảnh này giữ là lỗ. Hồ lớn của Kẻ Gỗ thông ra ngoài miền nên không phải lỗ kín, nhưng độ sâu vẫn đúng vì
BFS xuất phát từ mọi cell trống. Độ sâu lớn nhất 3–12 chặng, tăng theo mật độ vì cell nhỏ đi.

![Hình 19. Bước 2: độ sâu](figures/axis-s2-depth-kego200.png)

Hình 19. Xanh lá càng đậm thì độ sâu càng lớn (Kẻ Gỗ 200: 1 tới 4 chặng); xanh nhạt là hồ; gạch đỏ là vùng trống nhỏ được coi là có mạng.

#### Bước 3. Trục giữa

Cài đúng theo mô tả thì không ra trục, nên có hai chỗ sửa.

1. Cell cực đại địa phương của độ sâu (Kẻ Gỗ 200: 139 cell) rời thành nhiều mảnh vì độ sâu chỉ có 1–4 giá trị trên lưới thô, nên làm mảnh
   riêng tập này chỉ còn những chấm rời. Bản cài làm mảnh cả vùng có mạng, bóc cell nông trước, giữ các cell cực đại làm điểm neo (cách làm
   mảnh theo khoảng cách trong xử lý ảnh). Một cell chỉ bị bóc khi các cell còn lại quanh nó liền một dải và nó có một mặt giáp chỗ đã bóc,
   nên vùng không đứt và không sinh lỗ mới; mỗi lỗ kín còn lại có một vòng trục quanh nó. Sau đó bóc thêm cell ở góc để đường rộng đúng một
   cell.
2. Hai luật cắt nhánh giả của mô tả (ngắn hơn 500 m, nằm trong dải hẹp hơn 400 m) chỉ cắt được 2–59 cell, còn lại 8–34 đầu mút. Phần lớn
   là nhánh chạy từ trục thẳng ra một góc của biên: nhánh dài hơn 500 m và đi qua cell sâu nên hai luật không bắt được. Bản cài thêm luật
   thứ ba: nhánh cụt không dài hơn độ sâu của chỗ rẽ nhánh nó treo vào thì cắt, vì nhánh đó nằm gọn trong vòng tròn lớn nhất vẽ được quanh
   chỗ rẽ nhánh, tức chỉ ứng với một chỗ lồi của biên. Luật này quen dùng khi tỉa trục giữa trong xử lý ảnh. Có nó, còn 2–8 đầu mút và
   0–8 chỗ rẽ nhánh (ba cell rẽ nhánh kề nhau tính là một).

| Bản đồ | Cell có mạng | Node LoRa (đặt cao) | Chặng LoRa nhiều nhất | Lỗ kín (cell được lấp) | Độ sâu lớn nhất | Điểm neo | Cell sau làm mảnh | Cell trục | Đầu mút | Chỗ rẽ nhánh | Đầu mút khi bỏ luật thứ ba |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 128 | 159 (28) | 3 | 0 (0) | 3 | 69 | 72 | 26 | 2 | 0 | 11 |
| Kẻ Gỗ 200 | 253 | 235 (42) | 3 | 2 (3) | 4 | 139 | 140 | 46 | 4 | 2 | 18 |
| Kẻ Gỗ 400 | 500 | 472 (96) | 3 | 3 (4) | 5 | 242 | 260 | 87 | 5 | 3 | 21 |
| Kẻ Gỗ 816 | 895 | 977 (185) | 3 | 2 (1) | 7 | 407 | 417 | 150 | 8 | 8 | 34 |
| Algonquin 100 | 125 | 126 (22) | 3 | 1 (2) | 3 | 79 | 79 | 32 | 5 | 2 | 8 |
| Algonquin 200 | 254 | 257 (49) | 3 | 1 (0) | 5 | 129 | 137 | 59 | 4 | 3 | 15 |
| Algonquin 400 | 510 | 514 (105) | 3 | 2 (2) | 7 | 239 | 249 | 97 | 5 | 3 | 18 |
| Algonquin 816 | 904 | 1038 (192) | 3 | 4 (4) | 8 | 365 | 385 | 144 | 4 | 6 | 29 |
| Bàu Sấu 100 | 119 | 135 (23) | 4 | 0 (0) | 5 | 60 | 62 | 15 | 2 | 0 | 10 |
| Bàu Sấu 200 | 244 | 238 (42) | 3 | 0 (0) | 6 | 112 | 116 | 34 | 4 | 2 | 13 |
| Bàu Sấu 400 | 500 | 491 (100) | 3 | 0 (0) | 9 | 188 | 202 | 81 | 6 | 4 | 18 |
| Bàu Sấu 816 | 886 | 1022 (189) | 3 | 0 (0) | 12 | 297 | 312 | 100 | 6 | 4 | 26 |

Trục luôn liền một mảnh. Kẻ Gỗ 200 còn một trục hình chữ C ôm hồ lớn qua phía bắc, đông và nam, cộng một nhánh xuống mũi đông nam. Thùy phía
tây của miền (bên trái hồ) không có trục vì nhánh vào đó bị cắt; cell ở đó cách trục khá xa, bước 4 sẽ kiểm khoảng lệch ngang và thêm làn
nếu cần.

![Hình 20. Bước 3: trục giữa](figures/axis-s3-middle-axis-kego200.png)

Hình 20, từ trái sang phải. Chấm xanh dương là cell cực đại địa phương của độ sâu (điểm neo). Nét đen nối tâm hai cell kề nhau còn lại sau
khi làm mảnh. Hình phải: nét đen là trục sau khi cắt nhánh giả, nét cam là phần bị cắt.

#### Bước 4. Thân chính, nhánh và làn

Cài như mô tả, thêm tham số mức ưu tiên cell sâu bằng 0,5: mỗi cell trục tính chi phí 1 cộng 0,5 lần phần độ sâu còn thiếu so với cell sâu
nhất, và thân chính là đường A–B rẻ nhất theo chi phí đó. Đầu A, B là đầu mút xa nhất đo bằng số cell dọc trục. Khoảng lệch ngang tối đa là
3 chặng cộng số khoảng cách cell nằm lọt trong tầm phủ A2G 200 m, tức 3 chặng ở R = 140–285 m và 4 chặng ở R = 105 m. Trước khi thêm làn có
0–265 cell vượt mức này; mỗi làn là đường quét xa nhất hai lần trên cặp CGW trong mảnh lớn nhất của các cell vượt, nối vào trục bằng đường
CGW ngắn nhất. Sau 0–8 làn, mọi cell của cả 12 bản đồ nằm trong khoảng lệch tối đa.

Kẻ Gỗ 200: thân chính 35 cell (11,8 km) theo chữ C ôm hồ, đầu bắt đầu tour ở phía tây vì gần BS hơn; năm làn vào thùy phía tây, thùy tây
nam, mũi phía bắc và dải đất giữa hồ. Cột "vòng" đếm nhánh chạm thân chính ở hai chỗ trở lên: vòng quanh lỗ kín, hoặc làn đi sát thân chính
mà không có cặp CGW nối thẳng sang.

| Bản đồ | Thân chính, cell (km) | Nhánh (vòng) | Cell vượt khoảng lệch trước khi thêm làn | Làn (cell) | Khoảng lệch tối đa, chặng |
|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 26 (12,3) | 0 (0) | 0 | 0 (0) | 3 |
| Kẻ Gỗ 200 | 35 (11,8) | 6 (0) | 19 | 5 (34) | 3 |
| Kẻ Gỗ 400 | 63 (15,0) | 8 (2) | 67 | 8 (76) | 3 |
| Kẻ Gỗ 816 | 85 (15,3) | 9 (3) | 75 | 4 (60) | 4 |
| Algonquin 100 | 18 (8,4) | 3 (2) | 11 | 3 (20) | 3 |
| Algonquin 200 | 36 (12,1) | 3 (2) | 23 | 2 (21) | 3 |
| Algonquin 400 | 55 (13,1) | 5 (4) | 58 | 6 (52) | 3 |
| Algonquin 816 | 77 (13,8) | 8 (5) | 127 | 7 (81) | 4 |
| Bàu Sấu 100 | 15 (6,9) | 2 (0) | 21 | 2 (19) | 3 |
| Bàu Sấu 200 | 20 (6,6) | 3 (1) | 48 | 5 (44) | 3 |
| Bàu Sấu 400 | 38 (9,0) | 4 (2) | 108 | 4 (51) | 3 |
| Bàu Sấu 816 | 49 (8,7) | 6 (3) | 265 | 5 (95) | 4 |

![Hình 21. Bước 4: thân chính, nhánh, làn](figures/axis-s4-trunk-kego200.png)

Hình 21. Trái: nét đen đậm là thân chính, chấm xanh lá là đầu bắt đầu tour, chấm đỏ là đầu kia; nét xanh dương là nhánh; nét cam là làn
thêm cho vùng quá rộng; ô vuông đen là BS. Phải: cell tô tím theo khoảng lệch ngang sau khi thêm làn (đậm là xa trục), gạch đỏ là cell vượt
khoảng lệch tối đa trước khi thêm làn, nét đen là trục kèm làn. Nền xám nhạt là cell có mạng, xanh nhạt là hồ.

#### Bước 5. Tour ước lượng

Cài theo mô tả bằng một cách làm chung. Thứ tự đi qua cell trục là đi dọc thân chính; tới mỗi cell thân chính thì đi hết các nhánh và làn treo
ở đó trước, theo chiều sâu và không bước ngược lên thân chính (nên vòng quanh hồ được đi trọn), rồi mới đi tiếp. Giữa hai cell liên tiếp
không kề nhau, UAV bay đường ngắn nhất qua vùng có mạng; đường đó tự thành quay lại theo nhánh hay nối tắt sang phần kế tiếp, lấy cái ngắn
hơn như mô tả. Thứ tự vào các nhánh ở mỗi chỗ rẽ được chọn bằng cách thử hết các hoán vị, hết chỗ rẽ này tới chỗ rẽ khác, tới khi tổng quãng
không giảm nữa; cách này rút tổng quãng 0–11 % (Kẻ Gỗ 816: từ 304 xuống 280 chặng). Đường bay được rút gọn (Douglas–Peucker, sai số bằng số
lớn hơn giữa 0,6 R và nửa bán kính quay) rồi bo góc bằng cung có bán kính quay 250 m; chỗ hai góc quá gần thì bo bằng cung nhỏ hơn (góc gắt),
chỗ quay ngược quá 150° là một lần quay đầu, cộng thêm nửa vòng tròn bán kính quay.

| Bản đồ | Cell trên tour | Tour, km | Quãng chuyển, km | Quay đầu | Góc gắt |
|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 26 | 11,8 | 0 | 0 | 0 |
| Kẻ Gỗ 200 | 75 | 36,0 | 10,4 | 4 | 0 |
| Kẻ Gỗ 400 | 155 | 56,2 | 17,9 | 8 | 22 |
| Kẻ Gỗ 816 | 206 | 51,5 | 15,8 | 5 | 9 |
| Algonquin 100 | 49 | 31,6 | 9,9 | 2 | 1 |
| Algonquin 200 | 78 | 35,0 | 8,0 | 5 | 1 |
| Algonquin 400 | 143 | 46,3 | 12,1 | 5 | 12 |
| Algonquin 816 | 218 | 57,0 | 17,3 | 8 | 15 |
| Bàu Sấu 100 | 32 | 22,2 | 7,9 | 1 | 0 |
| Bàu Sấu 200 | 73 | 37,7 | 13,5 | 4 | 3 |
| Bàu Sấu 400 | 128 | 48,3 | 18,2 | 5 | 14 |
| Bàu Sấu 816 | 190 | 54,6 | 21,5 | 4 | 13 |

Tour dài 12–57 km, tức tới 19 phút ở 50 m/s; quãng chuyển chiếm tới 39 %, vì mỗi nhánh cụt và mỗi làn phải bay về. Ở Kẻ Gỗ 200, quãng
chuyển từ đầu làn tây nam về thân chính bay đè lên ba cell thân chính sắp đi tới; đây là hệ quả của thứ tự "nhánh trước, thân sau", chưa
sửa. Góc gắt chỉ nhiều ở R = 105–140 m, vì khoảng cách giữa hai cell kề (180–240 m) ngắn hơn bán kính quay.

![Hình 22. Bước 5: tour ước lượng](figures/axis-s5-tour-kego200.png)

Hình 22. Tour ước lượng đã làm trơn: phần bay qua cell trục tô xanh dương, nhạt ở đầu tour và đậm dần về cuối; nét đứt xám là quãng chuyển;
chấm xanh lá là đầu tour, chấm đỏ là cuối tour; ô vuông đen là BS.

#### Bước 6. Chiếu cell lên tour

Cài đúng mô tả: BFS trên cặp CGW từ mọi cell trục, cell cách đều thì theo cell trục đứng trước trên tour. Đồ thị cặp CGW liền một mảnh ở cả
12 bản đồ nên mọi cell có mạng đều gắn được. Khoảng lệch 0–4 chặng; mỗi cell trục nhận trung bình 2,6–4,9 cell, nhiều nhất 7–13.

![Hình 23. Bước 6: vị trí trên tour của mọi cell](figures/axis-s6-projection-kego200.png)

Hình 23. Cell tô theo vị trí trên tour của cell trục nó gắn vào: vàng nhạt ở đầu tour, qua xanh lục, xanh đậm ở cuối; nét đen nối các cell
trục liên tiếp theo thứ tự tour; xanh nhạt nhất là hồ.

#### Bước 7. Cắt tour bằng quy hoạch động, chọn CH cùng lúc

Cài theo mô tả, chạy ngược từ cuối tour về đầu. Trạng thái ở mỗi điểm cắt là CH của cụm bắt đầu ở đó và số CH đang gửi nối tiếp qua nó, để
giữ giới hạn 5 chặng LoRa; tải chuyển tiếp được kiểm mỗi lần nối. CH của một cụm gửi qua CH của cụm đứng trước trên tour hoặc thẳng về BS,
và CH của cụm đầu tiên phải nghe được BS. Chi phí một cụm cộng các khoản sau, trọng số theo mức ưu tiên của mục 4.9:
- hình dạng, trọng số 4: phần thiếu so với chiều dài tối thiểu dọc tour, phần thiếu so với bề ngang tối thiểu (bề ngang tính bằng diện
  tích chia chiều dài dọc tour), số cell vượt khoảng lệch tối đa;
- vùng trống, trọng số 2: số cell trống nằm trong bao lồi của tâm các cell của cụm, chia cho số cell;
- cụm đứt, trọng số 20: số mảnh trên đồ thị cặp CGW trừ một;
- cân bằng, trọng số 1: bình phương độ lệch tương đối giữa số cell và cỡ đích; cỡ đích là số cell của 2,08 km², như `p0_ch.py`;
- vị trí CH (0,05 cho mỗi km cách giữa đoạn) và số chặng LoRa (0,02 cho mỗi chặng của mỗi CH), chỉ để phá hoà.

Điểm cắt được thưởng 0,05 khi rơi vào chỗ tour nhảy qua quãng chuyển, chỗ thắt (độ sâu thấp hơn hai phía) hay chỗ tour đổi hướng từ 90°
trở lên. Ba chỗ khác mô tả:
1. Thưởng lúc đầu đặt 0,3 thì quy hoạch động cắt thêm cụm để ăn thưởng (Kẻ Gỗ 200: 16 cụm nhỏ thay vì 12). Hạ xuống 0,05 thì thưởng chỉ
   dời điểm cắt sang chỗ tốt, không đổi số cụm.
2. Để chạy nhanh, mỗi đoạn chỉ xét 8 node sát đất và 8 node đặt cao gần giữa đoạn nhất (theo vị trí trên tour) làm ứng viên CH.
3. Tải chuyển tiếp chỉ được kiểm, không tối ưu: mỗi trạng thái giữ cách có chi phí nhỏ nhất. Ở SF7 một CH báo được 652 cell mỗi giờ nên
   không chạm (tải lớn nhất 29–348 cell); nếu phải lùi xuống SF12 (khoảng 21 cell) thì trạng thái phải giữ cả tải.

Cả 12 bản đồ đều có lời giải: 11–14 cụm, 0,1–5 giây mỗi bản đồ. Mỗi bản đồ có 5–9 CH gửi thẳng về BS, gộp cả 12 bản đồ là 92 CH, trong đó
90 là node đặt cao, hai node sát đất còn lại nằm trong tầm 1,5 km tới BS; chuỗi dài nhất 3–5 chặng. 67 % điểm cắt rơi vào chỗ có thưởng,
trong khi các chỗ đó chỉ chiếm 42 % vị trí trên tour.

![Hình 24. Bước 7: cắt tour và chọn CH](figures/axis-s7-dp-cut-kego200.png)

Hình 24. Trái: cụm do quy hoạch động cắt (màu nhạt, nét đen là ranh giới hai cụm), nét xám là thứ tự đi qua cell trục; chấm là điểm cắt:
xanh dương ở chỗ thắt, cam ở chỗ tour đổi hướng gấp, xám ở chỗ tour nhảy qua quãng chuyển, đen ở chỗ thường. Phải: sao là CH (đen là node
sát đất, trắng viền đen là node đặt cao), nét liền nối CH với CH nó gửi qua, nét đứt nối CH gửi thẳng về BS (ô vuông đen). Ô xanh dương là
hồ.

#### Bước 8. Sửa liền và cân lại

Sau bước 7 không cụm nào đứt, vì khoản phạt cụm đứt đủ lớn, nên phần sửa liền chưa phải chạy. Cân lại: cụm quá 1,25 lần cỡ đích đẩy cell
theo chuỗi cụm kề sang cụm còn chỗ; mỗi mắt xích chuyển cell biên có nhiều cặp CGW nhất sang cụm sau, không làm cụm cũ đứt, không chuyển cell
có CH. Thêm một điều kiện so với mô tả: cell chuyển sang phải nằm trong khoảng lệch tối đa tính tới các cell trục của cụm nhận. Thiếu điều
kiện này, ở Bàu Sấu 816 có 18 cell bị đẩy vào cụm có đoạn tour ở xa (lệch tới 7 chặng), tức cân bằng (ưu tiên 4) phá hình dạng (ưu tiên 1).
Có điều kiện thì việc cân lại dừng sớm hơn: Algonquin 816 hết cụm quá cỡ sau 23 lần chuyển, Bàu Sấu 816 còn một cụm 109 cell (cỡ đích 73).

![Hình 25. Bước 8: cân lại trên Algonquin 816](figures/axis-s8-repair-algonquin816.png)

Hình 25. Algonquin 816 node/km², vì ở Kẻ Gỗ 200 không có cụm quá cỡ. Trái: cụm sau quy hoạch động. Phải: sau khi cân lại, gạch đỏ là 23
cell đổi cụm.

#### Bước 9. Chốt CH

Cụm bị bước 8 đổi thì chọn lại CH: node LoRa gần giữa đoạn tour nhất mà vẫn nghe được CH nó gửi tới và các CH gửi qua nó; hoà thì ưu tiên
node đặt cao, rồi năng lực cao. Trên cả 12 bản đồ không CH nào đổi: CH của bước 7 đã là node gần giữa nhất trong số node giữ được chuỗi.

![Hình 26. Bước 9: CH và chuỗi LoRa](figures/axis-s9-final-ch-kego200.png)

Hình 26. Như hình 24 bên phải, sao càng to thì tải chuyển tiếp của CH càng lớn.

#### Bước 10. Đo hình dạng và sửa cục bộ

Đo cho từng cụm như mô tả, cụ thể hoá hai chỗ: bề ngang là bề ngang trung bình (diện tích chia chiều dài dọc tour); khoảng lệch ngang đo
tới các cell trục trong đoạn tour của chính cụm đó. Tỉ lệ diện tích trên bao lồi dưới 0,65 thì coi là cụm ôm vùng trống; cụm gọn trên lưới
lục giác cho 0,75–0,9. Sửa cục bộ tối đa 3 vòng: mỗi vòng, mỗi cụm vi phạm nhận một lần chuyển cell biên (cho đi hay lấy về) làm tổng vi
phạm giảm nhiều nhất, với điều kiện giữ cả hai cụm liền, giữ cell có CH, giữ cỡ cụm trong khoảng 0,5–1,25 lần cỡ đích và tải trong dung
lượng.

| Bản đồ | Cỡ đích | Cụm | Cỡ cụm | Lần cân lại (bước 8) | Lần sửa cục bộ | Tổng vi phạm trước → sau | Còn vi phạm | Tỉ lệ bao lồi nhỏ nhất | Tải lớn nhất |
|---|---|---|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 10 | 12 | 7–12 | 3 | 0 | 1 → 1 | một cell lệch 4 chặng | 0,67 | 30 |
| Kẻ Gỗ 200 | 20 | 12 | 18–25 | 0 | 2 | 0,11 → 0 | không | 0,66 | 67 |
| Kẻ Gỗ 400 | 41 | 12 | 29–51 | 1 | 6 | 0,34 → 0,20 | 2 cụm ôm vùng trống | 0,53 | 175 |
| Kẻ Gỗ 816 | 73 | 13 | 53–86 | 0 | 0 | 0 → 0 | không | 0,68 | 280 |
| Algonquin 100 | 10 | 13 | 7–12 | 0 | 3 | 0,16 → 0,01 | 1 cụm ngắn | 0,65 | 29 |
| Algonquin 200 | 20 | 13 | 16–25 | 0 | 0 | 0 → 0 | không | 0,66 | 101 |
| Algonquin 400 | 41 | 12 | 28–51 | 2 | 4 | 0,27 → 0,17 | 1 cụm ôm vùng trống | 0,54 | 230 |
| Algonquin 816 | 73 | 12 | 51–91 | 23 | 4 | 0,25 → 0,14 | 1 cụm ôm vùng trống | 0,56 | 348 |
| Bàu Sấu 100 | 10 | 11 | 9–12 | 2 | 0 | 0,01 → 0,01 | 1 cụm ngắn | 0,66 | 35 |
| Bàu Sấu 200 | 20 | 13 | 8–24 | 0 | 3 | 0,16 → 0,03 | 1 cụm ôm vùng trống | 0,63 | 62 |
| Bàu Sấu 400 | 41 | 14 | 12–43 | 0 | 1 | 0,02 → 0 | không | 0,65 | 139 |
| Bàu Sấu 816 | 73 | 12 | 39–109 | 11 | 0 | 0,06 → 0,06 | 1 cụm ôm vùng trống | 0,61 | 181 |

Còn vi phạm ở 7 trên 12 bản đồ, đều nhẹ: cụm ôm vùng trống (tỉ lệ 0,53–0,63) ở năm bản đồ; cụm ngắn 494 m ở Algonquin 100 và Bàu Sấu 100,
tức đúng một cell trục ở R = 285 m, sát mức 500 m; một cell lệch 4 chặng ở Kẻ Gỗ 100. Sửa cục bộ chỉ được 0–6 lần chuyển: cụm ôm hồ cần đổi
cả mảng cell, chuyển từng cell một không đủ.

![Hình 27. Bước 10: kết quả cuối trên Kẻ Gỗ 200](figures/axis-s10-shape-kego200.png)

Hình 27. Kẻ Gỗ 200, kết quả cuối: cụm (màu nhạt, nét đen là ranh giới), gạch đen là cell đổi cụm khi sửa cục bộ, nét xám là tour (đứt là
quãng chuyển), sao và nét đen là CH và chuỗi LoRa như hình 24; không cụm nào còn vi phạm.

![Hình 28. Bước 10: kết quả cuối trên Algonquin 816](figures/axis-s10-shape-algonquin816.png)

Hình 28. Algonquin 816, như hình 27; viền đỏ là cụm còn ôm vùng trống (tỉ lệ diện tích trên bao lồi 0,56), ôm quanh một hồ nhỏ.

#### So với chọn CH phân tán

So với `p0_ch.py` (mục 467) trên cùng cell và node, seed 1, bằng
[`compare.py`](../../logs/2026-12-06_0411-clusters-axis/compare.py). Mỗi ô ghi số của cách theo trục trước, cách phân tán sau. Số lần tour
đi vào một cụm đếm trên tour ước lượng của bước 5: số đoạn liền nhau của thứ tự đi qua cell trục rơi vào cụm đó. Chuỗi LoRa xét trên đồ thị
chỉ gồm các CH và BS với cùng tầm của bước 1 (phương án c: LoRa nhiều chặng qua CH).

| Bản đồ | Số cụm | Độ lệch cỡ cụm (CV) | Tỉ lệ bao lồi nhỏ nhất | Lần tour đi vào một cụm (trung bình, nhiều nhất) | Cụm tour không đi qua | CH không có chuỗi LoRa trong 5 chặng | Tải chuyển tiếp lớn nhất, cell |
|---|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 12 / 16 | 0,14 / 0,06 | 0,67 / 0,68 | 1,00, 1 / 0,69, 1 | 0 / 5 | 0 / 7 | 30 / 54 |
| Kẻ Gỗ 200 | 12 / 18 | 0,09 / 0,06 | 0,66 / 0,61 | 1,00, 1 / 1,17, 2 | 0 / 1 | 0 / 0 | 67 / 151 |
| Kẻ Gỗ 400 | 12 / 15 | 0,14 / 0,03 | 0,53 / 0,52 | 1,00, 1 / 2,20, 3 | 0 / 0 | 0 / 2 | 175 / 270 |
| Kẻ Gỗ 816 | 13 / 15 | 0,12 / 0,04 | 0,68 / 0,61 | 1,00, 1 / 2,20, 3 | 0 / 0 | 0 / 1 | 280 / 537 |
| Algonquin 100 | 13 / 16 | 0,17 / 0,11 | 0,65 / 0,61 | 1,00, 1 / 1,56, 3 | 0 / 0 | 0 / 3 | 29 / 74 |
| Algonquin 200 | 13 / 16 | 0,11 / 0,07 | 0,66 / 0,53 | 1,00, 1 / 1,44, 3 | 0 / 0 | 0 / 16 | 101 / – |
| Algonquin 400 | 12 / 16 | 0,17 / 0,04 | 0,54 / 0,59 | 1,17, 2 / 1,94, 4 | 0 / 0 | 0 / 9 | 230 / 478 |
| Algonquin 816 | 12 / 16 | 0,18 / 0,03 | 0,56 / 0,51 | 1,00, 1 / 2,50, 3 | 0 / 0 | 0 / 3 | 348 / 846 |
| Bàu Sấu 100 | 11 / 15 | 0,09 / 0,07 | 0,66 / 0,67 | 1,00, 1 / 0,73, 2 | 0 / 5 | 0 / 0 | 35 / 58 |
| Bàu Sấu 200 | 13 / 15 | 0,24 / 0,06 | 0,63 / 0,69 | 1,00, 1 / 1,80, 3 | 0 / 0 | 0 / 2 | 62 / 226 |
| Bàu Sấu 400 | 14 / 14 | 0,22 / 0,03 | 0,65 / 0,56 | 1,00, 1 / 2,07, 4 | 0 / 0 | 0 / 7 | 139 / 429 |
| Bàu Sấu 816 | 12 / 14 | 0,27 / 0,02 | 0,61 / 0,63 | 1,00, 1 / 2,14, 3 | 0 / 0 | 0 / 14 | 181 / – |

Cách theo trục đạt Y2 (mọi CH có chuỗi LoRa qua CH về BS) và Y6 (tour đi vào mỗi cụm đúng một lần, trừ một cụm ở Algonquin 400) trên cả 12
bản đồ. Cách phân tán không nhắm tới hai yêu cầu này: tour ước lượng đi vào một cụm trung bình 0,7–2,5 lần, có cụm 4 lần, ở mật độ 100 có 5
cụm tour không đi qua; 0–16 CH không có chuỗi LoRa qua CH, ở Algonquin 200 và Bàu Sấu 816 thì không CH nào có, vì gần như không CH nào là
node đặt cao. Đổi lại, cỡ cụm của cách theo trục lệch nhiều hơn (CV 0,09–0,27 so với 0,02–0,11), vì cắt theo vị trí trên tour, mỗi vị trí
mang 3–5 cell, và vì hình dạng được ưu tiên hơn cân bằng. Tỉ lệ bao lồi của hai cách tương đương. Cách theo trục tính ở BS, cần dữ liệu cả
mạng; cách phân tán không cần (mục 467).

#### Vấn đề còn mở sau lần cài thử

1. Gần như mọi CH gửi thẳng về BS là node đặt cao (90 trên 92), nên kết quả phụ thuộc mạnh vào tầm (giả định 5 km) và tỉ lệ (giả định
   20 %) của node đặt cao; cần chạy thêm với tầm 2–3 km và tỉ lệ 5–10 %.
2. Quãng chuyển chiếm tới 39 % tour, và thứ tự "nhánh trước, thân sau" có lúc bay đè lên thân chính.
3. Cỡ cụm lệch: cần cách cân lại không phá khoảng lệch, ví dụ đổi cả mảng cell, hay cho phép cắt giữa các cell cùng gắn vào một cell trục.
4. Cụm ôm hồ còn ở năm bản đồ; sửa cục bộ từng cell không đủ.
5. Trọng số các khoản phạt và mức thưởng chưa quét (vấn đề mở 5 của mục 4.9); bề ngang mới là bề ngang trung bình, chưa phải bề ngang nhỏ
   nhất.
6. Mới so với `p0_ch.py` trên một seed; chưa so với k-medoids có sức chứa chạy tại BS, chưa chạy nhiều seed.

### 4.11 Kiểm lần cài thử của mục 4.10 (mục 488)

Đọc mã [`analysis/p0_axis.py`](analysis/p0_axis.py), bảng và hình của mục 4.10, đối chiếu với mục 4.9. Theo khuôn của mục 481: thuật toán đã
cài, chỗ hở, đề xuất. Không chạy lại.

#### Thuật toán đã cài, chỗ khác mục 4.9

Bản cài theo đúng mười bước của mục 4.9. Những chỗ khác đều có lý do ghi trong mục 4.10 và hợp lý:
- Bước 3: làm mảnh cả vùng có mạng, giữ cell cực đại làm điểm neo, thay cho làm mảnh riêng tập cell cực đại (tập này rời thành chấm). Thêm luật
  cắt thứ ba: nhánh cụt không dài hơn độ sâu chỗ rẽ thì cắt. Cả hai là cách quen dùng khi lấy trục giữa trong xử lý ảnh.
- Bước 4: mức ưu tiên cell sâu đặt 0,5; thêm làn cho vùng vượt khoảng lệch ngang.
- Bước 7: CH của một cụm gửi qua CH của cụm đứng ngay trước trên tour hoặc thẳng về BS; mỗi đoạn xét 8 node sát đất và 8 node đặt cao gần giữa
  đoạn; thưởng điểm cắt hạ còn 0,05; mỗi trạng thái chỉ giữ cách có chi phí nhỏ nhất, không giữ tải.
- Bước 8: cell chuyển khi cân lại phải nằm trong khoảng lệch tối đa tới trục của cụm nhận.
- Bước 10: dùng bề ngang trung bình thay bề ngang nhỏ nhất.

Kết quả theo yêu cầu: Y1 đạt cả 12 bản đồ; Y2 đạt cả 12; Y3 không lần nào chạm; Y4 còn một cell lệch 4 chặng và hai cụm ngắn sát mức; Y5 còn
cụm ôm vùng trống ở năm bản đồ; Y6 đạt trừ một cụm; Y7 lệch cỡ cụm tới 0,27, có cụm 109 cell khi cỡ đích 73.

Mã khớp phần mô tả ở những chỗ đã đọc kỹ (quy hoạch động bước 7, cân lại bước 8, chốt CH bước 9). Quy hoạch động tính đúng số chặng và tải dọc
chuỗi: mỗi chuỗi là một dãy cụm liền nhau trên tour, cụm đầu dãy gửi thẳng về BS, cụm thứ k cách BS k chặng.

#### Chỗ hở

| # | Ở đâu | Chỗ hở |
|---|---|---|
| 1 | so sánh | Y6 và cột "cụm tour không đi qua" đo trên chính tour ước lượng dùng để cắt cụm. Cụm là các đoạn liền của tour đó, nên "tour vào mỗi cụm đúng một lần" gần như đúng theo cách dựng; cách phân tán bị chấm bằng tour của cách theo trục. Bảng so sánh chưa cho biết cụm có thuận cho một đường bay khác hay không. |
| 2 | bước 7, thiết kế 4.9 | CH chỉ được gửi về CH của cụm đứng ngay trước trên tour. Hạn chế này có từ mục 4.9. Cụm đứng trước trên tour chưa chắc gần BS hơn: ở Kẻ Gỗ 200 tour bắt đầu ở mũi tây, còn BS ở phía nam. Hiện chưa lộ vì node đặt cao nghe 5 km: 90 trên 92 CH gửi thẳng về BS là node đặt cao, Kẻ Gỗ 200 có 7 trên 12 CH gửi thẳng. Khi tầm còn 2–3 km, nhiều cách cắt sẽ bị loại dù vẫn có cây chuyển tiếp qua CH khác dùng được. |
| 3 | tham số | Tầm và dung lượng LoRa lấy ở hai SF khác nhau. Tầm 0,86–2,05 km là số đo chưa rõ SF, tầm xa thường đi với SF cao; dung lượng 652 cell lại tính ở SF7 trong một giờ. Ở SF12 một giờ chỉ được khoảng 21 cell, khi đó Y3 chặn mọi cụm (tải 29–348 cell). Cửa sổ một giờ cũng chưa có lý do, vì dữ liệu pha 0 không gấp (mục 4.7). |
| 4 | bước 1 | Node đặt cao rút ngẫu nhiên 20 % node LoRa với tầm 5 km. Thực tế chỗ đặt cao (đồi, cây cao, cột) là chọn có chủ đích và ít. Kết quả bước 7 gần như do giả định này quyết định. |
| 5 | bước 7 | Cỡ đích 2,08 km² lấy từ `p0_ch.py`; con số này gốc là trần 80 cell ở R = 100 m, sinh từ quãng bay của một bản truy vấn. Mục 471 đã bỏ việc gắn cỡ cụm với quãng bay, nên cỡ đích ở pha 0 chưa có lý do riêng, trong khi số cụm 11–14 do nó quyết định. |
| 6 | bước 7 | Mỗi trạng thái chỉ giữ cách rẻ nhất, bỏ cách rẻ hơn về tải. Đúng khi Y3 không chặn; sai khi chặn (mục 4.10 đã nêu). |
| 7 | bước 8 | Chuyển cell khi cân lại không kiểm Y3, chỉ tính lại tải sau đó; phần gộp mảnh đứt không kiểm khoảng lệch. Bước 10 có kiểm. Nhẹ, vì Y3 chưa chặn. |
| 8 | bước 10 | Bề ngang trung bình để lọt cụm hình quả tạ: hai đầu rộng, giữa thắt một cell. |
| 9 | bước 5 | Quãng chuyển tới 39 % tour; thứ tự nhánh trước, thân sau có chỗ bay đè lên thân chính (mục 4.10 đã nêu). Tour chỉ dùng để chia cụm, pha 1 tính lại, nhưng hình dạng cụm đi theo nó. |
| 10 | so sánh | Mới một seed, chỉ so với `p0_ch.py`, mà `p0_ch.py` không biết node nào đặt cao. Cột "CH không có chuỗi LoRa" vì vậy nghiêng về cách theo trục. |

#### Đề xuất

| # | Sửa chỗ hở | Đề xuất |
|---|---|---|
| a | 1, 10 | Đo Y6 bằng một tour độc lập với cách chia cụm, ví dụ tour đi qua tâm mọi cell có mạng giải như bài người bán hàng, hay bộ dựng đường bay pha 1 hiện có, áp cho cả hai cách. Cho `p0_ch.py` ưu tiên node đặt cao khi chọn CH rồi so lại. Chạy 5 seed. |
| b | 2 | Tách chuỗi LoRa khỏi ràng buộc "cụm liền trước". Quy hoạch động vẫn cắt và chọn CH, nhưng thay ràng buộc chuỗi bằng một khoản phạt mềm theo số chặng của ứng viên tới BS trên đồ thị LoRa của mọi ứng viên (bước 1 đã có). Sau khi cắt, dựng cây chuyển tiếp trên đồ thị chỉ gồm các CH và BS bằng BFS theo số chặng, kiểm Y2 và Y3; CH nào chưa có đường thì đổi CH trong cụm đó sang ứng viên nghe được một CH đã có đường, không được nữa thì dời điểm cắt kề. Bản cài hiện tại giữ làm phương án khi cây BFS không khả thi. |
| c | 3, 6 | Chốt SF và cửa sổ báo cáo cho dữ liệu pha 0, lấy tầm và dung lượng ở cùng một SF. Nếu cửa sổ là một ngày thì ở SF12 một CH báo được khoảng 14 gói 51 B mỗi giờ, nhân 24 giờ, chia 34 B mỗi cell, tức khoảng 500 cell [tính], vẫn trên tải lớn nhất đã gặp (348). Khi đó Y3 không chặn ở cả hai SF, có thể bỏ tải khỏi trạng thái quy hoạch động và chỉ kiểm lại ở cuối; báo cáo nhiệm vụ 20–40 B đi riêng. |
| d | 4 | Quét tầm node đặt cao 2–3 km và tỉ lệ 5–10 % như mục 4.10 đã đề nghị, thêm một kịch bản đặt có chủ đích: chọn ít chỗ cao nhất theo mô hình độ cao của miền thay cho rút ngẫu nhiên. |
| e | 5 | Cỡ đích cần bạn quyết (dưới đây). |
| f | 7, 8 | Bước 8 kiểm Y3 trước mỗi lần chuyển. Bề ngang đo tại từng vị trí tour bằng số cell gắn vào vị trí đó nhân diện tích cell chia khoảng cách hai cell; lấy giá trị nhỏ nhất trong cụm, bỏ hai đầu. |
| g | 9 | Để sau: tour ước lượng chỉ cần đủ để chia cụm. |

Thứ tự đề nghị giao phiên cài đặt: c (chỉ là chốt tham số), a (để biết kết quả có thật không), rồi b và d cùng lúc vì b chỉ có ý nghĩa khi tầm node
đặt cao nhỏ đi.

#### Cần bạn quyết

- Cỡ đích của cụm ở pha 0. Có ba cách: giữ 2,08 km² làm quy ước; lấy theo tầm LoRa sát đất (cụm dài không quá tầm, mục 4.9 vấn đề mở về cận trên
  chiều dài); hay lấy theo số cụm mong muốn cho cả miền.
- SF và cửa sổ báo cáo của dữ liệu pha 0.

### 4.12 Đường men biên thay cho thân chính có nhánh (mục 512)

Bạn chỉ ra chỗ hở ở bước 4, chỗ lấy trục rồi rẽ nhánh và thêm làn cho đủ phủ. Trục là ước lượng đường bay, nên một đường bay có nhánh, mỗi
nhánh phải bay vào rồi bay ra, là không hợp lý. Bạn đề xuất ép trục chính sang một bên và dựng thêm một trục phụ song song ở chỗ trục đi qua
đoạn rộng. Mục này đo nguyên nhân sinh nhánh trên 12 bản đồ, rồi cài thử một biến thể thay bước 4–5: đường men biên. Bước 1–3 và
6–10 giữ nguyên. Mã: [`analysis/p0_axis.py`](analysis/p0_axis.py) với `--route passes`; mặc định vẫn là bản cũ (`--route trunk`), nên đầu
ra bản cũ và bản C++ trong `wsn-p0` không đổi. Hình: [`analysis/fig_axis_1211.py`](analysis/fig_axis_1211.py). Log:
[logs/2026-12-11_1300-axis-parallel](../../logs/2026-12-11_1300-axis-parallel/README.md). Đầu vào như mục 4.10: cell, cặp CGW và node của
mục 467, seed 1.

#### Vì sao bản cũ phải rẽ nhánh

Một lượt bay dọc trục giữa với tới mép khi độ sâu của trục không quá khoảng lệch tối đa cộng một (tầm phủ A2G cộng 3 chặng, tức 3–4 chặng
cell). Cell vượt khoảng lệch tối đa trước khi thêm làn đều vượt theo khoảng cách trên lưới; không cell nào vượt chỉ vì thiếu cặp CGW.
Có hai nguồn sinh nhánh:
- Dải đất rộng hơn tầm phủ của một lượt (cột "cell thân chính ở dải rộng" khác 0): có ở 9 bản đồ, nhiều nhất ở Bàu Sấu 400 và 816. Trục
  giữa không với tới hai mép, bước 4 thêm làn vuông góc với thân chính, mỗi làn bay vào rồi bay ra.
- Thùy đất hẹp, cụt, nằm xa trục: Kẻ Gỗ 200 và Algonquin 100 không có dải rộng nào mà vẫn có 3–5 làn, vì nhánh trục vào thùy đã bị cắt ở
  bước 3 (luật cắt chỗ lồi).

| Bản đồ | Khoảng lệch tối đa | Độ sâu lớn nhất | Cell thân chính ở dải rộng | Cell vượt trước khi thêm làn | Làn | Nhánh |
|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 3 | 3 | 0 | 0 | 0 | 0 |
| Kẻ Gỗ 200 | 3 | 4 | 0 | 19 | 5 | 6 |
| Kẻ Gỗ 400 | 3 | 5 | 12 | 67 | 8 | 8 |
| Kẻ Gỗ 816 | 4 | 7 | 19 | 75 | 4 | 9 |
| Algonquin 100 | 3 | 3 | 0 | 11 | 3 | 3 |
| Algonquin 200 | 3 | 5 | 2 | 23 | 2 | 3 |
| Algonquin 400 | 3 | 7 | 14 | 58 | 6 | 5 |
| Algonquin 816 | 4 | 8 | 23 | 127 | 7 | 8 |
| Bàu Sấu 100 | 3 | 5 | 3 | 21 | 2 | 2 |
| Bàu Sấu 200 | 3 | 6 | 8 | 48 | 5 | 3 |
| Bàu Sấu 400 | 3 | 9 | 22 | 108 | 4 | 4 |
| Bàu Sấu 816 | 4 | 12 | 30 | 265 | 5 | 6 |

#### Khái niệm mới

- Dải rộng: mảnh vùng có mạng sâu hơn mức một lượt bay ở giữa còn với tới mép, tức độ sâu vượt khoảng lệch tối đa cộng một.
- Lượt men biên: lượt bay chạy song song với mép vùng có mạng, cách mép một số cell cố định. Ở dải rộng có hai lượt men biên, mỗi lượt một
  bên; đây là trục chính ép sang một bên và trục phụ song song ở bên kia.
- Khoảng lùi: số cell lượt men biên được đặt gần mép hơn mức cần thiết, để với tới răng cưa của mép (mép lưới lục giác của miền thật có nhiều
  chỗ nhô 2–3 cell).
- Vòng trong: lượt bay vòng quanh phần lõi của dải quá rộng mà hai lượt men biên không với tới.
- Đường khép vòng: đường bay đi một vòng quanh vùng có mạng rồi về gần BS. Chỗ nào đường đi lại đúng cell đã qua thì đó là quãng chuyển.

#### Thuật toán (thay bước 4–5)

**Bước 4a. Dải rộng và độ sâu của các vòng.** Gom các cell có độ sâu từ khoảng lệch tối đa cộng một trở lên thành mảnh; mảnh nào sâu hơn
mức đó ít nhất một cell là dải rộng. Vòng ngoài của dải rộng đặt ở độ sâu nhỏ hơn mức tối đa còn với tới mép 2 cell (khoảng lùi 2), nhưng
không nhỏ hơn độ sâu cần để một vòng với tới giữa dải. Dải sâu tới mức một vòng đặt ở mức tối đa cũng không với tới giữa thì thêm vòng trong,
mỗi vòng với tới vòng ngoài nó, vòng cuối với tới giữa dải. Trên 12 bản đồ chỉ Bàu Sấu 400 và 816 cần vòng trong.

**Bước 4b. Vùng đặt lượt bay.** Gồm các dải rộng, nở ra tới độ sâu của vòng ngoài, cộng trục giữa của bước 3.

**Bước 4c. Bỏ nhánh thừa.** Bóc dần các cell trục ở đầu cụt khi mọi cell nó phủ đã có cell khác của đường bay phủ, và chỉ bóc cell không làm
đứt vùng. Phần lớn nhánh trục chĩa từ dải rộng ra mép bị bóc, vì lượt men biên đã phủ phần đó; mỗi bản đồ bóc 3–19 cell.

**Bước 4d. Đi men biên.** Đi theo biên của vùng đặt lượt bay bằng cách dò biên trên lưới lục giác, luôn giữ mép ở cùng một tay (cách dò biên
Moore trong xử lý ảnh). Ở dải rộng đường đi dọc một mép rồi về dọc mép kia, đúng hình trục chính và trục phụ song song. Ở chỗ hẹp vùng chỉ còn
đường trục rộng một cell, nên đường đi dọc trục ra rồi quay về.

**Bước 4e. Nối vòng.** Vòng quanh hồ kín nằm trong dải rộng và vòng trong được nối vào đường tại cặp cell gần nhau nhất, chỉ khi vòng đó phủ
thêm cell mà đường chưa phủ. Hai vòng quanh hồ nhỏ ở Kẻ Gỗ 816 và Algonquin 816 bị bỏ theo luật này.

**Bước 4f. Chỗ còn sót.** Cell vẫn vượt khoảng lệch tối đa thì thêm làn như bước 4 cũ, bay vào rồi bay ra. Còn 0–5 làn mỗi bản đồ, phần
lớn ở thùy hẹp cụt.

**Bước 5. Chọn điểm đầu và làm trơn.** Đường men biên là một vòng khép. Thử mọi điểm đầu và cả hai chiều, chọn cách có tổng quãng bay ít
nhất, tính cả đoạn bay thẳng từ BS tới điểm đầu và từ điểm cuối về BS. Thứ tự đi qua giữ lần qua đầu tiên của mỗi cell; qua hết cell mới thì
bay thẳng về BS, nên đoạn quay về theo đường cũ ở cuối vòng được bỏ. Làm trơn như bước 5 cũ. Mỗi bản đồ chạy 0,1–2,4 giây.

![Hình 29. Vùng đặt lượt bay và đường men biên trên Bàu Sấu 816](figures/axis512-passes-bausau816.png)

Hình 29. Bàu Sấu 816 node/km², dải rộng nhất trong 12 bản đồ (độ sâu tới 12). Trái: dải rộng tô cam nhạt; nét xanh mảnh là đường men biên,
gồm vòng ngoài ở độ sâu 3 và vòng trong ở độ sâu 8; nét đen là trục giữ lại ở chỗ hẹp; nét xám là phần trục bị bóc vì lượt khác đã phủ; nét
cam là làn còn lại; gạch đỏ là cell vượt khoảng lệch tối đa trước khi thêm làn; ô vuông đen là BS. Phải: đường bay đã làm trơn, xanh nhạt ở
đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; chấm xanh lá là đầu, chấm đỏ là cuối; nét chấm là đoạn bay thẳng từ BS ra và về BS.

![Hình 30. Đường bay cũ và mới trên Bàu Sấu 816](figures/axis512-route-bausau816.png)

Hình 30. Bàu Sấu 816, cùng cách tô như hình 29 bên phải. Trái là bản cũ (thân chính, nhánh và làn), phải là đường men biên.

#### Kết quả trên 12 bản đồ

Quãng bay tính cả đoạn bay thẳng từ BS ra và về BS, cho cả hai bản; bản cũ kết thúc ở đầu kia của thân chính nên đoạn về BS thường dài. Cột
giữa là phép tách: đường khép vòng có chọn điểm đầu và bỏ nhánh thừa nhưng không có lượt men biên ở dải rộng (`--side-passes 0`). Cột cuối
là thời điểm UAV đã bay qua 90 % số cell, mỗi cell tính lúc UAV qua cell trên đường bay mà nó chiếu vào ở bước 6, bay 50 m/s từ lúc cất
cánh ở BS, quãng bay đo qua tâm cell, chưa làm trơn.

| Bản đồ | Bản cũ: bay, km (quãng chuyển; quay đầu) | Khép vòng, không có lượt song song | Men biên | Phủ 90 % cell, phút: cũ → mới |
|---|---|---|---|---|
| Kẻ Gỗ 100 | 21,8 (0,0; 0) | 20,2 (0,0; 0) | 20,2 (0,0; 0) | 5,1 → 4,8 |
| Kẻ Gỗ 200 | 45,0 (10,4; 4) | 32,9 (7,6; 1) | 32,9 (7,6; 1) | 11,8 → 8,9 |
| Kẻ Gỗ 400 | 65,7 (17,9; 8) | 57,0 (19,4; 4) | 38,8 (7,0; 1) | 17,5 → 11,2 |
| Kẻ Gỗ 816 | 60,9 (15,8; 5) | 55,6 (17,3; 7) | 42,6 (9,1; 3) | 16,5 → 11,1 |
| Algonquin 100 | 41,6 (9,9; 2) | 35,5 (12,8; 3) | 35,5 (12,8; 3) | 10,4 → 8,3 |
| Algonquin 200 | 46,7 (8,0; 5) | 40,9 (12,8; 4) | 34,9 (7,6; 2) | 11,3 → 9,1 |
| Algonquin 400 | 58,9 (12,1; 5) | 49,6 (15,5; 2) | 43,5 (12,4; 1) | 15,6 → 11,9 |
| Algonquin 816 | 69,2 (17,3; 8) | 62,9 (23,6; 5) | 45,3 (9,3; 3) | 18,7 → 12,2 |
| Bàu Sấu 100 | 31,2 (7,9; 1) | 24,5 (3,5; 0) | 17,5 (0,0; 0) | 8,1 → 4,7 |
| Bàu Sấu 200 | 45,8 (13,5; 4) | 40,9 (12,5; 5) | 30,6 (4,5; 3) | 11,2 → 8,2 |
| Bàu Sấu 400 | 59,0 (18,2; 5) | 52,7 (19,2; 8) | 33,5 (2,7; 0) | 14,9 → 10,1 |
| Bàu Sấu 816 | 64,0 (21,5; 4) | 52,7 (15,1; 6) | 36,3 (4,4; 1) | 16,0 → 10,8 |

Đường men biên ngắn hơn bản cũ ở cả 12 bản đồ, từ 7 % (Kẻ Gỗ 100) tới 44 % (Bàu Sấu 100); cộng cả 12 bản đồ là 411 km so với 610 km, ít hơn
32,5 %. Phép tách cho thấy hơn nửa phần giảm (57 %) đến từ lượt men biên ở dải rộng, phần còn lại từ việc đi khép vòng, chọn điểm đầu và bỏ nhánh
thừa. Ba bản đồ không có dải rộng (Kẻ Gỗ 100, 200, Algonquin 100) cho cùng số ở hai cột mới. Thời điểm phủ 90 % cell sớm hơn ở mọi bản đồ,
lâu nhất 12,2 phút so với 18,7 phút. Số quãng chuyển còn 0–10 mỗi bản đồ (bản cũ 0–13), phần lớn là đoạn quay ra từ thùy hẹp cụt. Thùy hẹp hơn tầm phủ một lượt thì lượt thứ
hai chỉ bay sát lượt thứ nhất, nên đường nào cũng phải vào rồi ra.

| Bản đồ | Cụm: cũ / mới | Độ lệch cỡ cụm (CV) | Vi phạm còn lại | Tỉ lệ bao lồi nhỏ nhất | Khoảng lệch ngang trung bình, chặng |
|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 12 / 12 | 0,14 / 0,14 | 1 / 3 | 0,67 / 0,67 | 1,26 / 1,34 |
| Kẻ Gỗ 200 | 12 / 13 | 0,09 / 0,11 | 0 / 0 | 0,66 / 0,66 | 1,01 / 1,11 |
| Kẻ Gỗ 400 | 12 / 12 | 0,14 / 0,17 | 2 / 0 | 0,53 / 0,71 | 0,97 / 1,08 |
| Kẻ Gỗ 816 | 13 / 13 | 0,12 / 0,20 | 0 / 0 | 0,68 / 0,66 | 1,28 / 1,46 |
| Algonquin 100 | 13 / 11 | 0,17 / 0,12 | 1 / 4 | 0,65 / 0,67 | 0,77 / 1,12 |
| Algonquin 200 | 13 / 13 | 0,11 / 0,16 | 0 / 0 | 0,66 / 0,66 | 0,98 / 1,08 |
| Algonquin 400 | 12 / 13 | 0,17 / 0,25 | 1 / 0 | 0,54 / 0,66 | 1,07 / 1,26 |
| Algonquin 816 | 12 / 13 | 0,18 / 0,15 | 1 / 1 | 0,56 / 0,63 | 1,24 / 1,46 |
| Bàu Sấu 100 | 11 / 11 | 0,09 / 0,16 | 1 / 0 | 0,66 / 0,67 | 1,17 / 1,13 |
| Bàu Sấu 200 | 13 / 12 | 0,24 / 0,13 | 1 / 0 | 0,63 / 0,65 | 0,98 / 1,23 |
| Bàu Sấu 400 | 14 / 13 | 0,22 / 0,16 | 0 / 0 | 0,65 / 0,73 | 1,15 / 1,06 |
| Bàu Sấu 816 | 12 / 13 | 0,27 / 0,15 | 1 / 0 | 0,61 / 0,69 | 1,38 / 1,38 |

Bước 6–10 chạy không đổi trên đường mới. Tổng vi phạm còn lại 8 so với 9 của bản cũ, nhưng dồn vào ba bản đồ: Kẻ Gỗ 100 và Algonquin 100 có
cụm ngắn 494 m (một cell trên đường bay ở R = 285 m, sát mức 500 m như mục 4.10) và mỗi bản đồ một cụm có cell lệch quá mức tính tới đoạn
đường bay của chính cụm; Algonquin 816 còn một cụm ôm hồ nhỏ. Cụm ôm vùng trống giảm từ 6 xuống 1, tỉ lệ bao lồi nhỏ nhất không thấp hơn bản cũ ở 11 trên 12 bản đồ. Cỡ cụm lệch hơn ở 6 bản đồ và đều
hơn ở 5. Khoảng lệch ngang trung bình tăng nhẹ ở phần lớn bản đồ (tới 1,46 chặng), vì đường ngắn hơn thì mạng mặt đất chuyển tiếp xa hơn một
chút; mọi cell vẫn trong khoảng lệch tối đa. Tour vào mỗi cụm đúng một lần, trừ một cụm ở Algonquin 100 (bản cũ cũng có một cụm ở Algonquin
400): bước 8 và 10 có lúc chuyển cell nằm trên đường bay sang cụm khác.

![Hình 31. Cụm cuối của bản cũ và bản mới trên Bàu Sấu 816](figures/axis512-clusters-bausau816.png)

Hình 31. Bàu Sấu 816, cụm sau bước 10, trái là bản cũ, phải là bản mới. Cụm màu nhạt, viền đen; viền đỏ là cụm còn vi phạm hình dạng (bản cũ
có một cụm ôm vùng trống ở mép đông); nét xám là đường bay (đứt: quãng chuyển); sao là CH (trắng: node đặt cao), nét đen là chuỗi LoRa, nét
đứt nối thẳng về BS (ô vuông đen). Bản mới cho cụm dạng dải chạy dọc từng lượt bay.

![Hình 32. Đường bay cũ và mới trên Kẻ Gỗ 200](figures/axis512-route-kego200.png)

Hình 32. Kẻ Gỗ 200, bản đồ của các hình 18–27, cách tô như hình 30. Bản đồ này không có dải rộng, nên đường mới khác bản cũ chỉ ở chỗ đi khép
vòng, chọn điểm đầu và bỏ nhánh thừa; quãng bay giảm từ 45,0 xuống 32,9 km.

![Hình 33. Đường men biên trên 12 bản đồ](figures/axis512-routes-12maps.png)

Hình 33. Đường men biên trên 12 bản đồ, hàng từ trên xuống là Kẻ Gỗ, Algonquin, Bàu Sấu; cột từ trái sang là 100, 200, 400, 816 node/km²; cách
tô như hình 29 bên phải.

#### Vấn đề còn mở

1. Thùy hẹp cụt vẫn phải bay vào rồi ra (0–10 lần mỗi bản đồ). Muốn bớt thì phải cho cell ở đầu thùy vượt khoảng lệch tối đa một hai chặng, tức
   mạng mặt đất chuyển tiếp thêm cho các cell đó.
2. Đường bay ước lượng giờ khép về BS và điểm đầu chọn theo tổng quãng bay. Chọn theo thời điểm phủ 90 % cell có thể cho thứ tự khác.
3. Bước 8 và 10 vẫn được chuyển cell nằm trên đường bay sang cụm khác, nên có cụm bị tour đi vào hai lần. Có thể thêm luật giữ cell trên đường
   bay ở cụm của nó.
4. Cỡ cụm lệch hơn ở 6 bản đồ, đổi lại hình dạng tốt hơn; khoảng lệch ngang trung bình tăng nhẹ.
5. Khoảng lùi 2 chọn từ phép thử 0, 1, 2 (log `compare-slack2.md`); với khoảng lùi 0 răng cưa mép sinh thêm làn, như bản thử đầu.
6. Chưa chuyển sang C++ (`wsn-p0/model/p0-axis-logic.cc`); bản C++ vẫn là thân chính có nhánh.

#### Cần bạn quyết

- Có dùng đường men biên làm mặc định cho bước 4–5 và chuyển sang C++ trong `wsn-p0` không.
- Thùy hẹp cụt: giữ việc bay vào rồi ra, hay cho phép cell ở đầu thùy vượt khoảng lệch tối đa một hai chặng.

### 4.13 Đường bay trên ranh giới đất liền đã làm mịn (mục 513; thay bởi mục 4.14)

Bạn xem bản này và thấy trục vẫn rẽ nhánh theo đường xương (mục 514): ý của bạn là một trục chính duy nhất trên bản đồ đã làm mịn, chỗ còn rộng thì ép trục chính sang một bên và thêm trục phụ song song. Thiết kế theo ý đó ở mục 4.14; phần dưới giữ làm ghi chép của lần thử, gồm cách làm mịn ranh giới và số đo độ gấp khúc mà mục 4.14 dùng lại.

Bạn thấy đường men biên của mục 4.12 còn nhiều chỗ gấp khúc, và đề nghị không bám địa hình chính xác mà làm mịn ranh giới đất liền của miền
trước rồi mới giả định đường bay. Mục này cài ý đó thành một biến thể khác của bước 4–5, bước 1–3 và 6–10 giữ nguyên. Mã:
[`analysis/p0_smooth.py`](analysis/p0_smooth.py), gọi qua `p0_axis.py --route smooth`; mặc định của `p0_axis.py` vẫn là bản cũ, đầu ra bản cũ
không đổi. Hình: [`analysis/fig_axis_1212.py`](analysis/fig_axis_1212.py). Log:
[logs/2026-12-12_0733-axis-smooth](../../logs/2026-12-12_0733-axis-smooth/README.md). Đầu vào như mục 4.10.

#### Vì sao đường men biên còn gấp khúc

Đường men biên đi qua tâm cell trên lưới lục giác (hai cell kề cách nhau 180–490 m), dọc đường đồng độ sâu tính bằng số chặng tới vùng trống.
Mép miền thật răng cưa ở cỡ một hai cell, nên đường đồng độ sâu răng cưa theo. Bước 5 rút gọn rồi bo góc bằng cung bán kính 250 m, không xoá
được các khúc cỡ cell. Đo bằng số chỗ cua gắt (khái niệm ở dưới), đường men biên có 19–91 chỗ mỗi bản đồ, bản cũ 19–127.

#### Khái niệm mới

- Ảnh vùng có mạng: lưới điểm ảnh vuông phủ miền, cạnh bằng 1/8 khoảng cách hai cell kề (23–62 m). Điểm ảnh nằm trong cell có mạng, hay
  trong vùng trống nhỏ đã lấp ở bước 2, là đất có mạng.
- Ranh giới đã làm mịn: làm nhoè ảnh bằng bộ lọc Gauss có độ rộng một khoảng cách cell, rồi lấy ngưỡng một nửa. Răng cưa và khe hẹp cỡ một
  cell biến mất, góc được bo tròn.
- Khoảng cách tới biên: khoảng cách thẳng từ một điểm ảnh tới ranh giới đã làm mịn, thay cho số chặng của bước 2.
- Đường xương: đường giữa của vùng đã làm mịn, lấy bằng cách bóc dần điểm ảnh ở mép tới khi chỉ còn đường rộng một điểm ảnh.
- Chỗ cua gắt: một đoạn liền của đường bay đổi hướng gấp hơn vòng quay bán kính 250 m của UAV; mỗi lần quay đầu cũng là một chỗ. Đây là số
  đo độ gấp khúc dùng trong mục này, đo trên đường bay đã làm trơn, lấy mẫu mỗi 25 m.
- Dung sai: số chặng chuyển tiếp thêm cho phép với cell nằm ngoài ranh giới đã làm mịn, tức các chi tiết mà việc làm mịn bỏ qua.

#### Thuật toán (thay bước 4–5)

**Bước 4a. Ảnh và làm mịn.** Dựng ảnh vùng có mạng, làm mịn ranh giới, tính khoảng cách tới biên cho mọi điểm ảnh. Mảnh đất nhỏ hơn một cell
tách ra sau khi làm mịn thì bỏ, cell trong đó để bước 4e xử lý.

**Bước 4b. Dải rộng và vòng.** Tầm phủ của một lượt đi giữa là khoảng lệch tối đa cộng nửa khoảng cách cell, tính bằng mét. Chỗ nào khoảng
cách tới biên vượt tầm phủ là lõi của một dải rộng. Vòng ngoài của dải là mép của lõi nở đều ra phía biên, tới khi cách biên bằng tầm phủ trừ 2
khoảng cách cell (khoảng lùi như mục 4.12), nhưng không gần biên hơn mức để một vòng còn với tới giữa dải. Dải quá rộng thì thêm vòng trong như
mục 4.12. Vì vùng đặt lượt bay là lõi nở đều, mép của nó tròn, không có góc gắt.

**Bước 4c. Chỗ hẹp theo đường xương.** Lấy đường xương của vùng đã làm mịn, bỏ điểm ảnh bậc thang để đường đúng một điểm ảnh, bỏ nhánh ngắn
hơn nửa cell. Nhánh cụt chỉ bị bỏ khi mọi cell nó phủ đã có phần khác của đường phủ. Luật cắt nhánh của bước 3 không dùng ở đây, vì nó cắt cả
nhánh đi vào thùy đất, rồi bước 4e lại phải thêm làn thẳng vào đó.

**Bước 4d. Đi men biên.** Vùng đặt lượt bay là các dải rộng cộng đường xương. Dò biên Moore trên lưới điểm ảnh (8 hàng xóm) như mục 4.12; vòng
quanh hồ kín và vòng trong được nối vào tại cặp điểm ảnh gần nhau nhất, chỉ khi phủ thêm cell.

**Bước 4e. Cell còn ngoài tầm.** Ràng buộc phủ như các bản trước: mọi cell nằm trong khoảng lệch tối đa tính bằng chặng CGW tới một cell trên
đường bay. Cell còn ngoài tầm thì thêm làn, là đường điểm ảnh ngắn nhất trong vùng có mạng tới cell xa nhất của mảnh còn sót, bay vào rồi bay
ra. Khi đặt dung sai, cell nằm ngoài ranh giới đã làm mịn được thêm từng ấy chặng mà không cần làn.

**Bước 5. Điểm đầu và làm trơn.** Cắt đường đi vòng thành các đoạn điểm ảnh cùng một cell. Chọn điểm đầu và chiều như mục 4.12: tổng quãng
bay ngắn nhất, kể cả đoạn bay thẳng từ BS ra và về BS. Thứ tự đi qua giữ lần đầu qua mỗi cell. Đường bay được lấy mẫu lại theo cạnh điểm ảnh rồi
làm trơn bằng trung bình trượt trên một bán kính quay; mỗi lần quay đầu cộng thêm nửa vòng tròn bán kính quay như bước 5. Mỗi bản đồ chạy
0,1–3,9 giây.

Những cách đã thử rồi bỏ, số ở log `compare-first.md` và `compare-sigma.md`:
- Ngưỡng dải rộng là tầm phủ cộng nửa cell. Thùy đất tròn chỉ rộng hơn tầm phủ vài chục mét thì không có vòng mà phải dùng làn thẳng; ở Kẻ
  Gỗ 200 là 8 làn. Đặt ngưỡng đúng bằng tầm phủ thì thùy đó có một vòng bay trơn bên trong.
- Giữ luật cắt nhánh của bước 3: nhánh vào thùy bị cắt, sinh 6–8 làn thẳng.
- Thay làn thẳng bằng vòng kẹp tóc rộng bằng bán kính quay: dài hơn và nhiều chỗ cua gắt hơn (Kẻ Gỗ 200 bay 34,4 so với 30,9 km, Algonquin
  400 bay 35,0 so với 29,1 km), vì đầu vòng sau khi làm trơn gắt hơn bán kính quay và có thêm chỗ nối vào vòng.
- Dung sai 1 cho mọi cell: ở Kẻ Gỗ 200 có 7 trên 13 cụm có cell lệch quá mức. Thu dung sai lại chỉ cho cell ngoài ranh giới đã làm mịn.
- Mức làm mịn 1,5 và 2 khoảng cách cell: không tốt hơn mức 1 (mức 1,5 cộng 12 bản đồ bay 409 km, 206 chỗ cua gắt, 9 vi phạm).

![Hình 34. Làm mịn ranh giới và đường bay trên Bàu Sấu 816](figures/axis513-smooth-bausau816.png)

Hình 34. Bàu Sấu 816 node/km². Trái: cell có mạng xám nhạt, hồ xanh nhạt, nét đen là ranh giới đất liền đã làm mịn. Giữa: vùng đặt lượt bay ở
dải rộng tô cam nhạt (vòng ngoài và vòng trong), chấm đen là đường xương giữ lại, nét xanh mảnh là đường đi vòng trên lưới điểm ảnh, nét xám
là ranh giới đã làm mịn. Phải: đường bay đã làm trơn, xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; chấm xanh lá là đầu, chấm
đỏ là cuối; nét chấm là đoạn bay thẳng từ BS (ô vuông đen) ra và về BS.

![Hình 35. Đường men biên và đường trên ranh giới đã làm mịn, Bàu Sấu 816](figures/axis513-route-bausau816.png)

Hình 35. Bàu Sấu 816, cách tô như hình 34 bên phải. Trái là đường men biên của mục 4.12 (89 chỗ cua gắt), phải là đường trên ranh giới đã làm
mịn (24 chỗ).

#### Kết quả trên 12 bản đồ

Bản làm mịn trong bảng dùng mặc định: làm mịn một khoảng cách cell, phủ chặt (dung sai 0). Cột dung sai 1 cho phép cell ngoài ranh giới đã
làm mịn thêm một chặng. Quãng bay tính cả đoạn bay thẳng từ BS ra và về BS. Thời điểm phủ 90 % cell tính như mục 4.12.

| Bản đồ | Quãng bay, km: cũ / men biên / làm mịn / dung sai 1 | Chỗ cua gắt: cũ / men biên / làm mịn / dung sai 1 | Phủ 90 % cell, phút: men biên / làm mịn | Cell vượt khoảng lệch (dung sai 1) |
|---|---|---|---|---|
| Kẻ Gỗ 100 | 21,8 / 20,2 / 24,5 / 22,2 | 19 / 19 / 18 / 19 | 4,8 / 5,8 | 1 |
| Kẻ Gỗ 200 | 45,0 / 32,9 / 39,0 / 36,1 | 100 / 91 / 30 / 28 | 8,9 / 10,4 | 3 |
| Kẻ Gỗ 400 | 65,7 / 38,8 / 32,0 / 29,9 | 117 / 78 / 16 / 12 | 11,2 / 9,7 | 1 |
| Kẻ Gỗ 816 | 60,9 / 42,6 / 39,4 / 34,1 | 120 / 85 / 15 / 12 | 11,1 / 11,2 | 3 |
| Algonquin 100 | 41,6 / 35,5 / 24,1 / 21,8 | 70 / 55 / 20 / 15 | 8,3 / 6,0 | 1 |
| Algonquin 200 | 46,7 / 34,9 / 30,6 / 30,6 | 68 / 79 / 14 / 14 | 9,1 / 8,1 | 0 |
| Algonquin 400 | 58,9 / 43,5 / 43,0 / 35,1 | 95 / 78 / 26 / 16 | 11,9 / 12,4 | 5 |
| Algonquin 816 | 69,2 / 45,3 / 43,8 / 36,7 | 127 / 91 / 21 / 13 | 12,2 / 12,5 | 4 |
| Bàu Sấu 100 | 31,2 / 17,5 / 18,5 / 16,3 | 35 / 26 / 5 / 8 | 4,7 / 4,8 | 1 |
| Bàu Sấu 200 | 45,8 / 30,6 / 25,6 / 20,2 | 78 / 69 / 12 / 7 | 8,2 / 7,0 | 2 |
| Bàu Sấu 400 | 59,0 / 33,5 / 35,7 / 33,6 | 77 / 79 / 14 / 7 | 10,1 / 10,8 | 3 |
| Bàu Sấu 816 | 64,0 / 36,3 / 36,1 / 33,3 | 91 / 89 / 24 / 19 | 10,8 / 10,9 | 5 |

Cộng 12 bản đồ:

| | Bản cũ | Men biên | Làm mịn | Dung sai 1 |
|---|---|---|---|---|
| Quãng bay, km | 610 | 412 | 392 | 350 |
| Chỗ cua gắt | 997 | 839 | 215 | 170 |
| Lần quay đầu | 51 | 18 | 34 | 19 |
| Cell vượt khoảng lệch tối đa | 0 | 0 | 0 | 29 |
| Vi phạm hình dạng còn lại | 9 | 8 | 5 | 30 |
| Phủ 90 % cell, lâu nhất, phút | 18,7 | 12,2 | 12,5 | 10,5 |

Bản làm mịn phủ chặt có số chỗ cua gắt ít hơn đường men biên 74 %, ít hơn ở cả 12 bản đồ (ở Kẻ Gỗ 100 chỉ ít hơn một chỗ). Quãng bay ngắn hơn 5 % cộng cả
12 bản đồ, ngắn hơn ở 8 bản đồ, dài hơn ở Kẻ Gỗ 100, 200, Bàu Sấu 100 và 400. Thời điểm phủ 90 % cell gần như ngang đường men biên. Đổi lại,
số lần quay đầu tăng từ 18 lên 34, vì 0–6 làn mỗi bản đồ vẫn phải bay vào rồi ra, phần lớn ở thùy hẹp và ở chỗ ranh giới làm mịn bỏ đi. Với
dung sai 1 thì phần lớn các làn đó biến mất: quãng bay ngắn hơn 15 %, số lần quay đầu ngang đường men biên, nhưng 29 cell (0,5 %) cần mạng mặt
đất chuyển tiếp thêm một chặng và vi phạm hình dạng tăng lên 30, phần lớn là cụm có cell lệch quá mức.

| Bản đồ | Cụm: men biên / làm mịn | Độ lệch cỡ cụm (CV) | Vi phạm còn lại | Tỉ lệ bao lồi nhỏ nhất | Làn | Dải rộng (vòng) |
|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 12 / 12 | 0,14 / 0,14 | 3 / 2 | 0,67 / 0,60 | 2 | 0 (0) |
| Kẻ Gỗ 200 | 13 / 14 | 0,11 / 0,23 | 0 / 1 | 0,66 / 0,65 | 5 | 2 (2) |
| Kẻ Gỗ 400 | 12 / 13 | 0,17 / 0,15 | 0 / 0 | 0,71 / 0,72 | 1 | 6 (6) |
| Kẻ Gỗ 816 | 13 / 12 | 0,20 / 0,14 | 0 / 0 | 0,66 / 0,68 | 3 | 4 (4) |
| Algonquin 100 | 11 / 12 | 0,12 / 0,20 | 4 / 2 | 0,67 / 0,67 | 0 | 1 (1) |
| Algonquin 200 | 13 / 13 | 0,16 / 0,19 | 0 / 0 | 0,66 / 0,71 | 1 | 1 (1) |
| Algonquin 400 | 13 / 11 | 0,25 / 0,11 | 0 / 0 | 0,66 / 0,66 | 6 | 2 (2) |
| Algonquin 816 | 13 / 13 | 0,15 / 0,14 | 1 / 0 | 0,63 / 0,65 | 4 | 4 (4) |
| Bàu Sấu 100 | 11 / 11 | 0,16 / 0,08 | 0 / 0 | 0,67 / 0,71 | 1 | 1 (1) |
| Bàu Sấu 200 | 12 / 11 | 0,13 / 0,06 | 0 / 0 | 0,65 / 0,65 | 3 | 1 (1) |
| Bàu Sấu 400 | 13 / 12 | 0,16 / 0,07 | 0 / 0 | 0,73 / 0,67 | 2 | 1 (2) |
| Bàu Sấu 816 | 13 / 13 | 0,15 / 0,14 | 0 / 0 | 0,69 / 0,65 | 2 | 1 (2) |

Cụm của bản làm mịn không kém đường men biên: vi phạm còn lại 5 so với 8, độ lệch cỡ cụm thấp hơn ở 8 bản đồ, cao hơn ở 3. Có 4 bản đồ có
một cụm bị tour đi vào hai lần, so với 1 bản đồ của đường men biên. Sau quy hoạch động bước 7 không cụm nào bị đi vào hai lần; chỗ đó sinh ra
ở bước 8 và 10, khi một cell nằm trên đường bay bị chuyển sang cụm khác (vấn đề 3 của mục 4.12).

![Hình 36. Đường men biên và đường trên ranh giới đã làm mịn, Kẻ Gỗ 200](figures/axis513-route-kego200.png)

Hình 36. Kẻ Gỗ 200, cách tô như hình 34 bên phải; trái là đường men biên, phải là đường trên ranh giới đã làm mịn. Thùy đất phía bắc có một
vòng bay trơn; các đoạn thẳng bay vào rồi ra ở phía tây, nam và đông bắc là làn tới cell mà đường xương và vòng không với tới.

![Hình 37. Đường trên ranh giới đã làm mịn, 12 bản đồ, phủ chặt](figures/axis513-routes-12maps.png)

Hình 37. Đường bay trên ranh giới đã làm mịn, phủ chặt, 12 bản đồ. Hàng từ trên xuống là Kẻ Gỗ, Algonquin, Bàu Sấu; cột từ trái sang là 100,
200, 400, 816 node/km²; cách tô như hình 34 bên phải.

![Hình 38. Như hình 37 với dung sai 1](figures/axis513-routes-12maps-tolerance1.png)

Hình 38. Như hình 37, dung sai 1: cell nằm ngoài ranh giới đã làm mịn được thêm một chặng chuyển tiếp, nên phần lớn làn biến mất.

#### Vấn đề còn mở

1. Khi phủ chặt, thùy hẹp và chỗ ranh giới làm mịn bỏ đi vẫn cần làn bay vào rồi ra, 34 lần quay đầu cộng 12 bản đồ. Dung sai 1 bỏ phần lớn
   làn nhưng nới ràng buộc phủ cho 29 cell.
2. Bước 8 và 10 chuyển cell nằm trên đường bay sang cụm khác. Đề xuất giữ các cell đó ở cụm của mình; việc này đổi cả đầu ra bản cũ.
3. Mức làm mịn chọn một khoảng cách cell theo phép quét 1, 1,5 và 2; chưa thử làm mịn theo bán kính quay thay vì theo cell.
4. Biến thể này không dùng trục giữa của bước 3 (đường xương lấy trên ảnh); bước 3 chỉ còn cần cho hai bản trước.
5. Chưa có bản C++: lưới điểm ảnh, lọc Gauss, khoảng cách tới biên và làm mảnh ảnh phải viết lại trong `wsn-p0`.

### 4.14 Một trục chính, các lượt quay về theo dải khoảng cách ưu tiên (mục 514–517)

Bạn chỉ lại ý của mục 512 bằng hai hình vẽ trên Kẻ Gỗ 200 (mục 514): trên bản đồ đã làm mịn dựng một trục chính duy nhất, không nhánh; chỗ
còn rộng thì ép trục chính sang một bên và dựng các trục phụ song song. Trong lúc tôi làm, bạn thêm ba ý. Trục không được ép quá sát biên mà
giữ một ngưỡng khoảng cách, lớn nhất ở đầu đường bay và giảm dần khi UAV quay lại (mục 515). Ở cuối đường bay ngưỡng không nhỏ hơn tầm phủ
của UAV, kể cả ở đầu mút các trục (mục 516). Khoảng cách giữa các trục cũng tính theo ngưỡng này, và ngưỡng là ưu tiên, không phải ràng buộc
cứng (mục 517). Mục này cài các ý đó thành biến thể thứ ba của bước 4–5; bước 1–3 và 6–10 giữ nguyên. Mã: `step4a`, `step5a` trong
[`analysis/p0_smooth.py`](analysis/p0_smooth.py), gọi qua `p0_axis.py --route parallel`; mặc định vẫn là bản cũ, đầu ra của nó giống từng
byte bản đã commit (36 tệp, 12 bản đồ). Hình: [`analysis/fig_axis_1212.py`](analysis/fig_axis_1212.py) `--what=parallel`. Log:
[logs/2026-12-12_0826-axis-main-parallel](../../logs/2026-12-12_0826-axis-main-parallel/README.md). Đầu vào như mục 4.10.

#### Khái niệm mới

- Trục chính: đường dài nhất trên đường xương của vùng đã làm mịn (quét xa nhất hai lần trên điểm ảnh), làm trơn theo bán kính quay. Trục
  chính chỉ cho hướng chung của đường bay, không có nhánh.
- Hai bên biên: mỗi điểm trên ranh giới đã làm mịn thuộc bên trái hay bên phải trục chính, xét theo điểm gần nhất trên trục.
- Bên ép: bên có biên gần trục chính hơn (khoảng cách trung bình từ trục tới biên bên đó nhỏ hơn). Trên Kẻ Gỗ 200 đó là phía hồ, như hình
  bạn vẽ.
- Lượt chính: lượt bay đầu tiên, dọc trục chính từ đầu này tới đầu kia, ép về bên ép ở chỗ rộng. Lượt quay về: các lượt bay sau lượt chính,
  chạy song song với biên bên kia.
- Tầm với ngang của một lượt: khoảng cách xa nhất tới cell mà lượt vẫn phủ được (tầm phủ A2G cộng số chặng chuyển tiếp), lấy bằng khoảng
  lệch tối đa cộng nửa cell, nhân khoảng cách hai cell kề: 820–1730 m tuỳ bản đồ.
- Khoảng cách ưu tiên: khoảng cách mong muốn từ một lượt tới biên, đồng thời bằng nửa khoảng cách tới lượt bên cạnh; mỗi lượt quét một dải
  rộng gấp đôi khoảng này. Lượt chính có khoảng cách lớn nhất; trên đường về khoảng cách giảm dần, cuối cùng bằng tầm phủ A2G của UAV (200 m,
  tham số `--cov`).
- Uốn để phủ: cell còn vượt số chặng cho phép kéo lượt bay gần nhất về phía nó bằng một chỗ uốn trơn.

#### Cách tôi hiểu mục 515–517

"Tầm phủ của UAV" ở mục 516 tôi hiểu là tầm phủ A2G, vùng nhận truy vấn trực tiếp từ UAV, không phải tầm với ngang (có cả chặng chuyển
tiếp); nếu là tầm với ngang thì ngưỡng không giảm được, vì lượt chính đã phải nằm trong tầm với ngang để phủ biên bên ép. "Các trục cách
nhau tính theo khoảng cách này" tôi hiểu là mỗi lượt quét một dải, cách biên một khoảng cách ưu tiên và cách lượt bên cạnh tổng khoảng cách
ưu tiên của hai lượt. "Đầu đường bay" là lượt chính, "khi UAV quay lại" là các lượt quay về; khoảng cách giảm theo vị trí dọc trục chính
(từ đầu xa, nơi đường về bắt đầu, tới đầu gần, nơi đường về kết thúc), không theo thời gian bay thật. "Ưu tiên, không cứng" thể hiện ở ba
chỗ: chỗ hẹp hơn hai lần khoảng cách thì lượt chạy giữa; chỗ chưa lượt nào phủ tới thì thêm lượt; cell còn vượt số chặng thì uốn lượt về phía
nó. Riêng tầm phủ A2G vẫn là sàn của bước uốn.

Lý do khoảng cách giảm dần, theo cách tôi hiểu: cell được bay qua sớm còn thời gian chờ dữ liệu chuyển tiếp qua nhiều chặng, cell bay qua
muộn thì cần ít chặng. Số đo dưới đây khớp với cách hiểu này: 1/4 số cell được bay qua cuối cùng cần trung bình 1,02 chặng, 1/4 đầu cần 1,30;
bản giữ khoảng cách không đổi cần 1,55 và 1,61.

#### Thuật toán (thay bước 4–5)

1. Ảnh vùng có mạng, ranh giới đã làm mịn và khoảng cách tới biên như mục 4.13.
2. Trục chính như trên. Mỗi điểm ảnh nhận vị trí dọc trục (từ 0 ở đầu A tới 1 ở đầu B) theo điểm gần nhất trên trục.
3. Chia ranh giới đã làm mịn thành hai bên; tính khoảng cách từ mỗi điểm ảnh tới biên từng bên. Bề rộng tại một điểm là tổng hai khoảng cách.
4. Khoảng cách ưu tiên của lượt chính bằng tầm với ngang trừ một cell (610–1230 m). Đo trên Kẻ Gỗ 200, Bàu Sấu 816 và Algonquin 816 (log
   `cover.md`): cell cách lượt bay gần nhất không quá khoảng lệch tối đa trừ nửa cell (tính bằng khoảng cách cell) đều nằm trong số chặng cho
   phép, xa hơn thì bắt đầu có cell vượt. Khi thử đặt lượt chính đúng ở tầm với ngang, nhiều cell sát biên bên ép vượt số chặng, nên lùi một
   cell.
5. Lượt chính: đường đồng mức nơi khoảng cách tới biên bên ép bằng nửa bề rộng (chỗ hẹp) hay bằng khoảng cách ưu tiên (chỗ rộng); làm trơn
   theo bán kính quay; hai đầu lùi lại tới khi biên phía trước cách ít nhất khoảng cách ưu tiên.
6. Khoảng cách ưu tiên trên đường về giảm tuyến tính theo vị trí dọc trục: bằng của lượt chính ở đầu nơi lượt chính kết thúc, bằng tầm phủ
   A2G ở đầu nơi lượt chính bắt đầu.
7. Lượt quay về theo dải: dải thứ k chạy cách biên bên kia 2k+1 lần khoảng cách ưu tiên. Chỉ giữ phần nằm ngoài dải của lượt chính (nửa dải
   trở lên chưa ai quét) và cách mọi biên ít nhất khoảng cách ưu tiên; đoạn ngắn hơn một cell bỏ, lỗ ngắn hơn một cell nối liền; làm trơn.
8. Phủ trước: chỗ chưa lượt nào với tới (xa hơn tầm với ngang) thì thêm lượt cách biên gần nhất đúng khoảng cách ưu tiên ở gần chỗ đó; không
   có thì lấy đường giữa của dải còn sót.
9. Thứ tự: thử hai chiều của lượt chính; với mỗi chiều, thứ tự và chiều bay của các lượt quay về chọn để tổng đường nối giữa các lượt và
   đoạn về BS ngắn nhất (thử mọi hoán vị khi có không quá 7 lượt); giữ chiều có tổng quãng bay ngắn hơn.
10. Uốn để phủ: tính số chặng từ đường bay tới mọi cell trên đồ thị cặp CGW. Cell vượt khoảng lệch tối đa kéo lượt gần nhất về phía nó, tới
    khi tâm cell cách lượt khoảng lệch tối đa trừ nửa cell, hay gần hơn hiện tại nửa cell. Chỗ uốn có dạng cosin, rộng ít nhất ba khoảng cách
    cell, bán kính cong không dưới bốn lần bán kính quay; lượt không được vào gần biên hơn tầm phủ A2G. Lặp tối đa năm vòng.
11. Bước 5 nối các lượt theo thứ tự thành đường bay, làm trơn và ghi thứ tự cell được bay qua như mục 4.13.

#### Kết quả trên 12 bản đồ

Bảng 1 cộng 12 bản đồ (T90 và số chặng lấy lớn nhất hay trung bình). "Như trên, không uốn" bỏ bước 10 (`--bend 0`); "khoảng cách không
giảm" giữ khoảng cách ưu tiên của lượt chính cho mọi lượt (`--edge-min 10`). Chặng: số chặng chuyển tiếp trung bình của 1/4 số cell được
bay qua đầu tiên và 1/4 cuối cùng.

| Phương án | Quãng bay, km | Chuyển, km | Quay đầu | Cua gắt | Cell vượt số chặng | Vi phạm còn lại | T90 lớn nhất, phút | Chặng: 1/4 đầu / 1/4 cuối |
|---|---|---|---|---|---|---|---|---|
| bản cũ | 610 | 152 | 51 | 997 | 0 | 9 | 18,7 | 1,14 / 1,05 |
| men biên (512) | 411 | 77 | 18 | 839 | 0 | 8 | 12,2 | 1,28 / 1,11 |
| biên làm mịn (513) | 392 | 54 | 34 | 215 | 0 | 5 | 12,5 | 1,18 / 1,01 |
| trục chính và dải (514-517) | 382 | 61 | 7 | 122 | 5 | 13 | 11,6 | 1,30 / 1,02 |
| như trên, không uốn | 372 | 61 | 8 | 122 | 57 | 41 | 11,5 | 1,41 / 1,05 |
| khoảng cách không giảm | 314 | 27 | 4 | 80 | 188 | 58 | 9,2 | 1,61 / 1,55 |

Bảng 2 so với bản làm mịn của mục 4.13, từng bản đồ.

| Bản đồ | Quãng bay, km (513 / mới) | Cua gắt | T90, phút | Lượt quay về | Chỗ uốn | Cell vượt số chặng (không uốn) | Chặng 1/4 cuối | Vi phạm còn lại |
|---|---|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 24,5 / 21,1 | 18 / 3 | 5,8 / 5,6 | 1 | 4 | 0 (1) | 1,09 / 0,81 | 2 / 2 |
| Kẻ Gỗ 200 | 39,0 / 26,6 | 30 / 6 | 10,4 / 7,0 | 3 | 0 | 0 (0) | 1,02 / 0,97 | 1 / 0 |
| Kẻ Gỗ 400 | 32,0 / 37,0 | 16 / 6 | 9,7 / 8,7 | 3 | 6 | 0 (7) | 0,96 / 0,90 | 0 / 0 |
| Kẻ Gỗ 816 | 39,4 / 40,4 | 15 / 9 | 11,2 / 10,9 | 7 | 10 | 0 (10) | 1,26 / 1,14 | 0 / 0 |
| Algonquin 100 | 24,1 / 28,1 | 20 / 34 | 6,0 / 6,9 | 3 | 2 | 0 (2) | 0,94 / 0,81 | 2 / 2 |
| Algonquin 200 | 30,6 / 31,9 | 14 / 13 | 8,1 / 7,8 | 3 | 4 | 1 (2) | 1,00 / 1,03 | 0 / 1 |
| Algonquin 400 | 43,0 / 42,0 | 26 / 10 | 12,4 / 11,6 | 6 | 3 | 4 (7) | 0,98 / 1,06 | 0 / 2 |
| Algonquin 816 | 43,8 / 40,2 | 21 / 9 | 12,5 / 11,5 | 5 | 7 | 0 (10) | 1,16 / 1,26 | 0 / 0 |
| Bàu Sấu 100 | 18,5 / 16,7 | 5 / 8 | 4,8 / 3,7 | 1 | 2 | 0 (3) | 0,69 / 1,38 | 0 / 6 |
| Bàu Sấu 200 | 25,6 / 24,2 | 12 / 7 | 7,0 / 6,1 | 2 | 2 | 0 (2) | 1,07 / 0,80 | 0 / 0 |
| Bàu Sấu 400 | 35,7 / 35,6 | 14 / 7 | 10,8 / 9,4 | 4 | 7 | 0 (8) | 0,89 / 0,93 | 0 / 0 |
| Bàu Sấu 816 | 36,1 / 38,0 | 24 / 10 | 10,9 / 10,2 | 7 | 4 | 0 (5) | 1,07 / 1,20 | 0 / 0 |

Quãng bay cộng 12 bản đồ là 382 km, ngắn hơn bản 513 (392 km) và đường men biên (411 km); ngắn hơn bản 513 ở 7 bản đồ, dài hơn ở 5 (Kẻ Gỗ 400
dài hơn 5 km, Algonquin 100 dài hơn 4 km). Số chỗ cua gắt giảm từ 215 xuống 122, số lần quay đầu từ 34 xuống 7, T90 lớn nhất từ 12,5 xuống
11,6 phút. Riêng Algonquin 100 có nhiều chỗ cua gắt hơn bản 513 (34 so với 20), tôi chưa tìm nguyên nhân. Bước uốn thêm 51 chỗ uốn cộng 12
bản đồ, hạ số cell vượt số chặng từ 57 xuống 5; 5 cell còn lại (Algonquin 400 và 200) cần lượt vào gần biên hơn tầm phủ A2G. Vi phạm cụm còn
lại là 13 so với 5 của bản 513, 6 trong số đó ở Bàu Sấu 100 (cụm ngắn, cụm rỗng, cụm có cell xa). Bản giữ khoảng cách không đổi ngắn nhất
(314 km) nhưng để 188 cell vượt số chặng.

![Hình 39. Một trục chính và các lượt quay về, Kẻ Gỗ 200](figures/axis517-parallel-kego200.png)

Hình 39. Kẻ Gỗ 200, để so với hình bạn vẽ ([`user514-parallel-axes-sketch.png`](figures/user514-parallel-axes-sketch.png)). Trái: ranh
giới đã làm mịn (đen), trục chính (đỏ). Giữa: dải gần biên hơn khoảng cách ưu tiên (cam nhạt), lượt chính (đỏ) ép về phía hồ, các lượt quay
về (xanh dương) dọc mép ngoài. Dải cam bên phía hồ rộng đều; bên mép ngoài rộng ở thùy bắc, nơi đường về bắt đầu, hẹp dần về phía nam và tây.
Phải: đường bay đã làm trơn, xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; chấm xanh lá là đầu, chấm đỏ là cuối; nét chấm là
đoạn bay thẳng từ BS (ô vuông đen) ra và về BS.

![Hình 40. Như hình 39, Bàu Sấu 816](figures/axis517-parallel-bausau816.png)

Hình 40. Như hình 39, Bàu Sấu 816. Miền rộng nên đường về có ba dải song song với mép tây bắc, dày dần về phía tây nam nơi đường về kết thúc;
hai đoạn ngắn ở thùy phía nam và một đoạn ở góc đông nam là lượt thêm để phủ.

![Hình 41. Như hình 39, Algonquin 816](figures/axis517-parallel-algonquin816.png)

Hình 41. Như hình 39, Algonquin 816. Miền nhiều thùy nên lượt chính uốn theo mép bắc, các lượt quay về rời rạc và quãng chuyển cắt ngang
miền.

![Hình 42. Như hình 39, Kẻ Gỗ 816](figures/axis517-parallel-kego816.png)

Hình 42. Như hình 39, Kẻ Gỗ 816. Lượt chính ép về mép ngoài; các lượt quay về chạy quanh hồ, có chỗ uốn xuống thùy phía nam để phủ.

![Hình 43. Một trục chính và các lượt quay về, 12 bản đồ](figures/axis517-routes-12maps.png)

Hình 43. Đường bay của bản này trên 12 bản đồ. Hàng từ trên xuống là Kẻ Gỗ, Algonquin, Bàu Sấu; cột từ trái sang là 100, 200, 400, 816
node/km²; cách tô như hình 39 bên phải.

#### Vấn đề còn mở

1. Đường nối giữa các lượt là đoạn thẳng. Ở bản đồ nhiều thùy (Algonquin, Kẻ Gỗ 400 và 816) đường nối cắt ngang miền, có khi qua hồ; quãng
   chuyển cộng 12 bản đồ là 61 km so với 54 km của bản 513.
2. Khoảng cách ưu tiên giảm theo vị trí dọc trục chính, không theo thời gian bay; lượt quay về thứ hai, thứ ba bay sau lượt thứ nhất nhưng ở
   cùng vị trí có cùng khoảng cách.
3. Bên ép chọn theo biên gần trục hơn; chưa so với cách chọn khác (luôn về phía hồ, hay bên cho quãng bay ngắn hơn).
4. Vi phạm cụm còn lại tăng từ 5 lên 13; bước 7–10 chưa chỉnh theo đường bay mới. Bước 8 và 10 vẫn có thể chuyển cell trên đường bay sang
   cụm khác (vấn đề 2 của mục 4.13); ở bản này 1 bản đồ có cụm bị đi vào hai lần.
5. Chưa có bản C++ trong `wsn-p0`.

#### Cần bạn quyết

1. Hai cách hiểu ở trên (tầm phủ của UAV là tầm phủ A2G 200 m; hai lượt kề nhau cách nhau gấp đôi khoảng cách ưu tiên) có đúng ý bạn không.
2. Giữ bước uốn để phủ (5 cell còn vượt số chặng, 13 vi phạm cụm), bỏ nó (57 cell, 41 vi phạm), hay cho phép uốn vào gần biên hơn tầm phủ A2G
   ở chỗ cần.
3. Có dùng `--route parallel` làm mặc định và chuyển sang C++ không.

### 4.15 Lượt bay ngắn không thành cụm: mức làm mịn và ngưỡng độ dài (mục 518)

Bạn thấy đường bay của mục 4.14 còn nhiều đoạn lượt bay nhỏ, không đủ dài để thành một cụm, và đề xuất loại chúng bằng cách chỉnh mức làm mịn
ranh giới đất liền. Mục này quét mức làm mịn (`--smooth`, độ rộng bộ lọc Gauss tính bằng khoảng cách cell, mặc định 1), rồi thử thêm một cách
bỏ thẳng lượt ngắn (`--min-pass`, mới). Log: [logs/2026-12-12_0837-axis-smooth-level](../../logs/2026-12-12_0837-axis-smooth-level/README.md).

Khái niệm mới. Lượt ngắn: lượt quay về ngắn hơn quãng bay của một cụm, tức quãng bay có ích chia cho số cụm (0,9–2,1 km tuỳ bản đồ). Một lượt
như vậy không chứa đủ cell cho một cụm riêng; cell của nó bị ghép vào cụm ở lượt khác, qua một quãng chuyển. `--min-pass 1` bỏ các lượt quay
về ngắn hơn quãng bay của một cụm, ước lượng ngay ở bước 4 từ số cell và cỡ cụm (2,08 km²); cell của lượt bị bỏ do bước uốn phủ.

Bảng 3 quét mức làm mịn, cộng 12 bản đồ.

| Mức làm mịn | Bản đồ chạy được | Quãng bay, km | Chuyển, km | Cua gắt | Quay đầu | Cell vượt số chặng | Vi phạm cụm | Lượt ngắn / lượt quay về | Chỗ uốn | T90 lớn nhất, phút | Chặng 1/4 cuối |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (mặc định) | 12 | 382 | 61 | 122 | 7 | 5 | 13 | 18 / 45 | 51 | 11,6 | 1,02 |
| 1,5 | 12 | 361 | 44 | 87 | 5 | 5 | 14 | 16 / 36 | 82 | 11,2 | 1,03 |
| 2 | 12 | 358 | 35 | 90 | 2 | 16 | 21 | 11 / 35 | 125 | 10,9 | 1,08 |
| 2,5 | 12 | 356 | 30 | 80 | 1 | 27 | 29 | 7 / 31 | 160 | 9,7 | 1,08 |
| 3 | 11 | 332 | 30 | 67 | 1 | 63 | 32 | 11 / 34 | 190 | 9,9 | 1,33 |

Làm mịn mạnh hơn thì lượt ngắn giảm (18 ở mức 1, 7 ở mức 2,5), quãng bay và quãng chuyển giảm, nhưng cell vượt số chặng tăng (5 lên 27) và vi
phạm cụm tăng (13 lên 29): ranh giới làm mịn bỏ đi những thùy và răng cưa lớn hơn, cell ở đó xa lượt bay hơn, bước uốn phải kéo lượt bay nhiều
hơn mà vẫn không với tới hết. Ở mức 3, Algonquin 100 không chia được cụm. Chỉ chỉnh mức làm mịn thì không bỏ hết lượt ngắn: ở mọi mức vẫn có
bản đồ còn 1–2 lượt ngắn.

Bảng 4 ghép mức làm mịn với việc bỏ lượt ngắn, cộng các bản đồ chạy được.

| Phương án | Bản đồ chạy được | Quãng bay, km | Chuyển, km | Cua gắt | Quay đầu | Cell vượt số chặng | Vi phạm cụm | Lượt ngắn / lượt quay về | Chỗ uốn | T90 lớn nhất, phút | Chặng 1/4 cuối |
|---|---|---|---|---|---|---|---|---|---|---|---|
| làm mịn 1 | 12 | 382 | 61 | 122 | 7 | 5 | 13 | 18 / 45 | 51 | 11,6 | 1,02 |
| làm mịn 1,5 | 12 | 361 | 44 | 87 | 5 | 5 | 14 | 16 / 36 | 82 | 11,2 | 1,03 |
| làm mịn 1, bỏ lượt ngắn | 11 | 331 | 23 | 98 | 7 | 4 | 17 | 1 / 18 | 292 | 10,6 | 1,08 |
| làm mịn 1,5, bỏ lượt ngắn | 12 | 347 | 25 | 83 | 3 | 5 | 17 | 0 / 21 | 145 | 10,4 | 1,08 |
| làm mịn 2, bỏ lượt ngắn | 12 | 353 | 24 | 90 | 1 | 17 | 26 | 0 / 24 | 190 | 12,4 | 1,12 |

Làm mịn 1,5 và bỏ lượt ngắn: không còn lượt ngắn nào, quãng bay 347 km (bớt 35 km so với mặc định), quãng chuyển 25 km (bớt 36 km), quay đầu
3, cell vượt số chặng vẫn 5. Đổi lại chỗ uốn tăng từ 51 lên 145 và vi phạm cụm từ 13 lên 17 (9 cụm ngắn, 2 cụm rỗng, 6 cụm có cell xa). Làm
mịn 1 mà bỏ lượt ngắn thì Kẻ Gỗ 400 không chia được cụm và Kẻ Gỗ 816 cần 167 chỗ uốn; làm mịn 2 thì cell vượt số chặng lên 17.

Bảng 5 từng bản đồ, mặc định (làm mịn 1, giữ mọi lượt) / làm mịn 1,5 và bỏ lượt ngắn.

| Bản đồ | Quãng bay, km | Lượt ngắn / lượt quay về | Cell vượt số chặng | Vi phạm cụm | Chỗ uốn |
|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 21,1 / 19,8 | 0/1 → 0/1 | 0 / 0 | 2 / 5 | 4 / 6 |
| Kẻ Gỗ 200 | 26,6 / 31,2 | 1/3 → 0/2 | 0 / 1 | 0 / 1 | 0 / 28 |
| Kẻ Gỗ 400 | 37,0 / 34,1 | 1/3 → 0/1 | 0 / 0 | 0 / 0 | 6 / 8 |
| Kẻ Gỗ 816 | 40,4 / 33,8 | 3/7 → 0/2 | 0 / 0 | 0 / 0 | 10 / 24 |
| Algonquin 100 | 28,1 / 22,6 | 0/3 → 0/1 | 0 / 0 | 2 / 1 | 2 / 8 |
| Algonquin 200 | 31,9 / 22,6 | 2/3 → 0/1 | 1 / 1 | 1 / 2 | 4 / 10 |
| Algonquin 400 | 42,0 / 37,8 | 4/6 → 0/2 | 4 / 3 | 2 / 3 | 3 / 11 |
| Algonquin 816 | 40,2 / 37,8 | 2/5 → 0/1 | 0 / 0 | 0 / 2 | 7 / 17 |
| Bàu Sấu 100 | 16,7 / 17,7 | 0/1 → 0/2 | 0 / 0 | 6 / 3 | 2 / 1 |
| Bàu Sấu 200 | 24,2 / 23,9 | 0/2 → 0/2 | 0 / 0 | 0 / 0 | 2 / 6 |
| Bàu Sấu 400 | 35,6 / 32,8 | 1/4 → 0/3 | 0 / 0 | 0 / 0 | 7 / 10 |
| Bàu Sấu 816 | 38,0 / 32,4 | 4/7 → 0/3 | 0 / 0 | 0 / 0 | 4 / 16 |

![Hình 44. Làm mịn 1,5 và bỏ lượt ngắn, Kẻ Gỗ 816](figures/axis517-parallel-kego816-smooth1.5-min-pass1.png)

Hình 44. Như hình 39, Kẻ Gỗ 816, làm mịn 1,5 và bỏ lượt ngắn. Lượt chính (đỏ) ép về phía hồ và theo hồ vào thùy bắc; hai lượt quay về (xanh
dương) dọc mép ngoài, một ở đỉnh thùy bắc, một dọc phía đông và nam. So với hình 42, bảy lượt quay về còn hai.

![Hình 45. Như hình 44, Kẻ Gỗ 200](figures/axis517-parallel-kego200-smooth1.5-min-pass1.png)

Hình 45. Như hình 44, Kẻ Gỗ 200. Ở mức làm mịn này lượt chính cuộn lại trong thùy bắc, quãng bay dài hơn mặc định (31,2 so với 26,6 km); hình
39 gần hình bạn vẽ hơn.

![Hình 46. Như hình 44, Bàu Sấu 816](figures/axis517-parallel-bausau816-smooth1.5-min-pass1.png)

Hình 46. Như hình 44, Bàu Sấu 816: ba lượt quay về dài, song song với mép tây bắc, không còn đoạn ngắn ở thùy nam và góc đông nam như hình 40.

![Hình 47. Như hình 44, Algonquin 816](figures/axis517-parallel-algonquin816-smooth1.5-min-pass1.png)

Hình 47. Như hình 44, Algonquin 816: một lượt quay về dọc phía nam; lượt chính bám mép bắc nên đi vào thùy lớn phía bắc rồi ra.

![Hình 48. Làm mịn 1,5 và bỏ lượt ngắn, 12 bản đồ](figures/axis517-routes-12maps-smooth1.5-min-pass1.png)

Hình 48. Như hình 43, làm mịn 1,5 và bỏ lượt ngắn.

#### Vấn đề còn mở

1. Lượt chính bám biên bên ép, nên khi biên đó có thùy lớn hơn mức làm mịn thì lượt chính đi vào thùy rồi ra, trông như nhánh (Algonquin 816);
   ở Kẻ Gỗ 200 lượt chính cuộn lại trong thùy bắc.
2. Chỗ uốn tăng lên 145. Uốn là chỗ lượt bay rời khoảng cách ưu tiên để phủ cell; chưa đặt giới hạn cho độ lệch lớn nhất.
3. Vi phạm cụm 17, phần lớn là cụm ngắn; bước 7–10 chưa chỉnh theo đường bay mới.
4. Bước 8 lỗi khi bước 7 không chia được cụm (làm mịn 3 ở Algonquin 100, làm mịn 1 bỏ lượt ngắn ở Kẻ Gỗ 400); lỗi có từ trước, script so sánh
   ghi lại bản đồ đó là không chạy được, chưa sửa trong `p0_axis.py`.

#### Cần bạn quyết

1. Dùng làm mịn 1,5 và bỏ lượt ngắn làm mặc định của `--route parallel` không (hiện mặc định vẫn là làm mịn 1, giữ mọi lượt), hay chọn mức
   làm mịn riêng cho từng bản đồ (thử 1; 1,5; 2 rồi giữ phương án có quãng bay ngắn nhất mà không thêm cell vượt số chặng).
