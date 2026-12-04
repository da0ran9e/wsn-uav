---
status: current
updated: 2026-12-04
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
   cố định đặt đều trong cell. Tôi nghiêng về (b): gần cách người ta lắp thật, mật độ giữ nguyên, khe và cụm biến mất.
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
