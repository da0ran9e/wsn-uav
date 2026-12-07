---
status: current
updated: 2026-12-06
---
# J1 pha 0: phát triển deploy và chọn AI node (chatlog mục 450)

Báo cáo từng bước theo mục 450, nối tiếp [P0-MODEL](P0-MODEL-vi.md). Hình vẽ bằng `paper/j1/analysis/fig_p0dev_1201.py`, mỗi hình có
bản không chữ và bản `-labelled` trong `figures/` (tiền tố `p0d-`); log ở [logs/2026-12-01_1642-p0-dev](../../logs/2026-12-01_1642-p0-dev/README.md).
Bước ghi chú bài Ding 2016 ở [log riêng](../../logs/2026-12-01_1634-ding-note/README.md) và ghi chú
[ding2016-forestlink](../../research_notes/literature/papers/ding2016-forestlink.md).

## 1. Tour nằm trong chuỗi pha 0 vì kế hoạch pha 1 được tính sẵn, còn UAV không bay ở pha 0

Tour trong chuỗi là kế hoạch bay của pha 1 do trạm gốc tính sẵn, và đứng trước khâu chọn AI cell vì ba chỗ:
- Mục 415 tạm chốt "kế hoạch pha 1 tính sẵn từ pha 0" ([PROBLEMS](PROBLEMS-vi.md) mục 6, [STATEMENT](STATEMENT-vi.md) III.2 ý 10). Vùng
  nhiệm vụ luôn là cả mạng nên trạm gốc tính kế hoạch một lần và lưu phần của mỗi cell tại cell đó; khi có sự cố, một bản tin LoRa vài byte
  đủ để mỗi cell tự tính cửa sổ thức.
- Mục tiêu của (P0) trong STATEMENT V.2 là thời gian tìm người ước lượng qua surrogate River, tức phụ thuộc kế hoạch pha 1. `cc_select.py`
  của K9 tính T1 = max_k(leave_k + T_k) với leave_k lấy từ tour, nên `mission.py --phase0` của mục 448 lập tour trước khi chọn AI cell.
  Hình 1 của [báo cáo 01/12](REPORT-2026-12-01-vi.md) vẽ đúng thứ tự đó.
- `deploy-bin` dựng CL, CH, cặp gateway cùng lúc với đường bay trong cụm, và CH phải cách biên cụm 300 m để đường bay qua CH đủ chỗ.

Như vậy việc chọn AI cell và CH ở pha 0 đang phụ thuộc đường bay. Surrogate River lại khớp trên bản phố (hình học CHORD-T, mục 3 của báo
cáo 01/12), nên phần phụ thuộc này không có nghĩa trên bản đồ rừng. Tôi tách pha 0 khỏi đường bay (hình 1). Pha 0 dựng tổ chức mạng và
chọn AI cell chỉ từ dữ liệu pha 0, còn kế hoạch bay thành khâu đầu của pha 1, nhận AI cell, CL, CH làm đầu vào. Còn giữ hay bỏ tiền đề
"tính sẵn kế hoạch pha 1" và vòng lặp (P0)–(P1) của STATEMENT ý 53 thì cần bạn quyết (mục 5).

![Hình 1. Pha 0 và pha 1 sau khi tách: kế hoạch bay chuyển sang pha 1](figures/p0d-phases-labelled.png)

## 2. `mission.py --phase0` dừng sau deploy, các tệp pha 0 giữ nguyên từng byte

`--phase0` giờ chỉ dựng bản đồ và chạy `deploy-bin`, không lập tour, không ghi `domain-cl.csv` và `plan-opts.json` (hai tệp này là đầu vào
kế hoạch River). Cách cũ còn dùng được bằng `--k9select` khi cần chạy `cc_select.py`. Chạy lại Kẻ Gỗ (`phase0.md`) cho 187 tệp giống
từng byte với lượt ngày 01/12 lúc 07:38, chỉ thiếu `tour.json`, `domain-cl.csv`, `plan-opts.json`.

`deploy-bin` vẫn tính đường bay trong cụm như một sản phẩm phụ (`c<k>-path-s35.csv`, góc bay). Pha 0 không đọc các tệp đó; quy tắc CH không
dùng đường bay ở bước 4 thay cho CH của `deploy-bin`. Bước này không có số liệu để vẽ ngoài hình 1.

## 3. Bỏ đường bay và gán cell trên cả vùng thì cần ít AI cell hơn khoảng một phần ba

`paper/j1/analysis/p0_ai.py` chọn AI cell cho AI node loại b chỉ từ dữ liệu pha 0. Đồ thị cell gồm 919, 907, 913 cell đất có thiết bị; mọi
cặp cell kề đều nối bằng một cặp gateway (STATEMENT III.1.3), kể cả qua biên cụm. Có 12, 5 và 0 cặp yếu, khi hai thiết bị gần nhau nhất xa
hơn tầm tin cậy R_L = 106 m; cặp xa nhất 150 m, tỉ lệ nhận ở suy hao trung bình khoảng 0,77. Với mỗi H, số AI cell nhỏ nhất để mọi cell
cách một AI cell không quá H chặng là bài phủ tập, giải đúng bằng MILP (HiGHS, mỗi bài vài giây, đều tối ưu). Giữ số đó, tôi đổi từng AI
cell sang cell khác nếu môi trường bận nhất nhẹ đi. Mô hình tải giống `bg_load.py` của K9. Ba cách được so (hình 2):
- cả vùng: mỗi cell gán cho AI cell gần nhất ở bất kỳ cụm nào, như STATEMENT V.2;
- theo cụm, tối ưu: cùng bài phủ nhưng từng cụm riêng, như cách gán của K9;
- theo cụm, K9: kết quả `cc_select.py` của mục 449, tìm kiếm cục bộ và chọn giữa m, m + 1, m + 2 AI cell theo thời gian River ước lượng
  từ tour.

| Khu | Cách | H = 3 | 4 | 5 | 6 | 8 | 10 |
|---|---|---|---|---|---|---|---|
| Kẻ Gỗ | cả vùng | 38 | 26 | 19 | 14 | 9 | 7 |
| | theo cụm, tối ưu | 53 | 35 | 30 | 22 | 14 | 13 |
| | theo cụm, K9 | 57 | 39 | 32 | 22 | 14 | 13 |
| Algonquin | cả vùng | 37 | 23 | 17 | 13 | 8 | 6 |
| | theo cụm, tối ưu | 54 | 40 | 27 | 22 | 15 | 13 |
| | theo cụm, K9 | 63 | 47 | 30 | 22 | 15 | 13 |
| Bàu Sấu | cả vùng | 33 | 22 | 15 | 11 | 7 | 5 |
| | theo cụm, tối ưu | 49 | 37 | 25 | 16 | 13 | 13 |
| | theo cụm, K9 | 54 | 39 | 26 | 16 | 13 | 13 |

Với H ≤ 5, kết quả K9 nhiều hơn mức tối ưu theo cụm 1–9 AI cell, do tìm kiếm cục bộ và do tie-break theo thời gian River (phụ thuộc tour)
được phép thêm tới hai AI cell mỗi cụm; tôi chưa tách phần nào do nguyên nhân nào. Từ H = 6 hai cách cho cùng số. Gán trên cả vùng cần ít
hơn 26–43 % AI cell so với gán theo cụm ở cùng H trong khoảng H = 3–6, và ít hơn nữa ở H lớn.

![Hình 2. Số AI cell theo H: gán cả vùng, gán theo cụm tối ưu, kết quả K9 của mục 449](figures/p0d-ai-count-labelled.png)

Ít AI cell thì mỗi AI cell nhận bản ghi của nhiều thiết bị hơn, nên môi trường bận nhất nặng hơn (hình 3). Ở H = 6, gán cả vùng làm môi
trường bận nhất chiếm 0,87–1,0 % thời gian kênh ở ρ = 1, so với 0,74–0,76 % khi gán theo cụm. Gán cả vùng với H = 5 cần 19, 17, 15 AI cell
và môi trường bận nhất 0,61–0,76 %: ít AI cell hơn cách đã chọn ở mục 449 (gán theo cụm, H = 6: 22, 22, 16) mà tải đỉnh không nặng hơn.

![Hình 3. Số AI cell và môi trường bận nhất ở ρ = 1, mỗi điểm một H](figures/p0d-ai-tradeoff-labelled.png)

Tôi đổi mặc định thành gán cả vùng với H = 5. Node chuyển tiếp gánh cả môi trường bận nhất tốn khoảng 8–10 kJ một năm ở ρ = 1 và 42–52 kJ
ở ρ = 5 (cách tính của [log loại b](../../logs/2026-12-01_0738-p0b-forest/README.md)), nên ở ρ = 5 vẫn vượt 2 pin AA. H = 6 bớt thêm 4–5 AI
cell nhưng tải đỉnh tăng 31–46 %; chọn giữa hai mức chờ mô hình năng lượng. Ở H = 5 cụm nào cũng có ít nhất một AI cell, và 21–30 % số cell
gửi bản ghi sang AI cell của cụm khác (hình 4), nên tổ chức mạng phải có cặp gateway qua biên cụm (bước 4).

![Hình 4. AI cell gán cả vùng, H = 5, trên ba bản đồ; nét đen là biên cụm](figures/p0d-ai-map-labelled.png)

Từ mục 464, `p0_ai.py --cells` chọn AI cell trên dữ liệu đo của cấu trúc cell mới (cặp CGW có thật, ETX từng cell); kết quả ở [REVIEW](REVIEW-vi.md) mục 3.4.

## 4. Deploy không dùng đường bay đưa CH về tâm cụm và nối các cụm; quy tắc CL mới lợi ít

`paper/j1/analysis/p0_deploy.py` dựng lại tổ chức mạng pha 0 từ thiết bị và kênh của bản đồ, rồi so với vai của `deploy-bin`. Liên kết lập
theo suy hao trung bình, vì trạm gốc không biết shadowing trừ khi đo như M1. Tỉ lệ nhận tính dưới fading Rayleigh ở +10 dBm, độ nhạy
−100 dBm; chi phí của một liên kết là ETX = 1/tỉ lệ nhận, trong cell lấy đường ETX nhỏ nhất.
- CL: thiết bị có tổng ETX từ các thiết bị khác trong cell nhỏ nhất; `deploy-bin` lấy thiết bị có obs × cpu × comm lớn nhất.
- CH: CL của cell ở tâm cụm (độ lệch tâm theo chặng cell nhỏ nhất, rồi tổng chặng nhỏ nhất); `deploy-bin` lấy thiết bị mạnh nhất cách biên
  cụm 300 m.
- Cặp gateway: mọi cặp cell kề, kể cả qua biên cụm, chọn hai thiết bị có liên kết tốt nhất; `deploy-bin` chỉ dựng trong từng cụm.

| Khu | CL đổi | ETX gom về CL, trung bình cũ / mới | p90 cũ / mới | Độ lệch tâm CH, trung bình cũ / mới | lớn nhất cũ / mới | CH dời (trung vị) | Cặp gateway thêm qua biên cụm |
|---|---|---|---|---|---|---|---|
| Kẻ Gỗ | 871 / 919 | 1,10 / 1,04 | 1,16 / 1,05 | 8,4 / 6,9 | 11 / 10 | 228 m | 239 |
| Algonquin | 872 / 907 | 1,10 / 1,04 | 1,16 / 1,05 | 8,9 / 7,2 | 14 / 10 | 289 m | 302 |
| Bàu Sấu | 872 / 913 | 1,10 / 1,04 | 1,17 / 1,05 | 7,8 / 6,2 | 10 / 8 | 298 m | 301 |

Quy tắc CL mới đổi CL ở hầu hết cell nhưng chi phí gom chỉ giảm khoảng 5 %: với R gần bằng R_L, ở suy hao trung bình gần như thiết bị nào
cũng tới CL bằng một chặng tốt (hình 5, trái). Khác biệt sẽ lớn hơn khi có shadowing, nhưng trạm gốc chỉ biết shadowing qua đo liên kết.
Đặt CH ở tâm cụm làm cell xa nhất gần CH hơn 1,5–1,8 chặng trung bình, nhiều nhất 5 chặng (hình 5, phải; hình 6). Số chặng này là đường
bản tin đánh thức đi từ CH ra cả cụm và đường báo cáo của AI cell về CH.

![Hình 5. Chi phí gom về CL theo quy tắc cũ và mới; độ lệch tâm của CH từng cụm](figures/p0d-deploy-labelled.png)

![Hình 6. Kẻ Gỗ: CH cũ và mới, các cặp gateway qua biên cụm](figures/p0d-deploy-map-labelled.png)

Vai mới mới có trong tệp của `p0_deploy.py`; `deploy-bin` và `river-bin` vẫn dùng vai cũ cho tới khi đưa vai mới vào tệp của deploy (mục 5).

## 5. Tiền đề "kế hoạch pha 1 tính sẵn từ pha 0" đã chốt một chiều (mục 451)

Bạn chọn cách một chiều: pha 0 quyết định không dựa vào đường bay, rồi trạm gốc tính sẵn kế hoạch bay từ kết quả pha 0 và không quay lại
sửa pha 0. Đã sửa [STATEMENT](STATEMENT-vi.md) III.2 ý 10, V.1 ý 53 và V.2 ý 55–59: mục tiêu của (P0) thành số AI node, tải luồng nền là
tiêu chí phụ, thời gian tìm người là mục tiêu của (P1); [PROBLEMS](PROBLEMS-vi.md) mục 6 ghi lại quyết định.

## 6. Mô hình năng lượng pha 0: cần MAC theo lịch, và H = 5 chịu được ρ cao hơn H = 6 khoảng 30–45 % (02/12)

`paper/j1/analysis/p0_energy.py` tính năng lượng một năm của từng thiết bị trên tổ chức mạng của bước 4 và tập AI cell của bước 3
([log](../../logs/2026-12-02_1425-p0-energy/README.md)). Mô hình cũ ở [ENERGY](../../uav-l2/docs/ENERGY-vi.md) tính cho một nhiệm vụ pha 1
từ bộ đếm trạng thái PHY của ns-3; mô hình này tính cho cả năm và theo từng vai, gồm:
- luồng nền: mỗi thiết bị sinh 0,3ρ bản ghi mỗi giờ (30 % thiết bị là camera), bản ghi 528 B đi theo đường ETX nhỏ nhất trong cell và cặp
  gateway giữa các cell tới AI node (CL của AI cell); mỗi chặng tỉ lệ nhận p tốn 1/p lần phát;
- giữ đồng bộ và nghe bản tin đánh thức, ngủ (1 µA), dựng pha 0 12 lần một năm (60 s thức để đo liên kết mỗi lần), 12 nhiệm vụ pha 1 một
  năm (năng lượng theo vai của M2), LoRa của CH.

Radio là CC2652P ở 3 V: phát 22 mA, thu và nghe 6,9 mA [repo]. Có ba cách tổ chức MAC cho luồng nền, đều giữ được thiết bị trong tầm gọi:
- theo lịch kiểu TSCH (IEEE 802.15.4, slot 10 ms theo khuôn mặc định của chuẩn [chung]): mỗi lần phát tốn một slot phát, bên nhận một slot
  thu; trạm gốc cấp cho mỗi liên kết gấp đôi số slot cần, ít nhất một slot mỗi phút, và bên nhận vẫn nghe trong slot trống; đồng bộ và cờ
  đánh thức đi trong beacon, mỗi thiết bị nghe một beacon của nút cha mỗi 30 s;
- cửa sổ chung mỗi giờ như GreenOrbs [repo]: cả mạng cùng thức một cửa sổ đủ cho môi trường bận nhất, gấp đôi;
- nghe định kỳ không đồng bộ kiểu ContikiMAC [chung]: mỗi thiết bị dò kênh 8 lần một giây, bên gửi lặp khung trung bình nửa chu kỳ.

Kết quả ở H = 5, ρ = 1, tính tuổi thọ trên 2 pin AA lithium khoảng 30 kJ ([P0-MODEL](P0-MODEL-vi.md) mục 3):

| MAC | Thiết bị thường (trung vị) | Thiết bị nóng nhất |
|---|---|---|
| theo lịch (TSCH) | 202 J/năm, khoảng 150 năm | 6,1 / 6,2 / 7,1 kJ/năm, 4,9 / 4,9 / 4,2 năm |
| cửa sổ chung mỗi giờ | 8,1–10,1 kJ/năm, 3,0–3,7 năm | 10,1–12,8 kJ/năm, 2,3–3,0 năm |
| nghe định kỳ (LPL) | 3,3 kJ/năm, 9 năm | 29–40 kJ/năm, 0,8–1,0 năm |

Số ba khu theo thứ tự Kẻ Gỗ / Algonquin / Bàu Sấu. Cửa sổ chung bắt cả mạng thức theo nhu cầu của môi trường bận nhất (44–55 s mỗi giờ).
LPL rẻ với thiết bị thường nhưng mỗi lần phát phải lặp khung khoảng 60 ms, nên gateway sát AI cell hết pin trong khoảng một năm. Mô hình
vì vậy dùng MAC theo lịch, đúng với cách trạm gốc đã tính sẵn đường đi ở pha 0 (hình 7).

![Hình 7. Tuổi thọ của thiết bị trung vị và thiết bị nóng nhất với ba cách tổ chức MAC, H = 5, ρ = 1](figures/p0e-mac-labelled.png)

Với MAC theo lịch, thiết bị thường chỉ tốn khoảng 200 J một năm, phần lớn là ngủ và nghe beacon; pin của chúng do phần cảm biến quyết
định, không phải radio. Năng lượng dồn vào AI node (4,7–5,3 kJ trung vị, tối đa 6,1–7,1 kJ) và gateway sát AI cell (tối đa 4,5–5,7 kJ),
vì luồng nền của cả vùng giao cho một AI cell đổ về đó (hình 8, hình 9). CL và gateway ở xa AI cell gần như không tốn thêm.

![Hình 8. Năng lượng một năm theo thành phần, thiết bị trung vị và nóng nhất của từng vai, Kẻ Gỗ](figures/p0e-roles-labelled.png)

![Hình 9. Năng lượng một năm của từng thiết bị ở Kẻ Gỗ: thiết bị nóng tập trung quanh AI cell](figures/p0e-map-labelled.png)

Năng lượng của thiết bị nóng nhất tăng gần tỉ lệ với ρ (hình 10). Giữ thiết bị nóng nhất sống ít nhất 2 năm trên 30 kJ thì ρ tối đa là
2,8 / 2,8 / 2,3 với H = 5 và 2,0 / 1,9 / 1,7 với H = 6; sống 5 năm thì ρ tối đa 1,0 / 1,0 / 0,8 và 0,7 / 0,7 / 0,6. Tôi giữ H = 5: so với
H = 6, H = 5 cần thêm 4–5 AI cell nhưng chịu được ρ cao hơn 30–45 %. Nếu AI node loại b có pin lớn hơn (nó đã là thiết bị riêng có chip
AI), giới hạn chuyển sang gateway sát AI cell; khi đó có thể xoay vai gateway hoặc dùng nhiều cặp gateway cho cạnh cell sát AI cell.

![Hình 10. Năng lượng một năm của thiết bị nóng nhất theo ρ, H = 5 và H = 6, MAC theo lịch](figures/p0e-rho-labelled.png)

Giới hạn của mô hình: tính trên suy hao trung bình, không có shadowing hay biến động theo thời gian (Ding 2016 cho thấy liên kết trong rừng
bất đối xứng và đổi theo phút); thời gian slot và chi phí khởi động radio lấy theo khuôn chuẩn, chưa đo trên CC2652P; chưa có năng lượng xử
lý của AI node và bộ nhớ chứa bản ghi (ở ρ = 1 một AI node nhận khoảng 7 MB bản ghi mỗi ngày, cần giới hạn thời gian lưu cho ràng buộc
B_a); số lần dựng pha 0 và số nhiệm vụ mỗi năm là giả định.

## 7. Việc tiếp theo

1. Kiểm mô hình năng lượng trong ns-3: mô hình năng lượng radio viết trong module của repo, đọc trạng thái PHY qua trace source của lr-wpan,
   không sửa mã ns-3 gốc (quy tắc mục 451). Xong ngày 03/12 thành mô hình đầy đủ: [ENERGY-MODEL](ENERGY-MODEL-vi.md).
2. Ghi vai mới vào tệp của deploy (`c<k>-nodes-s35.csv`, cặp gateway qua biên cụm) để pha 1 dùng; River vẫn chạy theo cụm, cụm nào có AI cell
   thì phát truy vấn tới AI cell đó.
3. Giảm tải cho gateway sát AI cell (xoay vai, nhiều cặp gateway); gateway một radio (M4); chi phí dựng pha 0 (L5, K7).

## 8. Rải mạng và dựng cell theo mục 459–460 (04/12)

Bạn đặt lại bước rải node (chatlog mục 459) và chọn ba chi tiết (mục 460): năng lực hai lớp thiết bị, CL là node năng lực cao nhất trong số
node gần giữa cell, CH do trạm gốc chọn với số cell mỗi cụm gần bằng nhau. Log: [logs/2026-12-04_1105-deploy-new](../../logs/2026-12-04_1105-deploy-new/README.md).
Mã: `uav-l2/tools/forest_map.py` (`--place disc`, `--strong`, `--clusters`), `uav-l2/tools/partition.py` (tâm cụm chỉ ở cell có ứng
viên), [`p0_place.py`](analysis/p0_place.py) (kiểm mesh), [`p0_cells.py`](analysis/p0_cells.py) (dựng cell phân tán),
[`fig_deploy_1204.py`](analysis/fig_deploy_1204.py) (hình). Chế độ cũ của `forest_map.py` vẫn dựng lại đúng từng byte cả ba bản đồ hộp và
ba bản đồ miền mới. Số dưới đây ghi theo thứ tự Kẻ Gỗ / Algonquin / Bàu Sấu.

### 8.1 Bước 1: rải giãn cách gần đều, có vá để mesh không vỡ

Số node N bằng diện tích đất của các cell miền chia cho s², với s = 1000/√ρ là khoảng cách danh định ở mật độ ρ node/km². Mỗi node vẫn
rút đều trên điểm ảnh đất như trước, nhưng lượt nào cách một node đã đặt dưới 0,7 s thì rút lại (rải Poisson-disc theo kiểu đặt lần lượt).
Rải xong thì kiểm mesh trên liên kết tin cậy, tức liên kết có tỉ lệ nhận gói từ 0,9 ở suy hao trung bình (tới 106 m). Ở cell có node bị
tách khỏi phần còn lại của cell, hoặc ở cell không nối được cell nào, chương trình đặt thêm một node chuyển tiếp lên điểm ảnh đất của cell
gần trung điểm của cặp node gần nhất hai bên, miễn là node đó tới được cả hai. Nếu nước ngăn quá rộng, không điểm ảnh nào làm được việc
đó, thì bỏ phần node bị cô lập. Mỗi node mang một chỉ số năng lực: 5 % là node mạnh, chỉ số trong (0,5; 1]; còn lại là node thường,
chỉ số trong (0; 0,5]; lớp và chỉ số rút độc lập với vị trí.

Mesh được coi là nguyên khi đủ ba điều: mọi node liền một đồ thị qua liên kết tin cậy; node của mỗi cell liền nhau qua node cùng cell;
đồ thị cell qua các cặp cell kề có liên kết là liền. Cặp cell kề không có liên kết, chẳng hạn hai bờ một mặt nước, được coi như một lỗ.
Bốn mức mật độ dùng R theo quy tắc của mục 445–447 (R lấy số lớn hơn giữa tầm tin cậy và bán kính chứa trung bình 21 node).

| Mật độ, s, R | Ngẫu nhiên đều: chỗ vỡ (mảnh thừa + cell bị chia) | Gần đều: node chuyển tiếp thêm; node bỏ | Mesh nguyên, gần đều |
|---|---|---|---|
| 816/km², 35 m, 105 m | 0 / 2 / 0 | 0 / 1 / 0; 0 | cả ba |
| 400/km², 50 m, 140 m | 19 / 16 / 8 | 1 / 1 / 0; 0 | cả ba |
| 200/km², 70,7 m, 200 m | 126 / 127 / 122 | 8 / 9 / 4; 21 / 0 / 0 | cả ba |
| 100/km², 100 m, 285 m | 437 / 394 / 365 | 322 / 293 / 286 (khoảng 11 % số node); 48 / 8 / 0 | cả ba |

Ở 816/km², khoảng cách tới node gần nhất của cách rải gần đều thấp nhất 24,5 m, trung vị 27,4 m; rải ngẫu nhiên đều là 0,1–0,2 m và
16,6 m. Hệ số biến thiên của số node mỗi cell giảm từ 0,21–0,23 xuống 0,09–0,12. Ở 100/km², khoảng cách danh định bằng tầm tin cậy nên
phải thêm khoảng 11 % node chuyển tiếp; ở mức này mesh còn nguyên chủ yếu nhờ bước vá. Mức thấp nhất mà rải gần đều tự giữ được mesh,
gần như không cần vá, là 200/km².

![Hình 11. Rải ngẫu nhiên đều và rải gần đều ở 816 và 200 node/km²](figures/n5-place-levels.png)

Hình 11, cùng một ô 600 m ở Kẻ Gỗ. Hàng trên rải ngẫu nhiên đều, hàng dưới rải gần đều; cột trái 816 node/km² (R = 105 m), cột phải
200 node/km² (R = 200 m). Chấm xám là node thường, thoi cam là node mạnh, viền xám là cell; ô này không có node chuyển tiếp nào.

![Hình 12. Mesh ở bốn mức mật độ](figures/n6-mesh-levels.png)

Hình 12. Trái: số chỗ vỡ của cách rải ngẫu nhiên đều ở 816, 400, 200, 100 node/km² (từ trái sang). Phải: số node chuyển tiếp cách rải
gần đều phải thêm trên 1000 node. Cam là Kẻ Gỗ, xanh dương là Algonquin, xanh lá là Bàu Sấu. Trục dọc tuyến tính từ 0 tới 1, logarit
từ 1 trở lên.

### 8.2 Bước 2: node tự biết cell của mình

Mỗi node có tọa độ và biết lưới chung (R, hướng, gốc), nên tự tính được cell (q, r). Ở cả 12 bản đồ gần đều, cell mỗi node tự tính trùng
cell trong tệp bản đồ.

### 8.3 Bước 3: node cùng cell dựng CL, các CGW và bảng định tuyến bằng một thuật toán chung

Mọi node chạy cùng một thuật toán, kênh lấy theo bản đồ: suy hao trung bình, che khuất tĩnh riêng cho từng cặp node (đúng các giá trị
kênh ns-3 rút với cùng seed) và fading Rayleigh theo từng khung.
1. Chào: mỗi node phát 8 beacon. Beacon mang số beacon node phát đã nghe được từ từng láng giềng, nên hai đầu liên kết đều biết cả hai
   chiều. Chất lượng liên kết là tỉ lệ nhận của chiều kém hơn, dùng được khi từ 0,25; chi phí ETX bằng nghịch đảo chất lượng.
2. Trạng thái liên kết: trong cell, mỗi node phát một bản tin gồm năng lực, các liên kết dùng được trong cell và liên kết tốt nhất sang
   từng cell kề. Mỗi node của cell phát lại mỗi bản tin một lần, nên mọi node trong cell có cùng một bức tranh của cell (coi việc lan bản
   tin là tin cậy).
3. CL: trên bức tranh đó, tính đường ít ETX nhất trong cell. CL là node năng lực cao nhất trong số node có ETX trung bình tới các node khác
   không quá 10 % so với node tốt nhất (mục 460); hoà thì lấy id nhỏ hơn.
4. CGW: với mỗi cell kề, lấy liên kết dùng được có chất lượng cao nhất giữa một node của mỗi cell; hoà thì lấy liên kết ngắn hơn (node biết
   tọa độ), rồi tổng năng lực lớn hơn, rồi id nhỏ hơn. Hai cell thấy cùng một tập liên kết với cùng chất lượng và tọa độ, nên chọn trùng
   một cặp.
5. Bảng định tuyến: mỗi node giữ chặng kế tiếp tới CL và tới từng CGW của cell, theo đường ít ETX nhất trong cell.

| Kiểm | 816/km² | 400/km² | 200/km² | 100/km² |
|---|---|---|---|---|
| Cell không liền trên liên kết dùng được | 0 | 0 | 0 | 0 |
| CL là node mạnh | 34 / 37 / 35 % | 24 / 28 / 23 % | 17 / 22 / 17 % | 20 / 18 / 21 % |
| CL cách trọng tâm node của cell, trung vị | 44 / 42 / 43 m | 49 / 50 / 51 m | 66 / 65 / 60 m | 94 / 98 / 92 m |
| Chặng tới CL: nhiều nhất; phần đi thẳng | 2; 98 % | 2; 94–95 % | 2; 82–83 % | 3; 61–63 % |
| Chặng tới CGW: nhiều nhất; phần đi thẳng (mục 462) | 2; 91 % | 2; 78–79 % | 3; 58–59 % | 3–4; 39–40 % |
| Cặp cell kề có CGW | đủ | đủ | 637/642, 642/643, 655/655 | 305/317, 294/297, 307/307 |
| Độ dài liên kết CGW, trung vị | 29 m | 43 m | 62–64 m | 96–101 m |
| Khung mỗi node: chào + trạng thái liên kết | 33 / 33 / 35 | 28 / 28 / 29 | 28 / 28 / 29 | 30 / 30 / 32 |

Cặp cell kề thiếu CGW đều là cặp không có liên kết, thường do nước, và đồ thị cell vẫn liền (mục 8.1). Bản tin trạng thái liên kết dài
trung vị 50–92 byte, vừa một khung. Với 8 beacon, phần lớn liên kết ngắn đạt 8 trên 8, nên ETX trung bình của nhiều node trong cell nằm
trong 10 % so với node tốt nhất. Tập "node gần giữa" vì vậy rộng: CL cách trọng tâm trung vị 43 m ở 816/km², so với 16 m khi chọn thuần
theo ETX và 63 m khi chọn thuần theo năng lực (REVIEW mục 2.4).

![Hình 13. Một cell dựng bằng thuật toán phân tán](figures/n7-cell-build.png)

Hình 13, một cell của Kẻ Gỗ ở 816 node/km² và sáu cell kề. Viền đen đậm là cell đang xét, viền xám là cell kề. Chấm xám là node của cell,
chấm xám nhạt là node của cell kề. Nét đen nối mỗi node với chặng kế tiếp tới CL, vòng đen là CL (ở đây là một node mạnh, thoi cam). Vuông
xanh là CGW, nét xanh là liên kết CGW sang cell kề.

### 8.4 Bước 4: trạm gốc chọn CH trong tập ứng viên

Ứng viên là các node mạnh; chúng báo id, tọa độ và năng lực về trạm gốc. Trạm gốc lấy số cụm K bằng số cell chia trần 2,08 km² làm tròn
lên (13 ở ba mức đầu, 14–15 ở 100/km²) hoặc theo tham số, đặt sức chứa mỗi cụm bằng số cell chia K làm tròn lên, rồi chạy k-medoids có
sức chứa trên đồ thị cell như `partition.py`. Khác ở chỗ tâm cụm chỉ được đặt ở cell có ứng viên (61–72 % số cell). CH là ứng viên năng lực
cao nhất của cell tâm. Từ mục 463, CH chọn trong cell tâm theo bước 6 của thuật toán 1 và kiêm CL của cell đó (mục 8.6).

Ở mọi bản đồ, cụm nào cũng liền, mọi CH là node mạnh và là ứng viên mạnh nhất của cell tâm. Số cell mỗi cụm ở 816/km² là 67–69 / 68–70 /
62–69, ở 400/km² là 35–39 / 33–40 / 35–39, ở 200/km² là 16–20 / 18–20 / 17–19, ở 100/km² là 6–9 / 8–9 / 5–9. CH đồng thời là CL của cell
mình ở 0–7 trên 13 cụm. CH cách trạm gốc 1,3–7,5 km, vẫn là vấn đề LoRa ở [REVIEW](REVIEW-vi.md) mục 2.3 điểm 3.

![Hình 14. Trạm gốc chọn CH](figures/n8-ch-select.png)

Hình 14, Kẻ Gỗ ở 816 node/km². Trái: cell cam nhạt có ít nhất một ứng viên CH, cell xanh lá nhạt không có, ô xám là hồ, viền đen là ranh
giới cụm, sao đen là CH, tam giác là trạm gốc. Phải: số cell của 13 cụm xếp tăng dần, vạch cam là sức chứa 69 cell.

### 8.5 Điểm cần bạn xem

1. Ngưỡng 10 % trên ETX đo bằng 8 beacon cho tập "node gần giữa" khá rộng, CL cách trọng tâm khoảng 43 m. Muốn CL sát giữa hơn thì hạ ngưỡng
   hoặc tăng số beacon, đổi lại tốn thêm khung chào. Mục 463 thêm tiên nghiệm từ mô hình kênh (mục 8.7).
2. CH là ứng viên mạnh nhất của cell tâm nhưng chỉ trùng CL của cell đó ở vài cụm. Có thể ép CL của cell tâm là chính CH, để một node giữ
   cả hai vai. Đã làm ở mục 463 (mục 8.7).
3. Ở 100/km² cần thêm khoảng 11 % node chuyển tiếp, nên mức thấp nhất dùng được với tầm tin cậy 106 m là khoảng 200/km².
4. Các bước sau (chọn AI node, lịch, năng lượng) chưa chuyển sang vai mới; LoRa từ CH về trạm gốc vẫn chờ bạn chọn.

### 8.6 Hai thuật toán chính (mục 461, cập nhật theo mục 463, 465, 466 và 467)

Mục này mô tả bản hiện hành. Từ mục 467 hai thuật toán tách riêng, mỗi thuật toán một luồng: thuật toán 1 dựng cấu trúc trong từng cell,
thuật toán 2 chọn CH trên đầu ra của thuật toán 1 và không cần trạm gốc. Những gì đổi từng đợt và số đo kèm theo nằm ở mục 8.7 (mục 463),
8.8 (mục 465), 8.9 (mục 466), 8.10 và 8.11 (mục 467).

#### Thuật toán 1: dựng cấu trúc cell (phân tán, mọi node chạy cùng một bản)

Luồng: thuật toán chạy một lần sau khi rải, theo ba pha có lịch chung (node có đồng hồ đồng bộ lấy từ GNSS lúc rải): pha chào (bước 2), pha
quảng bá có vá (bước 3), rồi mỗi node tự tính (bước 4–6). Tin chỉ đi giữa các node của một cell, trừ beacon và bản tin hàng xóm mà node ở
cell kề nghe được; không có tin nào tới trạm gốc.

Đầu vào của mỗi node là tọa độ (x, y) và năng lực c của nó, các tham số lưới dùng chung (bán kính R, hướng, gốc), mô hình kênh của vùng
(suy hao trung bình theo khoảng cách, độ lệch shadowing σ, công suất phát, độ nhạy), số beacon chào k = 8, ngưỡng dùng được θ = 0,25,
dung sai ε = 0,1 cho node thường và ε_m = 0,3 cho node mạnh, số láng giềng giữ lại cho mỗi cell kề trong bản tin hàng xóm m = 2. Đầu ra là
một CL cho mỗi cell, một cặp CGW cho mỗi cặp cell kề và bảng định tuyến trong cell của từng node. Mã: [`p0_cells.py`](analysis/p0_cells.py).

1. Nhận cell. Node đổi (x, y) sang tọa độ lục giác (q, r) theo lưới chung, không cần trao đổi tin.
2. Chào. Node phát k beacon ngắn mang id, cell, tọa độ và năng lực, rồi phát hai lần bản tin hàng xóm liệt kê các node của cell mình và
   sáu cell kề mà nó nghe được ít nhất θk lần, kèm số lần nghe; bản tin dài hơn một khung thì người nhận ghép từng khung từ hai lần phát
   (mục 466). Với mỗi cell kề, bản tin chỉ giữ m láng giềng nghe được nhiều nhất, hoà thì lấy node gần hơn (mục 467). Node a biết n_ba
   (số beacon của b mà a nghe được) và chỉ biết n_ab khi nhận được bản tin hàng xóm của b có tên a. Liên kết dùng được khi cả hai đầu biết
   đủ hai số và min(n_ab, n_ba) ≥ θk. Chất lượng liên kết trộn số đếm với giá trị mô hình kênh dự đoán
   cho độ dài d của liên kết, theo kiểu tiên nghiệm Beta: q_ab = (min(n_ab, n_ba) + w·p̄(d)) / (k + w), chi phí ETX = 1 / q_ab. Ở đây p̄(d)
   là xác suất nhận một khung lấy trung bình qua shadowing, w là trọng số của phân bố Beta có cùng trung bình và cùng độ phân tán mà
   shadowing gây ra, chặn trên ở k. Liên kết ngắn gần như chắc chắn tốt nên w chạm trần k. Liên kết dài nằm ở đoạn dốc của đường xác suất
   nhận, shadowing làm kết quả đổi nhiều, nên w nhỏ và ước lượng dựa chủ yếu vào số beacon nghe được (trước khi chặn, w khoảng 9 ở 80 m,
   6 ở 100 m, 2,6 ở 200 m).
3. Trao đổi trạng thái liên kết trong cell. Mỗi node lập một bản tin gồm năng lực, các liên kết dùng được tới node cùng cell kèm chất
   lượng, và với mỗi cell kề là liên kết tốt nhất của nó sang cell đó (xếp theo thứ tự ở bước 5). Một liên kết vào cơ sở dữ liệu của cell
   khi cả hai đầu cùng quảng bá nó. Node phát bản tin của mình. Node nhận một bản tin lần đầu chỉ phát lại khi còn láng giềng cùng cell
   chưa được phủ, tức là không phải node nó đã nghe phát bản tin đó trong lượt, cũng không phải láng giềng của một node như vậy; nó biết ai
   là láng giềng của ai nhờ các bản tin hàng xóm (mục 466; trước đó chỉ xét node đầu tiên nó nghe). Sau lượt quảng bá có tối đa ba vòng
   vá. Node nào biết có một node trong cell (là láng giềng của nó, hay được liệt kê trong các bản tin nó đã có) mà thiếu bản tin của node
   ấy thì phát một khung yêu cầu. Với mỗi bản tin bị thiếu, láng giềng nghe được yêu cầu, có bản tin đó và có liên kết tốt nhất tới người
   yêu cầu sẽ phát lại. Sau bước này mọi node trong cell có cùng một cơ sở dữ liệu liên kết của cell.
4. Bầu CL, mỗi node tự tính. Đồ thị G_c gồm các node của cell và các liên kết dùng được giữa chúng, trọng số ETX. Tính đường ít ETX nhất
   giữa mọi cặp node. Với mỗi node i tới được mọi node khác trong cell, m_i là ETX trung bình từ i tới các node còn lại; m* là m_i nhỏ
   nhất. Tập gần giữa A gồm các node thường có m_i ≤ (1 + ε) m* và các node mạnh có m_i ≤ (1 + ε_m) m* (mục 467: node mạnh được ưu tiên
   làm CL). CL là node năng lực cao nhất trong A, nên có node mạnh trong A thì CL là node mạnh; hoà thì lấy id nhỏ hơn.
5. Chọn CGW, mỗi node tự tính. Với mỗi cell kề c', xét mọi liên kết dùng được (a, b) có a thuộc cell c, b thuộc c'. Liên kết được chọn
   theo thứ tự: chất lượng q cao hơn, ngắn hơn (tính từ tọa độ), tổng năng lực hai đầu lớn hơn, id nhỏ hơn. Khi đó a là CGW của c về phía
   c', b là CGW của c' về phía c. Chất lượng đối xứng, còn tọa độ và năng lực hai bên đều biết, nên cell c' tự tính ra đúng cặp đó, không
   cần thương lượng.
6. Lập bảng định tuyến. Từ đường ít ETX nhất ở bước 4, mỗi node ghi chặng kế tiếp và chi phí tới CL và tới từng CGW của cell, kèm cell kề
   mà CGW đó dẫn sang.

Chi phí, khi khung bị mất đúng theo tỉ lệ nhận của kênh (trung bình 3 miền × 5 seed kênh): mỗi node phát 29 khung ở 816/km², 25 ở 400, 23
ở 200 và 26 ở 100. Trong đó có 8 beacon, 2–3,6 khung bản tin hàng xóm (hai lần phát), 13–17 khung quảng bá và dưới 0,5 khung vá (mục 8.10).
Phần tính là đường ngắn nhất trên đồ thị 20–25 node, vừa sức một MCU.

Tính chất và giả định: kết quả xác định, giống nhau ở mọi node của cell khi cơ sở dữ liệu đã đồng bộ; hai cell kề chọn cùng một cặp CGW;
không cần tin từ trạm gốc. `p0_cells.py --loss` cho bản tin hàng xóm, quảng bá và vá mất khung theo tỉ lệ nhận của kênh; mô phỏng chưa có
xung đột kênh, và beacon chỉ hiện qua số đếm. Ở mọi lần chạy (mục 8.10), mọi node tới được CL và mọi CGW của cell mình. Đường tới CL dài
nhất 2 chặng ở 816 và 400 node/km², 3 ở 200 và 100; đường tới CGW dài nhất 2, 2, 3 và 4 chặng. Ở 816/km² mỗi node giữ trung bình 6,5 dòng
bảng định tuyến.

#### Thuật toán 2: chọn cụm và CH (phân tán giữa các cell, mục 467)

Luồng: thuật toán chạy một lần sau thuật toán 1, khi mọi cell đã có CL, các cặp CGW và bảng định tuyến. Mỗi cell hành động qua CL của nó.
Tin giữa hai cell kề đi qua cặp CGW của chúng, gọi là một chặng cell; tin giữa hai seed đi qua cặp cell biên gần cả hai seed nhất. Các bước
chạy theo vòng của một lịch chung. Không có tin nào tới trạm gốc, không cell nào cần biết cả miền, và mỗi seed chỉ giữ đồ thị của cụm mình.

Đầu vào của mỗi cell là tọa độ lục giác của nó, các cặp CGW (cell kề nào nối được), cờ ứng viên và kích thước cụm mong muốn S. Cell ứng viên
là cell có node mạnh tới được mọi node trong cell; node đó (cột `ch_pick` của thuật toán 1) là CL nếu CL là node mạnh, không thì là node
mạnh mà quy tắc CL ở bước 4 của thuật toán 1 chọn trong các node mạnh. S mặc định là phần nguyên của 2,08 km² chia diện tích cell, tức
72, 40, 20 và 9 cell ở 816, 400, 200 và 100 node/km²; ngưỡng cụm nhỏ là 0,5 S. Đầu ra là cụm của từng cell, cell tâm và CH của từng cụm.
Mã: [`p0_ch.py`](analysis/p0_ch.py), đọc đầu ra của `p0_cells.py`.

1. Vùng. Một lưới lục giác thô có bán kính R·√S, nên một vùng trọn chứa khoảng S cell. Mỗi cell tự biết vùng của mình từ tọa độ tâm cell,
   như node tự biết cell, không cần tin.
2. Bầu seed. Trong mỗi vùng, các cell loang qua cặp CGW giữa các cell cùng vùng để tìm ứng viên gần tâm vùng nhất. Ứng viên bắt đầu loang
   ở vòng bằng khoảng cách của nó tới tâm vùng tính theo bước cell, trừ khi đã nhận được ứng viên tốt hơn; cell chỉ chuyển tiếp khi nhận
   được ứng viên tốt hơn cái đang giữ. Ứng viên thắng thành seed. Vùng bị hồ hay cặp thiếu CGW cắt thành nhiều mảnh thì mỗi mảnh có ứng
   viên được một seed.
3. Lan cụm. Một sóng lan theo chiều rộng từ mọi seed qua cặp CGW. Cell nhận lời mời tới trước (ít chặng hơn, rồi seed có id nhỏ hơn, rồi
   cell gửi có id nhỏ hơn) và qua sóng này biết cụm của từng cell kề. Mỗi cell gửi mục của mình (id, các cặp CGW kèm cụm ở phía bên kia,
   cờ ứng viên) ngược lên cây của sóng, gộp dần trên đường, nên seed giữ đồ thị của cụm mình. Mỗi seed báo kích thước cụm cho seed của
   các cụm kề.
4. Giải tán cụm nhỏ. Theo vòng, cụm có ít hơn 0,5 S cell, kề một cụm khác và nhỏ nhất trong các cụm nhỏ nó kề thì giải tán. Seed của nó
   giao từng cell cho cụm kề gần cell đó nhất, hoà thì cho cụm nhỏ hơn, rồi gửi mục của các cell này tới seed mới; các seed nhận báo lại
   kích thước. Hai cụm kề nhau không giải tán trong cùng một vòng, nên cell nào cũng có cụm để về.
5. Cân bằng. Theo vòng, cụm X có cụm kề Y nhỏ hơn từ 2 cell trở lên thì đề nghị cụm Y nhỏ nhất như vậy nhận tối đa ⌊(|X| − |Y|) / 2⌋
   cell biên. Seed của X chọn từng cell trên đồ thị nó giữ: cell kề Y hoặc kề cell đã chọn, không phải cell seed, bỏ đi không làm X đứt;
   ưu tiên cell có nhiều cặp CGW sang phần Y sẽ có, rồi cell xa seed của X. Cụm đang đề nghị thì từ chối mọi đề nghị, cụm còn lại nhận đề
   nghị của cụm lớn nhất, nên các lần chuyển trong một vòng không dùng chung cụm nào. Hai seed báo lại kích thước. Bước này dừng khi không
   cụm nào đề nghị được; mỗi lần chuyển làm tổng bình phương kích thước giảm, nên luôn dừng.
6. Tâm. Mỗi seed tìm trên đồ thị nó giữ cell ứng viên có tổng số chặng tới các cell của cụm nhỏ nhất, hoà thì giữ chính nó, rồi dời vai
   CH tới cell đó; cụm giữ nguyên. Tuỳ chọn `--iters k` dời seed tới tâm rồi chạy lại bước 3–5, k lần; mặc định 0 vì lợi không đáng chi
   phí (mục 8.11).
7. CH là node mà cell tâm đưa ra (`ch_pick`). CL của cell tâm giữ vai CL, nên khi CL không phải node mạnh thì cell tâm có hai node giữ hai
   vai.

Chi phí: mỗi tin tính theo chặng cell, đổi ra khung bằng ETX trung bình của một chặng cell trên bảng định tuyến (CL tới CGW, liên kết CGW,
CGW tới CL; tin chỉ đi ngang qua một cell thì tốn ít hơn). Tin đi bằng unicast có ACK và phát lại nên không mất. Trung bình 3 miền × 5 seed
kênh, mỗi node phát 4,6 khung ở 816 và 400/km², 4,1 ở 200 và 3,8 ở 100, khoảng một phần sáu chi phí dựng cell (23–29 khung). Bầu seed cần
6–10 vòng, sóng lan 3–7, giải tán cụm nhỏ 1–3, cân bằng 4–26 vòng (mục 8.11).

Tính chất: cell thuộc mảnh có cell ứng viên của đồ thị cặp CGW đều vào một cụm, cell của mảnh không có ứng viên thì không, vì không tới
được CH nào. Cụm nào cũng liền trên đồ thị cặp CGW, mảnh nào có ứng viên cũng có ít nhất một cụm. Các tâm khác nhau, mỗi tâm là cell ứng
viên trong cụm của mình. Khi dừng, không cụm nào dưới 0,5 S cell mà kề cụm khác, và không hai cụm kề nào chênh từ 2 cell trở lên mà cụm lớn
còn cell biên nhả được. Cả 350 trường hợp kiểm ở mục 8.11 đều đạt các tính chất này.

Giới hạn: K không cho trước mà do lưới vùng và ngưỡng cụm nhỏ quyết định, nên cụm trung bình khoảng 0,8 S. Không có trần cứng: khi ứng viên
thưa, cụm lớn hơn S nhiều (bản tập trung cũng vậy, vì K không vượt số ứng viên); ở 100/km², 5 trên 15 lần chạy có một cụm 10 cell (2,11
km²) trong khi S = 9. Cân bằng chỉ giữa hai cụm kề nên kích thước kém đều hơn bản tập trung, và số chặng trung bình tới CH cao hơn 1–9 %.
Mô phỏng chạy theo vòng đồng bộ, chưa có trễ, xung đột kênh hay CL hỏng giữa chừng. Chưa xét tầm LoRa từ CH tới trạm gốc.

#### Bản tập trung của thuật toán 2 (mục 459–466, giữ làm mốc so sánh)

Mục 467 thay bản này bằng bản phân tán ở trên. Mô tả dưới đây giữ lại làm mốc so sánh (mục 8.11); các mục 8.7–8.9 nói về bản này.

Đầu vào: đồ thị cặp CGW của miền, trong đó hai cell nối nhau khi chung cạnh và có cặp CGW (mục 465; trước đó là mọi cặp chung cạnh); tập
cell ứng viên C, tức các cell có ít nhất một node mạnh, vì mỗi node mạnh báo
id, tọa độ và năng lực về trạm gốc; số cụm K, hoặc kích thước cụm S với K = ⌈n / S⌉, n là số cell, mặc định S là phần nguyên của 2,08 km²
chia diện tích cell; seed. Đầu ra: cụm của từng cell và cell tâm của từng cụm, nơi đặt CH. Khoảng cách giữa hai cell là số chặng trên đồ thị
đó, nên đường đi vòng quanh hồ và quanh cặp cell thiếu CGW. Sức chứa mỗi cụm cap = ⌈n / K⌉, sàn ⌊n / K⌋. Mã: `partition.partition` với
tham số `cand` và `cut` (các cặp cell kề không có CGW), gọi từ `p0_cells.py` sau bước 5 của thuật toán 1; trước mục 465 gọi từ
`forest_map.py --strong`, khi chưa có cặp CGW.

Trước bước 1 (mục 466): đồ thị cặp CGW đứt thành nhiều mảnh thì thuật toán chạy riêng từng mảnh. Mảnh có cell ứng viên được ít nhất một
cụm và nhiều nhất một cụm cho mỗi cell ứng viên; các cụm còn lại chia dần, mỗi lần một cụm cho mảnh đang có cụm lớn nhất. Mảnh không có cell
ứng viên thì không có cụm, vì các cell ấy không tới được CH nào. Trong mỗi mảnh, K không vượt số cell ứng viên.

1. Tâm đầu: rút ngẫu nhiên một cell của C làm tâm đầu, rồi lần lượt thêm cell của C xa các tâm đã có nhất (khoảng cách tới tâm gần nhất)
   tới khi đủ K tâm.
2. Lan có sức chứa: mọi cụm lan cùng lúc từ tâm của mình theo số chặng, dùng một hàng đợi ưu tiên chung với khoá là khoảng cách rồi chỉ số
   cụm. Cell thuộc về cụm nào tới nó trước, miễn cụm đó chưa đủ cap cell; vì vậy cụm nào cũng liền.
3. Cell còn sót: cell bị các cụm đầy vây kín thì nhập vào cụm nhỏ nhất kề nó, kể cả khi cụm đó vượt cap.
4. Cân lại: còn cụm vượt cap thì lấy cụm lớn nhất, tìm trên đồ thị kề giữa các cụm cụm gần nhất còn chỗ. Dọc chuỗi cụm từ cụm thừa tới cụm
   thiếu, mỗi cụm chuyển một cell biên sang cụm kế tiếp. Cell được chọn là cell có nhiều cạnh chung nhất với cụm nhận mà bỏ đi không làm
   cụm cho bị đứt đôi, và không phải cell ứng viên cuối cùng của cụm cho (mục 466). Cả chuỗi chỉ được áp dụng khi mọi mắt đều chuyển
   được. Chuỗi gần nhất không đi được thì tìm chuỗi gần nhất chỉ gồm các bước đi được, tức cụm cho có cell biên hợp lệ sang cụm nhận; không
   có chuỗi nào như vậy thì dừng bước này.
5. Nâng cụm nhỏ (mục 463): còn cụm có ít hơn ⌊n / K⌋ cell thì cụm nhỏ nhất kéo một cell về dọc chuỗi cụm từ cụm gần nhất có nhiều hơn
   ⌊n / K⌋ cell, cùng các quy tắc như bước 4. Vì chuỗi áp dụng trọn vẹn hoặc không, dọc đường không cụm nào vượt cap hay xuống dưới sàn;
   mỗi lần kéo thành công làm tổng phần thiếu so với sàn giảm 1, nên bước này luôn dừng.
6. Tâm mới: trong mỗi cụm, tâm mới là cell ứng viên có tổng số chặng (đi trong cụm) tới các cell của cụm nhỏ nhất; cụm không có cell ứng viên
   thì giữ tâm cũ.
7. Lặp bước 2–6 tới khi tâm không đổi, hoặc tới khi bộ tâm quay về một bộ đã gặp (tâm dao động, mục 462). Khi dừng, trả về các cụm của vòng
   cuối cùng tâm tính ở bước 6 trên chính các cụm đó (mục 463). Trần 100 vòng.
8. Trạm gốc báo cho mỗi cell tâm; CH do cell đó chọn theo bước 6 của thuật toán 1.

Tính chất: cụm nào cũng liền trên đồ thị cặp CGW. Mỗi cụm luôn giữ ít nhất một cell ứng viên, nên tâm và CH nằm trong cụm của mình và các
tâm khác nhau. Thuật toán luôn dừng. Khi bước 4 và bước 5 đều làm xong, mỗi cụm có ⌊n / K⌋ hoặc ⌈n / K⌉ cell; điều này đạt ở mọi lần chạy
trên đồ thị thật, dừng sau 3–10 vòng (mục 8.9).

Giới hạn: tải tính bằng số cell, chưa tính số node hay lưu lượng; khoảng cách tính theo số chặng, chưa theo chất lượng liên kết; chưa xét
khoảng cách LoRa từ CH tới trạm gốc; trong cell tâm, CH phải là node mạnh nên thường lệch khỏi giữa cell (mục 8.7). Cân bằng chính xác có
thể không đạt khi một cụm nằm trong túi, chỉ nối với một cụm khác qua những cell mà cụm đó không nhả được; muốn đạt cần dời cả khối cell
(mục 8.9).

### 8.7 Cải tiến nhẹ hai thuật toán (mục 463)

Mục 8.5 và lần chạy của mục 462 cho thấy năm chỗ nên sửa trong phạm vi một lần cải tiến nhẹ. ETX đo bằng 8 beacon còn thô, nên tập gần giữa
khá rộng. Mỗi bản tin trạng thái liên kết được cả cell phát lại, nên mỗi node tốn thêm khoảng n_c khung. Chi phí chào chưa tính danh sách
láng giềng mà node phải gửi để hai đầu liên kết biết cả hai số đếm. Cân bằng tải mới có chặn trên: ở Bàu Sấu 816/km² cụm nhỏ nhất có 62 cell
trong khi sức chứa là 69. CH chỉ trùng CL của cell tâm ở 0–7 trên 13 cụm, nên cell tâm có hai node giữ hai vai. Các thay đổi:

1. Ước lượng liên kết có tiên nghiệm từ mô hình kênh (bước 2 của thuật toán 1). Đã thử trọng số cố định 0, 4, 8 beacon (trung bình lấy ở suy
   hao trung bình) và trọng số tính theo độ phân tán của shadowing; cách sau làm mặc định (`--prior auto`).
2. Phát lại bản tin theo vùng phủ (bước 3), dùng hiểu biết hai chặng từ bản tin hàng xóm (`--flood cover`, mặc định).
3. Tính bản tin hàng xóm vào chi phí chào: mỗi node một bản tin ⌈(8 + 3m) / 100⌉ khung, m là số láng giềng nghe được ít nhất θk lần.
4. Gộp CH với CL ở cell tâm (bước 6 của thuật toán 1). Tệp mới `<map>-ch.csv` ghi CH của từng cụm.
5. Nâng cụm nhỏ (bước 5 của thuật toán 2). Khi dừng, thuật toán trả về tâm tính lại trên các cụm cuối thay cho bộ tâm đã dựng ra các cụm như ở
   mục 462: bước 4 và 5 có thể dời cell tâm cũ sang cụm khác, còn tâm tính lại luôn nằm trong cụm. Chế độ cũ của `partition.py` (không có tập
   ứng viên) không chạy bước 5 và vẫn dựng lại đúng từng byte 6 bản đồ cũ.

Để đánh giá, `p0_cells.py` đo thêm chi phí gom thật. ETX thật của một liên kết là 1 chia xác suất nhận của kênh (có shadowing tĩnh). Chi phí
gom của một node là trung bình, qua các node khác của cell, của tổng ETX thật dọc đường đã lập tới node đó; chi phí này được chia cho chi phí
của node tốt nhất khi biết kênh thật, nên tỉ số 1 là tối ưu. Tỉ số được tính cho CL và cho node giữa nhất theo ước lượng (bỏ qua năng lực),
để tách sai số ước lượng khỏi phần nhường cho năng lực trong dung sai ε. Bảng dưới lấy khoảng giá trị qua ba miền, mũi tên nối trước và sau
cải tiến ([log](../../logs/2026-12-04_1538-algo-improve/README.md)).

| Mật độ (node/km²) | Sai số ETX tương đối, p90 | Node giữa nhất theo ước lượng, tỉ số p90 | CL, tỉ số trung vị | CH kiêm CL ở cell tâm, tỉ số trung vị | Khung mỗi node, mọi node phát lại → theo vùng phủ | Số cell mỗi cụm Kẻ Gỗ, Algonquin, Bàu Sấu |
|---|---|---|---|---|---|---|
| 816 | 0,28 → 0,17 | 1,03 → 1,02 | 1,04 → 1,04 | 1,07–1,12 | 36–38 → 19–20 | 67–69, 68–70, 62–69 → 68–69, 69–70, 68–69 (cap 69, 70, 69) |
| 400 | 0,38–0,39 → 0,26 | 1,05 → 1,04 | 1,04–1,05 → 1,04–1,05 | 1,12–1,20 | 30 → 22–23 | 35–39, 33–40, 35–39 → 38–39, 39–40, 38–39 (cap 39, 40, 39) |
| 200 | 0,49 → 0,37–0,38 | 1,07–1,08 → 1,05–1,06 | 1,07–1,08 → 1,06 | 1,11–1,27 | 29–30 → 27–28 | 16–20, 18–20, 17–19 → 19–20, 19–20, 18–19 (cap 20, 20, 19) |
| 100 | 0,54–0,56 → 0,48 | 1,10–1,12 → 1,09 | 1,08–1,10 → 1,08–1,09 | 1,15–1,26 | 31–33 → 30–32 | 6–9, 8–9, 5–9 → 8–9, 8–9, 8–9 (cap 9, 9, 9) |

Tiên nghiệm cố định có lợi ở mật độ cao, nhưng ở 100/km² trọng số 8 làm sai số p90 tăng từ khoảng 0,56 lên 0,67. Liên kết ở mật độ này dài,
nằm ở đoạn dốc của đường xác suất nhận, nên giá trị trung bình của mô hình đoán kém. Trọng số theo shadowing tốt nhất hoặc gần tốt nhất ở cả
bốn mức: sai số p90 giảm khoảng 35–40 % ở 816 và 400/km², 23 % ở 200 và 13 % ở 100 (hình 16, trái). Ước lượng tốt hơn nhưng chọn CL gần như
không đổi: tỉ số trung vị của CL vẫn 1,04–1,09, vì dung sai ε = 10 % rộng hơn sai số ước lượng. Phần cải thiện thấy ở node giữa nhất theo
ước lượng, p90 giảm 0,01–0,03. Cặp CGW gần như không đổi.

Gộp CH với CL có giá ở cell tâm: chi phí gom của CL mới cao hơn node tốt nhất 7–27 % ở trung vị, p90 tới 54 %, vì node mạnh ít (5 %, khoảng
một node mỗi cell ở 816/km²) và thường không nằm giữa cell. Chi phí này chỉ tăng ở cell tâm, tức một trên khoảng 69 cell của cụm ở 816/km².
Đổi lại, một node giữ cả hai vai, cụm không cần chặng từ CL tới CH, và vai CL của cell tâm nằm trên node có pin lớn. Nếu sau này thấy giá này
đáng kể thì trạm gốc có thể ưu tiên cell ứng viên có node mạnh gần giữa cell, khi cell báo kèm m_i của node mạnh.

Phát lại theo vùng phủ giảm số khung mỗi node từ 36–38 xuống 19–20 ở 816/km², khoảng một phần tư ở 400/km², còn ở 200 và 100/km² chỉ bớt
1–3 khung vì cell thưa, node xếp gần thành chuỗi nên gần như node nào cũng phải phát lại (hình 16, phải). Lần thử đầu cho node chỉ dựa vào
bản tin hàng xóm của bên gửi thì thiếu node ở cả 12 bản đồ, vì bản tin đó chỉ cho một chiều của liên kết; node nhận phải dùng thêm bản tin
của chính láng giềng để biết đủ hai chiều. Sau khi sửa, mô phỏng kiểm được mọi bản tin tới đủ mọi node ở cả 12 bản đồ. Bước nâng cụm cho mỗi
cụm ⌊n / K⌋ hoặc ⌈n / K⌉ cell ở cả 12 bản đồ, số vòng 3–10 thay cho 3–14 (hình 15).

Kiểm hồi quy: chạy `p0_cells.py` mới với `--prior 0 --flood all` trên bản đồ của mục 462 cho cặp CGW trùng từng byte, CL và bảng định
tuyến trùng ở mọi cell không phải cell tâm; chế độ cũ của `forest_map.py` dựng lại đúng từng byte 3 bản đồ hộp vuông và 3 bản đồ theo
lưu vực.

![Hình 15. Chọn CH sau bước nâng cụm](figures/n9-ch-lift.png)

Hình 15. Trái: Kẻ Gỗ ở 816 node/km² sau bước nâng cụm; cell cam nhạt có ứng viên CH, cell xanh lá nhạt không có, ô xám là hồ, viền đen là
ranh giới 13 cụm, sao đen là CH (kiêm CL của cell tâm), tam giác là trạm gốc. Phải: mỗi cặp vạch là một bản đồ, xếp theo miền (Kẻ Gỗ,
Algonquin, Bàu Sấu từ trái sang) và trong mỗi miền theo mật độ 816, 400, 200, 100 node/km²; vạch chạy từ kích thước cụm nhỏ nhất tới lớn
nhất, chia cho sức chứa; vạch xám là trước bước nâng cụm, vạch đen là sau; đường cam là sức chứa (tỉ số 1), trục dọc từ 0,5 tới 1, vạch chia
cách 0,1.

![Hình 16. Tiên nghiệm kênh và phát lại theo vùng phủ](figures/n10-prior-flood.png)

Hình 16. Trục ngang của cả hai đồ thị là mật độ 816, 400, 200, 100 node/km² từ trái sang. Trái: phân vị 90 % của sai số tương đối giữa ETX
ước lượng và ETX thật trên các liên kết dùng được trong cell, trung bình ba miền; ba đường xám từ nhạt tới đậm là tiên nghiệm cố định 0, 4,
8 beacon, đường cam là tiên nghiệm theo shadowing; trục dọc từ 0, vạch lưới cách 0,1. Phải: số khung mỗi node phát khi dựng cell (beacon,
bản tin hàng xóm, bản tin trạng thái liên kết); đường xám khi mọi node phát lại, đường xanh khi phát lại theo vùng phủ; trục dọc từ 0, vạch
lưới cách 5 khung.

### 8.8 Chọn CH trên đồ thị cặp CGW (mục 465)

Lỗi: thuật toán 2 chạy trong `forest_map.py`, trước khi các cell dựng cặp CGW, nên coi mọi cặp cell chung cạnh đều nối được. Ở mật độ thấp có
cặp cell kề không có liên kết dùng được nào, nên không có CGW. Ở Kẻ Gỗ 100/km² (13 cặp như vậy), cụm 10 và cụm 15 mỗi cụm có một cell bị cắt
khỏi phần còn lại trên đồ thị cặp CGW, nên dữ liệu của cell đó phải đi ra ngoài cụm mới về được CH. Phép kiểm liền cụm trong `p0_cells.py`
cũng tính trên lưới cell nên không bắt được lỗi này.

Cách sửa: trạm gốc chọn CH sau khi cell đã dựng, nên dùng được đồ thị cặp CGW. `partition.partition` nhận thêm tập `cut` gồm các cặp cell kề
không có CGW; khoảng cách, bước lan, cụm kề nhau và phép kiểm "bỏ cell đi mà cụm không đứt" đều chỉ đi qua cặp có CGW. `p0_cells.py` gọi nó
sau bước 5, với cùng tập ứng viên, số cụm và seed như `forest_map.py`, rồi ghi `<map>-clusters.csv`. Cụm của `forest_map.py` chỉ còn dùng để
chia tệp node (và vì thế đánh số node). `p0_ai.py --cells` đọc cụm mới. Phép kiểm liền cụm tính trên đồ thị cặp CGW.

Kiểm ([log](../../logs/2026-12-05_0256-ch-cgw/README.md)): môi trường mới dựng lại đúng từng byte 24 bản đồ và đầu ra dựng cell của mục 463.
Sau khi sửa, `forest_map.py` ở mọi chế độ cho 970 tệp giống từng byte bản cũ; ở 816 và 400/km², nơi mọi cặp cell kề đều có CGW, tệp cell,
CGW, CH và bảng định tuyến của `p0_cells.py` giống từng byte; `p0_ai.py` không có `--cells` cho 156 tệp giống từng byte.

| Bản đồ | Cặp cell kề không có CGW | Cụm đứt trên đồ thị CGW, trước → sau | Cell khác cụm so với trước | Số vòng | Số cell mỗi cụm (sức chứa) |
|---|---|---|---|---|---|
| Kẻ Gỗ, Algonquin, Bàu Sấu ở 816 và 400/km² | 0 | 0 → 0 | 0 | 4–10 | ⌊n/K⌋ hoặc ⌈n/K⌉ |
| Kẻ Gỗ 200/km² | 4 | 0 → 0 | 59 trên 253 | 6 | 19–20 (20) |
| Algonquin 200/km² | 1 | 0 → 0 | 12 trên 254 | 6 | 19–20 (20) |
| Bàu Sấu 200/km² | 0 | 0 → 0 | 0 | 6 | 18–19 (19) |
| Kẻ Gỗ 100/km² | 13 | 2 → 0 | 94 trên 128 | 8 | 8–9 (9) |
| Algonquin 100/km² | 3 | 0 → 0 | 76 trên 125 | 4 | 8–9 (9) |
| Bàu Sấu 100/km² | 0 | 0 → 0 | 0 | 3 | 8–9 (9) |

Ở mọi bản đồ, mọi cụm liền trên đồ thị cặp CGW, mọi CH là node mạnh nằm trong cụm của mình, kích thước cụm vẫn là ⌊n/K⌋ hoặc ⌈n/K⌉. Bản đồ
nào thiếu cặp CGW thì khoảng cách đổi, nên tâm đầu và bước lan đổi theo: cả cách chia cụm đổi, kể cả ở ba bản đồ trước đó không có cụm đứt.
Cột "cell khác cụm" đếm cell mang số cụm khác bản cũ, nên chỉ cho biết cách chia đã đổi nhiều hay ít. Chọn AI node làm lại trên các cụm mới ở
[REVIEW](REVIEW-vi.md) mục 3.5.

![Hình 18. Chọn CH trên đồ thị cặp CGW](figures/n11-ch-cgw.png)

Hình 18. Kẻ Gỗ ở 100 node/km²; trái là cụm chia trên lưới cell (trước), phải là cụm chia trên đồ thị cặp CGW có thật (sau). Mỗi cụm một màu
nhạt (cụm kề nhau khác màu), ô xám là hồ, viền đen là ranh giới cụm, nét cam đậm trên cạnh chung là cặp cell kề không có CGW, cell gạch chéo
đen là mảnh nhỏ của một cụm bị đứt trên đồ thị cặp CGW (bên trái có hai cell như vậy, bên phải không còn), sao đen là CH.

### 8.9 Các trường hợp đã kiểm và insight (mục 466)

Bạn yêu cầu cải tiến tiếp hai thuật toán tới khi chạy ổn và kiểm các trường hợp có thể xảy ra (mục 466). Thay đổi đã nằm trong mô tả ở mục
8.6. Mỗi thay đổi đều gắn với một trường hợp đã làm thuật toán hỏng trong lần kiểm ([log](../../logs/2026-12-05_0312-p0-cases/README.md)).

Trong mô phỏng, node giờ được đánh số theo cell và tọa độ, không theo cụm của `forest_map.py`. Trước đây shadowing tĩnh băm theo số node,
nên đổi thuật toán chọn CH cũng đổi kênh của thuật toán dựng cell (4 trên 24 bản đồ đổi cách chia tệp sau khi sửa bước cân lại). Nay đầu ra
dựng cell không phụ thuộc thuật toán chọn CH. `p0_cells.py` ghi thêm `<map>-nodes.csv` làm bảng số node cho các bước sau. Chế độ cũ của
`forest_map.py` (hộp, miền) vẫn dựng lại đúng từng byte.

| Thuật toán | Trường hợp | Cách xử lý | Kết quả kiểm |
|---|---|---|---|
| Dựng cell | Kênh khác: 5 seed × 12 bản đồ, không và có mất khung | (bình thường) | 120 lần chạy: không cell nào bị chia, không node nào mất đường tới CL hay CGW, đồ thị cặp CGW luôn liền, mọi cụm đúng kích thước |
| Dựng cell | Mất bản tin hàng xóm | gửi hai lần, ghép từng khung; liên kết chỉ dùng khi cả hai đầu biết đủ hai số đếm | 20–30 % liên kết yếu bị loại, không cell nào bị chia; gửi một lần thì 44–62 % bị loại, 1–3 cell bị chia, tới 62 node mất đường (tổng ba bản đồ cùng mật độ) |
| Dựng cell | Mất bản tin quảng bá | phát lại theo vùng phủ tính trên mọi node đã nghe, rồi tối đa ba vòng vá | không node nào thiếu bản tin, không cell nào có hai node tính ra CL khác nhau, không node nào nhận sai CGW; không vá thì ở 816/km² có khoảng 10 % node thiếu bản tin và 823 trên 2685 cell (ba bản đồ) có node tính ra CL khác nhau |
| Dựng cell | Cell bị chia: liên kết dùng được không nối hết node | CL chọn trong các node tới được mọi node khác (không có thì trong mọi node); node không tới được CL được đếm và báo | không xảy ra khi bản tin hàng xóm gửi hai lần; trường hợp dựng tay cho đúng hành vi |
| Dựng cell | Cell một, hai, ba node | CL là node duy nhất hoặc chọn theo năng lực | trường hợp dựng tay đúng; bản đồ thật có ít nhất 9–12 node mỗi cell |
| Dựng cell | CL hỏng sau khi dựng | các node bầu lại trên cơ sở dữ liệu sẵn có, không cần trao đổi thêm | CL là điểm cắt (bỏ đi thì phần còn lại đứt) ở 1 cell trong 120 lần chạy |
| Dựng cell | CGW hỏng | dùng liên kết kế tiếp theo cùng thứ tự | ít nhất 97 % cặp cell kề có liên kết dự phòng không chung node với cặp CGW (100 % ở 816/km²) |
| Chọn CH | Seed khởi tạo khác (10 seed) | (bình thường) | 120/120 đạt mọi kiểm |
| Chọn CH | K giảm nửa, tăng gấp đôi | (bình thường) | 24/24 |
| Chọn CH | Node mạnh 0,1–10 %, có khi ít cell ứng viên hơn K | K không vượt số cell ứng viên; không lấy cell ứng viên cuối cùng của một cụm | trước sửa: 48/144 hỏng (hai cụm chung tâm, tâm ngoài cụm, lỗi khi không có ứng viên); sau sửa: mọi bất biến cấu trúc đạt, 7/144 lệch kích thước, đều ở 0,1–1 % |
| Chọn CH | Đồ thị cặp CGW thưa hay đứt: cắt ngẫu nhiên 10–30 % cặp | chạy riêng từng mảnh; mảnh không có cell ứng viên thì không có cụm | trước sửa: 68/108 lỗi (KeyError, treo), 7 lệch kích thước; sau sửa: không lỗi, 9/108 lệch kích thước |
| Cả hai | Trường hợp nhỏ dựng tay: 3 cell, K lớn hơn số ứng viên, đồ thị đứt có mảnh không ứng viên, không có ứng viên nào | như trên | 11/11 đúng như mô tả |

Các kiểm "lệch kích thước" còn lại đều là đồ thị bị cắt nhân tạo hoặc node mạnh thưa cực độ. Ở đó có cụm nằm trong túi, chỉ nối với một cụm
khác qua những cell mà cụm đó không nhả được (nhả thì cụm đứt hoặc tụt dưới sàn), nên chuyển từng cell không đủ. Trên đồ thị thật, kích
thước luôn là ⌊n/K⌋ hoặc ⌈n/K⌉.

Insight của hai thuật toán:

1. Mọi quyết định trong cell (CL, CGW, bảng định tuyến, CH trong cell tâm) là hàm xác định của cơ sở dữ liệu chung, của tọa độ và năng lực,
   nên không cần thương lượng hay bầu nhiều vòng. Toàn bộ độ tin cậy dồn vào một việc: phát tán trạng thái liên kết sao cho mọi node trong
   cell có cùng cơ sở dữ liệu.
2. Quy tắc "liên kết chỉ dùng khi cả hai đầu biết đủ hai số đếm và cùng quảng bá" khiến mất bản tin hàng xóm chỉ làm bớt liên kết, không làm
   lệch cơ sở dữ liệu. Mất khung tác động như một ngưỡng chặt hơn, loại 20–30 % liên kết yếu mà không làm chia cell, miễn bản tin gửi hai lần.
3. Phát lại theo vùng phủ tiết kiệm khung nhưng coi một láng giềng là đã phủ kể cả khi nối qua liên kết yếu. Khi có mất khung, chính các vòng
   vá làm quảng bá đáng tin. Vá rẻ, dưới 0,25 khung mỗi node, vì thiếu sót ít và chỉ node thiếu mới hỏi.
4. Chi phí chủ yếu là quảng bá (13–18 khung mỗi node) và, ở mật độ cao, bản tin hàng xóm (6,6 khung mỗi node ở 816/km², vì danh sách láng
   giềng dài). Muốn giảm thì chỉ liệt kê láng giềng trong cell và láng giềng gần biên cell kề.
5. Cấu trúc bền với hỏng node: CL gần như không bao giờ là điểm cắt của cell, và cặp CGW gần như luôn có liên kết dự phòng.
6. Ở thuật toán chọn CH, các bất biến cấu trúc giữ trong mọi trường hợp đã thử: cụm liền, mỗi cụm có cell ứng viên, tâm khác nhau, thuật toán
   dừng. Cân bằng kích thước là mục tiêu mềm: đạt trên đồ thị thật, có thể hụt khi có túi.
7. Đồ thị cặp CGW là đồ thị đúng cho mọi quyết định cấp cụm (mục 465). Ở mật độ thấp nó khác lưới cell ở 0–14 cặp, đủ để cắt cụm nếu
   bỏ qua.

Chọn AI node (H = 5, gán cả vùng) trên cấu trúc mới, đầu ra không mất khung: 19, 18, 15 AI cell ở 816/km²; 12, 10, 9 ở 400; 6, 7, 5 ở 200;
3, 4, 3 ở 100 (Kẻ Gỗ, Algonquin, Bàu Sấu). AI cell trùng cell tâm 0–2 mỗi bản đồ, bận kênh tối đa 2,9 %.

Đầu ra mặc định của `p0_cells.py` (không mất khung) vẫn là đầu vào cho các bước sau. `--loss` dùng để kiểm tính nhất quán và đo chi phí thật.

![Hình 19. Số khung mỗi node khi dựng cell có mất khung](figures/n12-p0-frames.png)

Hình 19. Bốn cột là bốn mức mật độ 816, 400, 200, 100 node/km² từ trái sang, mỗi cột là số khung một node phát khi dựng cell có mất khung,
trung bình 3 miền × 5 seed kênh. Từ dưới lên: xám là 8 beacon, xanh dương là hai lần phát bản tin hàng xóm, xanh lá là quảng bá trạng thái
liên kết, cam là vá (dưới 0,25 khung nên gần như không thấy). Trục dọc từ 0 tới 36 khung, vạch lưới cách 5 khung.

### 8.10 Thuật toán 1 tách riêng: ưu tiên node mạnh làm CL, rút gọn bản tin hàng xóm (mục 467)

Theo mục 467, hai thuật toán tách riêng. `p0_cells.py` giờ chỉ dựng cấu trúc cell; phần chọn cụm và CH chuyển sang `p0_ch.py` (mục 8.11).
CH cũng không còn bắt buộc kiêm CL, nên CL của mọi cell là CL do bước 4 bầu. Với tham số cũ (ε_m = ε = 0,1, bản tin giữ mọi láng giềng),
bản tách riêng cho đúng từng byte cặp CGW, CL và bảng định tuyến của mục 466 ở mọi cell không phải cell tâm, có và không có mất khung
([log](../../logs/2026-12-05_1552-p0-split/README.md)).

Hai thay đổi đều nhắm vào thực tế. Node mạnh có pin lớn hơn, nên nên gánh vai CL, vai tốn năng lượng nhất trong cell. Bản tin hàng xóm ở mật độ
cao thì dài vì liệt kê cả trăm láng giềng ở cell kề, trong khi việc chọn CGW chỉ cần vài liên kết tốt nhất. Kết quả thử trên 12 bản đồ, seed 1:

| ε_m | CL là node mạnh, trong các cell có node mạnh (816 / 400 / 200 / 100 node/km²) | Chi phí gom thật của CL so với node tốt nhất, trung vị (p90) |
|---|---|---|
| 0,1 (như trước) | 58 / 39 / 28 / 29 % | 1,05–1,08 (1,10–1,16) |
| 0,2 | 91 / 69 / 54 / 56 % | 1,07–1,09 (1,16–1,20) |
| 0,3 (chọn) | 100 / 90 / 79 / 75 % | 1,08–1,11 (1,20–1,29) |
| 0,5 | 100 / 100 / 99 / 98 % | 1,08–1,18 (1,20–1,41) |

| Bản tin hàng xóm, có mất khung | Khung bản tin mỗi node (816 / 400 / 200 / 100) | Tổng khung mỗi node | Liên kết bị loại vì mất bản tin | Cặp cell kề không có CGW |
|---|---|---|---|---|
| giữ mọi láng giềng | 6,6 / 3,9 / 2,4 / 2,0 | 33,1 / 26,9 / 23,6 / 25,5 | 29 / 23 / 20 / 23 % | 0 / 0 / 7 / 17 |
| giữ 2 mỗi cell kề (chọn) | 3,6 / 2,2 / 2,0 / 2,0 | 28,7 / 24,8 / 23,1 / 25,5 | 8 / 10 / 16 / 23 % | 0 / 0 / 7 / 17 |
| giữ 3 mỗi cell kề | 3,9 / 2,9 / 2,0 / 2,0 | 29,2 / 25,7 / 23,1 / 25,5 | 8 / 11 / 16 / 22 % | 0 / 0 / 7 / 17 |

ε_m = 0,3 cho CL là node mạnh ở phần lớn cell có node mạnh, đổi lại chi phí gom tăng khoảng 3 % ở trung vị. ε_m = 0,5 thêm CL mạnh ở 200 và
100/km² nhưng đẩy phân vị 90 % của chi phí gom lên tới 1,41. Giữ 2 láng giềng mỗi cell kề giảm 13 % tổng số khung ở 816/km², không mất cặp CGW nào, chất lượng
CGW và tỉ lệ có liên kết dự phòng giữ nguyên. Bản tin ngắn hơn nên ít bị mất hơn, và ít liên kết bị loại hơn. Ở 100/km² bản tin vốn vừa
một khung nên không đổi.

Với hai mặc định mới, chạy lại 5 seed kênh × 12 bản đồ, có và không có mất khung (120 lần): không cell nào bị chia, không node nào mất đường
tới CL hay CGW, đồ thị cặp CGW luôn liền. Khi có mất khung, không node nào thiếu bản tin, không cell nào có node tính ra CL hay CGW khác.
CL là node mạnh ở 64–68 % cell ở 816/km² và 44–59 % ở các mức khác (tính trên mọi cell, kể cả cell không có node mạnh). Chi phí gom thật của
CL so với node tốt nhất có trung vị 1,07–1,14. CL là điểm cắt ở 1 cell trong 120 lần chạy, và ít nhất 97 % cặp cell kề có liên kết dự phòng.


### 8.11 Thuật toán 2 tách riêng: chọn CH phân tán, không qua trạm gốc (mục 467)

Theo mục 467, chọn cụm và CH không còn gom dữ liệu về trạm gốc: mỗi cell chỉ trao đổi với cell kề qua cặp CGW (mô tả ở mục 8.6). `p0_ch.py`
đọc đầu ra của `p0_cells.py` và ghi `<map>-clusters.csv`, `<map>-ch.csv` cùng một tóm tắt; `p0_ai.py --cells` cần các tệp này nằm cùng thư
mục với đầu ra của thuật toán 1. Thuật toán 1 chỉ thêm cột `ch_pick` vào `<map>-cells.csv`; các cột và tệp khác giống từng byte với phần 1
ở cả 60 lần chạy (5 seed kênh × 12 bản đồ, [log](../../logs/2026-12-05_1610-p0-ch-dist/README.md)).

Bốn lựa chọn thiết kế, mỗi lựa chọn có số đo đi kèm:

- Lưới vùng thô thay cho số cụm K. Muốn tính K = ⌈n / S⌉ thì phải đếm số cell n của cả miền, tức là gom về một chỗ. Với lưới vùng, mỗi cell
  tự biết vùng của mình và mỗi vùng trọn tự sinh một seed; vùng sát biên hay sát hồ chỉ có vài cell thì sinh cụm nhỏ, cụm này bị giải tán
  ở bước 4. Ở 816/km² trung bình có 30 seed và 15 cụm nhỏ bị giải tán.
- Loang có trễ khi bầu seed. Không có trễ thì mỗi cell đổi ứng viên vài lần và mỗi lần phát lại cho mọi cell kề cùng vùng. Có trễ theo khoảng
  cách tới tâm vùng thì ứng viên tốt thường tới trước: số tin bầu seed giảm một nửa ở 816/km², 40 % ở 400 và khoảng 28 % ở 200 và 100, đổi
  lại thêm 1,3–1,7 vòng.
- Seed nhắn thẳng seed qua cặp biên gần nhất. Bản thử đầu để mọi cell biên báo kích thước lên seed của mình và mỗi lần cân bằng chỉ chuyển
  một cell, tốn khoảng 42 khung mỗi node ở Kẻ Gỗ 816/km² (kèm một vòng dời seed), hơn cả dựng cell; bản hiện hành tốn 4,6.
- Chuyển nhiều cell một lượt khi cân bằng, tối đa ⌊(|X| − |Y|) / 2⌋. So với chuyển từng cell, số vòng cân bằng ở 816/km² giảm từ 60 xuống 26
  và số khung mỗi node từ 6,6 xuống 4,6, còn số chặng tới CH chỉ tăng 0,6 %. Đã thử ưu tiên cell xa seed trước thay cho cell nhiều cặp CGW
  sang cụm nhận: cụm thành dải dài, chặng xa nhất ở 816/km² hơn bản tập trung trung bình 9 chặng (ưu tiên cặp CGW chỉ hơn 1,3), nên bỏ.

So với bản tập trung (`partition.partition` với cùng tập ứng viên, cùng các cặp thiếu CGW và cùng số cụm K mà bản phân tán tìm ra), trung
bình 3 miền × 5 seed kênh:

| Mật độ (node/km²) | K | Cụm nhỏ nhất / lớn nhất: phân tán (tập trung) | CV kích thước: phân tán (tập trung) | Chặng trung bình tới CH: phân tán / tập trung | Chặng xa nhất: phân tán (tập trung) | Khung mỗi node |
|---|---|---|---|---|---|---|
| 816 | 15,0 | 57,7 / 62,7 (59,3 / 60,3) | 0,026 (0,008) | 3,58 / 3,30 (+8,5 %) | 14 (11) | 4,61 |
| 400 | 15,0 | 32,0 / 35,3 (33,0 / 34,0) | 0,033 (0,012) | 2,63 / 2,48 (+6,3 %) | 9 (9) | 4,60 |
| 200 | 16,3 | 14,0 / 17,0 (14,9 / 16,0) | 0,063 (0,024) | 1,74 / 1,67 (+4,5 %) | 6 (6) | 4,11 |
| 100 | 15,7 | 6,9 / 9,3 (7,3 / 8,0) | 0,085 (0,031) | 1,18 / 1,17 (+0,7 %) | 3 (4) | 3,82 |

Bản tập trung chạy với K = ⌈n / S⌉ (13–14 cụm) cho số chặng trung bình 3,56 ở 816/km² và 1,24 ở 100/km², ngang hoặc cao hơn bản phân tán
vì cụm lớn hơn. Thay ngưỡng cụm nhỏ và số lần dời seed:

| Biến thể | K (816 / 100) | Chặng trung bình tới CH (816 / 100) | Khung mỗi node (816 / 100) |
|---|---|---|---|
| mặc định: ngưỡng 0,5 S, không dời seed | 15,0 / 15,7 | 3,58 / 1,18 | 4,61 / 3,82 |
| dời seed 1 lần (`--iters 1`) | 15,0 / 15,4 | 3,39 / 1,18 | 6,30 / 6,09 |
| dời seed 3 lần | 15,0 / 15,4 | 3,37 / 1,16 | 9,53 / 9,26 |
| ngưỡng 0,3 S | 19,7 / 19,0 | 3,01 / 1,09 | 4,55 / 3,85 |
| ngưỡng 0,7 S | 10,7 / 12,2 | 4,25 / 1,38 | 4,26 / 3,88 |

Dời seed một lần bớt 5 % số chặng ở 816/km² nhưng thêm 37 % số khung, ở 100/km² không bớt gì, nên mặc định không dời. Ngưỡng cụm nhỏ đổi K
và cỡ cụm nhiều hơn đổi chất lượng; 0,5 S giữ cụm lớn nhất dưới S ở 816, 400 và 200/km².

Chi phí theo bước, khung mỗi node, trung bình 3 miền × 5 seed kênh:

| Mật độ | Bầu seed | Sóng lan | Gom mục | Báo kích thước | Cụm nhỏ | Cân bằng | Dời tâm | Tổng | Vòng: seed, sóng, cụm nhỏ, cân bằng | Cell đổi cụm khi cân bằng | CH trùng CL |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 816 | 1,16 | 0,81 | 0,16 | 1,29 | 0,31 | 0,87 | 0,01 | 4,61 | 10,0; 7,0; 3,3; 26,0 | 24 % | 100 % |
| 400 | 1,24 | 1,00 | 0,19 | 1,13 | 0,29 | 0,75 | 0,01 | 4,60 | 8,7; 6,0; 2,0; 11,7 | 20 % | 94 % |
| 200 | 1,19 | 1,11 | 0,20 | 0,95 | 0,22 | 0,44 | 0,01 | 4,11 | 6,3; 4,0; 1,3; 5,3 | 11 % | 71 % |
| 100 | 0,76 | 1,14 | 0,19 | 1,10 | 0,21 | 0,41 | 0,01 | 3,82 | 5,7; 3,3; 1,9; 3,5 | 11 % | 72 % |

CH trùng CL ở gần như mọi cụm ở 816 và 400/km², nhờ cửa sổ ε_m = 0,3 của phần 1 cho CL là node mạnh ở phần lớn cell có node mạnh. Ở 200 và
100/km², khoảng 28 % cụm có cell tâm với CL thường và CH là một node mạnh khác.

Các trường hợp đã kiểm, 350 lần chạy, đều đạt mọi tính chất ở mục 8.6 và dừng dưới 1 giây:

| Loại | Số lần | Ghi chú |
|---|---|---|
| seed kênh 1–5 | 60 | như bảng trên |
| S × 0,5 và × 2 | 24 | 28–34 cụm và 8–9 cụm |
| node mạnh rút lại với tỉ lệ 0,1; 1; 2; 10 % (3 lần rút) | 144 | ở 0,1 % chỉ có 0–27 cell ứng viên, cụm lớn tới 254 cell; 3 lần rút không có ứng viên nào thì không có cụm |
| cắt ngẫu nhiên 10, 20, 30 % cặp CGW (3 lần rút) | 108 | đồ thị đứt tới 12 mảnh; mảnh có ứng viên luôn có cụm, mảnh không có thì bỏ trống (nhiều nhất 3 cell một lần chạy) |
| đồ thị dựng tay | 14 | một cell; dải 40 cell với một ứng viên ở đầu và với mọi cell là ứng viên; đĩa 127 cell với mọi cell, một cell ở rìa và không cell nào là ứng viên; vành quanh hồ; hai mảnh, một mảnh không có ứng viên; tường có một khe; sao sáu cánh với ứng viên ở tâm và ở các đầu cánh; S = 1 và S = 500 |

![Các bước chọn CH phân tán](figures/n13-ch-dist-steps.png)

Hình 20. Các bước của thuật toán 2 trên Kẻ Gỗ 200 node/km², seed kênh 1 (253 cell, S = 20). Ô xám là hồ, nét cam đậm là cặp cell kề không
có CGW, viền đen là ranh giới. Góc trên trái: màu là vùng của lưới thô, chấm xám nhỏ là cell ứng viên, chấm đen là 23 seed. Góc trên phải:
cụm sau sóng lan, mỗi cụm một màu nhạt, giữ màu ấy ở hai hình dưới. Góc dưới trái: sau khi giải tán 5 cụm nhỏ còn 18 cụm, 29 cell gạch chéo
là cell đổi cụm ở bước này. Góc dưới phải: sau cân bằng, 17 cell gạch chéo đổi cụm, sao đen là vị trí CH.

Nhận xét: bỏ trạm gốc khỏi việc chọn CH tốn khoảng 4–5 khung mỗi node và vài chục vòng, rẻ hơn dựng cell khoảng sáu lần; đổi lại số chặng
tới CH cao hơn 1–9 % và kích thước cụm kém đều hơn một chút. Phần lớn chi phí là bầu seed, sóng lan và báo kích thước. Tính theo node thì chi
phí gần như không đổi theo mật độ, vì cell ở mọi mức mật độ đều chứa khoảng 22 node; số vòng cân bằng thì tăng theo số cell mỗi cụm. Bước chọn
AI node (mục 464) chưa chạy lại trên cụm mới, sẽ làm khi chuyển sang bước đó. Tầm LoRa từ CH tới trạm gốc vẫn chờ bạn chọn.

### 8.12 Tóm tắt các bước của hai thuật toán layer 1 (mục 473)

Layer 1 của pha 0 là tổ chức mạng. Hai thuật toán chạy riêng, nối tiếp nhau; mô tả đầy đủ ở mục 8.6.

Thuật toán 1, dựng cấu trúc cell ([`p0_cells.py`](analysis/p0_cells.py)). Mọi node chạy cùng một bản ngay sau khi rải, tin chỉ đi trong cell
và sang cell kề:

1. Node đổi tọa độ (x, y) của mình sang cell lục giác (q, r) theo lưới chung bán kính R, không cần tin.
2. Node phát 8 beacon (id, cell, tọa độ, năng lực), rồi phát hai lần bản tin hàng xóm. Bản tin liệt kê các node cùng cell và tối đa 2 node
   nghe rõ nhất ở mỗi cell kề, mỗi node kèm số beacon đã nghe được. Liên kết dùng được khi mỗi đầu nghe đầu kia ít nhất 2 trong 8 beacon.
   Chất lượng là số lần nghe ít hơn trộn với xác suất nhận mà mô hình kênh dự đoán cho độ dài đó (tiên nghiệm Beta); ETX = 1 / chất lượng.
3. Các node trong cell quảng bá trạng thái liên kết: năng lực, các liên kết dùng được trong cell, liên kết tốt nhất sang mỗi cell kề. Node chỉ
   phát lại khi còn láng giềng cùng cell chưa được phủ; sau đó tối đa ba vòng vá cho bản tin còn thiếu. Xong bước này mọi node của cell giữ
   cùng một cơ sở dữ liệu liên kết.
4. Mỗi node tự bầu CL: tính đường ít ETX nhất giữa mọi cặp node, lấy ETX trung bình m_i từ mỗi node tới các node khác, nhỏ nhất là m*. Node
   thường có m_i ≤ 1,1 m* và node mạnh có m_i ≤ 1,3 m* vào tập gần giữa; CL là node năng lực cao nhất trong tập đó.
5. Mỗi node tự chọn CGW: với mỗi cell kề, cặp CGW là liên kết dùng được tốt nhất giữa hai cell (chất lượng, rồi ngắn hơn, rồi tổng năng lực,
   rồi id), nên hai cell tính ra cùng một cặp mà không cần thương lượng.
6. Mỗi node ghi chặng kế và ETX tới CL và tới từng CGW. Mỗi cell ghi thêm node nó sẽ đưa ra làm CH nếu được chọn làm tâm (`ch_pick`): CL
   nếu CL là node mạnh, không thì node mạnh mà quy tắc ở bước 4 chọn trong các node mạnh.

Thuật toán 2, chọn cụm và CH ([`p0_ch.py`](analysis/p0_ch.py)). Chạy sau thuật toán 1; mỗi cell hành động qua CL của nó, tin đi qua cặp CGW,
không có tin nào tới trạm gốc:

1. Mỗi cell tự biết vùng của mình trên một lưới lục giác thô bán kính R·√S, với S là số cell của 2,08 km².
2. Trong mỗi vùng, các cell loang ứng viên gần tâm vùng nhất; ứng viên bắt đầu loang trễ theo khoảng cách tới tâm. Ứng viên thắng làm seed;
   vùng bị cắt thành mảnh thì mỗi mảnh có ứng viên được một seed.
3. Một sóng lan theo chiều rộng từ mọi seed qua cặp CGW; cell nhận lời mời tới trước. Mỗi cell gửi mục của mình ngược cây về seed, nên seed
   giữ đồ thị cụm mình; seed báo kích thước cụm cho seed của các cụm kề.
4. Cụm nhỏ hơn 0,5 S, kề cụm khác và nhỏ nhất trong các cụm nhỏ nó kề thì giải tán; seed giao từng cell cho cụm kề gần nhất.
5. Cụm X có cụm kề Y nhỏ hơn từ 2 cell trở lên thì đề nghị Y nhận tối đa ⌊(|X| − |Y|) / 2⌋ cell biên, không làm X đứt. Cụm đang đề nghị thì
   từ chối mọi đề nghị, cụm khác nhận đề nghị của cụm lớn nhất. Lặp tới khi không cụm nào đề nghị được.
6. Seed tìm cell ứng viên có tổng số chặng tới các cell của cụm nhỏ nhất và dời vai CH tới đó.
7. CH là node `ch_pick` của cell tâm; CL của cell tâm giữ vai CL.

Chi phí: dựng cell tốn 23–29 khung mỗi node khi có mất khung (mục 8.10); chọn CH tốn 3,8–4,6 khung mỗi node, đã tính phát lại theo
ETX (mục 8.11).

## 9. Layer 2 của pha 0: chọn AI cell, gán cell phụ thuộc, chi phí hợp tác (mục 473, 06/12)

Pha 0 chia layer như ở mục 454 và cây vấn đề theo layer ([PROBLEM-TREE](PROBLEM-TREE-vi.md), mục 468): layer 1 là tổ chức mạng (loại cấu
trúc: dựng cell, chọn cụm và CH, mục 8), layer 2 là bố trí nhận dạng (loại nhận dạng: AI node), layer 3 là vận hành nền (loại truyền tải:
định tuyến luồng nền, lịch, năng lượng). Theo mục 473, layer 2 có ba vấn đề, mỗi vấn đề một thuật toán: chọn tập AI cell, gán các cell phụ
thuộc cho AI cell, ước lượng chi phí hợp tác; trong cây đó là 0.2a, 0.2b và 0.2c. Thuật toán 3 dưới đây ước lượng chi phí của luồng bản ghi
nền, tức phần cell hợp tác gửi bản ghi về AI cell hằng ngày; cây vấn đề lại xếp phần này vào layer 3 (0.3a, 0.3c), còn 0.2c là chi phí về
sau, tức chi phí hợp tác mặt đất ở pha 1. Cần bạn chọn nghĩa (mục 9.6). Tôi hiểu "tập ứng viên AI cell" như ở mục 464: tập cell
trạm gốc chọn để đặt AI node, trong khi mọi cell có thiết bị đều đặt được AI node loại b. Nếu bạn muốn nói tập cell đủ điều kiện, lọc trước
khi chọn, thì thuật toán 1 cần thêm một bước lọc. Cả ba thuật toán chạy ở trạm gốc sau layer 1, khi mạng đã chạy một thời gian (mục 464),
trên dữ liệu đo: đồ thị cặp CGW, số thiết bị mỗi cell, bảng định tuyến trong cell. Log:
[logs/2026-12-06_0138-p0-l2-ai](../../logs/2026-12-06_0138-p0-l2-ai/README.md).

### 9.1 Kiểm lại cách cũ trên cụm mới

`p0_ai.py --cells` chạy nguyên trạng trên cụm và CH của `p0_ch.py` (mục 8.11), 12 bản đồ × 5 seed kênh ở H = 5, thêm H = 3 và 8 ở seed 1:
168 lần chạy, mọi bài phủ giải tới tối ưu, mọi cell cách AI cell của nó không quá H chặng trên đồ thị cặp CGW.

| Mật độ (node/km²) | AI cell, gán cả vùng | AI cell, gán theo cụm (mục 466 → nay) | AI cell trùng cell tâm, 15 lần chạy | Bận kênh lớn nhất ở ρ = 5 |
|---|---|---|---|---|
| 816 | 15–19 | 22–29 → 26–32 | 2 | 3,2 % |
| 400 | 9–12 | 16–19 → 16–20 | 2 | 2,7 % |
| 200 | 5–7 | 13 → 15–18 | 6 | 2,8 % |
| 100 | 3–4 | 14–15 → 15–17 | 5 | 3,5 % |

Gán cả vùng không phụ thuộc cụm nên số AI cell giữ như mục 466. Gán theo cụm cần nhiều AI cell hơn trước, vì `p0_ch.py` cho 15–16 cụm nhỏ hơn
thay vì 13 cụm. Từ đây layer 2 chỉ dùng cách gán cả vùng (STATEMENT V.2); cụm chỉ còn dùng để đánh dấu AI cell trùng cell tâm, nơi AI node kiêm CH.

### 9.2 Giới hạn của cách cũ

Đo trên 12 bản đồ, seed 1, H = 5 ([log](../../logs/2026-12-06_0138-p0-l2-ai/README.md), bước `limits`):

1. Gán mỗi cell cho AI cell gần nhất làm AI cell bận nhất nhận nhiều hơn mức trung bình 6–45 % số thiết bị. Cùng bộ AI cell đó, cách gán
   nguyên cell tốt nhất (MILP) chỉ còn hơn 0–20 %.
2. Tiêu chí phụ cũ là môi trường bận nhất, mà môi trường bận nhất chỉ bận tối đa 3,5 % ở ρ = 5, xa ngưỡng φ = 10 %. Chọn theo một ràng buộc
   không chặt thì gần như chọn ngẫu nhiên giữa các bộ phủ tối thiểu.
3. Ràng buộc thật là năng lượng, và node tốn nhất cho luồng bản ghi nằm ở cửa AI cell. Ở Kẻ Gỗ 100/km², một node chuyển tiếp trong AI cell
   chuyển 58 % luồng vào AI node, tốn 24,8 kJ một năm ở ρ = 5, trong khi AI node tốn 15 kJ và pin 2 AA khoảng 30 kJ. Ở mật độ cao điểm nóng
   là CGW nhận nhánh lớn nhất của cây luồng. Số cell có mọi CGW nối thẳng tới CL giảm từ 79 % ở 816/km² xuống 6 % ở 100/km².
4. Mất một AI node làm 29–64 cell ra ngoài H chặng; mất một cặp CGW làm tối đa 1–11 cell ra ngoài H.
5. Vùng của cách gán gần nhất luôn liền một mảnh.

### 9.3 Ba thuật toán

Cả ba chạy ở trạm gốc, mỗi thuật toán một tệp và một luồng riêng. Thuật toán 1 và 2 dùng thuật toán 3 làm hàm đánh giá, không làm thay việc
của nhau. `p0_ai.py` giữ nguyên vì `p0_energy.py` và `p0_tsch.py` còn dùng.

#### Thuật toán 1: chọn AI cell

Luồng: trạm gốc chạy một lần trên đồ thị cặp CGW (đầu ra của thuật toán 1 ở layer 1), rồi người lắp đặt mang AI node tới các cell được chọn.
Đầu vào là đồ thị cặp CGW, số thiết bị mỗi cell và số chặng tối đa H (mặc định 5). Đầu ra là tập AI cell, kèm cờ AI cell nào trùng cell tâm cụm
(AI node ở đó kiêm CH, mục 464). Mã: [`p0_aicells.py`](analysis/p0_aicells.py).

1. Với mỗi cell, tìm các cell cách nó không quá H chặng trên đồ thị cặp CGW.
2. Trong mỗi mảnh của đồ thị, tìm số AI cell ít nhất sao cho mọi cell của mảnh cách một AI cell không quá H chặng (bài phủ tập, giải đúng bằng
   MILP).
3. Giữ số đó, đổi từng AI cell sang một cell khác mà vẫn phủ đủ. Phép đổi được giữ khi làm giảm cận cân tải L; L bằng nhau thì xét tổng số
   chặng có trọng số thiết bị tới AI cell gần nhất. L là số thiết bị lớn nhất một AI cell phải nhận nếu thiết bị của mỗi cell được chia tự do
   cho các AI cell trong H chặng của nó (một bài LP nhỏ). Với mỗi AI cell lấy phép đổi tốt nhất, lặp tới khi một vòng không còn phép đổi nào.
4. Làm lại bước 2–3 từ các bộ phủ tối thiểu khác (cộng vào chi phí của mỗi cell một lượng ngẫu nhiên đủ nhỏ để không đổi số AI cell),
   tổng cộng 8 điểm xuất phát.
5. Đưa từng bộ khác nhau qua thuật toán 2 (có vòng theo chi phí) và thuật toán 3, giữ bộ có node tốn năng lượng nhất ít tốn nhất.

#### Thuật toán 2: gán cell phụ thuộc

Luồng: chạy sau thuật toán 1. Trạm gốc gửi cho mỗi cell AI cell của nó; thiết bị trong cell gửi bản ghi về AI node đó. Đầu vào là đồ thị cặp
CGW, tập AI cell, số thiết bị mỗi cell, H. Đầu ra là AI cell của từng cell. Mã: [`p0_aiassign.py`](analysis/p0_aiassign.py).

1. Với mỗi cell, các AI cell cách nó không quá H chặng là lựa chọn; AI cell luôn giữ chính cell của nó.
2. Tìm cách gán nguyên cell sao cho AI cell nhận nhiều thiết bị nhất nhận ít nhất (MILP, sai số 1 %). Ràng buộc liền vùng: cell c chỉ được
   gán cho AI cell a khi có một cell kề của c gần a hơn một chặng cũng gán cho a. Nhờ vậy mỗi vùng liền một mảnh, và từ mỗi cell có một đường
   ngắn nhất tới AI cell nằm trong vùng.
3. Giữ mức tải đó, tìm cách gán có tổng số chặng có trọng số thiết bị nhỏ nhất (MILP, cùng ràng buộc).
4. Gán theo chi phí, 4 vòng. Thuật toán 3 tính năng lượng một năm của node tốn nhất trong mỗi vùng (node chuyển tiếp hay AI node). Thiết bị
   của mỗi vùng được nhân trọng số bằng năng lượng đó chia số thiết bị của vùng, lấy trung bình nhân với trọng số vòng trước để đỡ dao động,
   rồi chạy lại bước 2–3 trên thiết bị có trọng số. Vùng có luồng dồn vào ít node thì nhận bớt cell. Giữ cách gán có node tốn nhất ít tốn
   nhất qua các vòng.

#### Thuật toán 3: ước lượng chi phí hợp tác

Luồng: hàm đánh giá, gọi bởi thuật toán 1 và 2 và chạy riêng để báo cáo. Đầu vào là tập AI cell, cách gán, bảng định tuyến trong cell và cặp
CGW của layer 1, tốc độ luồng nền. Đầu ra là năng lượng một năm của từng node và thời gian bận của từng môi trường (cell hay cặp CGW). Mã:
[`p0_aicost.py`](analysis/p0_aicost.py).

1. Mỗi thiết bị tạo fcam·ρ / 3600 bản ghi mỗi giây (fcam = 0,3), mỗi bản ghi 528 B, tức 528 / 99 khung.
2. Đường cấp cell: bản ghi của một cell đi theo đường cell ngắn nhất tới AI cell, qua các cell cùng vùng. Luồng về một AI cell thành một cây,
   dựng từ vòng xa nhất vào. Mỗi cell trong một vòng (cell mang nhiều luồng trước) chọn cell kế tiếp đang mang ít luồng nhất, nên luồng vào AI
   cell chia đều trên các cặp CGW của nó; cell biết được luồng của cell kề qua bản tin quảng bá. Tuỳ chọn `--routes straight` lấy cell kế
   tiếp gần AI cell nhất như `p0_ai.py`.
3. Đường cấp node: trong một cell, luồng đi theo bảng định tuyến của layer 1, từ mỗi node tới CGW hướng về cell kế tiếp, từ CGW vào tới CGW
   ra, và trong AI cell tới CL, tức AI node; giữa hai cell nó qua liên kết CGW. Liên kết có ETX e tốn e lần truyền mỗi khung.
4. Mỗi node cộng số lần truyền, số khung nhận và số lần nghe hỏng, đổi ra jun một năm theo năng lượng khe TSCH của `p0_energy.py` (CC2652P,
   3 V). Mỗi môi trường bận 6,5 ms mỗi lần truyền.

Chi phí tính: chọn AI cell mất trung bình 3 s ở 100/km² và 100 s ở 816/km² (tối đa 129 s), phần lớn ở bước 5; gán mất tối đa 7,5 s; ước
lượng chi phí khoảng 1 s mỗi lần.

Tính chất: số AI cell luôn bằng lời giải đúng của bài phủ tập (thuật toán 1 chỉ đổi chỗ, không thêm). Mọi cell được gán cho một AI cell trong
H chặng của mảnh đồ thị chứa nó; mỗi vùng liền một mảnh; AI cell giữ chính nó. Ước lượng chi phí giữ đủ luồng: tổng khung AI node nhận bằng
số thiết bị trừ số AI cell, vì AI node không gửi cho chính nó.

### 9.4 Kết quả so với cách cũ

12 bản đồ × 5 seed kênh, H = 5, ρ = 5 người mỗi giờ mỗi camera, fcam = 0,3; mỗi ô là trung bình 3 miền × 5 seed, cũ → mới. Cũ là `p0_ai.py`
(gán gần nhất, đường thẳng nhất); mới là ba thuật toán với mặc định. Số AI cell bằng nhau ở mọi lần chạy.

| Mật độ (node/km²) | Tải lớn nhất / trung bình | Node tốn nhất (kJ/năm) | Node chuyển tiếp tốn nhất (kJ/năm) | AI node tốn nhất (kJ/năm) | Chặng trung bình | Bận kênh lớn nhất |
|---|---|---|---|---|---|---|
| 816 | 1,29 → 1,13 | 24,6 → 19,3 | 23,7 → 18,6 | 23,2 → 19,2 | 2,98 → 3,01 | 2,7 → 2,6 % |
| 400 | 1,23 → 1,14 | 21,9 → 16,5 | 21,5 → 15,7 | 18,6 → 16,4 | 2,92 → 2,94 | 2,3 → 2,4 % |
| 200 | 1,27 → 1,14 | 19,1 → 14,8 | 17,4 → 13,0 | 17,4 → 14,8 | 2,79 → 2,77 | 2,2 → 2,4 % |
| 100 | 1,17 → 1,14 | 21,5 → 16,9 | 21,2 → 16,2 | 17,4 → 16,1 | 2,76 → 2,73 | 2,9 → 3,0 % |

Tính từng lần chạy, node tốn nhất còn 0,80, 0,76, 0,78 và 0,81 lần so với cách cũ ở 816, 400, 200 và 100/km². Hai trên 60 lần chạy kém hơn:
Kẻ Gỗ 100/km² seed 2 tốn hơn 14 % và Algonquin 100/km² seed 4 tốn hơn 1 %. Số lần truyền mỗi khung tăng 0–1,5 %.

Đóng góp của từng phần, node tốn nhất (kJ/năm), trung bình 15 lần chạy mỗi mức:

| Cấu hình | 816 | 400 | 200 | 100 |
|---|---|---|---|---|
| cũ: AI cell của `p0_ai.py`, gán gần nhất, đường thẳng nhất | 24,6 | 21,9 | 19,1 | 21,5 |
| đổi sang đường chia đều | 23,4 | 19,6 | 17,5 | 19,2 |
| thêm gán cân tải liền vùng (bước 1–3 của thuật toán 2) | 22,7 | 19,7 | 16,1 | 18,8 |
| thêm vòng theo chi phí (bước 4 của thuật toán 2) | 20,3 | 17,8 | 15,2 | 17,1 |
| thay bằng AI cell của thuật toán 1 | 19,3 | 16,5 | 14,8 | 16,9 |

Cân số thiết bị (bước 1–3) đưa tải lớn nhất xuống 1,07–1,12 lần trung bình với bộ AI cell cũ (1,05–1,08 với bộ mới) nhưng chỉ hạ node tốn
nhất 0–8 %. Vòng theo chi phí hạ node tốn nhất thêm 6–11 %, đổi lại tải lớn nhất lên 1,13–1,14 lần trung bình. Chọn bộ AI cell theo chi phí thật (bước 5 của thuật toán 1) hạ thêm
1–7 %; các bộ phủ tối thiểu cùng số AI cell cho node tốn nhất chênh nhau tới 30 % (Algonquin 816/km², seed 1).

![Layer 2 trước và sau](figures/n14-ai-l2.png)

Hình 21. Kẻ Gỗ 200 node/km², seed kênh 1, H = 5, 6 AI cell. Trái là cách cũ, phải là ba thuật toán mới. Mỗi vùng (các cell gửi bản ghi về
một AI cell) một màu nhạt, viền đen là ranh giới vùng, ô xám là hồ, nét cam đậm là cặp cell kề không có CGW, sao trắng là AI node. Chấm đỏ là
15 node tốn năng lượng nhất cho luồng bản ghi ở ρ = 5, to theo năng lượng (cùng thang cho hai hình), vẽ đè lên sao; vòng đen là node tốn
nhất: 20,1 kJ một năm ở trái, 16,1 kJ ở phải. Các node tốn nhất đều nằm sát AI node.

### 9.5 Các trường hợp đã kiểm

Bộ kiểm `cases_l2.py` chạy trên seed 1 với 4 điểm xuất phát cho nhẹ, tổng cộng 190 trường hợp; lần đầu 189 đạt mọi phép kiểm, ca còn lại
đạt sau khi sửa. Các phép kiểm gồm:
thuật toán 1 phủ đủ trong H chặng trên mảnh đồ thị chứa mỗi cell và dùng đúng số AI cell của lời giải phủ tập; thuật toán 2 gán mọi cell trong
H chặng, AI cell giữ chính nó, vùng liền, tải lớn nhất không dưới cận cân tải; khi có bước theo chi phí, cách gán được giữ không kém bước 3,
và thuật toán 3 chuyển đủ mọi bản ghi tới AI node.

| Loại | Số lần | Đạt | Ghi chú |
|---|---|---|---|
| H = 3, 5 và 8, cả ba thuật toán | 36 | 36 | ở H = 3 cần 5–36 AI cell; Bàu Sấu 816/km² ở H = 3 lần đầu quá 600 s, đạt sau khi sửa (dưới đây) |
| cắt ngẫu nhiên 10, 20, 30 % cặp CGW, 3 lần rút, cả ba thuật toán | 108 | 108 | đồ thị đứt tới 12 mảnh; lâu nhất 66 s |
| dồn thiết bị, 5 % cell có số thiết bị nhân 10, 3 lần rút, thuật toán 1–2 | 36 | 36 | |
| đồ thị dựng tay, thuật toán 1–2 | 10 | 10 | một cell; dải 40 cell; đĩa 127 cell ở H = 1, 5 và 20; đĩa có một cell 2000 thiết bị; vành quanh hồ; hai mảnh; tường có một khe; sao sáu cánh |

Ca trượt là Bàu Sấu 816/km² ở H = 3, quá giới hạn 600 s chứ không sai kết quả. Ở H = 3 bài phủ tập thường mất 25 s, còn bài phủ có chi phí
nâng ngẫu nhiên (để lấy điểm xuất phát khác, bước 4 của thuật toán 1) khó hơn nhiều, mỗi bài có thể chạm trần 300 s. Thuật toán 1 giờ cho bài
có chi phí nâng tối đa 60 s mỗi mảnh và bỏ điểm xuất phát không xong kịp hoặc thừa AI cell. Chạy lại, ca này mất 249 s và đạt mọi phép
kiểm: ba bài phủ có chi phí nâng đều chạm trần 60 s nhưng vẫn ra 32 AI cell, bằng lời giải đúng, nên vẫn dùng được làm điểm xuất phát. Ở H = 5,
bài phủ có chi phí nâng lâu nhất 14,5 s trên cả 60 bản đồ, nên trần mới không đổi kết quả nào ở mục 9.4.

### 9.6 Nhận xét và việc còn mở

Node tốn nhất cho luồng bản ghi luôn nằm ở cửa AI cell: ở mật độ thấp là node chuyển tiếp trong AI cell, ở mật độ cao là CGW nhận nhánh lớn
nhất. Vì vậy đỉnh năng lượng phụ thuộc cách luồng đổ vào AI cell nhiều hơn số thiết bị của vùng, và thuật toán 2 phải cân theo năng lượng
của node tốn nhất mới hạ được đỉnh. Bận kênh tối đa 3,3 % ở ρ = 5, không ràng buộc gì; ràng buộc thật là năng lượng: node tốn nhất còn
15–19 kJ một năm ở ρ = 5, tức khoảng 1,6–2 năm với pin 2 AA chỉ riêng luồng bản ghi.

Việc còn mở:

1. Mất một AI node vẫn làm 34–52 cell ra ngoài H chặng (trung bình). Phủ kép (mỗi cell trong H chặng của hai AI cell) cần thêm AI node; cần
   bạn quyết có đặt mục tiêu này không.
2. Phần còn lại của đỉnh năng lượng thuộc layer 3: nhiều cặp CGW ở cửa AI cell, xoay vai node chuyển tiếp, đặt AI node mới ở chỗ nối thẳng được
   tới các CGW của AI cell (hiện AI node lấy vị trí CL có sẵn).
3. ρ trong rừng, bộ nhớ B_a của AI node, tầm LoRa từ AI node và CH về trạm gốc vẫn chờ số liệu hoặc quyết định của bạn.
4. Nghĩa của "chi phí hợp tác". Nếu là chi phí hợp tác mặt đất ở pha 1 (0.2c của cây vấn đề) thì thuật toán 3 cần làm lại: từ mục 470 pha 0
   được dùng một đường bay ước lượng, nên ước lượng được mỗi AI cell còn thiếu bao nhiêu gói sau một lượt bay và mạng mặt đất phải chuyển
   bao xa. Khi đó thuật toán 1 và 2 sẽ chấm theo chi phí đó thay cho năng lượng luồng nền, còn thuật toán 3 hiện nay chuyển sang layer 3.
5. Mục 470 cho chọn CH chỉ trong số node có LoRa; ứng viên CH hiện là node mạnh, vốn có LoRa (mục 460), nên chưa phải sửa gì ở layer 2.

### 9.7 Kiểm lại thuật toán 1, chọn AI cell (mục 479, 481; đề xuất, chưa sửa mã)

Theo mục 481: đi từng thuật toán, bắt đầu từ thuật toán 1 vì nó quyết định AI node đặt ở đâu; thuật toán 2 chỉ gán cell vào các AI cell đã
chọn, thuật toán 3 chỉ chấm. Với mỗi thuật toán: nêu lại thuật toán đã cài theo từng bước, rồi chỗ hở, rồi đề xuất.

Khái niệm dùng ở đây:
- Bộ phủ: tập AI cell sao cho mọi cell cách một AI cell không quá H chặng trên đồ thị cặp CGW. Bộ phủ tối thiểu là bộ ít AI cell nhất; thường
  có nhiều bộ cùng số đó.
- Cận cân tải: số thiết bị lớn nhất một AI cell phải nhận nếu thiết bị của mỗi cell được chia tuỳ ý cho các AI cell trong H chặng của nó; tính
  bằng một bài LP nhỏ.
- Cửa vào AI cell: các cặp CGW nối AI cell với cell kề, cộng đường từ các CGW đó tới AI node. Mọi bản ghi của vùng đi qua đây.
- Node tốn nhất: node tiêu nhiều năng lượng nhất một năm cho việc chuyển bản ghi về AI node, theo thuật toán 3.

#### Thuật toán đã cài (`p0_aicells.py`)

Chạy ở BS sau layer 1. Đầu vào: đồ thị cặp CGW có thật, số thiết bị mỗi cell, H (mặc định 5). Đầu ra: danh sách AI cell, cờ đánh dấu AI cell
trùng cell tâm cụm (AI node ở đó kiêm CH).

1. Tầm H của mỗi cell: với mỗi cell, BFS trên đồ thị cặp CGW lấy các cell cách nó không quá H chặng.
2. Số AI cell ít nhất: tách đồ thị thành các mảnh liền; trong mỗi mảnh giải bài phủ tập bằng MILP để được bộ phủ tối thiểu (giới hạn 300 s
   mỗi bài).
3. Đổi chỗ: lần lượt với từng AI cell, tìm các cell mà chỉ AI cell này phủ; lấy các cell phủ được tất cả chúng (giao các tầm H) làm chỗ đổi
   được. Thử từng chỗ, chấm theo cận cân tải, hoà thì theo tổng số chặng nhân số thiết bị tới AI cell gần nhất; giữ phép đổi tốt nhất nếu nó
   tốt hơn hiện tại. Lặp cả vòng tới khi không còn phép đổi nào.
4. Nhiều điểm xuất phát: làm lại bước 2–3 thêm 7 lần, mỗi lần cộng vào chi phí của mỗi cell một lượng ngẫu nhiên rất nhỏ để MILP ra một bộ
   phủ tối thiểu khác; mỗi bài giới hạn 60 s, bộ nào quá giờ hay thừa AI cell thì bỏ. Tổng cộng 8 bộ.
5. Chấm bằng chi phí thật: mỗi bộ khác nhau được đưa qua thuật toán 2 (có 4 vòng gán theo năng lượng) và thuật toán 3; giữ bộ có node tốn nhất
   ít tốn nhất. Thuật toán 3 ở đây tính phần năng lượng do luồng bản ghi gây ra, không gồm phần nền của thiết bị.

Thời gian: khoảng 3 s ở 100 node/km², khoảng 100 s ở 816 node/km² (tối đa 129 s), phần lớn ở bước 5.

#### Chỗ hở

| # | Ở bước | Chỗ hở |
|---|---|---|
| 1 | 2 | Số AI cell khoá ở mức tối thiểu. Node tốn nhất luôn nằm ở cửa vào AI cell (mục 9.6), nên thêm một AI cell là thêm một cửa vào để chia luồng; thuật toán không bao giờ thử. Chưa có số đo cho việc thêm một AI cell được bao nhiêu. |
| 2 | 3 | Đổi chỗ theo cận cân tải, tức cân số thiết bị. Mục 9.4 đo được cân số thiết bị chỉ hạ node tốn nhất 0–8 %. Thứ quyết định là cửa vào (bao nhiêu cặp CGW, CGW có nối thẳng tới AI node không), bước này không nhìn thấy. |
| 3 | 3 | Chỉ đổi một AI cell mỗi lần, và chỉ sang cell phủ được đúng phần cell nó phủ riêng; những bộ tốt cần đổi hai AI cell cùng lúc thì không tới được. |
| 4 | 4 | Các bộ khác nhau sinh từ nhiễu ngẫu nhiên nhỏ; không kiểm soát được chúng khác nhau bao nhiêu, có thể trùng nhau. Mục 9.4 cho thấy các bộ phủ tối thiểu chênh nhau tới 30 % ở node tốn nhất, 8 bộ có thể bỏ sót bộ tốt. |
| 5 | 5 | Chấm thật đắt (thuật toán 2 có 4 vòng cộng thuật toán 3), nên chỉ chấm được vài bộ; trong khi chọn bộ nào đưa vào chấm lại dựa trên đại lượng yếu ở bước 3. |
| 6 | ngoài các bước | AI node lấy đúng vị trí CL có sẵn; chọn node nào làm AI node làm đổi cửa vào, nhưng nằm ngoài thuật toán. |
| 7 | ngoài các bước | Không có độ dư: một AI node hỏng làm 29–64 cell ra ngoài H chặng (mục 9.2). |
| 8 | ngoài các bước | Không dùng thông tin layer 1 hướng tập trung (trục, tour ước lượng, CH; REVIEW mục 4.9) và không kiểm bộ nhớ AI node. |

#### Đề xuất

| # | Sửa chỗ hở | Đề xuất |
|---|---|---|
| a | 1 | Đổi đích thành "ít AI cell nhất mà node tốn nhất vẫn đủ tuổi thọ mục tiêu": thử số AI cell tăng dần từ mức tối thiểu, dừng ở số đầu tiên đạt; in bảng số AI cell, năng lượng node tốn nhất, số cell mất khi hỏng một AI node. Tuổi thọ mục tiêu là tham số, ví dụ 3 năm với pin 2 AA khoảng 30 kJ. |
| b | 2 | Thay cận cân tải bằng tải mỗi cửa vào: số thiết bị của vùng chia cho số đường vào AI node (số cặp CGW của AI cell, giảm khi CGW không nối thẳng tới AI node), nhân ETX trung bình các đường đó. Tính nhanh từ bảng định tuyến của layer 1. |
| c | 3 | Cho phép đổi hai AI cell cùng lúc khi một vòng đổi đơn không còn cải thiện. |
| d | 4, 5 | Dùng đại lượng ở b để lọc nhanh nhiều bộ (vài chục), loại bộ trùng, chỉ đưa 3–5 bộ tốt nhất qua thuật toán 2 và 3 để chấm thật. |
| e | 6 | Đưa việc chọn AI node vào thuật toán: trong mỗi AI cell, chọn node có tổng ETX tới các CGW của cell nhỏ nhất. |
| f | 7, 8 | Thêm hai khoản phụ bật bằng tham số: số cell mất khi hỏng một AI node, và khoảng cách từ AI cell tới tour ước lượng. Bộ nhớ AI node để khi có số. |

Cần bạn quyết: tuổi thọ đặt trước số AI cell hay không (đề xuất a); tuổi thọ mục tiêu bao nhiêu năm; độ dư là yêu cầu hay chỉ báo số.

### 9.8 Thuật toán 1 chi tiết hơn và bản cải tiến thử (mục 482; lần chạy thử làm ngoài yêu cầu, xem mục 9.9)

Log: [logs/2026-12-06_1500-l2-alg1](../../logs/2026-12-06_1500-l2-alg1/README.md). Dữ liệu đầu vào dựng lại trong phiên này (12 bản đồ gần
đều, seed kênh 1, dựng cell và chọn CH phân tán như mục 8), vì dữ liệu của lần chạy trước nằm ở scratchpad của phiên khác.

#### Mảnh liền của đồ thị

Đồ thị ở đây có đỉnh là cell, cạnh là cặp CGW có thật giữa hai cell kề. Mảnh liền là một nhóm cell đi được tới nhau qua các cặp CGW; hai
cell khác mảnh thì không có đường nào nối chúng. Mảnh tách ra khi một hồ hay một dải cell không nối được cắt ngang mạng, hoặc khi nhiều cặp CGW
hỏng. Thuật toán phải giải riêng từng mảnh, vì bản ghi chỉ đi được qua cặp CGW nên AI cell của một cell phải nằm cùng mảnh. Trên 12 bản đồ
seed 1, mỗi bản đồ chỉ có một mảnh (bảng dưới); nhiều mảnh chỉ xuất hiện trong bộ kiểm cắt cặp CGW của mục 9.5 (tới 12 mảnh).

#### Bài phủ tập giải bằng MILP

- Biến: mỗi cell của mảnh có một biến nhận 0 hay 1, bằng 1 khi cell đó được chọn làm AI cell.
- Ràng buộc: với mỗi cell, tổng các biến của những cell nằm trong tầm H của nó phải ít nhất bằng 1, tức có ít nhất một AI cell trong H chặng.
  Ma trận ràng buộc vuông, mỗi hàng là một cell, mỗi cột là một ứng viên, phần tử bằng 1 khi ứng viên nằm trong tầm H.
- Mục tiêu: tổng các biến nhỏ nhất, tức ít AI cell nhất. Ở các điểm xuất phát khác (bước 4 của thuật toán cũ), mỗi biến có chi phí 1 cộng
  một lượng ngẫu nhiên nhỏ, tổng phần cộng thêm dưới 1/2, nên số AI cell tối ưu không đổi mà bộ được chọn có thể khác.
- Bộ giải: `scipy.optimize.milp`, bên dưới là HiGHS (nhánh cận kèm mặt cắt). Lời giải là tối ưu khi trạng thái trả về bằng 0; giới hạn
  300 s cho bài đầu, 60 s cho các bài có nhiễu.
- Cỡ bài trên 12 bản đồ: 119–904 biến và bấy nhiêu ràng buộc; trung bình mỗi cell có 42–75 cell trong tầm 5 chặng (đĩa lục giác đầy đủ là
  91), tổng 5 400–67 000 phần tử khác 0. Mọi bài ở H = 5 giải tới tối ưu, lâu nhất 14,5 s (mục 9.5).

#### Bản cải tiến thử (`p0_aicells2.py`)

Giữ nguyên `p0_aicells.py` để so. Bản thử làm theo đề xuất a, b, d, f của mục 9.7; chưa làm c (đổi hai AI cell cùng lúc) và e (chọn node làm
AI node), vì e cần bảng định tuyến của layer 1 có đường tới mọi node trong cell, hiện chỉ có đường tới CL và CGW.

1. Số AI cell ít nhất: như cũ, giải bài phủ tập trên từng mảnh.
2. Đại lượng thay thế mới, tải cửa vào: gán mỗi cell cho AI cell gần nhất theo số chặng; thiết bị của vùng vào AI cell chia đều qua các cặp
   CGW nhìn ra vùng; trong AI cell, luồng đi theo bảng định tuyến của layer 1 tới AI node; điểm của một bộ là năng lượng một năm của node tốn
   nhất trong các AI cell. Mỗi lần tính mất vài mili giây.
3. Với số AI cell bằng mức tối thiểu: đổi chỗ từng AI cell như cũ, nhưng chấm theo tải cửa vào. Sau khi hội tụ, 8 lần ép một phép đổi ngẫu
   nhiên còn giữ phủ rồi tìm lại; giữ mọi bộ khác nhau tìm được.
4. Chấm thật: 4 bộ có tải cửa vào thấp nhất đưa qua thuật toán 2 (có 4 vòng theo năng lượng) và thuật toán 3; giữ bộ có node tốn nhất ít
   tốn nhất ở ρ = 5. Ghi thêm số cell mất khi hỏng một AI node (lớn nhất và trung bình).
5. Thêm AI cell: nếu node tốn nhất còn quá ngân sách (mặc định 10 kJ một năm, khoảng 3 năm với pin 2 AA chỉ riêng luồng bản ghi), thêm một
   cell làm giảm tải cửa vào nhiều nhất, rồi làm lại bước 3–4; tối đa thêm 4 AI cell. Dừng ở số AI cell đầu tiên đạt ngân sách; bảng mọi số
   AI cell đã thử luôn được ghi ra.

#### Kết quả (12 bản đồ, seed 1, H = 5, ρ = 5)

| Bản đồ | Cũ: số AI cell, node tốn nhất (kJ/năm), mất tối đa khi hỏng một AI node | Mới theo số AI cell: node tốn nhất (mất tối đa) |
|---|---|---|
| Kẻ Gỗ 816 | 19; 19,1; 48 | 19: 17,5 (46); 20: 16,3 (42); 21: 15,9 (36); 22: 14,2 (34); 23: 13,5 (34) |
| Algonquin 816 | 18; 18,4; 52 | 18: 19,4 (53); 19: 17,3 (45); 20: 15,8 (44); 21: 15,0 (38); 22: 14,4 (40) |
| Bàu Sấu 816 | 15; 21,1; 59 | 15: 22,7 (60); 16: 19,8 (52); 17: 18,5 (46); 18: 17,5 (41); 19: 17,1 (36) |
| Kẻ Gỗ 400 | 12; 14,3; 39 | 12: 13,7 (35); 13: 12,5 (35); 14: 11,4 (29); 15: 11,0 (29); 16: 10,2 (26) |
| Algonquin 400 | 10; 17,8; 53 | 10: 20,0 (56); 11: 20,0 (44); 12–14: 17,2 (38–44) |
| Bàu Sấu 400 | 9; 17,7; 49 | 9: 17,9 (47); 10: 16,0 (47); 11: 14,1 (36); 12: 12,7 (31); 13: 12,0 (28) |
| Kẻ Gỗ 200 | 6; 16,1; 50 | 6: 16,5 (50); 7: 13,2 (21); 8: 10,6 (17); 9: 9,6 (11), đạt |
| Algonquin 200 | 7; 12,3; 32 | 7: 11,6 (35); 8: 10,0 (29); 9: 8,8 (20), đạt |
| Bàu Sấu 200 | 5; 15,6; 36 | 5: 15,8 (47); 6: 13,2 (30); 7: 11,6 (21); 8: 10,1 (10); 9: 9,2 (20), đạt |
| Kẻ Gỗ 100 | 3; 15,2; 39 | 3: 15,2 (38); 4: 12,6 (25); 5: 9,8 (16), đạt |
| Algonquin 100 | 4; 13,9; 25 | 4: 14,4 (17); 5: 11,0 (10); 6: 11,0 (9); 7: 8,4 (10), đạt |
| Bàu Sấu 100 | 3; 14,9; 36 | 3: 18,4 (33); 4: 12,9 (9); 5: 9,2 (4), đạt |

Bản thử mất 8–413 s mỗi bản đồ (cũ 6–130 s).

Nhận xét:
- Cùng số AI cell tối thiểu, bản thử kém cũ ở 8/12 bản đồ (tới 24 % ở Bàu Sấu 100) và chỉ hơn ở 3 bản đồ. Tải cửa vào nhắm đúng chỗ: kiểm
  hai bản đồ thì năm node tốn nhất đều nằm trong AI cell (AI node hay CGW, `07-hotspot.txt`). Nhưng nó giả định gán gần nhất và chia đều qua
  cửa vào, khác cách thuật toán 2 gán theo năng lượng và thuật toán 3 dựng cây luồng, nên xếp hạng các bộ sai. Thêm nữa, phép đổi có ép chỉ
  ra 3–6 bộ khác nhau, ít hơn 8 bộ của cách cũ.
- Thêm AI cell hạ node tốn nhất nhiều hơn mọi cách đổi chỗ. So với cách cũ, thêm 1 AI cell hạ node tốn nhất 6–21 % (trừ Algonquin 400), thêm 2 AI cell hạ 12–38 %. Số cell
  mất khi hỏng một AI node cũng giảm, ví dụ Bàu Sấu 100 từ 36 xuống 4 khi có 5 AI cell.
- Ngân sách 10 kJ một năm đạt ở cả 6 bản đồ 100 và 200/km² với 2–3 AI cell thêm; ở 400 và 816/km² chưa đạt sau 4 AI cell thêm (tốt nhất
  10,2–17,1 kJ).
- Ở Algonquin 400, thêm AI cell thứ 11 rồi 13, 14 không hạ được node tốn nhất (17,2 kJ, một CGW trong AI cell): chọn thêm theo tải cửa vào
  không nhắm đúng chỗ nóng thật.

#### Đề xuất cho bản thử tiếp theo

1. Giữ cách cũ (8 bộ từ bài phủ có nhiễu, chấm thật) cho số AI cell tối thiểu, để bản mới không bao giờ kém cũ ở mức này.
2. Khi thêm AI cell, dùng tải cửa vào chỉ để lọc ra khoảng 8 ứng viên, rồi chấm thật từng ứng viên; ưu tiên ứng viên đặt cạnh AI cell đang
   chứa node tốn nhất, để chia luồng của đúng cửa vào đó.
3. Sửa tải cửa vào cho gần thuật toán 3 hơn: chia luồng theo cây của thuật toán 3 thay vì chia đều.
Thời gian ước chừng 5 phút mỗi bản đồ dày; cần bạn đồng ý trước khi chạy, và chốt ngân sách năng lượng hay tuổi thọ mục tiêu.

### 9.9 Thuật toán 1 cải tiến, bản thiết kế (mục 483, chưa cài)

Theo mục 483: phiên bàn thuật toán chỉ cải tiến thuật toán trên giấy; lập trình và chạy là việc của phiên khác. Mục 9.8 là một lần chạy thử
làm ngoài yêu cầu; nó để lại ba dữ kiện dùng cho bản thiết kế này:
- node tốn nhất nằm trong AI cell (AI node hay CGW của AI cell);
- thêm một hai AI cell hạ node tốn nhất nhiều hơn mọi cách đổi chỗ trong cùng số AI cell;
- một đại lượng thay thế nhanh mà giả định cách gán và cách đi khác thuật toán 2 và 3 thì xếp hạng các bộ sai, nên chấm thật vẫn phải là
  bước quyết định.

#### Khái niệm

- Tầm của một cell: các cell cách nó không quá số chặng tối đa (mặc định 5) trên đồ thị cặp CGW.
- Mảnh liền: nhóm cell đi được tới nhau qua cặp CGW (mục 9.8).
- Bộ phủ: tập AI cell mà mọi cell đều có ít nhất một AI cell trong tầm. Bộ phủ tối thiểu: bộ phủ ít AI cell nhất.
- Chấm thật: chạy thuật toán 2 (gán, có vòng theo năng lượng) rồi thuật toán 3 (chi phí) cho một bộ, lấy năng lượng một năm của node tốn
  nhất cho luồng bản ghi.
- AI cell nóng: AI cell chứa node tốn nhất sau khi chấm thật.
- Nhánh nóng: các cell mà luồng bản ghi của chúng đi qua node tốn nhất; thuật toán 3 biết điều này khi dựng cây luồng.
- Ngân sách năng lượng: năng lượng một năm tối đa node tốn nhất được tiêu cho luồng bản ghi, suy từ tuổi thọ mục tiêu và dung lượng pin
  (ví dụ 3 năm, pin 2 AA khoảng 30 kJ, trừ phần nền của thiết bị).

#### Đầu vào, đầu ra

- Đầu vào: đồ thị cặp CGW, số thiết bị mỗi cell, bảng định tuyến trong cell của layer 1, số chặng tối đa, ngân sách năng lượng, số AI cell
  thêm tối đa, thuật toán 2 và 3 làm hàm chấm.
- Đầu ra: tập AI cell; bảng theo từng số AI cell đã thử (năng lượng node tốn nhất, số cell mất khi hỏng một AI node); lý do dừng (đạt ngân
  sách, hay hết số AI cell được thêm).

#### Các bước

1. **Tầm và mảnh liền.** Với mỗi cell, lấy tầm bằng BFS trên đồ thị cặp CGW. Tách đồ thị thành các mảnh liền; các bước sau làm riêng từng
   mảnh rồi gộp.
2. **Bộ phủ tối thiểu và các bộ khác nhau có kiểm soát.** Giải bài phủ tập bằng MILP như mục 9.8: mỗi cell một biến 0 hay 1, mỗi cell một
   ràng buộc "có ít nhất một AI cell trong tầm", mục tiêu là ít AI cell nhất. Sau khi có một bộ, thêm một ràng buộc cấm lặp lại nó: trong
   các cell của bộ vừa tìm, số cell được chọn lại không quá số AI cell trừ đi một số d (mặc định 2), rồi giải lại với ràng buộc giữ đúng số AI
   cell tối thiểu. Lặp tới khi có 8 bộ hoặc không còn bộ nào. Cách này thay cho nhiễu ngẫu nhiên của bản cũ: mỗi bộ mới chắc chắn khác các bộ
   trước ít nhất d AI cell.
3. **Chấm thật từng bộ, giữ bộ tốt nhất.** Như bước 5 của bản cũ. Nhờ vậy ở số AI cell tối thiểu, bản mới không kém bản cũ.
4. **Đổi chỗ quanh điểm nóng.** Với bộ đang giữ, tìm AI cell nóng. Ứng viên đổi là các cell kề AI cell nóng (trong 1–2 chặng) mà khi AI cell
   nóng dời sang đó thì bộ vẫn phủ; thường dưới 20 ứng viên. Chấm thật từng ứng viên, nhận phép đổi tốt nhất nếu nó hạ node tốn nhất. Lặp
   tới khi không còn phép đổi nào có lợi hoặc tối đa vài vòng. Bước này thay cho đổi chỗ theo cận cân tải của bản cũ: chỉ đổi ở chỗ nóng
   thật, và chấm bằng chi phí thật.
5. **Kiểm ngân sách.** Node tốn nhất không quá ngân sách thì dừng, trả bộ đang giữ.
6. **Thêm một AI cell nhắm vào nhánh nóng.** Ứng viên là các cell thuộc nhánh nóng, xếp theo lượng luồng chúng mang (cell gần AI cell nóng
   mang nhiều nhất). Lấy khoảng 8 cell đầu, thêm thử từng cell làm AI cell mới, chấm thật, giữ cell làm node tốn nhất thấp nhất. Cell mới
   cắt nhánh nóng thành hai vùng, nên luồng qua cửa vào đang quá tải giảm. Quay lại bước 4 với bộ mới, rồi bước 5.
7. **Dừng khi hết số AI cell được thêm.** Nếu đã thêm tới giới hạn mà chưa đạt ngân sách, trả bộ tốt nhất và báo rõ chưa đạt. Phần đỉnh
   năng lượng còn lại khi đó thuộc layer 3: chọn node làm AI node, thêm cặp CGW ở cửa vào, xoay vai node chuyển tiếp.
8. **Ghi bảng và độ dư.** Với mỗi số AI cell đã thử, ghi năng lượng node tốn nhất và số cell mất khi hỏng một AI node (cell chỉ có đúng một
   AI cell trong tầm). Nếu bạn chọn độ dư là yêu cầu, đổi ràng buộc ở bước 2 thành "có ít nhất hai AI cell trong tầm" cho mọi cell hoặc cho
   các cell có nhiều thiết bị.

#### Chi phí tính, ước lượng

Mỗi lần chấm thật mất cỡ vài giây tới khoảng 10 s ở bản đồ dày (mục 9.3). Bước 3 tốn 8 lần chấm; bước 4 tốn dưới 20 lần mỗi vòng; bước 6 tốn
khoảng 8 lần mỗi AI cell thêm. Với 4 AI cell thêm và 2 vòng đổi chỗ mỗi lần, cỡ 200 lần chấm, tức vài phút tới nửa giờ ở bản đồ dày. Nếu cần
nhanh hơn: giảm số vòng đổi chỗ, hoặc chấm thuật toán 2 không có vòng theo năng lượng ở bước 4 và chỉ chấm đủ ở bộ cuối mỗi số AI cell.

#### Việc cần layer 1 làm thêm

Chọn node nào trong AI cell làm AI node (đề xuất e của mục 9.7) cần bảng định tuyến có đường từ mọi node trong cell tới node đó. Hiện bảng
chỉ có đường tới CL và CGW. Nếu layer 1 tính thêm đường tới vài node ứng viên trong mỗi cell, bước 4 có thể đổi cả vị trí AI node trong cell.

#### Cần bạn quyết

- Tuổi thọ mục tiêu (từ đó ra ngân sách năng lượng), và số AI cell thêm tối đa chấp nhận được.
- Độ dư: chỉ báo số, hay đặt thành yêu cầu ở bước 2.

#### Bộ giải MILP và heuristic (mục 484)

- Bài phủ tập là NP-khó: không có thuật toán nào được biết giải mọi trường hợp trong thời gian đa thức, và thời gian xấu nhất có thể tăng
  theo hàm mũ. NP-khó nói về thời gian, không nói về độ đúng của lời giải.
- HiGHS giải bằng nhánh cận: nới biến 0–1 thành số thực để có bài LP (giải nhanh), cho một cận dưới của số AI cell; chia nhánh trên các
  biến lẻ; thêm mặt cắt để siết cận; dùng heuristic nội bộ để sớm có lời giải khả thi. Khi lời giải khả thi tốt nhất bằng cận dưới (trong
  dung sai), bộ giải dừng và báo tối ưu, kèm một chứng nhận: không bộ phủ nào ít AI cell hơn.
- Vì vậy kết quả "tối ưu" của bộ giải đáng tin. Chỗ cần để ý là khi chạm giới hạn thời gian: bộ giải trả lời giải tốt nhất đã có cùng khoảng
  cách tới cận dưới, khi đó lời giải chưa chắc tối ưu và phải báo khoảng cách đó. Thuật toán 2 hiện chấp nhận khoảng cách 1 %, tức lời giải của
  nó chỉ được bảo đảm cách tối ưu không quá 1 %.
- Trên 12 bản đồ ở H = 5, mọi bài phủ giải tới tối ưu, lâu nhất 14,5 s (mục 9.5). Bài khó lên khi H nhỏ (H = 3 tới 25 s, bài có nhiễu chạm trần
  60–300 s), vì khi đó cần nhiều AI cell hơn và có nhiều bộ gần bằng nhau.
- Heuristic tham lam (mỗi bước chọn cell phủ thêm được nhiều cell chưa phủ nhất) chạy tức thì nhưng không có chứng nhận; về lý thuyết nó chỉ
  bảo đảm không quá khoảng 1 + ln(số cell lớn nhất trong một tầm) lần tối ưu, cỡ 5 lần ở đây [chung], còn thực tế thường chỉ thừa vài AI cell.
- Đề xuất: giữ MILP cho bước tìm số AI cell ít nhất, vì nó nhanh ở cỡ bài này và cho đúng số tối ưu làm mốc. Dùng heuristic tham lam theo hai
  cách: làm lời giải khởi đầu cho MILP (bộ giải dừng sớm hơn), và làm phương án dự phòng khi MILP chạm giới hạn thời gian, kèm báo khoảng cách
  giữa số AI cell của heuristic và cận dưới LP. Phần còn lại của thuật toán 1 (đổi chỗ, thêm AI cell) vốn là heuristic, nên không cần MILP ở đó.

#### Lời giải đầu cho MILP và phương án dự phòng (mục 485)

Khái niệm dùng ở đây:
- Lời giải đầu: một bộ phủ khả thi nạp cho bộ giải trước khi chạy. Bộ giải coi nó là lời giải tốt nhất đang có, nên ngay từ đầu đã bỏ được
  mọi nhánh không thể ít AI cell hơn nó.
- Cận dưới làm tròn: giá trị bài LP nới (mục 9.8) làm tròn lên số nguyên. Mục tiêu là số AI cell, luôn nguyên, nên không bộ phủ nào ít hơn số này.
- Khoảng cách theo AI cell: số AI cell của lời giải tốt nhất trừ cận dưới làm tròn. Bằng 0 là tối ưu; bằng 2 nghĩa là lời giải thừa nhiều nhất
  2 AI cell. Báo theo AI cell dễ đọc hơn phần trăm.

Heuristic sinh lời giải đầu, chạy trong từng mảnh liền:
1. Tham lam: lặp lại, chọn cell phủ thêm được nhiều cell chưa phủ nhất; hoà thì chọn cell có nhiều thiết bị chưa phủ hơn, còn hoà nữa thì theo
   thứ tự cell cố định để chạy lại ra cùng kết quả.
2. Bỏ thừa: duyệt các AI cell theo thứ tự ngược với lúc chọn, bỏ AI cell nào mà mọi cell nó phủ đều đã có AI cell khác phủ. Tham lam hay chọn
   thừa ở những bước đầu, bước này gỡ phần đó.
3. Gộp hai thành một: với mỗi cặp AI cell cách nhau không quá 2H chặng, lấy các cell chỉ hai AI cell này phủ; nếu có một cell phủ được hết
   chúng thì thay cả hai bằng cell đó. Lặp tới khi không gộp được nữa.

Ba bước tốn cỡ phần nghìn tới phần trăm giây ở 904 cell, không đáng kể so với MILP.

Cách nạp lời giải đầu:
- Kiểm trước khi gọi MILP: giải bài LP nới (dưới 1 s). Nếu số AI cell của heuristic bằng cận dưới làm tròn thì heuristic đã tối ưu, có chứng
  nhận, bỏ qua MILP.
- `scipy.optimize.milp` (bản 1.18.1 đang cài) không có chỗ nạp lời giải đầu: tuỳ chọn chỉ gồm `disp`, `node_limit`, `presolve`, `time_limit`,
  `mip_rel_gap`. Có hai cách:
  - Dùng `highspy`, giao diện Python chính thức của HiGHS (chưa cài, cài bằng pip), gọi `setSolution` để nạp bộ phủ của heuristic rồi mới giải.
    Đây là cách đúng nghĩa lời giải đầu, và nên dùng.
  - Giữ scipy, thêm ràng buộc tổng các biến không quá số AI cell của heuristic trừ 1, tức chỉ hỏi bộ giải có bộ phủ nào ít hơn heuristic không.
    Bộ giải báo vô nghiệm thì heuristic là tối ưu (cũng là một chứng nhận); chạm trần mà không tìm được thì dùng heuristic. Cách này không cần
    thư viện mới, nhưng bộ giải không cầm sẵn bộ phủ nào, và chứng minh vô nghiệm có thể lâu ngang chứng minh tối ưu.
- Ở bước sinh các bộ phủ tối thiểu khác nhau bằng ràng buộc cấm lặp (mục 9.9, bước 1), lời giải đầu cho bài sau là bộ trước đã qua vài phép đổi
  giữ phủ sao cho khác bộ trước ít nhất 2 AI cell; không tìm được bộ như vậy thì không nạp.

Thuật toán cũ lấy điểm xuất phát khác bằng cách cộng nhiễu nhỏ vào chi phí. Mục tiêu khi đó không còn nguyên, nên bộ giải không dùng được việc làm
tròn cận dưới để đóng khoảng cách và phải phân biệt các bộ chỉ chênh nhau phần nghìn. Đây có thể là lý do bài có nhiễu ở H = 3 chạm trần trong khi
bài không nhiễu chỉ mất 25 s (mục 9.5); chưa kiểm. Ràng buộc cấm lặp của mục 9.9 giữ mục tiêu nguyên nên không mắc chỗ này.

Giới hạn của bộ giải, mỗi giới hạn kèm dấu hiệu và cách xử lý:

| Giới hạn | Dấu hiệu | Xử lý |
|---|---|---|
| Thời gian: NP-khó nên có bài chạy rất lâu | trạng thái 1, có lời giải | lấy bộ ít AI cell hơn giữa bộ giải và heuristic; báo khoảng cách theo AI cell, cận dưới lấy từ `mip_dual_bound` |
| | trạng thái 1, không có lời giải | dùng heuristic, báo khoảng cách so với cận dưới LP |
| Kết quả phụ thuộc máy: cùng trần thời gian, máy chậm dừng ở lời giải kém hơn | khó thấy, chỉ lộ khi so hai lần chạy | trong thí nghiệm, đặt trần theo số nút (`node_limit`) thay cho thời gian; số nút không phụ thuộc máy nên chạy lại ra cùng kết quả |
| Bộ nhớ: cây nhánh phình ở bài lớn | trạng thái 4, hay tiến trình bị dừng | dùng heuristic; chạy lại với trần số nút nhỏ hơn |
| Cỡ bài: tầm H chứa tới 3H² + 3H + 1 cell, nên số phần tử khác 0 tăng theo bình phương H; H nhỏ thì cần nhiều AI cell và có nhiều bộ gần bằng nhau, bài khó hơn | thời gian tăng nhanh khi giảm H hay mở rộng miền | đã đo: H = 5 tới 14,5 s; H = 3 tới 25 s, có nhiễu thì chạm trần 60 s. Chưa có số cho H = 2 hay miền lớn hơn 25 km²; trước khi chạy dải tham số mới thì đo thời gian một bản đồ lớn nhất trước |
| Dung sai: bộ giải dừng khi khoảng cách tương đối dưới `mip_rel_gap` (mặc định 0,0001) | không có | với mục tiêu nguyên 5–40 AI cell, dung sai này nhỏ hơn 1 AI cell nên "tối ưu" là tối ưu thật. Thuật toán 2 dùng 1 %, khi đó phải báo khoảng cách |
| Không lặp lại giữa phiên bản: đổi phiên bản HiGHS hay số luồng có thể ra bộ phủ tối ưu khác, cùng số AI cell | bộ AI cell khác giữa hai lần chạy | ghi phiên bản scipy hay highspy vào log; so kết quả bằng số AI cell và năng lượng, không bằng danh sách cell |

Luồng chọn lời giải trong mỗi mảnh liền:
1. Chạy heuristic ba bước được bộ phủ của heuristic; giải bài LP nới được cận dưới làm tròn.
2. Hai số bằng nhau: dùng bộ của heuristic, ghi nguồn "heuristic, tối ưu".
3. Ngược lại: chạy MILP có nạp lời giải đầu, trần thời gian mặc định 300 s cho bài đầu (trong thí nghiệm dùng trần số nút).
4. Bộ giải báo tối ưu: dùng lời giải của bộ giải.
5. Chạm trần: dùng bộ ít AI cell hơn giữa bộ giải và heuristic, ghi nguồn "chạm trần" cùng khoảng cách theo AI cell.
6. Trạng thái khác hay lỗi: dùng bộ của heuristic, ghi khoảng cách so với cận dưới.
7. Mọi trường hợp đều ghi vào bảng đầu ra: nguồn lời giải, số AI cell, cận dưới, khoảng cách, thời gian, số nút, phiên bản bộ giải.

Khoảng cách khác 0 ít ảnh hưởng tới kết quả cuối của thuật toán 1, vì số AI cell tối thiểu chỉ là điểm xuất phát; các bước sau vẫn thêm AI cell
tới khi node tốn nhất đạt ngân sách năng lượng. Thứ bị ảnh hưởng là con số "thêm bao nhiêu AI cell so với tối thiểu" trong bảng kết quả, nên con
số đó tính so với cận dưới làm tròn, không so với lời giải. Bài MILP của thuật toán 2 (cân tải có ràng buộc vùng liền) dùng được cùng cách,
lời giải đầu là gán mỗi cell về AI cell gần nhất rồi sửa cho liền; phần đó bàn khi kiểm thuật toán 2.

### 9.10 Thuật toán 1, phát biểu đầy đủ hai phiên bản để giao cài đặt (mục 486; cài ở mục 9.11)

Mục này gộp mục 9.9 và phần bộ giải (mục 484–485) thành một bản phát biểu đủ để phiên cài đặt làm theo mà không phải đọc lại các mục trước.
Có hai phiên bản. Bản heuristic không gọi bộ giải nào trong thuật toán 1. Bản bộ giải dùng MILP cho phần tìm bộ phủ tối thiểu, heuristic làm
lời giải đầu và phương án dự phòng. Hai bản chỉ khác ở bước 2; các bước còn lại vốn là heuristic và giống hệt nhau.

#### Khái niệm

- Tầm của một cell: các cell cách nó không quá số chặng tối đa trên đồ thị cặp CGW.
- Mảnh liền: nhóm cell đi được tới nhau qua cặp CGW.
- Bộ phủ: tập AI cell mà mọi cell có ít nhất một AI cell trong tầm. Bộ phủ tối thiểu là bộ ít AI cell nhất.
- Phép đổi giữ phủ: thay một AI cell bằng một cell khác mà bộ vẫn là bộ phủ. Cell thay được phải nằm trong tầm của mọi cell mà chỉ AI cell bị
  thay phủ.
- Chấm thật: chạy thuật toán 2 rồi thuật toán 3 cho một bộ AI cell, lấy năng lượng một năm của node tốn nhất cho luồng bản ghi.
- AI cell nóng: AI cell chứa node tốn nhất sau khi chấm thật.
- Nhánh nóng: các cell có luồng bản ghi đi qua node tốn nhất.
- Ngân sách năng lượng: năng lượng một năm tối đa node tốn nhất được tiêu cho luồng bản ghi.
- Cận dưới: số AI cell mà không bộ phủ nào ít hơn được. Bản bộ giải lấy từ bài LP nới; bản heuristic lấy từ tập cell rời (dưới đây).
- Tập cell rời: các cell từng đôi cách nhau hơn hai lần số chặng tối đa. Tầm của chúng không chồng nhau, nên mỗi cell cần một AI cell riêng, và
  số cell của tập là một cận dưới.

#### Đầu vào, đầu ra, tham số

Đầu vào: đồ thị cặp CGW có thật, số thiết bị mỗi cell, bảng định tuyến trong cell của layer 1, thuật toán 2 và 3 làm hàm chấm.

Thuật toán 3 phải trả thêm hai thứ mà bản hiện tại chưa trả: node tốn nhất nằm ở cell nào, và danh sách cell nguồn có luồng đi qua node đó
kèm lượng luồng của từng cell.

Đầu ra:
- tập AI cell, kèm cờ AI cell trùng cell tâm cụm;
- bảng theo từng số AI cell đã thử, ghi năng lượng node tốn nhất, AI cell nóng, số cell mất khi hỏng một AI node (lớn nhất và trung bình);
- lý do dừng: đạt ngân sách, hay hết số AI cell được thêm;
- cận dưới và khoảng cách theo AI cell ở bước 2, cùng nguồn của bộ phủ (heuristic, MILP tối ưu, MILP chạm trần);
- số lần chấm thật, thời gian từng bước, hạt ngẫu nhiên, phiên bản bộ giải.

| Tham số | Mặc định | Dùng ở |
|---|---|---|
| số chặng tối đa | 5 | mọi bước |
| ngân sách năng lượng | chờ bạn quyết | bước 5 |
| số AI cell thêm tối đa | chờ bạn quyết, tạm 4 | bước 7 |
| độ dư (báo số hay yêu cầu phủ hai lần) | báo số | bước 2, 8 |
| số bộ phủ khác nhau | 8 | bước 2, 3 |
| hai bộ khác nhau ít nhất | 2 AI cell | bước 2 |
| vùng ứng viên đổi chỗ quanh AI cell nóng | 2 chặng | bước 4 |
| số vòng đổi chỗ tối đa | 3 | bước 4 |
| số ứng viên thêm AI cell | 8 | bước 6 |
| hạt ngẫu nhiên | 1 | bước 2 bản heuristic |
| số lần thử tham lam ngẫu nhiên | 200 | bước 2 bản heuristic |
| trần bộ giải | 300 s bài đầu, 60 s bài sau; trong thí nghiệm dùng trần số nút | bước 2 bản bộ giải |

Khi chấm thật hoà nhau, ưu tiên bộ có ít cell mất khi hỏng một AI node hơn, rồi bộ có tổng năng lượng luồng bản ghi thấp hơn.

#### Bước 1. Tầm và mảnh liền (chung)

BFS từ mỗi cell trên đồ thị cặp CGW, dừng ở số chặng tối đa, được tầm của cell. Tách đồ thị thành các mảnh liền. Bước 2 làm riêng từng mảnh;
từ bước 3 trở đi làm trên cả đồ thị, vì thuật toán 2 và 3 đã xử lý nhiều mảnh.

#### Bước 2, bản heuristic. Bộ phủ tối thiểu và các bộ khác nhau

Trong mỗi mảnh liền:
1. Tham lam: lặp lại, chọn cell phủ thêm được nhiều cell chưa phủ nhất; hoà thì chọn cell có nhiều thiết bị chưa phủ hơn, còn hoà thì theo thứ
   tự cell cố định.
2. Bỏ thừa: duyệt AI cell theo thứ tự ngược lúc chọn, bỏ AI cell nào mà mọi cell nó phủ đều có AI cell khác phủ.
3. Gộp hai thành một: với mỗi cặp AI cell cách nhau không quá hai lần số chặng tối đa, lấy các cell chỉ hai AI cell này phủ; có một cell phủ
   được hết chúng thì thay cả hai bằng cell đó. Lặp tới khi không gộp được.
4. Tham lam ngẫu nhiên: làm lại 1–3 nhiều lần (200 lần), mỗi lần ở bước 1 chọn ngẫu nhiên trong ba cell phủ thêm nhiều nhất thay vì luôn lấy
   cell đầu, và ở bước 2 duyệt theo thứ tự ngẫu nhiên. Giữ các bộ có số AI cell ít nhất đã gặp.
5. Lọc khác nhau: trong các bộ ít AI cell nhất, giữ lần lượt bộ nào khác mọi bộ đã giữ ít nhất 2 AI cell, tới khi đủ 8 bộ. Chưa đủ 8 thì sinh
   thêm từ các bộ đã giữ bằng chuỗi phép đổi giữ phủ ngẫu nhiên, mỗi chuỗi tới khi bộ mới khác bộ gốc ít nhất 2 AI cell.
6. Cận dưới: dựng tập cell rời bằng tham lam (lấy cell xa nhất các cell đã lấy, tới khi không còn cell nào cách mọi cell đã lấy hơn hai lần số
   chặng tối đa). Ghi khoảng cách giữa số AI cell của bộ tốt nhất và số cell của tập này.

Gộp các mảnh: bộ thứ k của cả đồ thị là hợp bộ thứ k của từng mảnh; mảnh nào ít bộ hơn thì dùng lại bộ đầu của mảnh đó.

Nếu độ dư là yêu cầu: các bước trên đổi "phủ" thành "phủ hai lần" với các cell phải dư; bước 2 chỉ bỏ AI cell khi mọi cell vẫn đủ số lần phủ;
cận dưới từ tập cell rời nhân hai.

Bản này không bảo đảm số AI cell tối thiểu; nó báo khoảng cách so với cận dưới. Cận dưới từ tập cell rời thường lỏng hơn cận LP, nên khoảng
cách báo ra có thể lớn hơn khoảng cách thật.

#### Bước 2, bản bộ giải. Bộ phủ tối thiểu và các bộ khác nhau

Trong mỗi mảnh liền:
1. Chạy bước 2.1–2.3 của bản heuristic, được bộ phủ của heuristic.
2. Giải bài LP nới của bài phủ tập (mỗi cell một biến từ 0 tới 1, mỗi cell một ràng buộc có tổng các biến trong tầm ít nhất 1, mục tiêu tổng
   các biến nhỏ nhất), làm tròn lên được cận dưới. Bằng số AI cell của heuristic thì dùng bộ của heuristic, ghi "heuristic, tối ưu".
3. Ngược lại giải MILP cùng bài với biến 0 hay 1, nạp bộ của heuristic làm lời giải đầu (`highspy`, hàm `setSolution`). Chi phí mỗi biến bằng 1,
   không cộng nhiễu.
4. Theo trạng thái: tối ưu thì dùng lời giải MILP; chạm trần thì dùng bộ ít AI cell hơn giữa MILP và heuristic, ghi khoảng cách theo AI cell;
   lỗi hay trạng thái khác thì dùng bộ heuristic, ghi khoảng cách so với cận dưới LP.
5. Bộ khác nhau: thêm ràng buộc cấm lặp cho bộ vừa có (trong các cell của bộ đó, số cell được chọn lại không quá số AI cell trừ 2) và ràng buộc
   giữ đúng số AI cell của bộ đầu, giải lại. Lời giải đầu cho mỗi lần giải lại là một bộ sinh từ bộ trước bằng chuỗi phép đổi giữ phủ, khác mọi
   bộ đã có ít nhất 2 AI cell; không tìm được thì không nạp. Dừng khi đủ 8 bộ, khi bộ giải báo vô nghiệm (hết bộ cùng số AI cell), hay khi chạm
   trần; chạm trần thì bổ sung bằng bước 2.5 của bản heuristic.

Gộp các mảnh như bản heuristic. Nếu độ dư là yêu cầu: vế phải của ràng buộc phủ bằng 2 với các cell phải dư.

Nếu không muốn thêm thư viện `highspy`, giữ `scipy.optimize.milp` và thay bước 3 bằng: thêm ràng buộc tổng các biến không quá số AI cell của
heuristic trừ 1; vô nghiệm thì heuristic tối ưu, chạm trần mà không có lời giải thì dùng heuristic.

#### Bước 3. Chấm thật các bộ, giữ bộ tốt nhất (chung)

Chấm thật 8 bộ của bước 2, giữ bộ có node tốn nhất thấp nhất. Ghi dòng đầu của bảng đầu ra.

#### Bước 4. Đổi chỗ quanh điểm nóng (chung)

1. Lấy AI cell nóng của bộ đang giữ.
2. Ứng viên: các cell trong 2 chặng quanh AI cell nóng mà phép đổi AI cell nóng sang đó giữ phủ. Thường dưới 20 cell.
3. Chấm thật từng ứng viên; nhận ứng viên tốt nhất nếu nó hạ node tốn nhất.
4. Đổi xong, AI cell nóng có thể sang chỗ khác; lặp lại từ 4.1, tối đa 3 vòng hay tới khi không còn phép đổi có lợi.

#### Bước 5. Kiểm ngân sách (chung)

Node tốn nhất không quá ngân sách thì dừng, trả bộ đang giữ, lý do "đạt ngân sách".

#### Bước 6. Thêm một AI cell nhắm vào nhánh nóng (chung)

1. Ứng viên: các cell của nhánh nóng, xếp theo lượng luồng đi qua node tốn nhất, lấy 8 cell đầu. Bỏ cell đã là AI cell.
2. Thêm thử từng ứng viên làm AI cell mới, chấm thật; giữ ứng viên làm node tốn nhất thấp nhất.
3. Ghi một dòng vào bảng đầu ra, rồi quay lại bước 4 với bộ mới, sau đó bước 5.

#### Bước 7. Dừng khi hết số AI cell được thêm (chung)

Đã thêm tới giới hạn mà chưa đạt ngân sách thì trả bộ tốt nhất đã gặp, lý do "chưa đạt", kèm năng lượng node tốn nhất. Phần đỉnh năng lượng còn
lại khi đó thuộc layer 3.

#### Bước 8. Độ dư (chung)

Với bộ trả về và mỗi dòng của bảng: đếm, cho từng AI cell, số cell chỉ có đúng AI cell đó trong tầm; ghi số lớn nhất và trung bình.

#### So sánh hai phiên bản

| | Bản heuristic | Bản bộ giải |
|---|---|---|
| Số AI cell tối thiểu | không bảo đảm; báo khoảng cách so với cận từ tập cell rời | bảo đảm khi bộ giải báo tối ưu; chạm trần thì báo khoảng cách so với cận LP |
| Bộ khác nhau | lọc từ các lần tham lam ngẫu nhiên và chuỗi phép đổi; có thể không đủ 8 bộ cùng số tối thiểu | ràng buộc cấm lặp, chắc chắn khác nhau và cùng số tối thiểu |
| Thời gian bước 2 | dưới vài giây | đã đo tới 14,5 s mỗi bài ở số chặng tối đa 5; mỗi bộ khác nhau một lần giải |
| Phụ thuộc | không thư viện tối ưu | `highspy`, hay `scipy` với cách thay ở trên |
| Chạy lại ra cùng kết quả | có, khi cố định hạt ngẫu nhiên | có khi dùng trần số nút và cùng phiên bản bộ giải |
| Tổng thời gian | do chấm thật quyết định (cỡ 200 lần chấm), hai bản gần như nhau | như bên trái |

Thuật toán 1 dùng thuật toán 2 để chấm, mà thuật toán 2 hiện giải MILP. Vì vậy bản heuristic của thuật toán 1 chỉ không dùng bộ giải ở phần của
riêng nó; muốn cả chuỗi không dùng bộ giải thì thuật toán 2 cần bản heuristic, sẽ bàn khi kiểm thuật toán 2.

#### Kiểm cho phiên cài đặt

- Bộ kiểm cũ của mục 9.5 (đồ thị dựng tay, cắt cặp CGW, dồn thiết bị, số chặng 3, 5, 8): mọi bộ trả về là bộ phủ, phủ hai lần khi độ dư là yêu
  cầu.
- Bản bộ giải: trên đồ thị dựng tay biết sẵn số tối thiểu, bước 2 ra đúng số đó; cận dưới LP không lớn hơn số AI cell.
- Bản heuristic: cận từ tập cell rời không lớn hơn số AI cell; so số AI cell với bản bộ giải trên 12 bản đồ.
- Ở số AI cell tối thiểu, node tốn nhất không cao hơn thuật toán cũ (`p0_aicells.py`) trên cùng bản đồ, vì bước 3 có thể chọn lại bộ của thuật
  toán cũ nếu thêm nó vào danh sách chấm.
- Mỗi dòng bảng đầu ra: node tốn nhất không tăng khi số AI cell tăng (bước 6 chỉ giữ ứng viên tốt nhất, nhưng có thể không hạ được; khi đó ghi
  rõ).
- Cùng hạt ngẫu nhiên và cùng trần số nút thì chạy lại ra cùng tập AI cell.

#### Cần bạn quyết trước khi giao

- Ngân sách năng lượng (hay tuổi thọ mục tiêu) và số AI cell thêm tối đa.
- Độ dư: báo số hay yêu cầu.
- Giao cả hai bản để so, hay chỉ một bản.

### 9.11 Cài đặt thuật toán 1 theo mục 9.10 (mục 487)

Mã: [`analysis/p0_aicells3.py`](analysis/p0_aicells3.py), hai bản chọn bằng `--version heuristic` hay `--version solver`;
`p0_aicells.py` và `p0_aicells2.py` giữ nguyên để so. Thuật toán 3 (`p0_aicost.py`) có thêm tham số `trace`: cho một node, trả các cell nguồn
có bản ghi đi qua node đó và lượng luồng mỗi cell mang trên đường tới node đó, đúng phần mục 9.10 yêu cầu. Hình:
[`analysis/fig_ai_alg1_1206.py`](analysis/fig_ai_alg1_1206.py). Log: [logs/2026-12-06_1646-l2-alg1-910](../../logs/2026-12-06_1646-l2-alg1-910/README.md).
Đầu vào là cell, cặp CGW, bảng định tuyến và cụm của mục 8 (seed 1) trên 12 bản đồ; hình vẽ trên Kẻ Gỗ 200 node/km².

Chỗ mục 9.10 để ngỏ, bản cài chọn như sau:
- Ngân sách năng lượng 10 kJ một năm như mục 9.8, thêm tối đa 4 AI cell; cả hai chờ bạn chốt.
- Độ dư chỉ báo số; chưa cài bản "phủ hai lần".
- Bản bộ giải dùng `scipy.optimize.milp` theo phương án thay thế mục 9.10 đã nêu (ràng buộc số AI cell không quá số của heuristic trừ 1, không
  nạp lời giải đầu), vì máy chưa có `highspy`; thêm thư viện là việc bạn quyết.
- AI cell nóng: khi node tốn nhất là node chuyển tiếp nằm ngoài AI cell, lấy AI cell của vùng chứa node đó.
- Bước 6 xếp ứng viên theo lượng luồng cell mang trên đường tới node tốn nhất, theo mục 9.9 ("cell gần AI cell nóng mang nhiều nhất"). Câu
  của mục 9.10 ("xếp theo lượng luồng đi qua node tốn nhất") đọc được theo nghĩa luồng của riêng từng cell nguồn; lần cài đầu làm theo nghĩa
  này thì ứng viên thực chất là các cell nhiều thiết bị nhất, nên đã sửa.
- Mỗi dòng của bảng ghi trạng thái sau khi đổi chỗ (bước 4) xong ở số AI cell đó; từng lần đổi và thêm ghi riêng trong `trail` của tệp kết quả.
- Chấm thật dùng ρ = 5, tỉ lệ camera 0,3, như mục 9.4 và 9.8.

#### Bước 1. Tầm và mảnh liền

Cả 12 bản đồ liền một mảnh. Mỗi cell có 12–91 cell trong tầm 5 chặng; trung vị tăng theo mật độ, 44 ở 100/km² và 68–83 ở 816/km² (đĩa lục
giác đầy đủ có 91 cell). Cặp cell kề nhau không có CGW chỉ có ở 100 và 200/km², nhiều nhất 12 cặp (Kẻ Gỗ 100).

![Hình 22. Bước 1: tầm của các cell](figures/ai1-s1-ranges-kego200.png)

Hình 22. Kẻ Gỗ 200: xanh lá càng đậm thì cell có càng nhiều cell trong tầm (19 tới 78); nét cam là cặp cell kề không có CGW; viền xanh dương
là tầm của cell có ít cell trong tầm nhất (mũi đông nam), viền đen là tầm của cell có nhiều nhất; xanh nhạt là hồ.

#### Bước 2. Bộ phủ tối thiểu và các bộ khác nhau

Cả hai bản chạy trên 12 bản đồ, seed 1 ([`step2.py`](../../logs/2026-12-06_1646-l2-alg1-910/step2.py)). Mọi bộ trả về là bộ phủ, hai bộ bất
kỳ của cùng một bản khác nhau ít nhất 2 AI cell.

| Bản đồ | Heuristic: tham lam một lần | Heuristic: tốt nhất sau 200 lần | Cận từ cell rời | Số bộ | Giây | LP nới | Bộ giải: số AI cell | Nguồn | Số bộ | Giây |
|---|---|---|---|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 4 | 3 | 3 | 4 | 0,14 | 3,0 | 3 | MILP, tối ưu | 4 | 0,16 |
| Kẻ Gỗ 200 | 7 | 7 | 5 | 8 | 0,18 | 6,0 | 6 | MILP, tối ưu | 8 | 0,43 |
| Kẻ Gỗ 400 | 12 | 12 | 10 | 8 | 0,7 | 11,333 | 12 | heuristic, bằng cận LP | 8 | 1,68 |
| Kẻ Gỗ 816 | 21 | 20 | 17 | 8 | 1,68 | 18,333 | 19 | MILP, tối ưu | 8 | 4,46 |
| Algonquin 100 | 4 | 4 | 4 | 8 | 0,09 | 4,0 | 4 | heuristic, bằng cận LP | 8 | 0,18 |
| Algonquin 200 | 8 | 7 | 5 | 8 | 0,32 | 7,0 | 7 | MILP, tối ưu | 8 | 0,64 |
| Algonquin 400 | 11 | 10 | 8 | 8 | 0,56 | 10,0 | 10 | MILP, tối ưu | 8 | 1,82 |
| Algonquin 816 | 22 | 19 | 13 | 8 | 2,01 | 17,25 | 18 | MILP, tối ưu | 8 | 11,07 |
| Bàu Sấu 100 | 3 | 3 | 2 | 8 | 0,1 | 3,0 | 3 | heuristic, bằng cận LP | 8 | 0,29 |
| Bàu Sấu 200 | 6 | 5 | 4 | 8 | 0,22 | 5,0 | 5 | MILP, tối ưu | 8 | 0,54 |
| Bàu Sấu 400 | 11 | 10 | 7 | 8 | 0,59 | 9,0 | 9 | MILP, tối ưu | 8 | 3,62 |
| Bàu Sấu 816 | 19 | 16 | 10 | 8 | 1,17 | 14,5 | 15 | MILP, tối ưu | 8 | 12,6 |

Bản bộ giải ra số tối thiểu ở cả 12 bản đồ, lâu nhất 12,6 s; ba bản đồ dừng ngay vì cận LP làm tròn lên bằng số của heuristic. Bản heuristic
bằng số tối thiểu ở 7 bản đồ và thừa đúng 1 AI cell ở 5 bản đồ (Kẻ Gỗ 200 và 816, Algonquin 816, Bàu Sấu 400 và 816), mỗi bản đồ dưới 2,1 s;
200 lần tham lam ngẫu nhiên hạ được 0–3 AI cell so với một lần tham lam. Cận từ tập cell rời lỏng: chỉ bằng số tối thiểu ở 2 bản đồ (Kẻ Gỗ
100, Algonquin 100), kém tới 5 AI cell ở Algonquin 816 và Bàu Sấu 816, nên khoảng cách bản heuristic báo ra lớn hơn khoảng cách thật. Kẻ Gỗ 100 chỉ có 4 bộ tối thiểu khác nhau từng đôi ít
nhất 2 AI cell: bản bộ giải báo hết bộ, bản heuristic gặp 1 bộ và sinh thêm 3 bằng chuỗi phép đổi.

![Hình 23. Bước 2: các bộ phủ của hai bản](figures/ai1-s2-covers-kego200.png)

Hình 23. Kẻ Gỗ 200. Trái: bản heuristic (8 bộ 7 AI cell); phải: bản bộ giải (8 bộ 6 AI cell). Tím càng đậm thì cell càng có mặt trong nhiều
bộ trong 8 bộ; xám là cell không bộ nào chọn; chấm đen là 5 cell rời nhau cho cận dưới; xanh nhạt là hồ. Bản bộ giải có hai cell phía bắc nằm
trong cả 8 bộ.

#### Bước 3–8 trên Kẻ Gỗ 200

Chạy trọn hai bản với ngân sách 10 kJ, thêm tối đa 4 AI cell. Bảng ghi node tốn nhất (kJ một năm, ρ = 5) và số cell mất khi hỏng một AI node
(lớn nhất / trung bình) ở mỗi số AI cell, kèm bản thử của mục 9.8 và thuật toán cũ trên cùng bản đồ.

| Số AI cell | Bản bộ giải | Bản heuristic | Bản thử mục 9.8 (`p0_aicells2.py`) | Cũ (`p0_aicells.py`) |
|---|---|---|---|---|
| 6 | 16,2 (50 / 24,8) | – | 16,5 (50) | 16,1 (50) |
| 7 | 14,2 (44 / 17,4) | 13,4 (33 / 20,9) | 13,2 (21) | – |
| 8 | 13,7 (37 / 11,0) | 13,6 (33 / 15,5) | 10,6 (17) | – |
| 9 | 9,66 (18 / 5,0), đạt | 10,4 (26 / 8,9) | 9,6 (11), đạt | – |
| 10 | – | 8,63 (22 / 4,9), đạt | – | – |

Từng bước của bản bộ giải:
- Bước 3: 8 bộ 6 AI cell cho node tốn nhất 16,2–17,3 kJ; bộ nào cũng có một AI cell phủ một mình 50 cell. Giữ bộ 16,2 kJ, cao hơn bộ của thuật
  toán cũ 0,1 kJ. Mục 9.10 dự kiến đưa bộ cũ vào danh sách chấm để bước 3 không kém cũ; bản cài có tùy chọn `--with-old` cho việc này nhưng lần
  chạy này chưa dùng.
- Bước 4 ở 6 AI cell: quanh AI cell nóng không có phép đổi nào giữ phủ, nên không đổi. Ở bộ phủ tối thiểu, AI cell nóng thường không có chỗ
  dời.
- Bước 6 lần một: nhánh nóng có 46 cell; thêm AI cell sát AI cell nóng hạ node tốn nhất từ 16,2 xuống 14,2 kJ. Lần hai, ứng viên tốt nhất không
  hạ được (14,2 lên 14,3); bước 4 sau đó đổi AI cell nóng mới và hạ xuống 13,7. Lần ba hạ còn 10,2, rồi bước 4 đổi hai lần còn 9,66 kJ.
- Bước 5 dừng ở 9 AI cell, đạt ngân sách. Bước 7 không phải dùng.
- Bước 8: số cell mất khi hỏng một AI node giảm từ 50 xuống 18 (trung bình từ 24,8 xuống 5,0).

Bản heuristic bắt đầu từ 7 AI cell, vì bước 2 của nó không tìm được bộ 6. Ở 7 AI cell nó lại tốt hơn bản bộ giải (13,4 so với 14,2 kJ);
chưa kiểm vì sao, có thể vì chọn trong 8 bộ 7 AI cell khác nhau cho nhiều lựa chọn hơn một bộ 6 cộng một AI cell thêm. Nó đạt ngân sách ở 10
AI cell (8,63 kJ), nhiều hơn bản bộ giải một AI cell.

So với bản thử của mục 9.8, bản mới kém ở 7 và 8 AI cell (14,2 và 13,7 so với 13,2 và 10,6 kJ), bằng nhau ở 9. Chưa kiểm nguyên nhân.
Chỗ khác nhau rõ nhất giữa hai bản: sau mỗi lần thêm, bản thử cho đổi chỗ mọi AI cell (chấm bằng tải cửa vào), còn bản mới chỉ đổi quanh AI
cell nóng trong 2 chặng và chỉ thêm trong nhánh nóng. Dữ liệu của mục 9.8 dựng lại ở phiên khác với cùng seed; số của thuật toán cũ trùng
nhau (6 AI cell, 16,1 kJ, 50 cell), nên hai bảng so được.

Thời gian: bản bộ giải 222 s khi máy rảnh (lần chạy đầu, trước khi sửa bước 6), 568 s khi máy bận; bản heuristic 373 s và 788 s; 88–102 lần
chấm thật. Bước 4 chiếm 69–91 % thời gian, vì mỗi vòng chấm thật tới 17 ứng viên.

![Hình 24. Bước 3: bộ phủ được chấm thật tốt nhất](figures/ai1-s3-scored-kego200.png)

Hình 24. Bản bộ giải, bộ 6 AI cell tốt nhất (16,2 kJ). Mỗi vùng gửi bản ghi về một AI cell có một màu nhạt, nét đen là ranh giới vùng; sao
trắng là AI cell; chấm đỏ là 15 node tốn nhất (to theo năng lượng); vòng đen là node tốn nhất; ô xanh dương là hồ.

![Hình 25. Bước 4: đổi chỗ quanh AI cell nóng](figures/ai1-s4-swap-kego200.png)

Hình 25. Bản bộ giải, lần đổi đầu tiên được nhận (8 AI cell). Trái: trước khi đổi; vòng xanh dương là AI cell nóng, viền xanh dương là 6 cell
ứng viên. Phải: sau khi đổi sang ứng viên tốt nhất (vòng xanh dương), node tốn nhất từ 14,3 xuống 13,7 kJ và chuyển sang vùng khác (vòng đen).

![Hình 26. Bước 5: node tốn nhất theo số AI cell](figures/ai1-s5-budget-kego200.png)

Hình 26. Trục ngang là số AI cell (6 tới 10), trục đứng là năng lượng một năm của node tốn nhất (8 tới 17 kJ); đen tròn là bản bộ giải, xanh
vuông là bản heuristic; nét đứt đỏ là ngân sách 10 kJ. Bản có nhãn trục: tệp cùng tên thêm `-labelled`.

![Hình 27. Bước 6: thêm AI cell vào nhánh nóng](figures/ai1-s6-add-kego200.png)

Hình 27. Bản bộ giải, lần thêm đầu tiên (6 lên 7 AI cell). Trái: nhánh nóng, cell tô đỏ càng đậm thì mang càng nhiều luồng trên đường tới
node tốn nhất (vòng đen, AI node của AI cell nóng phía đông bắc); viền xanh dương là 8 ứng viên; sao trắng là AI cell. Phải: sau khi thêm AI
cell mới, node tốn nhất từ 16,2 xuống 14,2 kJ và chuyển sang AI cell phía bắc (vòng đen).

![Hình 28. Bước 7–8: bộ cuối và độ dư](figures/ai1-s7-final-kego200.png)

Hình 28. Bản bộ giải, bộ cuối 9 AI cell (9,66 kJ). Trái: vùng và 15 node tốn nhất như hình 24; sao trắng là AI cell có trong bộ tối thiểu, sao
đen là AI cell thêm hay đã dời. Phải: số AI cell trong tầm của từng cell; đỏ nhạt là chỉ một (cell đó mất AI cell nếu AI node này hỏng),
xanh đậm dần là hai, ba, bốn trở lên.

### 9.12 Kiểm lại thuật toán 2, gán cell phụ thuộc (mục 489; đề xuất, chưa sửa mã)

Theo khuôn của mục 481: thuật toán đã cài theo từng bước, chỗ hở, đề xuất. Đọc mã [`p0_aiassign.py`](analysis/p0_aiassign.py) và phần
dựng cây luồng của [`p0_aicost.py`](analysis/p0_aicost.py); số liệu lấy từ mục 9.2–9.5, không chạy lại.

Khái niệm dùng ở đây:
- Vùng của một AI cell: các cell gửi bản ghi về AI node của AI cell đó.
- Cell đi trước: với cell c và AI cell a, một cell kề c gần a hơn đúng một chặng trên đồ thị cặp CGW.
- Cửa vào AI cell: các cặp CGW nối AI cell với cell kề trong vùng, cộng đường từ CGW đó tới AI node.
- Gán gần nhất: mỗi cell về AI cell ít chặng nhất.

#### Thuật toán đã cài

Chạy ở BS sau thuật toán 1. Đầu vào: đồ thị cặp CGW, tập AI cell, số thiết bị mỗi cell, số chặng tối đa (mặc định 5); ở bước 4 thêm bảng định
tuyến của layer 1. Đầu ra: AI cell của từng cell, số chặng tới nó.

1. Lựa chọn: BFS từ mỗi cell, các AI cell trong số chặng tối đa là lựa chọn của cell đó; số chặng đo trên cả đồ thị. AI cell bắt buộc giữ chính
   nó.
2. Cân tải (MILP thứ nhất). Mỗi cặp cell và AI cell lựa chọn có một biến 0 hay 1, thêm một biến thực là tải lớn nhất. Ràng buộc:
   - mỗi cell gán đúng một AI cell;
   - với mỗi AI cell, tổng số thiết bị các cell gán cho nó không quá tải lớn nhất;
   - liền vùng: cell c chỉ được gán cho a khi ít nhất một cell đi trước của c (với a) cũng gán cho a. Nhờ vậy vùng liền và mỗi cell có một
     đường ngắn nhất tới AI cell nằm trọn trong vùng.
   Mục tiêu: tải lớn nhất nhỏ nhất. Sai số chấp nhận 1 %, trần 60 s. Kết quả làm tròn lên số nguyên.
3. Đường ngắn (MILP thứ hai). Cùng biến và ràng buộc, thêm tải lớn nhất không vượt kết quả bước 2. Mục tiêu: tổng số chặng nhân số thiết bị nhỏ
   nhất. Sai số 1 %. Bộ giải không ra lời giải thì lấy lời giải bước 2.
4. Vòng theo năng lượng, 4 vòng. Mỗi vòng:
   - thuật toán 3 tính năng lượng một năm của mọi node; mỗi vùng lấy node tốn nhất của nó;
   - trọng số của mỗi AI cell bằng năng lượng node tốn nhất chia số thiết bị của vùng, lấy trung bình nhân với trọng số vòng trước để đỡ dao
     động;
   - chạy lại bước 2–3 với số thiết bị nhân trọng số.
   Giữ cách gán có node tốn nhất thấp nhất trong 5 cách (ban đầu và 4 vòng).

Sau đó thuật toán 3 dựng cây luồng trong từng vùng: từ vòng xa nhất vào, mỗi cell chọn cell đi trước đang mang ít luồng nhất (ưu tiên cell
trong vùng). Phần này quyết định luồng chia qua các cửa vào ra sao, nhưng nằm ở thuật toán 3, không ở thuật toán 2.

Thời gian tối đa 7,5 s mỗi lần. Kết quả (mục 9.4): bước 1–3 hạ node tốn nhất 0–8 %, bước 4 hạ thêm 6–11 %; 2 trên 60 lần chạy kém cách gán gần
nhất (Kẻ Gỗ 100/km² seed 2 tốn hơn 14 %).

#### Chỗ hở

| # | Ở bước | Chỗ hở |
|---|---|---|
| 1 | 2–3 | Đích của MILP là số thiết bị, trong khi điều cần hạ là node tốn nhất, nằm ở cửa vào AI cell (mục 9.6). Cân số thiết bị chỉ hạ node tốn nhất 0–8 %. |
| 2 | 4 | Vòng theo năng lượng là phép lặp không có bảo đảm hội tụ: mỗi vòng đổi trọng số mọi vùng cùng lúc, kết quả phụ thuộc số vòng, và có lần kém cả cách gán gần nhất (14 %). Mỗi vùng chỉ có một trọng số, còn điểm nóng nằm ở một cửa vào cụ thể; vùng có một cửa quá tải và các cửa khác rảnh vẫn bị phạt như nhau. |
| 3 | sau bước 4 | Thứ quyết định điểm nóng là luồng chia qua các cửa vào, do quy tắc chọn cell đi trước ít luồng nhất của thuật toán 3 quyết định một cách tham lam. Thuật toán 2 chỉ chọn cell nào thuộc vùng nào, không điều khiển được việc chia này. |
| 4 | 3 | Chi phí đường đi tính bằng số chặng cell, không tính ETX và số chặng node bên trong cell. Mục 464 đã chốt mô hình tải dùng ETX của từng cell. Ở mật độ thấp cell to, một chặng cell là nhiều chặng node. |
| 5 | 2 | Nếu MILP thứ nhất chạm trần 60 s mà chưa có lời giải, mã lỗi ngay (đọc giá trị của lời giải rỗng), không có phương án dự phòng. Chưa xảy ra vì lâu nhất 7,5 s, nhưng thuật toán 1 bản mục 9.10 gọi thuật toán 2 hàng trăm lần. |
| 6 | 2 | Ràng buộc liền vùng dùng đường ngắn nhất trên cả đồ thị. Cell có đường ngắn nhất đi qua vùng khác thì không được gán dù có đường dài hơn một chặng nằm trong vùng; ở quanh hồ việc này có thể loại những cách gán hợp lý. |
| 7 | ngoài các bước | Không tính phần AI node phải xử lý: năng lượng chạy mô hình nhận dạng và bộ nhớ đều tăng theo số bản ghi của vùng, tức theo số thiết bị. Thuật toán 3 chỉ tính năng lượng radio. Đây lại là lý do thật để cân số thiết bị, nhưng chưa được đưa vào. |
| 8 | ngoài các bước | Không có AI cell dự phòng cho từng cell. Hỏng một AI node thì các cell của vùng không biết gửi về đâu; mục 9.2 đo 29–64 cell ra ngoài tầm. |
| 9 | ngoài các bước | Thuật toán 1 (mục 9.10) gọi thuật toán 2 kèm 4 vòng cho mỗi lần chấm thật, cỡ 200 lần; mỗi lần tới 7,5 s, tức có thể tới 25 phút chỉ riêng phần gán. |

#### Đề xuất

| # | Sửa chỗ hở | Đề xuất |
|---|---|---|
| a | 1, 2, 3 | Thay vòng theo năng lượng bằng đổi cell biên quanh điểm nóng, chấm bằng thuật toán 3, giống bước 4 của thuật toán 1. Tìm node tốn nhất; lấy các cell của vùng nóng có luồng đi qua node đó, nằm ở biên vùng; thử chuyển từng cell sang vùng kề mà vẫn giữ liền vùng và trong tầm; nhận lần chuyển hạ node tốn nhất nhiều nhất; lặp tới khi không còn lần chuyển có lợi hay hết số vòng. Mỗi lần chấm khoảng 1 s, mỗi vòng vài tới chục ứng viên. |
| b | 3 | Đưa việc chia luồng qua các cửa vào thành một phần của thuật toán 2: sau khi có vùng, trong mỗi vùng chọn cell đi trước cho từng cell sao cho luồng lớn nhất qua một cửa vào nhỏ nhất (bài luồng nhỏ, mỗi vùng vài chục cell, giải tham lam hay LP). Thuật toán 3 chỉ còn tính năng lượng trên cây đã chọn. |
| c | 4 | Bước 3 tính chi phí đường đi bằng tổng ETX dọc đường node (bảng định tuyến layer 1 đã có), thay cho số chặng cell. |
| d | 5, 9 | Lời giải đầu và phương án dự phòng như mục 485: gán gần nhất, hoà thì lấy AI cell có số thứ tự nhỏ nhất. Cách gán này luôn thoả ràng buộc liền vùng (cell đi trước của c, gần a hơn một chặng, cũng có a là một AI cell gần nhất; nếu nó có AI cell gần nhất khác số nhỏ hơn thì AI cell đó cũng gần c nhất, trái với cách chọn của c). Hiện bản `--nearest` phá hoà theo khoảng cách tâm cell nên chưa chắc thoả. Khi thuật toán 1 chấm thật, dùng bản nhẹ (bước 1–3 hay đề xuất a với ít vòng), chỉ chấm đủ ở bộ cuối của mỗi số AI cell. |
| e | 6 | Nới liền vùng thành "có đường trong vùng không dài hơn đường ngắn nhất quá một chặng"; giữ nguyên nếu ràng buộc cũ chưa gây hại trên bản đồ thật. Cần đo trước: đếm cell có cách gán bị loại bởi ràng buộc cũ. |
| f | 7 | Thuật toán 3 cộng năng lượng xử lý của AI node theo số bản ghi (chip AI tiết kiệm, mục 449) và kiểm bộ nhớ AI node khi có số. Khi đó cân số thiết bị ở bước 2 có lý do rõ, và node tốn nhất có thể chuyển hẳn sang AI node. |
| g | 8 | Mỗi cell ghi thêm một AI cell dự phòng: AI cell thứ hai trong tầm, ưu tiên vùng kề; báo số cell không có dự phòng. Khi một AI node hỏng, cell chuyển sang dự phòng mà không chờ BS tính lại. |

Bản heuristic hoàn toàn của thuật toán 2 (cần cho chuỗi không dùng bộ giải, mục 9.10): gán gần nhất như d, rồi đổi cell biên để cân tải theo
số thiết bị (chuyển cell biên từ vùng nặng sang vùng kề nhẹ hơn, giữ liền vùng), rồi đề xuất a. Bản bộ giải giữ bước 2–3 hiện có, nạp gán gần
nhất làm lời giải đầu, rồi đề xuất a thay cho bước 4.

Thứ tự đề nghị: d trước (sửa lỗi khi chạm trần, rẻ), rồi a và c, rồi b; f và g cần bạn quyết.

#### Cần bạn quyết

- Có đưa năng lượng xử lý và bộ nhớ của AI node vào thuật toán 3 không (đề xuất f), và lấy số nào cho chip AI.
- AI cell dự phòng cho từng cell (đề xuất g): chỉ báo số, hay làm thành đầu ra bắt buộc.

## 10. Hình từng bước của các thuật toán pha 0 (mục 493, 07/12)

Chạy lại bằng mã đã cài, không đổi thuật toán, trên Kẻ Gỗ 200 node/km² seed kênh 1, để mỗi bước của mỗi thuật toán có một hình. Mã chỉ thêm
phần ghi lại kết quả từng bước: `p0_cells.py --dump`, `p0_aiassign.assign(trace=...)`, `p0_aicost.cost(tree=...)`; `p0_ch.choose(trace=...)`
có sẵn. Mọi đầu ra chạy lại giống từng byte với lần trước (cell, CGW, bảng định tuyến, cụm, CH), và phép gán chạy lại trong script vẽ hình
giống phép gán của `p0_aiassign.py`. Log: [logs/2026-12-07_1620-p0-steps](../../logs/2026-12-07_1620-p0-steps/README.md). Hai thuật toán khác
đã có hình từng bước: chia cụm tập trung theo trục ([REVIEW](REVIEW-vi.md) mục 4.10) và chọn AI cell theo mục 9.10 (mục 9.11).

### 10.1 Dựng cell (layer 1, thuật toán 1)

[`p0_cells.py`](analysis/p0_cells.py) mặc định: 4 971 node, 253 cell. Các hình 30–34 vẽ một cell điển hình (20 node, 2 node mạnh, đủ 6 cell
kề), hình 29 vẽ thêm hai vòng cell quanh nó. Hình vẽ: [`analysis/fig_cells_1207.py`](analysis/fig_cells_1207.py).

1. Cell từ toạ độ: mọi node tự tính đúng cell của mình.
2. Beacon và bản tin hàng xóm: thử 74 719 cặp node, dùng được 42 545 liên kết, 38 382 liên kết trong cùng cell; ETX ước lượng lệch so với
   kênh thật trung vị 9 %, phân vị 90 % là 38 %.
3. Lan trạng thái liên kết: luật phát lại theo vùng phủ tốn 89 387 khung, ít hơn 10 % so với mọi node đều phát lại (99 887); mọi node nhận đủ.
   Ở cell trong hình, 18–20 trên 20 node vẫn phát lại mỗi bản tin, vì mỗi node chỉ nối trung bình 15,5 trên 19 node còn lại.
4. Bầu CL: 53 % CL là node mạnh; CL cách tâm cell trung vị 89 m; chi phí gom thật của CL cao hơn node tốt nhất trong cell trung vị 11 %.
5. CGW: 638 trên 642 cặp cell kề có cặp CGW, chất lượng liên kết trung vị 0,98, dài trung vị 62 m; 631 cặp còn một liên kết dự phòng.
6. Bảng định tuyến: tới CL nhiều nhất 2 chặng (77 % đi thẳng), tới CGW nhiều nhất 3 chặng; cả bước 2 và 3 tốn trung bình 27 khung mỗi node.

![Hình 29. Dựng cell, bước 1](figures/cb-s1-cell-kego200.png)

Hình 29. Mỗi cell một màu nhạt (hai cell kề không cùng màu); chấm là node, cùng màu đậm với cell nó tự tính ra.

![Hình 30. Dựng cell, bước 2](figures/cb-s2-links-kego200.png)

Hình 30. Cell giữa và 6 cell kề: nét xám là liên kết dùng được trong cell (đậm theo chất lượng), nét cam là liên kết dùng được giữa hai cell
kề; tam giác là node mạnh.

![Hình 31. Dựng cell, bước 3](figures/cb-s3-flood-kego200.png)

Hình 31. Một bản tin trạng thái liên kết lan từ node có vòng đen: chấm xanh là node phát lại, chấm trắng chỉ nghe; nét xanh là lần nghe đầu
tiên của mỗi node; nét xám nhạt là liên kết trong cell.

![Hình 32. Dựng cell, bước 4](figures/cb-s4-cl-kego200.png)

Hình 32. Node tô xanh lá càng đậm thì ETX trung bình tới các node khác càng nhỏ; tam giác là node mạnh; vòng xanh dương là node đủ điều kiện
(ETX trung bình trong 10 % so với nhỏ nhất, node mạnh trong 30 %); sao lớn là CL, node đủ điều kiện có năng lực cao nhất.

![Hình 33. Dựng cell, bước 5](figures/cb-s5-cgw-kego200.png)

Hình 33. Nét cam là liên kết dùng được từ cell giữa sang 6 cell kề; nét đen đậm nối hai ô vuông đen là cặp CGW được chọn với mỗi cell kề.

![Hình 34. Dựng cell, bước 6](figures/cb-s6-routes-kego200.png)

Hình 34. Nét đen là chặng kế tiếp của mỗi node trên đường tới CL (sao); nét đứt xanh là chặng kế tiếp tới CGW xa CL nhất (vòng xanh); ô vuông
đen là 6 CGW của cell.

### 10.2 Chọn CH phân tán (layer 1, thuật toán 2)

[`p0_ch.py`](analysis/p0_ch.py) mặc định, cỡ cụm đích 20 cell (2,08 km²), 165 cell có ứng viên CH. Hình vẽ:
[`analysis/fig_ch_1207.py`](analysis/fig_ch_1207.py).

1. Vùng: lưới lục giác thô chia miền thành 23 vùng.
2. Hạt giống: 23 hạt giống, 6 vòng, 1 379 tin.
3. Sóng: 4 vòng là mọi cell vào cụm.
4. Cụm nhỏ: 5 cụm dưới nửa cỡ đích tan vào cụm kề, 29 cell đổi cụm.
5. Cân bằng: 3 vòng, 10 lần chuyển, 17 cell đổi cụm; còn 18 cụm, mỗi cụm 13–15 cell.
6. Tâm: 12 trong 18 cụm có cell tâm khác hạt giống.
7. CH: 13 trong 18 CH là CL của cell tâm, 5 CH là node mạnh khác CL. Cả 7 bước tốn trung bình 3,7 khung mỗi node.

![Hình 35. Chọn CH, bước 1](figures/ch-s1-zones-kego200.png)

Hình 35. Mỗi vùng của lưới thô một màu nhạt, nét đen là ranh giới; dấu cộng là tâm vùng (có tâm rơi ngoài miền); chấm xám là cell có ứng viên
CH; ô xanh dương là hồ.

![Hình 36. Chọn CH, bước 2](figures/ch-s2-seeds-kego200.png)

Hình 36. Như hình 35; chấm đen là hạt giống, mỗi vùng một hạt giống.

![Hình 37. Chọn CH, bước 3](figures/ch-s3-wave-kego200.png)

Hình 37. Cụm sau lượt sóng, mỗi cụm một màu, nét đen là ranh giới; chấm đen là hạt giống.

![Hình 38. Chọn CH, bước 4](figures/ch-s4-small-kego200.png)

Hình 38. Dấu nhân đỏ là hạt giống của cụm nhỏ đã tan; gạch đỏ là cell đổi cụm; chấm đen là hạt giống còn lại.

![Hình 39. Chọn CH, bước 5](figures/ch-s5-balance-kego200.png)

Hình 39. Cụm sau khi cân bằng; gạch đỏ là cell được chuyển sang cụm kề.

![Hình 40. Chọn CH, bước 6](figures/ch-s6-centre-kego200.png)

Hình 40. Sao trắng là cell tâm (cell có ứng viên với tổng chặng tới mọi cell của cụm nhỏ nhất); chấm đen là hạt giống; mũi tên xanh chỉ từ hạt
giống tới tâm khi hai chỗ khác nhau.

![Hình 41. Chọn CH, bước 7](figures/ch-s7-ch-kego200.png)

Hình 41. Sao đen là CH trùng CL của cell tâm; sao trắng là CH là node mạnh khác CL, chấm xám nối kèm là CL.

### 10.3 Gán cell phụ thuộc (layer 2, thuật toán 2)

[`p0_aiassign.py`](analysis/p0_aiassign.py) mặc định (H = 5, 4 vòng theo chi phí) trên 9 AI cell mà thuật toán 1 bản bộ giải chọn (mục 9.11).
Hình vẽ: [`analysis/fig_ai23_1207.py`](analysis/fig_ai23_1207.py).

1. Lựa chọn: 45 cell chỉ có một AI cell trong tầm, 155 cell có hai, 42 có ba, 11 có bốn trở lên.
2. Cân tải: phép gán làm AI cell nhận nhiều thiết bị nhất nhận ít nhất cho mức 577 thiết bị; các AI cell nhận 464–577.
3. Ít chặng nhất dưới mức đó: 43 cell đổi vùng so với bước 2.
4. Gán lại theo chi phí: node tốn nhất qua các vòng là 12,8; 9,8; 9,8; 10,5; 9,7 kJ một năm (ρ = 5); giữ vòng 4. So với bước 3, 28 cell đổi
   vùng; AI cell bận nhất nhận 614 thiết bị, chặng trung bình 2,6, nhiều nhất 5, mọi vùng liền. Cả thuật toán chạy 29 s.

![Hình 42. Gán cell, bước 1](figures/as-s1-options-kego200.png)

Hình 42. Số AI cell trong tầm 5 chặng của mỗi cell: đỏ nhạt là một, xanh lá đậm dần là hai, ba, bốn trở lên; sao là AI cell; ô xanh dương là hồ.

![Hình 43. Gán cell, bước 2](figures/as-s2-balance-kego200.png)

Hình 43. Mỗi vùng gửi bản ghi về một AI cell có một màu nhạt, nét đen là ranh giới vùng; sao to theo số thiết bị vùng gửi về.

![Hình 44. Gán cell, bước 3](figures/as-s3-shortest-kego200.png)

Hình 44. Như hình 43, sau bước 3; gạch đỏ là cell đổi vùng so với bước 2.

![Hình 45. Gán cell, bước 4](figures/as-s4-rounds-kego200.png)

Hình 45. Trái: năng lượng một năm của node tốn nhất (trục đứng, 9,7 tới 12,8 kJ) qua các vòng (trục ngang, vòng 0 là bước 3); vòng xanh là
vòng được giữ. Phải: phép gán được giữ, gạch đỏ là cell đổi vùng so với bước 3, chấm đỏ là 15 node tốn nhất, vòng đen là node tốn nhất.

### 10.4 Chi phí hợp tác (layer 2, thuật toán 3)

[`p0_aicost.py`](analysis/p0_aicost.py) mặc định (chia đều luồng, ρ = 1 và 5, tỉ lệ camera 0,3) trên phép gán của mục 10.3.

1. Tốc độ: mỗi thiết bị sinh 0,3 × ρ / 3600 bản ghi mỗi giây, mỗi bản ghi 528 B chia thành 99 B mỗi khung; ở ρ = 5 mỗi cell sinh 0,018–0,058
   khung mỗi giây.
2. Đường cell: luồng của mỗi vùng dồn theo cây về AI cell; AI cell bận nhất nhận luồng của 614 thiết bị.
3. Đường node: trong mỗi cell luồng theo bảng định tuyến của layer 1 tới CGW dẫn ra cell kế tiếp, trong AI cell tới AI node; mỗi khung sinh ra
   cần trung bình 9,7 lần phát trên cả đường đi, tính cả phát lại.
4. Năng lượng và thời gian bận: node tốn nhất là AI node của AI cell (6, −14), 9,66 kJ một năm ở ρ = 5; node chuyển tiếp tốn nhất 9,55 kJ,
   phân vị 99 % của node chuyển tiếp 5,15 kJ; kênh bận nhất 1,6 % thời gian, cũng ở cell (6, −14).

![Hình 46. Chi phí, bước 1](figures/co-s1-rates-kego200.png)

Hình 46. Cell tô cam càng đậm thì sinh càng nhiều khung mỗi giây (0,018 tới 0,058); sao là AI cell; xanh nhạt là hồ.

![Hình 47. Chi phí, bước 2](figures/co-s2-cell-paths-kego200.png)

Hình 47. Vùng như hình 45 (màu nhạt); nét đen nối mỗi cell với cell kế tiếp trên đường về AI cell (sao), dày theo luồng nó mang.

![Hình 48. Chi phí, bước 3](figures/co-s3-node-paths-kego200.png)

Hình 48. AI cell (6, −14) chứa node tốn nhất và 6 cell kề: nét đen là chặng node được dùng, dày theo số lần phát của node gửi; ô vuông đen là
CGW; chấm xám là node; sao là AI node.

![Hình 49. Chi phí, bước 4](figures/co-s4-energy-kego200.png)

Hình 49. Trái: mỗi node một chấm, đỏ càng đậm và càng to thì càng tốn năng lượng cho luồng bản ghi; vòng đen là node tốn nhất; sao là AI cell.
Phải: cell tô tím theo phần thời gian kênh trong cell bận, nét cam nối hai cell có cặp CGW, dày và đậm theo phần thời gian bận của cặp đó.
