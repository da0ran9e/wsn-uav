---
status: current
updated: 2026-12-06
---
# J1 pha 0: mô hình giả lập

Viết theo chatlog mục 448 (hoàn thiện pha 0 với mô hình chuẩn chỉnh trước khi chạy pha 1 trên bản đồ rừng). Pha 0 theo
[STATEMENT](STATEMENT-vi.md) III.2 và V.2 là những việc trạm gốc làm trước mọi sự cố: dựng tổ chức mạng, chọn AI cell và giao cell cho
AI cell, tính sẵn kế hoạch pha 1. Bảng dưới ghi từng thành phần: mô hình định dùng, mô phỏng hiện làm thế nào, và việc còn thiếu. Lý do
và phép thử nhanh của từng cơ chế ở [P0-INSIGHTS](P0-INSIGHTS-vi.md).

## 1. Thành phần

| Thành phần | Mô hình | Hiện trạng | Còn thiếu |
|---|---|---|---|
| Vùng, cell | cửa sổ rừng thật; lỗ là nước và đầm lầy cỏ (WorldCover, OSM); R đều cả bản đồ, R = max(R_L, R_ρ) | xong: `forest_map.py`, `g2g_forest.py`; ba bản đồ R = 105 m | — |
| Kênh mặt đất | Azevedo VD 1,5 cộng suy hao lắp đặt 10 dB, σ 4,4 dB, Rayleigh khối 100 ms | xong: cờ `--g2g*` của `river-bin` | quét VD 1–3, suy hao lắp đặt 5–15 dB |
| Thiết bị | camera hoặc cảm biến gắn 1–1,5 m, CC2652P +10 dBm, một radio 2,4 GHz, pin; AI node loại b: chạy pin, thêm chip AI tiết kiệm bậc MCU (mục 449); CH thêm LoRa; rải giãn cách gần đều có vá mesh, hai lớp năng lực, 5 % node mạnh (pin, MCU, LoRa) là ứng viên CH (mục 459–460) | mọi node giống nhau, coi như cắm điện; gateway có radio thứ hai cho mỗi cặp; rải mới: `forest_map.py --place disc --strong` ([P0-DEV](P0-DEV-vi.md) mục 8) | M4 (gateway một radio); lớp thiết bị và pin |
| Biết chất lượng liên kết | mỗi node phát k beacon; trạm gốc lập kế hoạch trên ước lượng | `--probe=k` trong `river-bin` (mặc định vẫn là biết trước) | tính số beacon vào chi phí pha 0 |
| CL | AI node là CL của AI cell (truy vấn tới thẳng chỗ đối sánh); cell khác: node năng lực cao nhất trong số node có ETX trung bình không quá 10 % so với node tốt nhất, do node trong cell tự chọn bằng thuật toán phân tán (mục 459–460, thay quy tắc ETX thuần); từ mục 463 ETX ước lượng có tiên nghiệm từ mô hình kênh, và ở cell tâm cụm CL chính là CH; từ mục 466 chịu được mất khung (bản tin hàng xóm gửi hai lần, quảng bá có vá) | `deploy-bin`: node có obs × cpu × comm lớn nhất; quy tắc ETX có trong `p0_deploy.py` ([P0-DEV](P0-DEV-vi.md) bước 4); quy tắc mục 460: `p0_cells.py` (P0-DEV mục 8) | ghi vai mới vào tệp deploy cho pha 1 |
| CH | trạm gốc chọn trong tập node mạnh: k-medoids có sức chứa trên đồ thị cell, tâm chỉ ở cell có ứng viên, số cell mỗi cụm gần bằng nhau; CH là ứng viên mạnh nhất của cell tâm (mục 459–460, thay quy tắc tâm cụm của mục 450); từ mục 465 trạm gốc chọn trên đồ thị cặp CGW có thật, sau khi dựng cell; từ mục 463 mỗi cụm có ⌊n/K⌋ hoặc ⌈n/K⌉ cell, CH là CL của cell tâm nếu CL là node mạnh, không thì là node mà quy tắc chọn CL chọn ra trong các node mạnh, và node đó kiêm CL; không dựa vào đường bay | `deploy-bin`: node mạnh nhất cách biên 300 m (chỗ cho đường bay qua CH); tâm cụm có trong `p0_deploy.py`; quy tắc mục 460: `forest_map.py --strong` (`ch.csv`, cell tâm); CH mục 463: `p0_cells.py` (`<map>-ch.csv`); cụm mục 465: `p0_cells.py` (`<map>-clusters.csv`) | như CL |
| Cặp gateway | một cặp cho mỗi cặp cell kề, kể cả qua biên cụm, chọn theo liên kết đo được; từ mục 459 hai cell tự chọn chung một cặp theo chất lượng đo bằng beacon, hoà thì lấy liên kết ngắn hơn | trong cụm: `deploy-bin`, `--gwSelect=quality`, `--probe`; qua biên cụm: `p0_deploy.py`; quy tắc mục 459: `p0_cells.py` | đưa cặp qua biên cụm vào tệp deploy |
| Cụm | k-medoids theo số chặng qua cell đất, trần 2,08 km² | xong | — |
| Kênh radio | 7 màu cho cell, cặp gateway cùng kênh cách nhau tới khoảng cách nền nhiễu | xong (`--pairSep`) | M4 |
| AI cell, (P0) | AI node loại b đặt được ở mọi cell; gán cell cho AI cell trên cả vùng; H = 5 chặng (tham số tự chỉnh, P0-DEV bước 3), luồng nền chiếm tối đa φ = 10 % thời gian kênh; từ mục 464 trạm gốc chọn sau khi đã dựng cell và cụm, trên cặp CGW có thật và ETX từng cell, AI cell trùng cell tâm thì AI node kiêm CH và CL ([REVIEW](REVIEW-vi.md) mục 3.4) | `p0_ai.py`: phủ tối thiểu giải đúng bằng MILP rồi cân tải, không dùng đường bay; dữ liệu đo: `p0_ai.py --cells`; từ mục 468 ba thuật toán `p0_aicells.py`, `p0_aiassign.py`, `p0_aicost.py` (gán cân tải liền vùng, cân theo năng lượng node tốn nhất; [P0-DEV](P0-DEV-vi.md) mục 9); `cc_select.py` (K9 B3) còn dùng được qua `mission.py --k9select` | ràng buộc bộ nhớ B_a và năng lượng trong (P0); H = 5 đã giữ theo mô hình năng lượng ([P0-DEV](P0-DEV-vi.md) mục 6) |
| Luồng nền | ρ người mỗi giờ mỗi camera, 30 % node là camera, bản ghi 528 B | ρ của phố (20–200) | số cho rừng; tạm dùng 1 và 5 |
| Năng lượng | năng lượng năm của từng thiết bị theo bộ phận (radio, MCU, nền, camera và chip AI, LoRa, thẻ nhớ, pin) và hoạt động (vận hành nền, dựng pha 0, nhiệm vụ); MAC theo lịch kiểu TSCH (mục 451–452) | [ENERGY-MODEL](ENERGY-MODEL-vi.md): mức 0 `p0_tsch.py`, mức 1 module ns-3 `wsn-energy`, cộng năm `energy_year.py` | số đo phần nhìn của camera; nhiệm vụ trên bản đồ rừng; dựng pha 0 trong ns-3; mô hình pin có đường xả |
| Chi phí dựng pha 0 (K7, L5) | beacon đo liên kết, báo bảng liên kết về, phát vai, đường và lịch xuống node | chưa có | đếm khung theo mô hình; kiểm phần beacon trong ns-3 |

## 2. Thứ tự làm

1. (P0) trên ba bản đồ rừng: xong với ứng viên trời thoáng (mục 4) và với AI node loại b (mục 5). Từ mục 450 pha 0 không dùng đường bay: tổ chức mạng và chọn AI cell ở [P0-DEV](P0-DEV-vi.md).
2. Mô hình năng lượng pha 0 bằng Python: tuổi thọ pin theo vai (camera thường, node chuyển tiếp luồng nền, CL, gateway, AI node, CH). Xong
   ngày 02/12 ([P0-DEV](P0-DEV-vi.md) mục 6); bản đầy đủ có mức 1 trong ns-3 ngày 03/12 ([ENERGY-MODEL](ENERGY-MODEL-vi.md)).
3. Quy tắc CL cho rừng và gateway một radio: sửa `deploy-bin`, `river-bin`, kiểm hồi quy như hôm nay.
4. Chi phí dựng pha 0: mô hình đếm khung (L5), kiểm phần beacon trong ns-3 (K7).

## 3. Số còn mở

- ρ trong rừng: số người qua mỗi camera mỗi giờ (STATEMENT ý 37). Rừng ít người nên ρ nhỏ, luồng nền khó làm ràng buộc chặt; ràng buộc
  chặng và chỗ đặt AI node sẽ quyết định.
- Pin của thiết bị thường (ví dụ 2 pin AA lithium, khoảng 30 kJ) và dòng nghe bản tin đánh thức LoRa theo chu kỳ.
- AI node có làm CL của AI cell được không, hay CL chỉ là node chuyển tiếp.

## 4. Kết quả bước 1: AI cell khi AI node cần trời thoáng

Ba bản đồ R = 105 m, 13 cụm mỗi bản đồ, `mission.py --phase0` rồi `cc_select.py`, ρ = 1 và 5 người/giờ mỗi camera, φ = 10 %
([log](../../logs/2026-11-30_1540-p0-forest/README.md), tổng máy khoảng 4 phút). Luồng nền ở mức ρ này không ràng buộc gì (hai mức ρ cho
cùng kết quả); ràng buộc chặng H và chỗ đặt AI node quyết định.

| Bản đồ | Cell trời thoáng (≥ 25 %) | Cụm không có ứng viên | Cell trong 5 chặng của ứng viên: theo cụm / gán toàn vùng | Gán toàn vùng, H = 8 / H = 10 |
|---|---|---|---|---|
| Kẻ Gỗ | 156 / 919 | 3 / 13 | 71 % / 78 % | 89 % / 93 % |
| Algonquin | 60 / 907 | 2 / 13 | 76 % / 90 % | 100 % / 100 % |
| Bàu Sấu | 170 / 913 | 6 / 13 | 50 % / 58 % | 71 % / 78 % |

Bảng đã cập nhật sau khi sửa quy tắc trời thoáng của `forest_map.py` ngày 01/12: đầm lầy OSM có cây theo WorldCover không còn tính là
trời thoáng, khớp quy tắc lỗ. Chỉ Algonquin đổi (trước đó 144 cell trời thoáng, mọi cụm có ứng viên, 95 % / 98 %); số mới tính lại trong
[báo cáo 01/12](REPORT-2026-12-01-vi.md) mục 12. Khi mọi cell đều đặt được AI node, cả ba bản đồ phủ 100 % với 26–32 AI cell. Hạ ngưỡng
trời thoáng xuống 10 % thay đổi ít. Rừng có hồ có nhiều chỗ ở bờ (78–90 % cell trong 5 chặng khi gán toàn vùng); rừng kín thì chỗ trống
tập trung ở vài nơi, phần lõi xa hơn 1–2 km. Hai điểm mô hình rút ra:
- (P0) phải gán cell cho AI cell trên cả vùng như STATEMENT V.2; `cc_select.py` đang gán trong từng cụm (cách làm của K9) nên để trống
  những cụm không có ứng viên.
- Với AI node chỉ chạy pin mặt trời, rừng kín không phủ được trong H = 5 chặng. Cần chọn loại AI node: loại chạy pin dùng chip AI tiết
  kiệm (bậc MCU trong [K9-PARAMS](K9-PARAMS-vi.md), ví dụ STM32N6) đặt được ở mọi cell, đổi lại đối sánh chậm hơn; hoặc nới H; hoặc
  trộn hai loại.

## 5. AI node loại b và H (chatlog mục 449)

Số ở mục này là của `cc_select.py` (gán theo cụm, tie-break theo thời gian River ước lượng từ tour). Từ mục 450, AI cell chọn không dùng
đường bay và gán trên cả vùng, mặc định H = 5: [P0-DEV](P0-DEV-vi.md) bước 3.

Người dùng chọn loại b: AI node chạy pin, chip AI tiết kiệm, đặt được ở mọi cell. H là tham số tự chỉnh. Kết quả ở
[log](../../logs/2026-12-01_0738-p0b-forest/README.md):

| Khu | AI cell, H = 3 / 4 / 5 / 6 / 8 / 10 |
|---|---|
| Kẻ Gỗ | 57 / 39 / 32 / 22 / 14 / 13 |
| Algonquin | 63 / 47 / 30 / 22 / 15 / 13 |
| Bàu Sấu | 54 / 39 / 26 / 16 / 13 / 13 |

Chọn H = 6 làm mặc định: ít AI cell hơn H = 5 khoảng 30–40 %, còn tải môi trường bận nhất gần như không đổi (0,76 % thời gian kênh ở ρ = 1,
đạt trần của cụm từ H = 5). Riêng phần thu, AI node tốn tối đa khoảng 5 kJ một năm ở ρ = 1 và 25 kJ ở ρ = 5 (cả thời gian bận của môi
trường đó ở dòng thu 6,9 mA); một node chuyển tiếp vừa thu vừa phát cả luồng đó tốn khoảng 10 kJ và 52 kJ (bảng `load.md` của log), so
với khoảng 30–38 kJ của 2 pin AA lithium. H vì vậy sẽ xem lại cùng mô hình năng lượng (bước 2) và số ρ của rừng. Đã xem lại ngày 02/12: giữ H = 5, vì với cùng tuổi thọ của thiết bị
nóng nhất H = 5 chịu được ρ cao hơn H = 6 khoảng 30–45 % ([P0-DEV](P0-DEV-vi.md) mục 6).
