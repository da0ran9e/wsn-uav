---
status: current
updated: 2026-12-01
---
# J1 bản rừng: kênh mặt đất dưới tán và radio tham chiếu

Viết theo chatlog mục 444–445, cho gói S2 và S3 của [SIM-PLAN](SIM-PLAN-vi.md). Nhãn nguồn: [bài] lấy từ Azevedo và Santos 2011 (PDF
người dùng gửi ngày 30/11), [repo] từ ghi chú trong repo, [web] tra ngày 30/11 (đoạn trích tìm kiếm, chưa đọc toàn văn datasheet),
[tính] do tôi tính, [chung] kiến thức chung chưa đối chiếu nguồn.

## 1. Mô hình kênh mặt đất: Azevedo và Santos 2011

Bài đo trong rừng ở đảo Madeira, hai băng 870 MHz và 2,414 GHz, khoảng 30 khu với nhiều loài cây và mật độ khác nhau, hơn 5 000 điểm
đo, ăng-ten đặt khoảng 3 m trên mặt đất (tầm thân cây), khoảng cách tới 90 m, vài khu tới 120–140 m [bài, tr. 4]. Dạng mô hình là
log-normal, đúng dạng mô hình G2G hiện có trong `river-bin`:

PL(d) = PL(d₀) + 10 n log₁₀(d / d₀) + X_σ, với d₀ = 1 m [bài, (8)].

Tham số phụ thuộc mật độ thực vật VD = TD · D, TD là số cây trên m², D là đường kính thân trung bình tính bằng cm [bài, (9)]. Ở 2,414
GHz [bài, (10)–(15)]:
- n = x_n1 · VD + x_n2, với x_n1 = 0,042 (d_m − 40)^0,47 và x_n2 = 0,284 (d_m − 40)^−0,11 + 2;
- PL(d₀) = x_PL1 · VD + x_PL2, với x_PL1 = −0,026 d_m + 0,74 và x_PL2 = 40,1 dB (bằng suy hao không gian tự do ở 1 m);
- σ = 4,4 dB, gần như không đổi theo VD;
- d_m là khoảng cách xa nhất cần mô phỏng, công thức đúng khi d_m ≥ 60 m (dưới 60 m thì lấy 60 m), tới 400 m;
- dưới khoảng 3,4 m dùng suy hao không gian tự do [bài, (16)].

Kiểm trên số liệu không dùng để khớp: chênh trung bình 0,4–2,4 dB; thân cây chắn ngay trước máy phát thêm khoảng 15 dB ở hướng bị
chắn [bài, tr. 9]. VD trong bài trải 0 (cỏ) tới 6 (bạch đàn 0,7 cây/m²) [bài, Bảng II].

Đề xuất dùng mô hình này cho kênh mặt đất (đúng yêu cầu "mô hình có sẵn sát kịch bản nhất, về sau chỉ chỉnh tham số"): giữ dạng
`PairG2gLoss` (log-distance, shadowing tĩnh theo cặp, fading khối), thay số mũ 3,5 và suy hao tham chiếu 40,05 dB bằng n(VD) và
PL(d₀)(VD), σ = 4,4 dB; VD và d_m là hai tham số chỉnh được, d_m = 100 m. Ghi chú bài: [azevedo2011-forest](../../research_notes/literature/papers/azevedo2011-forest.md).

Sửa ngày 30/11 sau khi đọc kỹ Bảng II (mục 1a dưới đây): mặc định VD = 1,5 thay cho VD = 3, cộng thêm suy hao lắp đặt 10 dB.

### 1a. Chỉnh cho rừng tự nhiên và thiết bị thật

VD. Các khu rừng tự nhiên trong Bảng II có 0,02–0,1 cây/m² với thân 28–65 cm, VD 0,7–2,8; VD từ 4,7 trở lên là rừng trồng dày thân nhỏ
[bài, tr. 6]. VD = 3 vì vậy là rừng thông trồng dày, không phải "rừng trung bình". Số liệu cấu trúc rừng của ba khu bản đồ chưa có;
số gần nhất [web, mới đọc đoạn trích của kết quả tìm kiếm]: một bài trên tạp chí ĐH Thái Nguyên ghi một khu rừng lá rộng thường xanh có
505 cây/ha, đường kính trung bình 25,7 cm (chưa kiểm địa điểm), tức VD ≈ 1,3; rừng già Algonquin có tiết diện ngang 30–38 m²/ha, ứng
với VD 1,4–1,8 nếu có 500–800 cây/ha [tính]. Mặc định VD = 1,5 cho cả ba khu, quét 1–3.

Suy hao lắp đặt ΔL. Azevedo đo với dipole và monopole tốt, cao 3 m. Hai số đo với phần cứng 802.15.4 thật trong rừng đều cho suy hao lớn
hơn mô hình: GreenOrbs (TelosB phát 0 dBm, RSSI khoảng −90 dBm ở 50 m, [repo] `liu2013-greenorbs`) lớn hơn khoảng 8 dB so với VD = 2;
Ding và cộng sự 2016 (Sensors 16(7):987, TelosB có ăng-ten ngoài 3 dBi, cao 1,2 m, rừng 0,17–0,25 cây/m²; khớp P = −50,8 − 22,8 log₁₀ d
dBm tới 28 m ở 0 dBm, link gần như mất ngoài 48 m; [repo] `ding2016-forestlink`) lớn hơn 10–14 dB so với VD ≈ 3,4 [tính]. Lấy ΔL = 10 dB cộng vào PL(d₀), quét
5–15 dB. Thiết bị giả định gắn ở độ cao 1–1,5 m (camera nhìn người), gần với độ cao của Ding. Độ chính xác RSSI của CC2420 là ±6 dB, nên
ΔL chỉ là ước lượng thô.

Chỗ lệch với kịch bản: bài đo ở độ cao 3 m. Thiết bị gắn thân cây (cảm biến cháy kiểu Dryad, cảm biến âm thanh) hợp với độ cao này;
camera bẫy ảnh thường đặt thấp hơn nhiều (Kissling 2024 đặt 30–50 cm [repo]) và ở sát đất suy hao lớn hơn. Fading theo thời gian (lá
lay theo gió) bài không tách riêng; giữ Rayleigh khối 100 ms như hiện tại là cách thận trọng.

## 2. Nhu cầu công suất phát trong rừng

Tính với mô hình trên, d_m = 100 m, độ nhạy −100 dBm (giá trị đang dùng trong ns-3), fading Rayleigh, chưa tính shadowing; "đủ" nghĩa
là một khung qua được với xác suất 0,9 (cần dư 9,8 dB so với ngưỡng) [tính]:

| Rừng | n | PL(1 m) | Phát cần cho 100 m | cho 150 m | cho 200 m | Tầm 90 % ở +10 dBm | Tầm 90 % ở 0 dBm |
|---|---|---|---|---|---|---|---|
| thưa, VD = 1 | 2,47 | 38,2 dB | −3 dBm | +2 dBm | +5 dBm | 324 m | 128 m |
| trung bình, VD = 3 | 3,04 | 34,5 dB | +5 dBm | +11 dBm | +14 dBm | 144 m | 68 m |
| dày, VD = 6 | 3,91 | 28,9 dB | +17 dBm | +24 dBm | +29 dBm | 67 m | 37 m |

So với mô hình phố đang dùng (n = 3,5), tầm 50 % ở +10 dBm là 267 m ở rừng trung bình thay vì 90 m: ở tầm thân cây, rừng thưa và rừng
trung bình suy hao ít hơn phố NLoS. Rừng dày thì gần bằng. Hệ quả cho pha 0: với R tính theo tầm truyền (chatlog mục 444), R ở rừng
trung bình có thể lớn hơn 100 m; R phụ thuộc mạnh vào VD và công suất phát.

## 3. Radio đang dùng trong các triển khai thật

| Triển khai | Radio | Băng | Phát | Nguồn |
|---|---|---|---|---|
| GreenOrbs, CitySee | TelosB (CC2420) | 2,4 GHz | tối đa 0 dBm | [repo] `liu2013-greenorbs`, `liu2013-citysee`; công suất [chung] |
| ExScal | XSM (CC1000) | 433 MHz | — | [repo] `arora2005-exscal` |
| Đo UAV của Nekrasov 2019 | XBee3 802.15.4 | 2,4 GHz | tối đa +8 dBm | [repo] `nekrasov2019-aerial154`; công suất [web] |
| Đo kênh rừng của Azevedo 2011 | XBee-PRO | 2,4 GHz | 18 dBm | [bài, tr. 3] |
| Dryad Silvanet | cảm biến cháy, mesh gateway LoRa (STM32WL) | sub-GHz (EU868, US915…) | gateway < 27 dBm | [web] datasheet Dryad, blog ST |
| Mạng camera bẫy ảnh có nối mạng | đa số LoRa; nRF24L01 2,4 GHz là lựa chọn khác | sub-GHz, 2,4 GHz | — | [web] MDPI Electronics 2025, Semtech |

Nhận xét: mạng 2,4 GHz trong rừng có số liệu (GreenOrbs) dùng chip đời cũ 0 dBm; các hệ mới ở rừng (Dryad, camera bẫy ảnh) chuyển sang
LoRa sub-GHz để có tầm xa. Với 802.15.4 ở 2,4 GHz, cần chip có bộ khuếch đại để giữ được cell cỡ 100–150 m trong rừng trung bình.
Một case study của Semtech ghi LoRa đạt 400–500 m trong rừng, Wi-Fi 20–30 m [web].

## 4. Chip 802.15.4 có thể làm radio tham chiếu

| Chip | Phát tối đa | Dòng phát | Dòng thu | Độ nhạy 802.15.4 | Nguồn |
|---|---|---|---|---|---|
| TI CC2652P | +19,5 dBm (PA cao), +10,5 dBm (cấu hình 10 dBm) | 22 mA ở +10 dBm, 85 mA ở +20 dBm, 7,3 mA ở 0 dBm | 6,9 mA | chưa tra | [web] datasheet và trang sản phẩm TI (số đo điều kiện BLE, 2440 MHz) |
| Silicon Labs EFR32MG21 | +20 dBm | 33,8 mA ở +10 dBm, 9,3 mA ở 0 dBm | 9,4 mA (802.15.4) | −104,5 dBm | [web] datasheet SiLabs |
| Nordic nRF52840 | +8 dBm | 16,4 mA ở +8 dBm, 6,4 mA ở 0 dBm (DC/DC 3 V) | 6,26 mA (1 Mbps) | chưa tra | [web] product brief Nordic |
| Digi XBee3 (module) | +8 dBm | 40 mA ở +8 dBm | 17 mA | chưa tra | [web] Mouser (bản tóm tắt của nhà bán) |
| TI CC2420 (TelosB) | 0 dBm | khoảng 17 mA | khoảng 19 mA | khoảng −95 dBm | [chung] |

Đề xuất radio tham chiếu: TI CC2652P ở cấu hình +10 dBm. Lý do: là SoC 802.15.4 có bộ khuếch đại tích hợp, TI giới thiệu cấu hình
+10 dBm cho thiết bị chạy pin cúc áo, dòng phát 22 mA và dòng thu 6,9 mA thấp nhất trong các chip phát được +10 dBm ở bảng trên; khớp
với công suất +10 dBm đang dùng nên tầm truyền và kết quả cũ không đổi. Rừng dày (VD từ khoảng 5) cần +17 dBm trở lên cho cell 100 m,
khi đó dùng cấu hình +20 dBm của cùng chip (85 mA) như một điểm độ nhạy.

Trước khi đưa số vào mô hình năng lượng cần lấy đúng bảng 802.15.4 trong datasheet CC2652P (mục 7.12–7.13), vì các số trên đo ở điều
kiện BLE. Giới hạn pháp lý ở 2,4 GHz thường là 100 mW EIRP (20 dBm) ở châu Âu [chung], nên +10 dBm và +20 dBm đều trong giới hạn.

## 4a. Bán kính cell theo kênh và mật độ (chatlog mục 447)

R đều trên cả bản đồ, R = max(R_L, R_ρ) (`uav-l2/tools/g2g_forest.py`, log `logs/2026-11-30_1530-forest-maps/radius.md`):
- R_L là tầm tin cậy của node mặt đất: khoảng cách mà một khung qua được với xác suất 0,9 dưới fading Rayleigh ở suy hao trung bình,
  phát +10 dBm, độ nhạy −100 dBm;
- R_ρ = √(2 n_min / (3√3 ρ)) là bán kính để một cell có trung bình n_min thiết bị ở mật độ ρ, n_min = 21 (như C4).

| Kênh | R_L | R ở 816/km² | 400/km² | 280/km² |
|---|---|---|---|---|
| VD 1,5, ΔL 10 dB (mặc định) | 106 m | 105 m | 140 m | 170 m |
| VD 1,5, ΔL 5 dB | 165 m | 165 m | 165 m | 170 m |
| VD 1,5, ΔL 15 dB | 68 m | 100 m | 140 m | 170 m |
| VD 3, ΔL 10 dB | 68 m | 100 m | 140 m | 170 m |

Với mặc định, khung từ các cell cùng kênh (7 màu) tới biên cell ở mức −104,6 dBm, sát nền nhiễu −106 dBm, nên cell ít ảnh hưởng nhau. Mật
độ thấp thì R do mật độ quyết định. Cặp gateway cùng kênh giữ cách nhau tới khi khung rơi xuống nền nhiễu (426 m với mặc định).

## 5. Việc tiếp theo

1. Đưa các tham số kênh thành cờ của `river-bin` (số mũ, suy hao tham chiếu, σ, hệ số Rician), mặc định giữ giá trị cũ; Python tính
   n và PL(d₀) từ VD và d_m.
2. `deploy-bin` đang dựng định tuyến bằng ngưỡng khoảng cách cố định 50 m (`--linkRange`); ngưỡng này phải suy ra từ cùng mô hình kênh,
   nếu không kế hoạch pha 0 và kênh lúc chạy không khớp nhau.
3. Mô hình năng lượng radio cho lr-wpan theo dòng điện của CC2652P (S3).

## Nguồn internet

- Azevedo, Santos, "An Empirical Propagation Model for Forest Environments at Tree Trunk Level", IEEE TAP 59(6):2357–2367, 2011, DOI
  10.1109/TAP.2011.2143664 (PDF người dùng gửi).
- [TI CC2652P datasheet](https://www.ti.com/document-viewer/CC2652P/datasheet/GUID-79748924-1F4A-4BD1-8BB3-225FCC651A1E)
- [Silicon Labs EFR32MG21 datasheet](https://WWW.SILABS.COM/documents/public/data-sheets/efr32mg21-datasheet.pdf)
- [Nordic nRF52840 product brief](https://www.rutronik.com/fileadmin/Rutronik/Supplier/Nordic/Micropage_2020/nRF52840_SoC_PB_2.3.pdf)
- [Digi XBee 3 (Mouser)](https://www.mouser.in/new/digi-international/digi-xbee-3-modules)
- [Dryad mesh gateway datasheet](https://www.dryad.net/_files/ugd/072dcb_f9502636716f43c09569ca2bb0e8f3ea.pdf), [blog ST về Silvanet](https://blog.st.com/?p=43695)
- [Mạng camera bẫy ảnh trong rừng, MDPI Electronics 2025](https://www.mdpi.com/2079-9292/14/21/4266), [Semtech, bẫy động vật dùng LoRaWAN](https://www.semtech.com/uploads/customer_stories/LoRa-CS-GreenHouse-Wild_Animal_Capture_Sensor-Case_Study-F.pdf)
- Ding, Sun, Yang, Shang, [Link Investigation of IEEE 802.15.4 Wireless Sensor Networks in Forests](https://europepmc.org/article/PMC/PMC4970038),
  Sensors 16(7):987, 2016, DOI 10.3390/s16070987 (toàn văn lấy qua Europe PMC ngày 30/11; đo TelosB ở ba khu rừng Bắc Kinh).
- [Bài về cấu trúc rừng lá rộng thường xanh, tạp chí ĐH Thái Nguyên](https://jst.tnu.edu.vn/jst/article/download/13001/pdf) (505 cây/ha, 25,73 cm).
- [Wilderness Committee, tóm tắt khảo sát rừng già Algonquin 2025](https://www.wildernesscommittee.org/sites/default/files/2025-12/AlgonquinOGFP7_Summary2025%20%287%29.pdf) (tiết diện ngang 30–38 m²/ha).
