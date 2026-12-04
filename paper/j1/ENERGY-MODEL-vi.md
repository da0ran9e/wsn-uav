---
status: current
updated: 2026-12-04
---
# Mô hình năng lượng đầy đủ của mạng mặt đất

Viết theo chatlog mục 451–452: mô hình năng lượng đầy đủ trước, chưa cần thật chi tiết nhưng phải thực tế và mở rộng được thêm các mức
chi tiết. Mô hình tính năng lượng một năm và tuổi thọ pin của từng thiết bị trên ba bản đồ rừng, theo từng bộ phận của thiết bị và từng
hoạt động trong năm. Bản Python đầu tiên (chỉ radio, ba kiểu MAC) ở [P0-DEV](P0-DEV-vi.md) mục 6; tài liệu này thay nó làm mô hình chính.
Log chạy ở [logs/2026-12-03_1120-energy-full](../../logs/2026-12-03_1120-energy-full/README.md).

## 1. Phạm vi và các mức chi tiết

Một thiết bị gồm SoC CC2652P (MCU và radio 2,4 GHz), phần nền luôn bật (PIR của camera hoặc cảm biến, bộ ổn áp), pin 2 viên AA lithium.
Thiết bị camera (30 %) có thêm cảm biến ảnh và chip AI bậc MCU, chỉ bật khi PIR kích. CH có thêm radio LoRa. AI node có thêm thẻ nhớ chứa
bản ghi. Mỗi bộ phận là một máy trạng thái có công suất từng trạng thái; năng lượng một năm là tổng theo bộ phận và theo hoạt động.

| Bộ phận | Trạng thái | Mức 0 (Python, kỳ vọng) | Mức 1 (ns-3) |
|---|---|---|---|
| radio 2,4 GHz | tắt, khởi động, nghe, thu, bật phát chờ, phát | số khe mỗi loại × năng lượng một khe theo khuôn thời gian | trạng thái thật của PHY lr-wpan qua trace source |
| MCU của SoC | standby, chạy | standby cả năm cộng thời gian thức mỗi khe | MAC bật MCU ở từng khe |
| nền luôn bật | một trạng thái | công suất × năm | như mức 0 |
| camera và chip AI | tắt, bật | (người + báo nhầm) × thời gian bật × công suất | sự kiện Poisson |
| LoRa của CH | ngủ, dò kênh | dò kênh định kỳ | như mức 0, theo sự kiện |
| thẻ nhớ của AI node | tắt, ghi | bản ghi nhận được ÷ tốc độ ghi, cộng thời gian khởi động mỗi lần ghi | ghi mỗi giờ phần đã nhận |
| pin | năng lượng dùng được, tự xả | tuổi thọ = năng lượng dùng được ÷ (năng lượng năm + tự xả) | nguồn `BasicEnergySource` của ns-3 |

| Hoạt động trong năm | Cách tính hiện nay |
|---|---|
| vận hành nền: đồng bộ, nghe cờ đánh thức, luồng bản ghi về AI node, cảm biến | mức 0 và mức 1 (mô phỏng một giờ rồi nhân lên) |
| dựng pha 0, 12 lần một năm | mỗi lần thức 60 s ở dòng thu để đo liên kết |
| nhiệm vụ pha 1, 12 lần một năm | năng lượng theo vai của M2 chính sách C (bản đồ phố k8) cho tới khi pha 1 chạy trên bản đồ rừng |

Mức 1 lấy từ ns-3 hai phần mà mô phỏng thêm được thông tin, radio và MCU: thời gian thật của khe, mất khung do fading và nhiễu, phát lại,
beacon lỡ, hàng đợi. Các phần chạy theo sự kiện (nền, camera, LoRa, thẻ nhớ) chỉ là tốc độ nhân năng lượng; một giờ mô phỏng có quá ít sự
kiện cho từng thiết bị (một camera thấy khoảng 3 lần), nên giá trị cả năm của chúng lấy kỳ vọng ở cả hai mức, còn giờ mô phỏng chỉ để kiểm
tổng. Mức chi tiết hơn về sau thay một bộ phận hay một hoạt động mà không đổi phần còn lại (mục 7).

## 2. Mức 1 trong ns-3: module `wsn-energy`

Module mới [`wsn-energy/`](../../wsn-energy/CMakeLists.txt) nằm trong repo, nối vào ns-3.46 qua symlink trong `ns3-dev/src` như các module
khác, không sửa lớp nào của ns-3 (quy tắc CLAUDE.md mục 6). Các lớp:

- `RadioEnergyModel`: một `DeviceEnergyModel` của API energy ns-3, đọc trạng thái PHY lr-wpan qua trace source `TrxStateValue`, dòng
  điện theo trạng thái của CC2652P. lr-wpan chuyển từ tắt sang nghe sau 192 µs vẫn ở trạng thái tắt, nên MAC báo trước để mô hình tính
  192 µs khởi động bộ tổng hợp tần số.
- `ComponentEnergyModel`: một `DeviceEnergyModel` có các trạng thái đặt tên và công suất lấy từ pin; dùng cho MCU, nền, camera, LoRa,
  thẻ nhớ. Muốn chi tiết hơn thì thêm trạng thái hoặc viết lớp con.
- Mỗi thiết bị một `BasicEnergySource` (pin) gom mọi bộ phận; năng lượng pin tiêu khớp tổng các mô hình tới 0,001 J ở mọi lượt chạy.
- `SlotMac`: MAC theo lịch kiểu TSCH rút gọn, điều khiển thẳng PHY lr-wpan qua SAP của nó (lr-wpan của ns-3.49 chưa có TSCH, DSME, GTS
  theo tài liệu `lr-wpan.rst` của module). Giữ khuôn thời gian khe mặc định của IEEE 802.15.4 (khe 10 ms), nhảy kênh theo channel
  offset, ACK và phát lại ở ô kế tiếp tới cùng nút (tối đa 7 lần), beacon cho đồng bộ. Bỏ ở mức này: trôi đồng hồ, ô dùng chung có
  back-off, quá trình gia nhập, IE và bảo mật.
- `ForestG2gLoss`: kênh mặt đất của bản đồ rừng (suy hao trung bình, shadowing tĩnh theo cặp, fading Rayleigh khối 100 ms), mọi lần rút
  là hàm băm của (seed, cặp nút, khối) như `PairG2gLoss` của `river-bin`.
- `OnListSpectrumChannel`: kênh phổ chỉ đưa tín hiệu tới các PHY đang nghe đúng kênh lúc khung bắt đầu, giữ danh sách theo trace
  source. Với 20 000 PHY tắt 99,9 % thời gian, một lần phát tốn công theo số máy đang nghe thay vì theo số PHY. Phần bỏ qua là khung của
  liên kết khác còn trên sóng khi một máy thu bật muộn trong cùng khe (để nghe ACK); lịch tránh dùng lại khe và kênh trong 500 m nên trường
  hợp này hiếm.

Một giờ mô phỏng cả bản đồ (20 400–21 200 thiết bị, 28 000–30 000 ô cho liên kết) mất 72–81 s máy ở ρ = 1 và 123 s ở ρ = 5.

## 3. Lịch của pha 0

[`p0_tsch.py`](analysis/p0_tsch.py) là phần trạm gốc lập trong pha 0, không dựa vào đường bay:
- Một cây về các AI node: mỗi cell gửi về AI node của AI cell được giao ([P0-DEV](P0-DEV-vi.md) bước 3, H = 5); trong cell đi theo đường ETX
  nhỏ nhất tới lối ra của cell (gateway của cặp hướng về cell kế trên đường cell, hoặc CL ở AI cell, chính là AI node); giữa hai cell qua
  cặp gateway. Mỗi thiết bị có một nút cha.
- Thiết bị nào là camera (30 %, rút theo seed: trạm gốc biết mình lắp gì).
- Số ô mỗi liên kết: gấp đôi số lần phát mà tải dự kiến cần (một khung tốn 1/PRR lần phát), ít nhất một ô mỗi slotframe 60 s; mỗi nút cha
  hai ô beacon mỗi slotframe, mọi nút con cùng nghe.
- Vị trí ô: khe trống ở cả hai đầu (ở nút cha và mọi nút con với beacon), không dùng lại cùng khe và channel offset trong 500 m; channel
  offset theo 7 màu cell cho liên kết trong cell và beacon, 9 offset còn lại cho cặp gateway.

Trạm gốc lập lịch trên liên kết đo được: suy hao trung bình cộng shadowing tĩnh của từng cặp, đúng các giá trị ns-3 rút với cùng seed,
như ước lượng từ beacon đo liên kết của pha 0; fading lấy trung bình theo Rayleigh. Cặp gateway của hai cell kề là hai thiết bị có liên kết
đo được tốt nhất. Lần chạy đầu lập lịch trên suy hao trung bình như `p0_deploy.py` và để lộ chỗ sai: vài cặp gateway chọn theo khoảng cách
bị shadowing làm hỏng, một gateway phát 414 lần trong một giờ không lần nào được ACK, 98 khung bị bỏ vì hàng đợi đầy. Lập trên liên kết đo
được thì không còn khung nào bị bỏ vì hàng đợi, trễ 95 % của bản ghi giảm từ 17 xuống 13 phút. `p0_deploy.py` vì vậy cũng phải chọn cặp
gateway theo liên kết đo được (mục 7).

## 4. Tham số

Một nguồn duy nhất: [`energy_params.yaml`](analysis/energy_params.yaml), mỗi tham số có giá trị, đơn vị, nhãn nguồn và nguồn.
`p0_tsch.py` sinh từ đó cả dòng lệnh của ns-3. Nhãn: [web] tra ngày 03/12, [repo] đã có trong repo, [chuẩn] IEEE 802.15.4, [ước] ước
lượng chưa có nguồn.

| Nhóm | Tham số chính | Nhãn |
|---|---|---|
| radio CC2652P, 3,0 V | thu 6,9 mA; phát 22 mA ở +10 dBm; độ nhạy −100 dBm (PER 1 %) | [web] datasheet SWRS195C mục 7.6, 7.12 |
| | bật phát chờ và khởi động 192 µs ở dòng thu | [ước], thời gian [chuẩn] |
| MCU của SoC | standby 1,09 µA (thạch anh 32 kHz giữ nhịp khe); chạy 3,39 mA | [web] mục 7.5 |
| | thức 1 ms mỗi khe phát, 0,6 ms mỗi khe nghe, 0,1 ms mỗi khe phát trống | [ước] theo cách chia khe của Vilajosana 2014 (tr. 484–485) |
| nền luôn bật | camera 2,4 µA (PIR Panasonic EKMB 1,9 µA cộng ổn áp); cảm biến 1,5 µA | [web] PIR, phần còn lại [ước] |
| camera và chip AI | 0,3 W khi bật; 3 s mỗi người, 1 s mỗi lần báo nhầm, 2 lần báo nhầm mỗi giờ | [ước] từ STM32N6 khoảng 9,4 mJ mỗi lần YOLOv8n-256 trong 29 ms [repo `edge_devices.md`], cảm biến ảnh dưới 2 mW [web Himax HM01B0] |
| bản ghi | 528 B (vector re-ID 512 chiều INT8 và 16 B thời điểm, vị trí), 6 khung 99 B | [repo] K9-PARAMS |
| LoRa của CH | dò kênh 10 ms mỗi 10 s ở 4,6 mA; ngủ 0,6 µA | dòng [web] trang SX1262 của Semtech, còn lại [ước] |
| thẻ nhớ AI node | ghi 0,2 W, 2 MB/s, 0,25 s khởi động, ghi mỗi giờ | [ước] |
| MAC | khuôn khe mặc định (10 ms; phát ở 2 120 µs; nghe từ 1 020 µs, chờ 2 200 µs; ACK sau 1 000 µs) | [chuẩn] |
| | slotframe 60 s; beacon mỗi 30 s; ô gấp đôi nhu cầu; ACK 12 B, beacon 50 B; tối đa 7 lần phát lại | [ước]; Vilajosana 2014 (tr. 487) tính cần đồng bộ ít nhất mỗi 43 s với guard 2,6 ms và lệch 60 ppm |
| kênh | suy hao của bản đồ (Azevedo VD 1,5 cộng 10 dB lắp đặt), σ 4,4 dB, Rayleigh 100 ms | [repo] P0-MODEL |
| pin | dùng được 30 kJ; tự xả 1 %/năm | [repo] P0-MODEL; L91 ghi 3 400 mAh [web], tự xả [ước] từ hạn dùng 15–25 năm |
| cả năm | 12 lần dựng pha 0 (thức 60 s); 12 nhiệm vụ (CL 2,97 J, gateway 3,76 J, thiết bị khác 1,64 J mỗi nhiệm vụ) | [ước]; năng lượng nhiệm vụ [repo] P0-INSIGHTS M2 |

Không tải được datasheet SX1262 và datasheet pin L91 (trang tải của Semtech và Energizer chặn tải tự động), nên thời gian dò kênh LoRa,
dòng ngủ và đường xả của pin vẫn là ước lượng.

## 5. Kết quả: ba bản đồ, H = 5, ρ = 1

| Nhóm thiết bị | Năng lượng mỗi năm (trung vị) | Phần lớn nhất | Tuổi thọ trung vị | Thiết bị tệ nhất của nhóm |
|---|---|---|---|---|
| thiết bị thường, không camera (70 %) | 358 J | nền 142 J, MCU 110 J, radio 70 J | khoảng 46 năm | 12,7 / 8,1 / 11,3 năm, thiết bị chuyển tiếp nhiều |
| mọi thiết bị có camera (30 %) | 13,6 kJ | camera và chip AI 13,1 kJ (97 %) | 2,2 năm | 1,4–1,5 năm (AI node có camera) |
| gateway không camera | 387 J | như thiết bị thường | 44 năm | nóng nhất 4,3–5,1 kJ, 5,5–6,5 năm |
| AI node không camera | 5,8–5,9 kJ | radio 4,6–4,7 kJ | 4,8–4,9 năm | 6,4 / 7,1 / 7,4 kJ, 3,9–4,5 năm |
| CH không camera | 0,86 kJ | LoRa 0,49 kJ | 26 năm | |

Số theo thứ tự Kẻ Gỗ / Algonquin / Bàu Sấu khi khác nhau; ba bản đồ cho kết quả gần như nhau.

![Hình 1. Năng lượng một năm theo bộ phận, Kẻ Gỗ, ρ = 1, mức 1](figures/e1-parts.png)

Hình 1, Kẻ Gỗ, ρ = 1, mức 1. Khung trái là thiết bị không camera, từ trên xuống: thường, CL, gateway trung vị, gateway nóng nhất, CH,
AI node trung vị, AI node nóng nhất; khung phải là thiết bị có camera: thường, CL, gateway, CH, AI node, đều là trung vị. Màu: xanh
dương radio, cam MCU, xanh lá nền luôn bật, vàng camera và chip AI, hồng là LoRa, thẻ nhớ, dựng pha 0 và nhiệm vụ. Trục ngang là năng
lượng mỗi năm, khung trái tới khoảng 7,8 kJ, khung phải tới khoảng 21,6 kJ.

Hai nhóm thiết bị có hai giới hạn khác nhau. Với camera, phần nhìn quyết định tuổi thọ: 0,3 W trong 3 s mỗi người và 1 s mỗi lần báo nhầm
đã là 13 kJ một năm ở ρ = 1, gấp khoảng 160 lần radio của chính nó. Ba thông số đó đều là ước lượng, và hình 3 cho thấy chúng đổi tuổi thọ
camera từ dưới nửa năm tới hơn 15 năm, nên đây là chỗ cần số đo phần cứng nhất. Với thiết bị không camera, radio chỉ là phần nhỏ (70 J),
nền và standby chiếm phần lớn, và tự xả 1 %/năm (tương đương 300 J) gần bằng năng lượng thiết bị dùng. Năng lượng của mạng dồn vào
AI node và các thiết bị trên nhánh chuyển tiếp về đó (hình 2); AI node không camera sống khoảng 4–5 năm, gateway nóng nhất 5,5–6,5 năm.

![Hình 2. Năng lượng radio và MCU của từng thiết bị, Kẻ Gỗ, ρ = 1, mức 1](figures/e3-map.png)

Hình 2, Kẻ Gỗ, ρ = 1, mức 1: mỗi chấm là một thiết bị, màu theo năng lượng radio và MCU một năm, thang log từ xanh nhạt (khoảng 150 J)
tới xanh đậm (khoảng 5 kJ), chấm to là thiết bị từ 400 J trở lên; sao cam là AI node; xám là hồ.

Ở ρ = 5 (Kẻ Gỗ), AI node không camera tốn 23,9 kJ một năm (radio 20,9 kJ), sống 1,2 năm; gateway nóng nhất 22,5 kJ, sống 1,3 năm; camera
0,7 năm. Thiết bị không camera ở xa AI node vẫn như ở ρ = 1.

![Hình 3. Tuổi thọ theo ρ: camera với ba bộ thông số phần nhìn, và thiết bị mạng nóng nhất từ ns-3](figures/e4-life.png)

Hình 3, hai trục log: ngang là ρ từ 0,2 tới 10 người mỗi giờ mỗi camera, dọc là tuổi thọ trên 30 kJ từ 0,2 tới khoảng 30 năm. Ba đường
là thiết bị camera với ba bộ thông số phần nhìn: xanh lá 0,1 W, 1 s mỗi người, không báo nhầm; xanh dương là mặc định (0,3 W, 3 s, 2 lần
báo nhầm mỗi giờ); đỏ 0,5 W, 5 s, 10 lần báo nhầm mỗi giờ. Chấm tròn ở ρ = 1 (ba bản đồ) và ô vuông ở ρ = 5 (Kẻ Gỗ) là AI node nóng nhất
(cam) và gateway nóng nhất (vàng), đều không camera, từ ns-3. Hai vạch chấm là 2 năm và 5 năm.

Luồng nền đi được: ở ρ = 1, 6,8 % lần phát không được ACK, 7,4 % beacon bị lỡ, cả bản đồ Kẻ Gỗ chỉ 5 khung bị bỏ sau 7 lần phát lại trên
258 000 khung, không khung nào bị bỏ vì hàng đợi đầy. Một bản ghi tới AI node sau 7,3 phút (trung vị), 13 phút (95 %), chủ yếu vì liên
kết ít tải chỉ có một ô mỗi phút mà bản ghi cần 6 khung. Ở ρ = 5 lịch có nhiều ô hơn nên bản ghi tới nhanh hơn: 3,5 và 7,3 phút.

## 6. Kiểm mức 1 với mức 0

Trên cùng lịch, năng lượng radio của ns-3 lớn hơn kỳ vọng mức 0 khoảng 2 % tính tổng cả ba bản đồ; theo từng thiết bị, trung vị của tỉ số là
1,03, 90 % thiết bị nằm trong 0,86–1,29 (hình 4). Phần lệch lên đến từ những gì mức 0 không có: lần phát hỏng tốn cả khung lẫn thời gian
chờ ACK, beacon lỡ, khung trùng khi ACK mất. Phần lệch rộng ở thiết bị radio nhỏ (cột bên trái hình 4) là camera: trong một giờ mỗi camera
sinh 0–5 bản ghi tuỳ lần rút Poisson, còn mức 0 lấy kỳ vọng 1. MCU, nền, LoRa khớp mức 0 tới 0,6 %; phần nhìn và thẻ nhớ khớp tổng (0,99
và 0,88: thẻ nhớ chỉ ghi một lần trong giờ mô phỏng).

![Hình 4. Năng lượng radio từng thiết bị: ns-3 so với kỳ vọng mức 0 trên cùng lịch, ba bản đồ, ρ = 1](figures/e2-levels.png)

Hình 4, ba bản đồ, ρ = 1, hai trục log từ khoảng 50 J tới 8 kJ mỗi năm: ngang là kỳ vọng mức 0 trên cùng lịch, dọc là ns-3; màu ô lục
giác là số thiết bị (đậm là nhiều, thang log); đường chéo đứt nét là hai mức bằng nhau. Hai cột bên trái là thiết bị thường: cột ở 66 J
là thiết bị không camera, cột ở 80 J là thiết bị có camera.

So với bản Python đầu tiên ([P0-DEV](P0-DEV-vi.md) mục 6), thiết bị nóng nhất gần như không đổi (6,4–7,4 kJ so với 6,1–7,1 kJ), còn thiết
bị thường tăng từ 202 J lên 358 J vì mô hình mới có nền luôn bật và standby theo datasheet.

## 7. Giới hạn và các mức chi tiết tiếp theo

Theo thứ tự ảnh hưởng tới kết quả:
1. Phần nhìn của camera: công suất, thời gian bật mỗi người, số lần báo nhầm trong rừng (động vật, gió, nắng) cần số đo trên phần cứng
   định dùng. Mức sau: máy trạng thái theo từng khung ảnh (thức, chụp, phát hiện, trích đặc trưng) thay cho một xung.
2. Cặp gateway của `p0_deploy.py` chọn theo suy hao trung bình; cần chọn theo liên kết đo được như mục 3, rồi ghi vai mới vào tệp deploy.
3. Nhiệm vụ pha 1 đang lấy năng lượng của bản đồ phố; khi pha 1 chạy trên bản đồ rừng thì thay bằng `OUT-energy.csv` của `river-bin`.
4. Dựng pha 0 đang tính bằng số đếm; mức sau mô phỏng beacon đo liên kết, báo bảng liên kết về và phát lịch xuống trong ns-3 (K7, L5).
5. Pin: mức sau dùng `GenericBatteryModel` của ns-3 (đường xả, nhiệt độ), cùng API nên không đổi các bộ phận.
6. MAC: trôi đồng hồ và cửa sổ chờ thích nghi, ô dùng chung cho gia nhập và điều khiển, tải theo giờ trong ngày thay cho Poisson đều.
7. Kênh: liên kết trong rừng đổi theo phút và bất đối xứng (Ding 2016); hiện chỉ có shadowing tĩnh và fading khối.
8. AI node: năng lượng đối sánh lúc có truy vấn và giới hạn bộ nhớ B_a.

## 8. Cách chạy

```text
# một lần: dựng ns-3.46 có module wsn-energy (tools/ns3-setup.sh làm cả việc này cho container mới)
bash tools/ns3-setup.sh
# lịch pha 0 và kỳ vọng mức 0 trên lịch
python3 paper/j1/analysis/p0_tsch.py WORK P0DEP P0AI OUT --H 5 --rho 1 --seed 1
# mức 1: một giờ sau 10 phút làm nóng
energy-bg $(cat OUT/<map>-args.txt) --devices=OUT/<map>-devices.csv --cells=OUT/<map>-cells.csv --seconds=3600 --warmup=600 --seed=1 --out=OUT/<map>-rho1
# cả năm, hai mức, so sánh
python3 paper/j1/analysis/energy_year.py OUT/<map>-plan.csv OUT/<map>-rho1-devices.csv OUT/<map>-rho1-summary.txt OUT/year-<map>-rho1
python3 paper/j1/analysis/fig_energy_1203.py SCRATCHPAD
```
