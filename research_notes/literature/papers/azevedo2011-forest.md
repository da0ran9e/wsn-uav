---
status: reference
updated: 2026-11-30
key: azevedo2011-forest
doi: 10.1109/TAP.2011.2143664
title: An Empirical Propagation Model for Forest Environments at Tree Trunk Level
authors: J. A. R. Azevedo, F. E. S. Santos
venue: IEEE TAP 59(6):2357–2367
year: 2011
file: azevedo2011.pdf (người dùng gửi qua chat 2026-11-30); tr. 1 = trang 2357
topics: g2g-channel, testbed
relevance: ★★★
read: full
---
# Azevedo và Santos 2011 · Mô hình suy hao thực nghiệm trong rừng ở tầm thân cây

## Tóm tắt một dòng
Đo hơn 5 000 điểm ở khoảng 30 khu rừng đảo Madeira tại 870 MHz và 2,414 GHz, ăng-ten cao 3 m, rồi lập mô hình log-normal có số mũ và suy hao tham chiếu tuyến tính theo mật độ thực vật VD (số cây trên m² nhân đường kính thân trung bình tính bằng cm), σ = 4,4 dB ở 2,4 GHz.

## Vì sao đọc
Làm kênh mặt đất (G2G) cho bản rừng của J1 (chatlog mục 444–445): cùng dạng log-normal mà `river-bin` đang dùng, tham số chỉnh theo
loại rừng.

## Bài toán và mô hình
- **[GĐ]** Máy phát và máy thu cùng ở trong rừng, cao vài mét, cách nhau tới vài trăm mét; đường truyền chủ yếu đi qua thân và cành
  không lá, vì lá tập trung ở tầng trên (tr. 1).
- **[GĐ]** Dạng log-normal (8): PL(d) = PL(d0) + 10 n log10(d/d0) + X_σ, X_σ là biến Gauss trung bình 0, d0 = 1 m (tr. 2–4).
- **[GĐ]** Thiết bị đo: ở 870 MHz máy phát tín hiệu 10 dBm và hai dipole 1,8 dBi; ở 2,414 GHz máy phát AWM612 27 dBm, monopole
  2,2 dBi bên phát, dipole 1,9 dBi bên thu; ăng-ten cao 3 m, thu bằng máy phân tích phổ (tr. 4).
- **[GĐ]** Mỗi mét một điểm đo, phần lớn tới 90 m, vài khu tới 120–140 m; hơn 5 000 vị trí ở khoảng 30 khu; 20 bộ đo để lập mô hình,
  các bộ còn lại để kiểm. Suy hao đo được gồm cả suy hao không gian tự do (tr. 4).
- **[GĐ]** Mỗi bộ đo được khớp bình phương tối thiểu với khoảng cách xa nhất d_m = 50, 60, 70, 80, 90 m; tham số phụ thuộc d_m. Cột
  50 m bị bỏ khi lập mô hình vì dao động lớn (tr. 4–5).

## Định nghĩa và ký hiệu
| Ký hiệu | Nghĩa |
|---|---|
| VD | mật độ thực vật, (9): VD = TD · D, TD là số cây trên m², D là đường kính thân trung bình tính bằng cm (tr. 4) |
| d_m | khoảng cách xa nhất dùng để khớp, hay xa nhất cần mô phỏng, m (tr. 5–6) |
| n | số mũ suy hao |
| PL(d0) | suy hao ở d0 = 1 m, dB |
| σ | độ lệch chuẩn của X_σ, dB |
| x_n1, x_n2 | hệ số của n theo VD, (10) |
| x_PL1, x_PL2 | hệ số của PL(d0) theo VD, (12) |
| d_M | khoảng cách mà dưới đó dùng suy hao không gian tự do, (16) |

## Kết quả chính
- **[KQ] Số mũ, (10)–(11)** (tr. 5). n = x_n1·VD + x_n2. Ở 2,414 GHz: x_n1 = 0,042 (d_m − 40)^0,47, x_n2 = 0,284 (d_m − 40)^−0,11 + 2;
  ở 870 MHz: x_n1 = 0,044 (d_m − 40)^0,47, x_n2 = 301,1 (d_m − 40)^−2,42 + 2. Đúng khi d_m ≥ 60 m; x_n2 tiến về 2 (không gian tự do)
  khi d_m lớn.
- **[KQ] Suy hao tham chiếu, (12)–(14)** (tr. 5). PL(d0) = x_PL1·VD + x_PL2; x_PL2 gần bằng suy hao không gian tự do ở 1 m: 40,1 dB ở
  2,414 GHz, 31,2 dB ở 870 MHz; x_PL1 = −0,026 d_m + 0,74 ở 2,414 GHz, −0,026 d_m + 0,46 ở 870 MHz. PL(d0) giảm khi VD tăng, bù lại
  n tăng.
- **[KQ] Độ lệch chuẩn, (15)** (tr. 5). σ = 4,4 dB ở 2,414 GHz, 4,8 dB ở 870 MHz, gần như không đổi theo d_m; sai số của cách lấy trung
  bình này là 0,7 dB và 0,6 dB.
- **[KQ] Gần máy phát, (16)** (tr. 6). Dưới d_M = d0 · 10^((PL(d0) − x_PL2)/(20 − 10n)) dùng suy hao không gian tự do; d_M đo được
  trung bình 3,4 m ở 2,414 GHz, 4,6 m ở 870 MHz. Với vùng nhỏ hơn 60 m thì lấy d_m = 60 m khi tính n và PL(d0).
- **[KQ] Dạng theo tần số, (17)** (tr. 8). n = 0,043 (d_m − 40)^0,47 VD + (0,54 f^0,42 − 0,45)(d_m − 40)^−0,15 + 2 và
  PL(d0) = (−0,026 d_m + 0,49 f^0,47) VD cộng suy hao không gian tự do ở 1 m, f tính bằng GHz; đúng tới 400 m và từ 300 MHz tới 30 GHz.
  Ở 2,414 GHz hai hệ số f cho 0,33 và 0,74, khớp (11) và (14).
- **[KQ] Thân cây chắn máy phát** (tr. 8–9, Fig. 12). Thân cây sát máy phát làm hướng bị chắn chịu thêm khoảng 15 dB, nhiều hơn ở gần
  (5 m) hoặc khi cây đứng riêng; máy phát cách thân 1 m thì phần thêm giảm khoảng 10 dB.

## Thuật toán
Không có.

## Thực nghiệm và số liệu
- **[SỐ]** Bảng II (2,414 GHz, d_m = 90 m, tr. 6): cỏ, VD 0: n 2,26, PL(d0) 39,3 dB, σ 3,9 dB; sồi 0,055 cây/m², thân 30 cm, VD 1,7:
  2,66, 35,9 dB, 3,5 dB; thông 0,1 cây/m², 28 cm, VD 2,8: 2,76, 35,8 dB, 4,5 dB; vân sam 0,1 cây/m², 40 cm, VD 4,0: 3,14, 38,0 dB,
  4,5 dB; bạch đàn 0,7 cây/m², 8,5 cm, VD 6,0: 3,72, 30,2 dB, 4,6 dB.
- **[SỐ]** Các khu trong Bảng II có 0,02–0,1 cây/m² (200–1 000 cây/ha) với thân 28–65 cm, VD 0,7–5,0; VD cao nhất là rừng trồng dày
  thân nhỏ: cryptomeria 0,365 cây/m², bạch đàn 0,56–0,7 cây/m² (tr. 6).
- **[SỐ]** Trên 20 khu dùng lập mô hình, sai khác mô hình–đo có độ lệch chuẩn 2,6 dB ở cả hai tần số; ba khu lệch 4–7 dB vì nhiều cây
  quanh máy phát chắn sóng (tr. 8).
- **[SỐ]** Kiểm trên số liệu ngoài: bạch đàn 0,65 cây/m², 9 cm (VD 5,9, d_m 90 m) lệch trung bình 0,4 dB ở 2,414 GHz và 2,4 dB ở
  870 MHz; khu tuyết tùng và thông VD 2,6 rất không đều, có khoảng trống, mô hình vẫn đi qua trung bình (tr. 9, Fig. 13).
- **[SỐ]** Máy thu nấp sau thân cây: mức nhận thấp hơn trung bình khoảng 6 dB, độ lệch chuẩn 5 dB ở 2,414 GHz (25 vị trí) (tr. 8).
- **[SỐ]** Khi tán lá nằm trên đường truyền, suy hao đo được cao hơn mô hình nhiều và phụ thuộc mạnh vào loại lá và vị trí máy phát
  (tr. 10).
- **[SỐ]** Đo sơ bộ bằng XBee-PRO 18 dBm, ăng-ten cao 2,7 m, ở rừng thông 0,075 cây/m², 30 cm và rừng cryptomeria 0,4 cây/m², 14 cm:
  Chen–Kuo khớp khu đầu nhưng không khớp khu sau, Weissberger và FITU-R thì ngược lại (tr. 3–4, Fig. 1).
- **[SỐ]** Ở 15 GHz trên số liệu Chen–Kuo (ăng-ten 1,5 m, 0,043 cây/m², 34 cm), mô hình lệch trung bình −1,6 dB, độ lệch chuẩn 5,6 dB;
  mô hình Chen–Kuo 3,8 dB và 3,1 dB (tr. 9). Ở 1,8 GHz tới 300 m (ăng-ten 3 m và 1,5 m), LITU-R lệch trung bình 7,6 dB, cao hơn mô
  hình của bài (tr. 10).

## Hình tiêu biểu
![Số mũ n theo VD khi khớp tới 90 m, 870 MHz (vòng trắng, nét đứt) và 2,414 GHz (chấm đen, nét liền) (Fig. 5, tr. 7)](figures/azevedo2011-forest-fig5.png)
*Đọc hình:* n tăng gần tuyến tính từ khoảng 2,2 ở VD = 0 lên 3,7 ở VD = 6; ở 2,414 GHz cao hơn 870 MHz khoảng 0,1.

![Suy hao thêm khi thân cây đứng sát máy phát, theo góc quay của máy thu ở 5, 20 và 40 m; nét liền là cây giữa rừng, nét đứt là cây đứng riêng (Fig. 12, tr. 9)](figures/azevedo2011-forest-fig12.png)
*Đọc hình:* hướng bị thân chắn (150°–210°) chịu thêm 12–27 dB; cây giữa rừng chịu ít hơn cây đứng riêng nhờ phản xạ từ cây khác.

![Mô hình so với đo ở hai khu ngoài bộ lập mô hình: (a) bạch đàn VD 5,9, d_m 90 m; (b) tuyết tùng và thông VD 2,6, d_m 100 m (Fig. 13, tr. 9)](figures/azevedo2011-forest-fig13.png)
*Đọc hình:* đường mô hình đi qua giữa đám điểm đo ở cả hai tần số; ở 2,414 GHz suy hao khoảng 100 dB tại 90 m với VD 5,9 và khoảng 93 dB
tại 100 m với VD 2,6.

## Trích nguyên văn
- **[TRÍCH]** "it was found that the signal attenuation is dependent on the vegetation density, defined by the product of the tree
  density and the average diameter of the trunks." (tr. 1)
- **[TRÍCH]** "for transmitters placed near trunks, an additional attenuation of about 15 dB must be considered for obstructed
  directions." (tr. 9)

## Liên hệ SigDrop
- **[NX] [KÊNH]** Dùng làm kênh G2G cho bản rừng ([SIM-G2G-RADIO](../../../paper/j1/SIM-G2G-RADIO-vi.md)): giữ dạng `PairG2gLoss`
  (log-distance, shadowing tĩnh theo cặp, fading khối), thay n = 3,5 và PL(1 m) = 40,05 dB bằng (10)–(14), σ = 4,4 dB; VD và d_m là
  tham số chỉnh được.
- **[NX] [KÊNH]** Rừng tự nhiên trong Bảng II có VD khoảng 0,7–2,8. VD = 3 mà SIM-G2G-RADIO lấy làm mặc định ứng với rừng thông trồng
  dày. Theo cách đếm của bài, rừng tự nhiên có 500–700 cây/ha (đường kính từ 10 cm) và thân trung bình 20–25 cm sẽ có VD khoảng 1–1,75
  (ước lượng của người ghi, chưa có số liệu từng khu).
- **[NX] [KÊNH]** Ăng-ten của bài cao 3 m và là dipole, monopole tốt. Hai số đo với phần cứng WSN thật cho suy hao lớn hơn mô hình 4–11
  dB: GreenOrbs (TelosB 0 dBm, 50 m, RSSI khoảng −90 dBm, [liu2013-greenorbs](liu2013-greenorbs.md)) và Ding và cộng sự 2016 (Sensors
  16(7):987, DOI 10.3390/s16070987: TelosB có ăng-ten ngoài 3 dBi, cao 1,2 m, rừng 0,17–0,25 cây/m²; ở 0 dBm link gần như mất hẳn ngoài
  48 m). Dùng cho node gắn thấp thì cần thêm một số hạng suy hao lắp đặt.
- **[NX] [KÊNH]** σ = 4,4 dB nhỏ hơn 7,8 dB của mô hình phố đang dùng. Phần suy hao do thân cây gần node (sau thân cây thêm 6 dB, thân sát
  máy phát thêm 15 dB) phụ thuộc hướng, có thể mô hình bằng xác suất một cặp bị chắn.
- **[NX] [ĐV]** Đây là nguồn số đo theo loại rừng để biện hộ cho kênh mô phỏng của J1; các bài WSN rừng như GreenOrbs không có số này.

## Hạn chế và câu hỏi mở
- Chỉ đo với ăng-ten cao 3 m (và 2,7 m với XBee); không có số cho node sát đất, nơi phản xạ mặt đất, thảm cỏ và cây bụi làm suy hao
  tăng.
- Khoảng cách đo chủ yếu tới 90 m, cá biệt 140 m; công thức được nói là đúng tới 400 m nhưng phần ngoài 140 m chỉ kiểm bằng một bộ đo
  1,8 GHz của bài khác (tr. 10).
- Rừng ở Madeira, không có rừng nhiệt đới nhiều tầng; bài không nói cây nhỏ cỡ nào thì được đếm vào TD.
- Không tách fading theo thời gian (lá, cành lay theo gió); mỗi điểm là một số đọc của máy phân tích phổ.
