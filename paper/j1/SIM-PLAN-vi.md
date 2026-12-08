---
status: current
updated: 2026-12-08
---
# J1 bản rừng: kế hoạch giả lập và kiểm định bộ ns-3

Viết theo chatlog mục 443, sau khi đọc [OUTLINE](OUTLINE-vi.md), [CONTEXT](CONTEXT-vi.md), [PROBLEMS](PROBLEMS-vi.md),
[STATEMENT](STATEMENT-vi.md) và [PROBLEM-TREE](PROBLEM-TREE-vi.md) bản rừng. Đây là đề xuất để bàn, chưa chạy gì. Phần 1 ghi kịch bản
mới đòi gì ở giả lập; phần 2 là các gói việc phải xây; phần 3 là danh mục kiểm định bộ ns-3 hiện có, kèm những gì rà mã ngày 30/11 đã
thấy; phần 4 là câu cần bạn quyết.

## 1. Kịch bản mới đòi gì ở giả lập

Bộ giả lập hiện tại gồm ba binary ns-3.46 (`deploy-bin`, `pass-bin`, `river-bin`, nguồn ở `uav-coop/examples/coop-deploy.cc`,
`coop-pass.cc`, `uav-coop2/examples/coop2-river.cc`) và lớp Python điều phối, lập kế hoạch, chấm điểm (`uav-l2/tools/mission.py`,
`lm_tour.py`, `l1_rank.py`, `paper/j1/analysis/`). Luồng chạy ở [PIPELINE](../../uav-l2/docs/PIPELINE-vi.md). Bộ này dựng cho bản
ICC: bản đồ tổng hợp có hồ, node cắm điện, kênh G2G kiểu phố, pha 2 với nghi vấn cố định.

| Yêu cầu của bản rừng | Nguồn trong kế hoạch | Bộ giả lập hiện có | Thiếu |
|---|---|---|---|
| Bản đồ rừng thật (Cát Tiên), sông và đầm là lỗ, AI node chỉ ở chỗ trống | OUTLINE VIII.1, STATEMENT III.1 | bản đồ tổng hợp C4; cửa sổ OSM 10 × 10 km chỉ ở mức hình (`analysis/osm_park.py`) | đường từ cửa sổ OSM ra bản đồ ns-3; tập ứng viên AI node |
| Kênh A2G qua tán | OUTLINE IV.5 | bốn chế độ `--lossDb` (0 / 9 / 19,8 / 25,7 dB), đã đối chiếu Weissberger | đủ cho bản chính; biến thể theo góc ngẩng (K1a) để ở độ nhạy |
| Kênh G2G dưới tán | OUTLINE IV.6, STATEMENT 32 | log-distance n = 3,5, shadowing 7,8 dB, Rayleigh khối 100 ms (thống kê phố) | thêm suy hao tán theo khoảng cách; tính lại ngưỡng mật độ để lưới còn liền |
| Thiết bị chạy pin, ngân sách năng lượng, cửa sổ thức | OUTLINE IV.3, PROBLEMS 3.2, STATEMENT 38–39 | `river-bin` ghi thời gian mỗi trạng thái PHY và số frame của từng radio (`-energy.csv`); node thức suốt | mô hình ngủ và thức theo kế hoạch; quy đổi ra năng lượng theo datasheet |
| Mật độ 816 / 400 / 280 và thấp hơn | OUTLINE VIII.9, K10 | `map_gen.py --spacing` có sẵn; chưa chạy | bản đồ và lượt ns-3 ở mật độ thấp |
| Người di chuyển, vết phát hiện thưa, hậu nghiệm theo lúc ghi | STATEMENT 12–14, 42–48 | `b5_phase2.py`, `l1_mission.py`: người đứng yên ở một AI cell | mô hình di chuyển, phát hiện theo cell, hậu nghiệm có thời gian |
| Mục tiêu $T^\star_{90}$ theo cách B (phân vị có trọng số $w_a$) | PROBLEMS 1, STATEMENT 50 | báo trung bình và p90 thô trên các lượt thành công | bộ chấm điểm tính $T^\star_{90}$ chung qua kênh và vị trí người, khoảng tin cậy |
| N ≥ 120 hiện thực cho số định lượng | OUTLINE VIII.1 | C4 có 6–10 seed mỗi ô | thiết kế chiến dịch C5 và ngân sách máy |
| Vá cell bị sót (K15), takeover bán kính thích nghi (K3) | OUTLINE VII.4, VII.6 | takeover cố định 3 hop có trong `river-bin`; bán kính thích nghi chỉ đánh giá ngoại tuyến | cài vào `river-bin` |

## 2. Các gói việc xây giả lập (đề xuất)

Thứ tự theo phụ thuộc. Chi phí ước theo các lần chạy đã có; "máy" là thời gian chạy, chưa tính đọc và viết.

**S0. Dựng lại ns-3.46 trong container và ghi nguồn gốc binary.** Container này không có bản build ns-3; mọi thay đổi mã C++ (S2, S3,
S7) đều cần build. Dựng ns-3.46 với `uav-coop`, `uav-coop2`, ghi commit của repo, phiên bản ns-3, trình biên dịch và cờ build, rồi
chạy lại bộ kiểm hồi quy của C4 (`validate-r500-k8.md`: so từng byte `pass*-runs.csv`, `r*-rf-crit.csv` với CAMP-BIN5). Máy khoảng
30–45 phút build và khoảng 30 phút kiểm. Đây cũng là bước đầu của kiểm định (A1).

**S1. Bản đồ rừng cho ns-3.** Từ cửa sổ Cát Tiên 10 × 10 km (`analysis/osm_park.py` đã có sông, đường mòn, địa hình): sông và đầm
thành lỗ, đặt thiết bị theo mật độ giả định, chia cụm bằng `partition.py`, chạy `deploy-bin` mỗi cụm. Một cửa sổ 100 km² là khoảng 3 800
cell, gần 50 cụm, tức gấp sáu bản đồ k8; một nhiệm vụ trên cả cửa sổ dài gần bằng sức bền UAV. Đề xuất cắt một vùng con 15–25 cụm cho
chiến dịch, giữ cả cửa sổ cho một hai lượt minh hoạ. Tập ứng viên AI node ở chỗ trống cần bản đồ lớp phủ (ví dụ ESA WorldCover 10 m),
OSM không đủ; nếu không tải được thì lấy ngẫu nhiên một tỉ lệ cell làm chỗ trống và nói rõ. Python, vài giờ máy cho deploy.

**S2. Kênh G2G dưới tán.** Thêm vào `PairG2gLoss` (`coop2-river.cc`) một số hạng suy hao tán theo khoảng cách (Weissberger, hoặc một
mô hình đo cho node sát đất nếu tìm được nguồn; repo chưa có). Kiểm bằng phép so tỉ lệ thành công từng cặp đo trong ns-3 với công
thức đóng như đã làm cho A2G. Kéo theo: tính lại khoảng cách nhận G2G, ngưỡng mật độ để lưới cell còn liền, và chọn cặp gateway. Cần
chọn mô hình trước (câu Q2).

**S3. Năng lượng và cửa sổ thức.** Hai mức:
- mức 1, hậu kỳ: từ `-energy.csv` (thời gian mỗi trạng thái PHY, số frame) quy ra năng lượng theo dòng điện CC2420 hoặc CC2520, cộng
  thời gian thức suy ra từ kế hoạch ($W_c$ là hệ quả, PROBLEMS 3.3). Không cần sửa ns-3.
- mức 2, trong ns-3: node ngủ tới đầu cửa sổ thức của mình, gói tới lúc ngủ thì mất. Cần sửa `river-bin` và chạy lại.

Đề xuất làm mức 1 trước; mức 2 chỉ khi ràng buộc năng lượng chặt (câu này PROBLEMS 3.2 còn mở).

**S4. Mật độ thấp (việc K10).** `map_gen.py --spacing 50`, `60` và thưa hơn, kiểm liên thông, deploy, pass, River trên k8. Sau S2 vì
ngưỡng liên thông đổi theo kênh G2G. Máy khoảng 2–3 giờ cho hai mức mật độ, một seed, hai kênh.

**S5. Pha 2 có người di chuyển.** Mở rộng `paper/j1/analysis/b5_phase2.py`: người đi với tốc độ không quá $v^\star$ rồi dừng, mỗi
cell trên đường đi ghi được người với xác suất $p^{\mathrm d}$, báo cáo gồm điểm và lúc ghi, hậu nghiệm ghép tiên nghiệm đều, điểm số
và mô hình di chuyển, chính sách tham lam giải lại khi có báo cáo, xác minh đúng $c^\star$ hiện tại. Chỉ Python, chạy trên kết quả
ns-3 có sẵn. Cần chốt mô hình di chuyển (câu Q4).

**S6. Bộ chấm điểm $T^\star_{90}$ và thiết kế chiến dịch C5.** Chấm theo cách B: lấy mẫu chung $(\omega, c^\star)$, phân vị 0,9 có
khoảng tin cậy bootstrap theo hiện thực mạng; báo kèm trung bình, makespan, tỉ lệ thành công, năng lượng. Thiết kế C5: bản đồ (k8,
k12, k15, vùng con Cát Tiên) × bốn chế độ kênh × phương án × hiện thực mạng. Một lượt pha 1 trên k8 (một seed, một kênh, một tập
critical cell) tốn khoảng 20–50 phút máy theo B4 và B8 của K9; 120 hiện thực cho mọi ô là hàng trăm giờ máy, nên cần chia: 120 hiện thực cho vài ô chính (k8, Cát Tiên, r100),
10–20 cho phần còn lại.

**S7. Cơ chế mới trong `river-bin`.** Vá cell bị sót (K15) và takeover bán kính thích nghi (K3). Sau S0. Mỗi cơ chế cần một lượt kiểm
hồi quy (tắt cơ chế thì kết quả giống từng byte bản cũ).

**S8. Việc cũ còn dở nên gộp vào C5:** cây dùng chung và cân tải 5 seed (K11), 70 job C4 chưa xong (HANDOFF), K9 seed 2.

## 3. Kiểm định bộ ns-3 cho chuẩn bài journal

Mục tiêu: mọi số trong bài tái lập được từ mã có phiên bản, mọi giả định mô hình được nêu và có phép kiểm, và thiết kế thống kê đủ cho
phân vị 0,9. Cột "đã thấy" là kết quả rà mã và log ngày 30/11, chưa chạy gì.

| Mã | Hạng mục | Đã thấy | Việc |
|---|---|---|---|
| A1 | Nguồn gốc binary | CAMP-BIN5 có hash của ba binary (`logs/2026-10-27_1714-campaign4/README.md`) nhưng không ghi commit mã nguồn lúc build. Mã `river-bin` có thể đã đổi sau đó (K11 thêm `--tree`) | S0: dựng lại từ một commit có gắn tag, ghi ns-3 3.46, trình biên dịch, cờ; kiểm từng byte với CAMP-BIN5 |
| A2 | Lỗi đã biết | `river-bin` segfault tất định ở `lmd 4 r500 16`, cụm C10, t = 0 (HANDOFF) | tái hiện và sửa trước C5 |
| A3 | Biến động giữa hai bản binary | dữ liệu khớp surrogate (CAMP-BIN4, thư mục FIX) và B4 (CAMP-BIN5) cho cụm 8 giống từng số nhưng cụm 2 khác hẳn (K9-REPORT mục 3.4) | so hai bản trên cùng đầu vào để biết do mã, do kế hoạch hay do lượt |
| A4 | Kênh A2G | `pass-bin` phát thẳng xuống PHY lr-wpan, Rician K = 2 bốc mỗi gói, có CHECK so đuôi phân bố với công thức đóng; p(d) ns-3 khớp mô hình sai số ≤ 0,003 | đủ; thêm bản hình có nhãn (OUTLINE IV.5) |
| A5 | Kênh G2G | `PairG2gLoss`: shadowing tĩnh theo cặp, thuận nghịch, sinh bằng hàm băm theo mã nhiệm vụ; Rayleigh khối 100 ms; thống kê lấy từ phố đô thị | kiểm tỉ lệ thành công từng cặp với công thức đóng; đổi mô hình theo S2 |
| A6 | PHY, MAC | độ nhạy `-100` dBm theo nghĩa của ns-3 (PER 1 % ở PSDU 20 B, `coop-params.h`), trong khi mô hình phân tích dùng ngưỡng hiệu dụng −101,04 dBm cho PSDU 127 B; `river-bin` không đặt tham số CSMA/CA nên dùng mặc định lr-wpan | ghi bảng tham số PHY, MAC đúng giá trị chạy; kiểm hai ngưỡng khớp nhau; đối chiếu mặc định với chuẩn 802.15.4-2011 |
| A7 | Nhiễu | mỗi số kênh là một `SpectrumChannel`, nên cell cùng màu và cặp gateway cùng kênh gây nhiễu cho nhau; không có nhiễu kênh kề | nêu giả định; nếu cần, đo tỉ lệ va chạm giữa cell cùng màu |
| A8 | Mô phỏng tách theo cụm | mỗi cụm một tiến trình `pass-bin` và `river-bin` riêng, nên River của cụm này không thấy nhiễu từ River cụm kề hay từ UAV đang phát ở cụm sau | ước lượng mức nhiễu bỏ qua (khoảng cách, kênh); hoặc chạy một lượt gộp hai cụm kề để so |
| A9 | Radio đôi ở gateway | node gateway có thêm một thiết bị lr-wpan trên kênh của cặp | nêu là giả định phần cứng; một lượt độ nhạy với một radio chia thời gian |
| A10 | Giới hạn 900 s | cell chưa xong bị cắt ở 900 s (B4 ở 161 AI cell) | báo tỉ lệ bị cắt; nâng giới hạn khi đo phân vị |
| A11 | Năng lượng | đếm thời gian trạng thái PHY và số frame; node thức suốt; chưa quy ra joule | S3 |
| A12 | Ngẫu nhiên và lặp lại | mã nhiệm vụ 100 000 K + 100 S + k + 10⁷ (R − 1) quyết định mọi bốc thăm; trùng mã khi k ≥ 100 hoặc S ≥ 1 000 | đổi công thức trước khi bản đồ lớn hơn 99 cụm (cửa sổ Cát Tiên khoảng 50 cụm vẫn ổn) |
| A13 | Thiết kế thống kê | C4: 6–10 hiện thực mạng mỗi ô, 100 lượt lớp 1 mỗi hiện thực, khoảng tin cậy Student-t qua hiện thực | S6: bootstrap theo hiện thực cho phân vị; số hiện thực đủ cho độ rộng khoảng tin cậy mong muốn |
| A14 | Kiểm hồi quy, công bố mã | `pass-bin` có các CHECK nội bộ; chưa có bộ kiểm chạy được một lệnh; mã chưa có giấy phép và README để công bố cùng bài | một script kiểm (bản đồ nhỏ, so từng byte), README build, chọn giấy phép |

## 4. Câu cần bạn quyết

1. **Q1. Bản đồ đánh giá chính.** Giữ k8, k12, k15 (tổng hợp) và thêm một vùng con Cát Tiên 15–25 cụm, hay đổi hẳn sang các vùng con
   cắt từ bản đồ rừng thật?
2. **Q2. Kênh G2G dưới tán.** Dùng Weissberger cộng vào mô hình hiện tại (có sẵn, nhưng vốn đo cho đường ngang ở độ cao ăng-ten khác),
   hay tôi tra một mô hình đo cho node sát đất trong rừng trước (theo quy tắc mục 328: repo trước, rồi internet)?
3. **Q3. Năng lượng.** Chỉ quy đổi hậu kỳ (mức 1), hay mô phỏng ngủ và thức trong ns-3 (mức 2)?
4. **Q4. Người di chuyển ở pha 2.** Đi ngẫu nhiên, đi thẳng rồi dừng, hay chỉ đứng yên (như B5) cho bản chính?
5. **Q5. Ngân sách máy cho C5.** 120 hiện thực cho vài ô chính và 10–20 cho phần còn lại có được không, và chạy trên container này hay
   chia phiên phụ như C4?
6. **Q6. Bắt đầu từ đâu.** Đề xuất: S0 (dựng ns-3, A1–A3) trước, vì mọi việc ns-3 khác cần nó; song song làm S5, S6 bằng Python trên dữ
   liệu sẵn có. S0 tốn khoảng 1–1,5 giờ máy.

## 5. Quyết định của người dùng (chatlog mục 444)

- Làm S0 trước. Pha 2 (S5), tiên nghiệm và hậu nghiệm để sau; trước mắt hoàn thiện pha 0 và pha 1. Lời nhắn ghi "pha 1 và pha 2",
  nhưng cùng câu nói chưa xét pha 2, nên tôi hiểu là pha 0 và pha 1.
- Đổi sang bản đồ rừng thật, ưu tiên vùng lồi lõm có hồ, đầm.
- Bán kính cell không cố định 100 m. R là ước lượng tầm truyền giữa thiết bị mặt đất, lấy tối thiểu để các cell ít ảnh hưởng nhau về
  đường truyền; nới R theo mật độ mạng để giữ đủ thiết bị trong mỗi cell.
- Kênh mặt đất: nếu sau này chỉ chỉnh tham số thì dùng mô hình có sẵn sát kịch bản nhất.
- Năng lượng: mô phỏng trong ns-3 nếu làm được sát thực tế, vì đây là chỉ số quan trọng ở kịch bản rừng.
- Ngân sách máy dùng tiết kiệm trước.
- Mục 445–447: R đều trên cả bản đồ, chọn theo khảo sát cho giống thực tế, tuỳ chất lượng kênh và mật độ node, không cố giữ 100 m;
  bản đồ S1 là Kẻ Gỗ và Algonquin, đối chứng Cát Tiên khu Bàu Sấu; làm trước ba bước: bản đồ, cờ kênh cho `river-bin`, đo liên kết.

## 6. Đề xuất cho S1–S3 sau các quyết định

### S1. Bản đồ rừng thật và bán kính cell

Quy tắc đề xuất: R = max(R_L, R_ρ).
- R_L là tầm liên kết mặt đất: khoảng cách mà xác suất một khung đi qua còn p_L (ví dụ 0,5) theo mô hình G2G đã chọn.
- R_ρ = √(2 n_min / (3√3 ρ)) là bán kính để một cell lục giác chứa trung bình n_min thiết bị ở mật độ ρ. Với ρ = 816/km² và n_min = 21
  thì R_ρ ≈ 100 m, đúng cỡ bản đồ C4 (trung bình 21 thiết bị mỗi cell); với ρ = 100/km² và n_min = 8 thì R_ρ ≈ 175 m.

Hệ quả cho mã:
- Cell lớn hơn tầm liên kết thì trong cell phải chuyển nhiều chặng về CL. `deploy-bin` đã có cờ `--radius` và `--linkRange` (tầm liên
  kết mặt đất, mặc định 50 m); `river-bin` định tuyến trong cell theo ETX.
- Phía Python lấy R từ hằng `map_gen.R` (41 tệp Python nhập `map_gen`), nên phải đổi thành tham số của bản đồ (ghi trong `map.json`).
- Trần cụm 80 cell nên đổi thành trần diện tích 2,08 km² (đường kính cụm khoảng bằng quãng bay một bản truy vấn, CONTEXT mục 9), tức số
  cell tối đa giảm khi R tăng.
- Đề xuất R đều trên cả bản đồ, lấy theo mật độ trung bình. R đổi theo vùng (dày dọc đường mòn, thưa trong lõi) thì lưới không còn là
  lục giác đều; để sau.

Chọn vùng: cửa sổ Cát Tiên hiện có không có mặt nước (OSM cho 0 %), và `analysis/osm_park.py` mới lấy natural=water, chưa lấy
natural=wetland (đầm, lầy). Đề xuất thêm đầm lầy vào lớp lỗ, quét vài vùng rừng đất thấp có hồ, đầm (ví dụ khu Bàu Sấu của Cát Tiên,
U Minh Thượng, Białowieża), tính độ lồi (diện tích đất chia diện tích bao lồi) và số lỗ nước, rồi chọn. Việc này chỉ tải dữ liệu OSM.

### S2. Kênh mặt đất dưới tán

- Mô hình hiện tại đã đúng dạng mà các bài đo kênh sát đất trong rừng dùng (log-distance, shadowing log-normal, fading); chỉ có tham số
  (số mũ, suy hao tham chiếu, σ) là của phố. Đề xuất giữ dạng, đổi tham số theo một bài đo ở 2,4 GHz với node sát đất trong rừng, và
  đưa các tham số thành cờ dòng lệnh của `river-bin` (mặc định giữ giá trị cũ để kiểm hồi quy).
- Ứng viên sát nhất [internet, chưa đọc toàn văn]: Azevedo và Santos 2011, IEEE TAP 59(6):2357–2367. Mô hình log-normal cho ăng-ten ở
  tầm thân cây, suy hao phụ thuộc mật độ thực vật (mật độ cây nhân đường kính thân trung bình), đo ở 870 MHz và 2,4 GHz; mật độ thực vật
  là tham số chỉnh được về sau. Container không tải được toàn văn (kho của ĐH Madeira chặn bot); báo cáo DTIC AD1009344 và bài Wang 2012
  (IJDSN) cũng bị chặn (HTTP 403).
- Tham số quyết định mật độ và R (tính nhanh): mô hình hiện tại (n = 3,5, phát +10 dBm, độ nhạy −100 dBm, Rayleigh, chưa tính shadowing)
  cho khoảng cách thành công 50 % khoảng 90 m, tức khoảng 21 thiết bị trong tầm ở 816/km². Cộng thêm suy hao tán Weissberger trên cả
  đường thì còn khoảng 36 m, chỉ 3,3 thiết bị trong tầm; muốn 8 thì cần khoảng 2 000 thiết bị/km². Cộng thẳng như vậy là tính trùng một
  phần, vì n = 3,5 đã gồm vật cản; số này chỉ để thấy tham số G2G kéo theo mật độ và R.

### S3. Năng lượng trong ns-3

- ns-3.46 có khung năng lượng (nguồn pin cơ bản, `GenericBatteryModel`) nhưng không có mô hình năng lượng radio cho lr-wpan. PHY lr-wpan
  có trace trạng thái thu phát (`TrxState`), MAC có `SetRxOnWhenIdle` để tắt máy thu khi rảnh.
- Đề xuất: viết `LrWpanRadioEnergyModel` theo khuôn `WifiRadioEnergyModel`, gắn vào trace `TrxState`, dòng điện theo datasheet một radio
  802.15.4 2,4 GHz; nguồn là `GenericBatteryModel`; node ngủ ngoài cửa sổ thức W_c (RxOnWhenIdle tắt, TRX_OFF), cửa sổ suy ra từ kế
  hoạch River. Kiểm: khi node thức suốt, năng lượng của mô hình phải khớp tích thời gian trạng thái nhân dòng điện từ `-energy.csv`.
- Cần chọn radio tham chiếu. Bài đang dùng phát +10 dBm và độ nhạy −100 dBm; CC2420, chip quen dùng trong WSN, chỉ phát tối đa 0 dBm,
  nên phải chọn chip có bộ khuếch đại công suất, hoặc hạ công suất phát (tầm truyền sẽ đổi theo).

## 7. Kết quả S0 (2026-11-30)

Chi tiết ở [log S0](../../logs/2026-11-30_1039-s0-ns3/README.md).
- A1: dựng lại ns-3.46 từ mã hiện tại; chạy lại từ đầu nhiệm vụ k8, kênh r100, seed 1 thì 110 tệp giống CAMP-BIN5 từng byte (bản đồ,
  deploy, tour, pass, kế hoạch River, thời điểm xong của từng critical cell); tệp tóm tắt River chỉ thêm một cột luôn bằng 0. Nguồn gốc
  binary ghi đủ (commit, phiên bản, trình biên dịch, hash).
- A2: lỗi segfault là lỗi của ns-3.46 lr-wpan: radio kẹt ở trạng thái đang nhận khi một yêu cầu chuyển sang phát bị một yêu cầu quay về
  nhận ghi đè. Đã vá (`tools/ns3-patches/lr-wpan-phy-rx-cancel.patch`), cụm hỏng chạy xong, kiểm hồi quy sau vá vẫn giống từng byte.
  Ở ns-3.46 radio kẹt thì khung tới sau đó làm tiến trình chết, nên các lượt C4 không chết gần như chắc không dính lỗi. Lỗi vẫn còn ở
  ns-3.49 và master ngày 30/11; ở đó nó để radio kẹt im lặng (cụm hỏng chỉ xong 1/8 critical cell), bản vá sửa được ở cả hai.
- A3: không phải do binary. Surrogate khớp trên hình học CHORD-T (`--chordTour 0.6,0.8`), còn C4 và K9 chạy CHORD thường.
- Dựng lại ở container mới: `bash tools/ns3-setup.sh OUT_BIN` (tự áp bản vá). Tổng máy của S0 khoảng 40 phút.

## 8. Bản đồ có hồ, đầm và cơ chế pha 0 (2026-11-30, chatlog mục 445)

- Khảo sát 15 khu rừng có hồ, đầm trên thế giới bằng lớp phủ ESA WorldCover và OSM ([bảng](maps-forest/INDEX.md), [log](../../logs/2026-11-30_1225-forest-wet-scan/README.md)).
  Sáu khu có 17–35 % cell là lỗ; đề xuất bản đồ S1 là Kẻ Gỗ và Algonquin, đối chứng là Cát Tiên khu Bàu Sấu (gần như không có lỗ).
- Kênh mặt đất và radio tham chiếu: [SIM-G2G-RADIO](SIM-G2G-RADIO-vi.md).
- Sáu điều bài ICC chưa xét ở pha 0 và năm cơ chế thử nhanh (đo liên kết bằng beacon, cửa sổ thức theo kế hoạch, chọn R cùng số màu kênh
  và công suất, gateway một radio, ứng viên AI node từ lớp phủ): [P0-INSIGHTS](P0-INSIGHTS-vi.md). Thứ tự sửa mô hình giả lập đề xuất ở
  mục 4 của tài liệu đó.

## 9. Bản đồ rừng chạy được trong mission.py (2026-11-30, chatlog mục 447)

- R theo kênh và mật độ ([SIM-G2G-RADIO](SIM-G2G-RADIO-vi.md) mục 4a): VD 1,5, suy hao lắp đặt 10 dB, 816 node/km² cho R = 105 m.
- `mission.py --forest` dựng bản đồ từ cửa sổ rừng (`uav-l2/tools/forest_map.py`); `river-bin` có cờ kênh mặt đất và `--probe`; với cờ
  mặc định, River của k8 giống bản S0 ở 24/24 tệp. Ba bản đồ Kẻ Gỗ, Algonquin, Bàu Sấu (13 cụm mỗi bản đồ) đã qua deploy và tour
  ([log](../../logs/2026-11-30_1530-forest-maps/README.md)).
- Chưa chạy lượt bay và River trên bản đồ rừng: khoảng 40–45 phút máy mỗi bản đồ.
- Mục 448: chưa chạy pha 1 trên bản đồ rừng; hoàn thiện mô hình pha 0 trước theo [P0-MODEL](P0-MODEL-vi.md).

## 10. Đưa các thuật toán pha 0 và pha 2 vào ns-3 (chatlog mục 496)

Mục 496: các thuật toán đã cài mới chạy bằng Python, cần chạy đúng từng bước logic và từng gói tin trong ns-3. Bản Python của dựng cell đã
lấy mất khung theo kênh rừng của ns-3 (cùng bốc bóng mờ), nhưng không có MAC: không có va chạm, chờ kênh, thời gian truyền hay năng lượng
từng khung. Chọn CH phân tán chỉ đếm tin nhắn theo chặng cell.

### 10.1 Hiện trạng

| Thuật toán | Mã Python | Kiểu | Đã có trong ns-3 | Còn thiếu |
|---|---|---|---|---|
| Dựng cell | `p0_cells.py` | phân tán, mọi node cùng chạy | kênh rừng `forest-g2g-loss`, PHY lr-wpan | ứng dụng giao thức trên node (beacon, báo cáo hàng xóm, phát tràn trạng thái liên kết có vá, chọn CL, CGW, bảng định tuyến); MAC CSMA/CA khi chưa có lịch |
| Chọn CH phân tán | `p0_ch.py` | phân tán giữa các cell qua cặp CGW | không | chuyển tiếp theo bảng định tuyến (CL, CGW, CGW bên kia, CL), unicast có ACK, các vòng của giao thức |
| Chia cụm theo trục | `p0_axis.py` | tập trung ở BS | không | gom bảng cell về BS qua LoRa, phát kết quả xuống |
| Chọn AI cell, gán cell phụ thuộc | `p0_aicells3.py`, `p0_aiassign.py` | tập trung ở BS, có MILP | không | gom ETX đo được về BS, phát phép gán xuống |
| Chi phí hợp tác | `p0_aicost.py` | ước lượng giải tích | `energy-bg`: luồng bản ghi trên MAC theo lịch, năng lượng từng bộ phận | nối với phép gán mới và lịch của `p0_tsch.py` |
| Điều khiển xác minh pha 2 | `p2_verify.py` | tập trung ở BS, báo cáo đến dần | `river-bin`, `pass-bin` của uav-coop2 (cụm cũ) | pha 1 trên bản đồ rừng, đường báo cáo AI node, CH, LoRa nhiều chặng, BS; đội 2 bay theo lệnh |
| LoRa | | | ns-3 gốc không có | mô hình LoRa (câu Q2) |

Quy mô Kẻ Gỗ 200: 4971 node, 253 cell. Bản Python của dựng cell gửi khoảng 139 nghìn khung (44,7 nghìn beacon, 5 nghìn báo cáo, 89,4 nghìn
khung phát tràn), mỗi khung quảng bá tới vài chục node nghe; chọn CH khoảng 18,5 nghìn khung unicast.

### 10.2 Cách làm đề xuất

- Mỗi thuật toán phân tán là một ứng dụng ns-3 chạy trên mọi node, gửi gói thật qua PHY lr-wpan và kênh rừng. Lúc dựng mạng chưa có lịch nên
  dùng CSMA/CA không chia khe của lr-wpan; lúc vận hành dùng `slot-mac`.
- Thuật toán tập trung chạy trong ứng dụng của BS: BS chỉ tính khi đã nhận đủ dữ liệu qua gói tin, rồi phát kết quả xuống bằng gói tin.
  Phần tính toán giữ đúng mã Python (BS gọi nó khi mô phỏng tới thời điểm đó) hoặc viết lại bằng C++ (câu Q3).
- Kiểm tương đương logic trước: chạy bản ns-3 với kênh không mất khung, so đầu ra (CL, CGW, bảng định tuyến, cụm, CH) với Python từng byte.
  Sau đó mới bật kênh và MAC thật, rồi so số khung, thời gian xong và năng lượng với ước lượng của Python.
- Ghi từng gói ra tệp (thời điểm, node gửi, node nhận, loại tin, kết quả nhận) để kiểm và vẽ hình từng bước.
- Không sửa lớp nào của ns-3 (mục 451); mô hình mới nằm trong module của repo.

### 10.3 Các bước

| Bước | Việc | Phụ thuộc |
|---|---|---|
| N0 | dựng ns-3.46 với `wsn-energy` và các bản vá (`tools/ns3-setup.sh`), khoảng 40 phút máy | |
| N1 | phần dùng chung: nạp bản đồ rừng (node, năng lực, LoRa), kênh, MAC CSMA/CA, tệp ghi gói | N0 |
| N2 | dựng cell trong ns-3, kiểm tương đương với `p0_cells.py` | N1 |
| N3 | chọn CH phân tán, kiểm với `p0_ch.py` | N2 |
| N4 | LoRa: mô hình, CH gửi bảng cell về BS, BS phát kết quả xuống | N1, Q2 |
| N5 | thuật toán tập trung chạy ở BS: chia cụm theo trục, chọn AI cell, gán cell phụ thuộc | N4, Q3 |
| N6 | chi phí hợp tác: `energy-bg` trên phép gán mới | N5 |
| N7 | pha 2 trong ns-3: cần pha 1 trên bản đồ rừng chạy trong ns-3 trước | N5, pha 1 |

Mỗi bước N2–N5 là vài trăm tới hơn một nghìn dòng C++; đây là ước lượng thô. Thời gian máy của một lượt dựng cell trên Kẻ Gỗ 200 chưa
đo, cỡ vài phút tới vài chục phút.

### 10.4 Câu cần bạn quyết

- Q1. Thứ tự: đề xuất N0, N1, N2 trước và báo cáo kèm hình từng bước, rồi mới sang N3.
- Q2. LoRa: viết một mô hình LoRa điểm tới điểm gọn trong module của repo (thời gian phát theo công thức của Semtech, độ nhạy theo SF, va
  chạm có hiệu ứng bắt, chu kỳ hoạt động 1 %), hay dùng module `lorawan` của nhóm signetlabdei (đầy đủ hơn, nhưng thiết kế cho LoRaWAN
  một chặng tới gateway, phải sửa để CH chuyển tiếp cho nhau).
- Q3. Thuật toán tập trung: BS gọi đúng mã Python hiện có tại thời điểm mô phỏng (giữ nguyên logic, gói tin vẫn mô phỏng đủ), hay viết lại
  bằng C++ (MILP cần thêm bộ giải C++).
- Q4. MAC lúc dựng mạng: CSMA/CA không chia khe của lr-wpan với tham số mặc định theo chuẩn, hay một lịch khởi động trên `slot-mac`.

### 10.5 Quyết định (chatlog mục 497)

- Làm hết N0–N6 rồi mới báo cáo; N7 (pha 2) chờ pha 1 trên bản đồ rừng.
- LoRa dùng module `lorawan` của signetlabdei: dùng PHY, kênh và mô hình nhiễu của module; phần MAC điểm tới điểm cho CH chuyển tiếp nhiều
  chặng và BS viết trong module của repo, không sửa mã của `lorawan`.
- Thuật toán tập trung (chia cụm theo trục, chọn AI cell, gán cell phụ thuộc, chi phí hợp tác) viết lại bằng C++ trong module của repo;
  MILP giải bằng HiGHS, bộ giải mà `scipy.optimize.milp` đang dùng, để bản C++ và bản Python cho cùng nghiệm khi cùng đầu vào.
- MAC lúc dựng mạng là CSMA/CA không chia khe của lr-wpan, tham số mặc định theo chuẩn.
- Kiểm tương đương: mỗi phần C++ chạy lại trên đúng đầu vào mà bản Python dùng và so đầu ra từng byte; phần giao thức trên ns-3 ghi lại
  dữ liệu mỗi node có lúc quyết định, để chạy lại phần tính của bản Python trên đúng dữ liệu đó và so kết quả.
