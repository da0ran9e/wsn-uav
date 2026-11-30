---
status: current
updated: 2026-11-30
---
# J1 pha 0: điều bài ICC chưa xét và cơ chế thử nhanh

Viết theo chatlog mục 445: tìm điều bài gửi ICC đã bỏ qua ở pha 0, đề xuất vài cơ chế đơn giản và thử nhanh. Nguồn: bản v5 trong
`paper/icc-v5/` (repo không có PDF bản nộp v5.3 nên tôi đọc bản v5 gần nhất), mã `uav-coop`, `uav-coop2`,
`uav-l2/tools/mission.py`, giả định ở [MODEL](MODEL-vi.md) mục 4. Phép thử chạy bằng Python trên dữ liệu sẵn có, không chạy ns-3:
`analysis/p0_mech.py`, log [p0-mech](../../logs/2026-11-30_1235-p0-mech/README.md), dữ liệu là nhiệm vụ k8 (kênh A2G r100, seed 1)
dựng lại ở S0 và 15 cửa sổ rừng của [khảo sát hồ, đầm](maps-forest/INDEX.md). Tổng máy của các phép thử dưới một phút.

Nhãn nguồn: [mã] đọc từ mã trong repo, [thử] số của phép thử ở đây, [bài] từ bản ICC, [chung] kiến thức chung chưa đối chiếu.

## 1. Pha 0 trong bài ICC

| Thành phần | Bài ICC và mô phỏng | Nguồn |
|---|---|---|
| Lưới cell | lục giác R = 100 m cho mọi bản đồ | [bài] III-A |
| CL | node có obs × cpu × comm lớn nhất trong cell | [mã] `coop-deploy.cc` bước 4 |
| Gateway, tuyến | một cặp gateway cho mỗi cặp cell kề, chọn là cặp có liên kết thật tốt nhất; tuyến trong cell theo ETX nhỏ nhất trên chất lượng thật của từng cặp | [mã] `coop2-river.cc` (`--gwSelect=quality`), `mission.py` |
| Kênh | 7 màu cho cell (kênh 11–17), cặp gateway trên kênh 18–26, gateway có thêm một radio cho mỗi cặp nó phục vụ | [mã] `coop2-river.cc` |
| Cụm | k-medoids có sức chứa, tối đa 80 cell, khoảng cách là số chặng qua cell đất (đi vòng hồ) | [mã] `partition.py` |
| Hồ | khối vài cell nằm trọn bên trong, không chạm biên | [mã] `map_gen.py --lakes` |
| AI cell | tỉ lệ ϕ cell ngẫu nhiên; một chế độ A2G cho cả bản đồ | [bài] III-A, V |
| Năng lượng | radio luôn thức (`SetRxOnWhenIdle(true)`), node coi như cắm điện | [mã] `coop2-river.cc` |
| Chi phí dựng pha 0 | không tính (giả định A4) | MODEL mục 4 |

## 2. Sáu điều chưa xét

**I1. Bản đồ liên kết được coi là biết trước.** Kế hoạch trong mô phỏng dùng suy hao và shadowing tĩnh của từng cặp node để chọn
gateway và đường trong cell [mã]. Pha 0 không có bước nào đo các liên kết đó, còn `coop-deploy.cc` chỉ dùng ngưỡng khoảng cách 50 m.
Mạng thật chỉ biết những gì node đo và báo về, nên kết quả ICC dựa trên một bản đồ liên kết mà pha 0 chưa dựng.

**I2. R = 100 m và 7 màu kênh chỉ hợp với kênh phố.** Với kênh của bài ICC (số mũ 3,5), khung +10 dBm rơi xuống dưới nền nhiễu (−106
dBm) sau 148 m, nên cell cùng kênh cách 4,6 R = 458 m không nghe thấy nhau [thử]. Kênh rừng ở tầm thân cây (Azevedo 2011,
[SIM-G2G-RADIO](SIM-G2G-RADIO-vi.md)) có số mũ thấp hơn, khung còn trên nền nhiễu tới 475 m ở VD = 3 và 1,4 km ở VD = 1. Ở R = 100 m, sáu
cell cùng kênh cùng phát làm SIR trung bình ở biên cell còn 9,1 dB (VD = 3) và 5,9 dB (VD = 1); bớt màu để dành kênh cho gateway (3–4
màu) thì còn 1,4–4,1 dB ở VD = 3 [thử]. Định nghĩa R ở chatlog mục 444 ("lấy tối thiểu để các cell hạn chế ảnh hưởng nhau") viết thành
công thức là R ≥ d_floor / (√(3N) − 1), với d_floor là khoảng cách khung rơi xuống nền nhiễu và N là số màu.

**I3. Lịch bay cũng là lịch thức.** Ý chính của bài ICC là đường bay quyết định gói nào rơi xuống cell nào. Cùng lý do đó, kế hoạch
biết lúc UAV qua mỗi cụm và lúc River của cụm xong, tức biết node nào cần thức lúc nào. Bài ICC để mọi radio thức suốt; ở rừng mọi
thiết bị chạy pin, nên đây là chỗ tiết kiệm năng lượng lớn nhất mà kế hoạch cho không.

**I4. Gateway có radio thứ hai.** Mỗi node gateway trong `river-bin` có thêm một thiết bị 802.15.4 cho mỗi cặp cell nó phục vụ (giả
định A5). Ở k8, 2 200 trong 13 086 node có 2–3 radio [thử]. CC2652P, nRF52840 và EFR32MG21 đều chỉ có một radio 2,4 GHz [chung], nên
gateway thật phải chuyển qua lại giữa kênh cell và kênh của cặp, và dung lượng mỗi cặp phải chia thời gian.

**I5. Lỗ trên bản đồ thật lớn, chạm biên và tạo đảo.** Trên các cửa sổ rừng có hồ, 17–35 % số cell là lỗ, nhiều hồ chạm biên cửa sổ,
bờ khúc khuỷu [thử]. Ở Kẻ Gỗ, với 10 % số cặp cell đất cách nhau từ 1 km, đường nhiều chặng qua cell đất dài gấp từ 2,4 lần trở lên
so với khi không có hồ, vì phải vòng qua lòng hồ. Ở Algonquin, 5,5 % cell đất nằm ngoài phần đất liền lớn nhất của cửa sổ (đảo, hoặc
mảnh đất chỉ nối với phần chính ở bên ngoài cửa sổ). Cell trên đảo chỉ nhận được truy vấn từ UAV; cell ở eo đất giữa hai hồ thành nút
cổ chai của mọi đường River qua đó.

**I6. Chỗ đặt được AI node cũng là chỗ UAV nghe rõ.** AI node cần tấm pin mặt trời nên chỉ đặt ở chỗ trống hoặc bờ nước
([OUTLINE](OUTLINE-vi.md) IV.2). Chính những chỗ đó không có tán che trên đầu, nên kênh A2G ở đó có lẽ gần chế độ mở hơn chế độ dưới
tán (chưa có số đo). Bài ICC chọn critical cell ngẫu nhiên và dùng một chế độ A2G cho cả bản đồ, nên chưa thấy (P0) và (P1) gắn
nhau ở điểm này. Ở rừng kín, chỗ trống lại hiếm: phép thử M5 dưới đây cho thấy hồ không chỉ là vật cản mà còn là nơi đặt AI node.

## 3. Cơ chế và kết quả thử

**M1. Một vòng đo liên kết ở pha 0 (cho I1).** Mỗi node phát k beacon, mỗi beacon ở một khối fading khác nhau; trạm gốc ước lượng mỗi
liên kết từ 2k beacon của hai chiều, rồi chọn gateway và đường ETX trong cell từ ước lượng đó. Hai cách ước lượng: đếm beacon nhận
được, và RSSI (dưới fading Rayleigh, công suất nhận trên ngưỡng bằng ngưỡng cộng một phần dư phân bố mũ có trung bình bằng công suất
trung bình của liên kết, nên phần dư trung bình của các beacon nhận được ước lượng công suất trung bình). k = 0 là chọn theo khoảng
cách như `coop-deploy.cc`. Đánh giá trên chất lượng thật, 8 cụm k8, 2 lần bốc thăm shadowing:

| Kênh | Cách chọn | Gateway có q < 0,5 | Node có ETX tới CL ≥ 1,5 lần tối ưu | ETX p90 / tối ưu | Beacon / khung River một nhiệm vụ |
|---|---|---|---|---|---|
| phố (ICC) | khoảng cách | 4,6 % | 32,3 % | 11,1 | 0 |
| phố (ICC) | RSSI, k = 3 | 0 | 1,4 % | 1,03 | 1,1 % |
| phố (ICC) | đếm, k = 10 | 0 | 0,2 % | 1,03 | 3,8 % |
| rừng VD = 3 | khoảng cách | 0 | 0,2 % | 1,00 | 0 |
| rừng VD = 6 | khoảng cách | 0,3 % | 11,1 % | 1,56 | 0 |
| rừng VD = 6 | RSSI, k = 3 | 0 | 1,6 % | 1,05 | 1,1 % |
| rừng VD = 6 | đếm, k = 10 | 0 | 0,3 % | 1,03 | 3,8 % |

Shadowing tĩnh nên chỉ cần đo một lần cho nhiều nhiệm vụ. Ở rừng thưa và trung bình (VD ≤ 3) với R = 100 m, liên kết trong cell đủ
mạnh để chọn theo khoảng cách cũng gần tối ưu; khi cell lớn lên theo M3, hay ở rừng dày và phố, cần đo. RSSI tốt hơn khi k nhỏ nhưng
có vài lựa chọn rất tệ khi chỉ nhận được một beacon; đếm với k = 10 ổn định hơn. Bảng đầy đủ ở log `probe.md`.

**M2. Cửa sổ thức lấy từ kế hoạch (cho I3).** Ba chính sách trên nhiệm vụ k8 (8 cụm, UAV qua các cụm từ giây 23 tới 582, River mỗi
cụm 71–248 s, River cuối xong ở giây 770), dòng điện CC2652P ở 3 V (phát 22 mA ở +10 dBm, thu và nghe 6,9 mA, chờ 1 µA):

| Chính sách | Năng lượng mỗi node, trung bình | p90 | lớn nhất | Gateway trung bình |
|---|---|---|---|---|
| A: thức từ bản tin đánh thức tới hết River cuối | 18,9 J | 32,0 J | 64,2 J | 33,6 J |
| B: thức từ lúc UAV tới cụm mình tới hết River của cụm | 4,9 J | 6,9 J | 22,0 J | 8,5 J |
| C: như B, nhưng sau lượt bay chỉ thức tới lần phát cuối của vai mình | 2,0 J | 3,3 J | 18,0 J | 3,8 J |

Cửa sổ theo cụm giảm 74 % năng lượng mỗi node, cửa sổ theo vai giảm 89 %. Phần còn lại dồn vào vài node có vai dài (Bank, gateway
trên đường River dài): node tốn nhất gấp chín lần trung bình, nên tuổi thọ mạng do những node này quyết định. Kế hoạch được tính lại
khi thiết bị thay đổi (STATEMENT III.2 mục 11); lần tính lại có thể xoay vai CL và gateway theo pin còn lại.

**M3. Chọn R, số màu N và công suất phát cùng lúc (cho I2).** Điều kiện: cell cùng kênh không nghe thấy nhau (R ≥ d_floor(P) /
(√(3N) − 1)) và liên kết một chặng trong cell còn qua được với xác suất 0,9 ở khoảng cách R. Với R = 100 m, N = 7 [thử]:

| Kênh | Công suất lớn nhất để cell cùng kênh không nghe thấy nhau | Tầm 90 % ở công suất đó |
|---|---|---|
| phố (ICC) | +23,4 dBm | 127 m |
| rừng VD = 1 | −4,7 dBm | 82 m (không đạt R, phải tăng R hoặc N) |
| rừng VD = 3 | +6,3 dBm | 109 m |
| rừng VD = 6 | +22,7 dBm | 141 m |

Ở rừng trung bình, hạ công suất từ +10 xuống khoảng +6 dBm giữ được R = 100 m và 7 màu, đồng thời giảm dòng phát. Ở rừng thưa thì
cell phải lớn hơn: R tối thiểu là 394 m với 7 màu ở +10 dBm. R tối thiểu cho từng kênh và số màu ở log `reuse.md`.

Quyết định (chatlog mục 447): không cố giữ R = 100 m. Công suất giữ +10 dBm như radio thật, R chọn theo kênh đo được và mật độ node
([SIM-G2G-RADIO](SIM-G2G-RADIO-vi.md) mục 4a). Với rừng tự nhiên (VD 1,5) và suy hao lắp đặt 10 dB, R = 105 m ở 816 node/km², và nhiễu
từ cell cùng kênh tới biên cell sát nền nhiễu.

**M4. Gateway một radio, chuyển kênh theo lịch từ kế hoạch (cho I4).** Kế hoạch biết lúc nào mỗi cặp gateway có việc (Bank, đường
Circle), nên lịch chuyển kênh của node gateway có thể tính sẵn như lịch thức. Kiểm sơ bộ trên k8: tổng thời gian phát và thu của mọi
radio trên một node gateway chiếm trung vị 18 %, p90 42 %, lớn nhất 80 % thời gian River của cụm; không node nào vượt 100 % [thử]. Một
radio vì vậy đủ chứa tải nếu chuyển kênh được xếp lịch tốt; 4,7 % node gateway bận trên một nửa thời gian sẽ chậm lại rõ. Muốn biết
River chậm bao nhiêu thì phải sửa `river-bin`; chưa thử.

**M5. Tập ứng viên AI node từ lớp phủ (cho I6).** Ứng viên là cell đất có ít nhất một phần tư diện tích không có cây che (đất trống,
mặt nước hay đầm lầy theo WorldCover). Với giới hạn 5 chặng của `cc_select.py` [thử]:

| Nhóm | Khu | Ứng viên / cell đất | Cell đất trong 5 chặng của ứng viên |
|---|---|---|---|
| rừng kín, ít nước | Chitwan, Białowieża, Okefenokee, Bàu Sấu | 1,4–13 % | 18–41 % |
| rừng có hồ | Algonquin, Quetico, Hossa, Müritz | 6–22 % (ba khu đầu phần lớn là cell bờ hồ) | 82–99 % |
| hồ chứa | Kẻ Gỗ, Đồng Nai | 12–25 % | 59–72 % |

Ở rừng kín, tập ứng viên do pin mặt trời làm ràng buộc chặng của (P0) không thoả được cho phần lớn vùng. Ở rừng có hồ, bờ hồ cho đủ
chỗ, và số AI cell cần gần bằng khi được đặt ở bất kỳ đâu (Algonquin 86 so với 85, Hossa 83 so với 81). Ngưỡng một phần tư là tham
số, chưa có nguồn.

## 4. Đề xuất cho mô hình giả lập pha 0

Theo thứ tự, mỗi bước giữ mặc định cũ để kiểm hồi quy từng byte:
1. Bản đồ: chuyển `maps-forest/<khu>/cells.csv` sang định dạng bản đồ của `mission.py`; đổi hằng `map_gen.R` thành tham số của bản đồ
   (41 tệp Python dùng nó). Không tốn máy.
2. Kênh mặt đất: cờ cho `river-bin` (suy hao 1 m, số mũ, σ, công suất phát), tham số Azevedo tính từ VD; R, N và công suất chọn theo
   M3. Một lần build và một lượt kiểm hồi quy, khoảng 15–20 phút máy.
3. Đo liên kết (M1): cờ `--probe=k` trong `river-bin` thay chất lượng thật bằng ước lượng từ k beacon, bốc thăm theo cùng hàm băm của
   kênh. Cùng lượt build với bước 2.
4. Năng lượng (S3): mô hình năng lượng radio cho lr-wpan theo trạng thái PHY, dòng điện CC2652P, ngủ ngoài cửa sổ M2. Cần sửa
   `river-bin` và chạy lại một nhiệm vụ để kiểm với `-energy.csv`.
5. AI cell (M5): `cc_select.py` nhận tập ứng viên từ `cells.csv`.
6. Gateway một radio (M4): sửa phần radio của `river-bin`, làm sau cùng vì đụng tới lịch PECEE.

## 5. Cần bạn quyết (đã trả lời ở chatlog mục 447)

1. Bản đồ cho S1: đề xuất Kẻ Gỗ (Việt Nam, hồ chứa cắt đôi vùng, độ vòng lớn nhất) và Algonquin (hồ và đảo, địa hình thoải), giữ cửa
   sổ Cát Tiên Bàu Sấu (gần lồi, gần như không có lỗ) làm đối chứng. Quetico, Hossa, Müritz để dự phòng.
2. Kênh mặc định: VD = 3 với công suất +6 dBm (theo M3) hay giữ +10 dBm và nới R?
3. Thứ tự các bước ở mục 4; đề xuất làm 1–3 trước (một lần build), rồi 4.
