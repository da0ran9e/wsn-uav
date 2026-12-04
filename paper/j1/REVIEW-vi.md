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
