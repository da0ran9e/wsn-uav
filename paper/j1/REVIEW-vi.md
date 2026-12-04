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
