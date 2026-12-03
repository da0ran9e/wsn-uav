---
status: current
updated: 2026-12-03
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
