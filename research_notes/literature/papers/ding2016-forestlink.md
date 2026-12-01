---
status: reference
updated: 2026-12-01
key: ding2016-forestlink
doi: 10.3390/s16070987
title: Link Investigation of IEEE 802.15.4 Wireless Sensor Networks in Forests
authors: X. Ding, G. Sun, G. Yang, X. Shang
venue: Sensors 16(7):987
year: 2016
file: sensors-16-00987.pdf (bản mở của MDPI, CC BY 4.0, tải 2026-12-01); tr. N = trang N trên 22 của PDF
topics: g2g-channel, testbed, deployment
relevance: ★★★
read: full
---
# Ding, Sun, Yang, Shang 2016 · Liên kết 802.15.4 trong rừng

## Tóm tắt một dòng
Đo liên kết TelosB (CC2420, 2,4 GHz, ăng-ten ngoài 3 dBi, cao 1,2 m) ở ba khu rừng quanh Bắc Kinh: RSSI giảm theo khoảng cách nhưng
PRR thì không đều, liên kết gần như mất ngoài 48 m ở 0 dBm, PRR chuyển từ gần 0 lên trên 90 % trong dải RSSI −92 tới −87 dBm, và liên
kết bất đối xứng, thay đổi theo thời gian.

## Vì sao đọc
Đây là số đo thật của liên kết 802.15.4 trong rừng với thiết bị gắn thấp (1,2 m), sát độ cao 1–1,5 m giả định cho camera và cảm biến của
J1. Bài là căn cứ chính của suy hao lắp đặt ΔL = 10 dB cộng vào mô hình Azevedo ([SIM-G2G-RADIO](../../../paper/j1/SIM-G2G-RADIO-vi.md)
mục 1a), và có số liệu về đo liên kết bằng gói dò cho cơ chế M1 của pha 0.

## Bài toán và mô hình
- **[GĐ]** Ba khu rừng trong và quanh Bắc Kinh: Campus 17 cây/100 m², tầng dưới cỏ cao trung bình 40 cm và cây bụi thưa; Bajia 20 cây/100
  m², tầng dưới mỏng cao 23,6 cm; Jiufeng trên sườn núi, 25 cây/100 m², tầng dưới phức tạp (cây bụi, cỏ dại, cành khô, đất trống)
  (tr. 3).
- **[GĐ]** Thiết bị: TelosB (MSP430, CC2420 2,4 GHz) thêm ăng-ten ngoài vô hướng 3 dBi, vỏ nhôm, đặt trên giá cao khoảng 1,2 m; công
  suất phát tối đa 1 mW (tr. 3–4).
- **[GĐ]** Lúc đo trời trung bình 20 °C, gió nhẹ, không người hay vật di động qua khu đo, không có tín hiệu Wi-Fi hay Bluetooth đáng kể
  (tr. 3).
- **[TS]** Thí nghiệm một liên kết: A phát 600 gói dò cách nhau 10 ms, rồi B phát lại 600 gói; hai node cách nhau 4d m với d = 1, …, 12,
  tới 48 m ở Bajia và 36 m ở Campus (giới hạn tầm nhìn của máy đo laser); sáu mức công suất 0, −1, −3, −5, −7, −10 dBm (tham số tx 31,
  27, 23, 19, 15, 11), hai mức −15 và −25 dBm quá yếu nên bỏ (tr. 5).
- **[TS]** Mạng 10 node ở Jiufeng đặt cạnh các thiết bị quan trắc thuỷ văn có sẵn (cách tối đa 0,2 m), liên kết dài nhất 8,85 m, các cặp
  gần như không nhìn thấy nhau; phát 0 dBm, chạy 2 pin AA. Mỗi 2 phút mỗi node phát 10 gói dò cách nhau 50 ms, giữ tối đa 5 hàng xóm có
  PRR tốt nhất và gửi thông tin liên kết về sink qua CTP; chạy 2 giờ giữa tháng 8/2015 (tr. 12–13).

## Định nghĩa và ký hiệu

| Ký hiệu | Nghĩa |
|---|---|
| PRR | số gói nhận đúng trên số gói gửi, tính ở bên nhận (tr. 4) |
| RSSI | mức tín hiệu CC2420 trả về, trung bình 8 symbol, từ −100 tới 0 dBm; dưới −90 dBm khó tách với nhiễu (tr. 4) |
| LQI | tương quan trung bình của 8 symbol đầu một gói nhận đúng, từ 50 tới 110 (tr. 4) |
| Dprr, Drssi, Dlqi | trị tuyệt đối hiệu hai chiều của PRR, RSSI, LQI trên một liên kết (tr. 8–9) |
| P0, n | RSSI ở 1 m và số mũ suy hao trong (1): RSSI(d) = P0 − 10 n log10 d (tr. 11) |
| Corr(ℓ1, ℓ2) | hệ số Pearson giữa PRR theo thời gian của hai liên kết cùng node phát, (3) (tr. 15) |

## Kết quả chính
- **[KQ] Khớp suy hao ở Bajia** (tr. 11–12, Fig. 12). Bình phương tối thiểu theo 10 log10 d. Ở 0 dBm, với d ≤ 28 m: P0 = −50,839 dBm,
  n = 2,277; với mọi mẫu tới 48 m: P0 = −56,359 dBm, n = 1,687. Ở −10 dBm, d ≤ 28 m: P0 = −66,966 dBm, n = 1,654; mọi mẫu: P0 = −70,558
  dBm, n = 1,256. Tác giả bỏ các mẫu xa hơn 28 m vì RSSI ở đó đã sát −90 dBm và không còn đáng tin, và nói các số này không phải mô hình
  dùng chung, chỉ là tham số gần đúng cho mô phỏng (tr. 12).
- **[KQ] PRR theo RSSI có bước chuyển hẹp** (tr. 11, Fig. 10). RSSI trên −87 dBm thì PRR luôn trên 90 %, dưới −92 dBm thì PRR gần 0,
  giữa hai mức thì không đoán được. Theo LQI: trên 96 thì PRR trên 90 %, dưới 96 thì PRR rải từ 0 tới 90 % (tr. 11, Fig. 11).
- **[KQ] PRR không giảm đều theo khoảng cách** (tr. 7, Fig. 4). Ở Bajia, 0 dBm, liên kết 8 m có PRR 42 % trong khi 32 m gần 100 %, dù hai
  node luôn nhìn thấy nhau dưới tán. Không thấy vùng chuyển tiếp (grey region) như các đo đạc ở đất trống (tr. 17).
- **[KQ] Công suất cao hơn không luôn tốt hơn** (tr. 8, Fig. 5). Bajia, 28 m, chiều B-A: PRR 0,23 ở 0 dBm, 0,07 ở −3 dBm, 0,49 ở −5 dBm;
  kết quả lặp lại khi giữ khoảng cách và đổi hướng máy thu. Tác giả đoán công suất cao làm đa đường phức tạp hơn.
- **[KQ] Liên kết bất đối xứng rõ** (tr. 8–9, Fig. 6–7). Ở Bajia PRR chiều B-A dao động mạnh khi chiều A-B gần 100 %; ở Campus liên kết
  gần đối xứng với ba mức công suất cao. Liên kết rất tốt hay rất kém cũng không luôn đối xứng như các bài đo ở đất trống (tr. 18). Tác
  giả đề nghị lấy tích PRR hai chiều làm độ đo của một chặng có ACK (tr. 18).
- **[KQ] Rừng rậm hơn thì nhiều liên kết trung bình** (tr. 14, Fig. 15). Ở Jiufeng, dù liên kết dài nhất chỉ 8,85 m và phát 0 dBm, phần
  lớn PRR nằm trong 50–80 %, chỉ 14 % liên kết có PRR trên 90 %; PRR trung bình của mạng dao động 70–80 % theo thời gian.
- **[KQ] Tương quan giữa các liên kết cùng node phát yếu** (tr. 16, Fig. 19). 91 % cặp có |Corr| dưới 0,6 và 80 % dưới 0,4; có cặp tương
  quan âm. Không suy được chất lượng một liên kết từ liên kết khác của cùng node.
- **[KQ] Cây bụi thưa không làm liên kết xấu đi** (tr. 5, tr. 17). Liên kết ở Campus (nhiều cỏ, cây bụi thưa) tốt và ổn định hơn ở Bajia
  có tầng dưới "sạch".

## Thuật toán
Không có thuật toán mới; quy trình đo ở mục trên.

## Thực nghiệm và số liệu
- **[SỐ]** 0 dBm, RSSI từ 4 m tới 20 m: Bajia −66 xuống −80 dBm, Campus −62 xuống −78 dBm; ngoài 20 m RSSI ở Campus giảm chậm (tr. 5).
- **[SỐ]** Ngoài 48 m ở Bajia và 36 m ở Campus, RSSI gần −90 dBm, ngưỡng độ nhạy tác giả dùng cho CC2420; ở Bajia ngoài 48 m liên kết gần
  như luôn mất ít nhất một chiều (tr. 5).
- **[SỐ]** LQI ở 0 và −1 dBm: Bajia 70–108, Campus 100–108 (tr. 7).
- **[SỐ]** Jiufeng: độ lệch chuẩn của bất đối xứng ở liên kết tốt (PRR từ 90 %) tối đa 15 %, thường dưới 10 %; ở liên kết trung bình
  (55–90 %) ít nhất 10 % (tr. 14).

## Hình tiêu biểu

![PRR theo khoảng cách, hai chiều, bốn mức công suất; trên là Bajia, dưới là Campus (Fig. 4, tr. 7)](figures/ding2016-forestlink-fig4.png)

![PRR theo RSSI ở Bajia (a) và Campus (b): PRR nhảy từ gần 0 lên gần 1 trong dải −92 tới −87 dBm (Fig. 10, tr. 10)](figures/ding2016-forestlink-fig10.png)

![RSSI theo 10 log10 d ở Bajia, 0 dBm (a) và −10 dBm (b); nét liền khớp mọi mẫu, nét đứt chỉ mẫu tới 28 m (Fig. 12, tr. 12)](figures/ding2016-forestlink-fig12.png)

## Trích nguyên văn
- **[TRÍCH]** "When the RSSI is greater than −87 dBm, the PRR is always beyond 90%, indicating a desirable link; when the RSSI is less
  than −92 dBm, the PRR is close to zero" (tr. 11).
- **[TRÍCH]** "It is therefore unreasonable to estimate or compare the link qualities only by the link distance, as theoretical studies
  often do." (tr. 17).

## Liên hệ SigDrop
- **[NX] [KÊNH]** Đổi khớp 0 dBm, d ≤ 28 m sang suy hao giữa hai ăng-ten đẳng hướng (bỏ hai ăng-ten 3 dBi): PL(d) ≈ 56,8 + 22,8 log10 d
  dB. Bài không cho đường kính thân; với 0,20 cây/m² của Bajia và thân giả định 17 cm thì VD khoảng 3,4, và số đo cao hơn mô hình Azevedo
  ở VD đó 10–14 dB trong khoảng 10–28 m [tính]. Kênh mặc định của J1 (VD 1,5 cộng ΔL 10 dB) nằm dưới đường khớp này khoảng 5 dB ở 28 m.
- **[NX] [KÊNH]** Bước chuyển PRR theo RSSI hẹp, khoảng 5 dB quanh độ nhạy, hợp với mô hình nhận theo ngưỡng cộng fading của `river-bin`.
  CC2420 có độ nhạy kém (bài dùng −90 dBm); radio tham chiếu CC2652P của J1 tốt hơn, mô phỏng dùng −100 dBm.
- **[NX] [C]** Bài ủng hộ M1 của pha 0 ([P0-INSIGHTS](../../../paper/j1/P0-INSIGHTS-vi.md)): chất lượng liên kết trong rừng không suy được
  từ khoảng cách, nên trạm gốc phải lập kế hoạch trên liên kết đo được. Mạng Jiufeng cũng đo bằng 10 gói dò mỗi lần, như k = 10 của M1.
- **[NX] [KÊNH]** Mô hình G2G của mô phỏng có shadowing tĩnh và thuận nghịch theo cặp (giả định A5 của SIM-PLAN). Bài cho thấy liên kết
  rừng bất đối xứng và PRR của liên kết trung bình đổi theo phút, nên một lần đo ở pha 0 chỉ là ảnh chụp; cần nêu giả định này, và nếu
  ước lượng liên kết theo từng chiều thì nên dùng tích PRR hai chiều như bài đề nghị.
- **[NX] [ĐV]** Ở rừng rậm (Jiufeng), liên kết chưa tới 9 m mà chỉ 14 % là liên kết tốt ở 0 dBm. Camera đặt thấp trong tầng dưới rậm có thể
  cần ΔL ở đầu trên của dải quét 5–15 dB.

## Hạn chế và câu hỏi mở
- Chỉ một loại radio (CC2420, 0 dBm, ăng-ten ngoài 3 dBi) và một mùa; mạng Jiufeng chỉ chạy 2 giờ.
- Khớp suy hao chỉ có ở Bajia, khoảng cách tới 48 m; bài không tách shadowing tĩnh với biến động theo thời gian và không cho σ.
- Không có đường kính thân, nên không đặt được ba khu vào thang VD của Azevedo mà không giả định.
- RSSI của CC2420 có sai số lớn quanh độ nhạy; các mẫu gần −90 dBm bị bỏ khi khớp, nên n ở khoảng cách lớn có thể bị ước thấp.
