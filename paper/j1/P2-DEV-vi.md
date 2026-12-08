---
status: current
updated: 2026-12-08
---
# J1 pha 2: bộ điều khiển đường bay xác minh (chatlog mục 495)

Cài đặt bài (P2) ở [STATEMENT](STATEMENT-vi.md) mục V.4 (ý 67–70): đội 2, UAV cánh quay, chọn lúc cất cánh và ô xác minh kế tiếp trong khi
báo cáo của các AI cell tới BS dần dần. Mã ở `paper/j1/analysis/p2_verify.py` (mô phỏng và bộ điều khiển) và `p2_compare.py` (so sánh từng
cặp); hình vẽ bằng `fig_p2_1208.py`, mỗi hình có bản không chữ và bản `-labelled` trong `figures/` (tiền tố `p2-`); log ở
[logs/2026-12-08_0353-p2-verify](../../logs/2026-12-08_0353-p2-verify/README.md).

Pha 1 và layer suy luận vị trí của pha 2 chưa có thiết kế, nên tài liệu này dùng một bộ sinh kịch bản và một bộ suy luận tạm để chạy được
bộ điều khiển. Số liệu dưới đây đo bộ điều khiển trong khung đó, chưa phải số của cả hệ.

## Khái niệm mới

- Trọng số của ô: xác suất người đang dừng ở ô đó, tính từ các báo cáo đã tới BS và các ô đã xác minh; tổng trọng số mọi ô bằng 1.
- Khối sắp tới: tổng trọng số của các vùng chưa báo cáo mà BS chờ báo cáo trong lúc đội 2 bay tới ô kế tiếp và xác minh nó (vùng trễ hẹn
  cũng tính).
- Dời: đội 2 chờ báo cáo trên không và bay dần về tâm có trọng số của khối sắp tới.
- Đổi hướng: một báo cáo tới khi đội 2 đang bay thì chặng bị cắt ở chỗ đó và bộ điều khiển quyết định lại.
- Mốc tham chiếu: đội 2 biết ô có người ngay khi vùng của ô đó báo cáo, bay thẳng từ BS tới. Đây không phải chặn dưới, vì đội 2 đã dời
  tới gần thì có thể tới sớm hơn mốc này.
- Chặn dưới: đội 2 biết ô có người ngay từ báo cáo đầu, bay thẳng từ BS tới. Mọi chính sách ở đây đều chờ báo cáo đầu ở BS nên không
  chính sách nào nhanh hơn chặn này.
- Bộ lọc tiến: cách tính trọng số theo từng bước thời gian của người đi bộ, cộng dồn mọi đường đi có thể (mục 2).

## 1. Giả định

Thế giới lấy từ đầu ra pha 0 của Kẻ Gỗ 200 node/km², seed kênh 1 (P0-DEV mục 10): 253 ô có mạng, 9 AI cell của `p0_aicells3.py` bản bộ
giải, vùng phụ thuộc của `p0_aiassign.py`, BS của bản đồ. Đội 1 (cánh bằng, 50 m/s) bay từ BS tới đầu tour ước lượng của `p0_axis.py`
(bước 1–5) rồi bay theo tour, tổng 37,2 km kể cả chặng từ BS; đội 1 qua một AI cell lúc nó bay gần tâm ô đó nhất, từ 1,6 tới 11,1 phút sau khi cất cánh. Thời
gian tính từ lúc đội 1 cất cánh.

| Nhóm | Giả định | Nguồn |
|---|---|---|
| Đội 2 | 15 m/s; xác minh một ô 78 s, luôn đúng | ý 40; ý 41 còn mở, tạm coi luôn đúng |
| Đội 2 | pin 30 phút bay, thay pin ở BS 5 phút; chờ ở BS cho tới báo cáo đầu | đề xuất (ý 67 chỉ yêu cầu trong sức bền và cất cánh sau báo cáo đầu) |
| Người | lạc 3 giờ trước khi đội 1 cất cánh, ở một ô bất kỳ như nhau | ý 42; 3 giờ là đề xuất |
| Người | đi bộ 0,4 m/s qua các ô (mỗi bước một khoảng cách tâm ô, 346 m, khoảng 14 phút), giữ hướng với xác suất 0,6, không quay ngược nếu còn đường khác; đi 0,5–2,5 giờ rồi dừng hẳn trước pha 1 | ý 43 còn mở, đây là đề xuất |
| Phát hiện | mỗi lần đi qua một ô được ghi với xác suất 0,7, lúc ghi nằm trong lần đi qua (ở ô cuối: trong thời gian dừng) | ý 44 |
| Điểm | binormal, độ tách 2,5; báo cáo kèm lúc ghi của bản ghi khớp nhất (ô không có bản ghi thì lúc ghi ngẫu nhiên) | ý 22, 45 |
| Báo cáo | AI cell báo cáo cả vùng sau khi đội 1 qua nó 4–8 phút (chuyển tiếp, đối sánh, LoRa); BS chờ ở mức giữa, 6 phút | đề xuất, chờ lịch thật từ mô phỏng pha 1 |
| Phạm vi | chỉ giữ nhiệm vụ có ít nhất một bản ghi (2 trên 1002 lần rút bị bỏ) | ý 26 |
| Kết thúc | quá 3 giờ sau khi đội 1 cất cánh mà chưa thấy thì tính là không tìm thấy | đề xuất |

Với giả định này, ô người dừng có bản ghi trong 72 % nhiệm vụ. 28 % còn lại chỉ có bản ghi ở các ô người đã đi qua trước đó.

## 2. Suy luận vị trí tạm

Trọng số theo ý 47: tiên nghiệm đều, điểm và lúc ghi của mọi ô đã báo cáo, mô hình di chuyển; ô chưa báo cáo giữ phần của mình. Cách tính
là bộ lọc tiến trên lưới ô:

- thời gian chia theo bước đi bộ, tính từ lúc người lạc; người xuất phát ở một ô bất kỳ, mỗi bước sang một ô kề bất kỳ, hoặc dừng hẳn sau
  một số bước suy từ khoảng thời gian đi;
- một bước ở một ô đã báo cáo được nhân hệ số theo bằng chứng của ô: lớn khi lúc ghi của ô rơi vào bước đó và điểm cao, bằng 0,3 khi
  không khớp (lần đi qua không được ghi); ô chưa báo cáo nhân 1;
- trọng số của một ô là xác suất người dừng ở ô đó, cộng qua mọi số bước đi; ô đã xác minh không có người thì trọng số về 0 và chuẩn hoá
  lại, nên phần trọng số của nó chuyển sang các ô mà đường đi cũng có thể kết thúc.

Bộ lọc biết xác suất ghi, mô hình điểm, lúc lạc và khoảng thời gian đi của bộ sinh, nhưng không biết việc giữ hướng. Vì khớp gần đúng với
bộ sinh, số liệu ở đây lạc quan hơn khi dùng suy luận thật.

Hai bản suy luận trước bị thay khi chạy thử:

- Bản 1 chỉ coi ô đã báo cáo có điểm cao là mục tiêu và tìm vòng quanh bản ghi có điểm cao muộn nhất khi hết mục tiêu. Bản này chỉ tìm
  thấy người trong 3 giờ ở khoảng 70 % trên 50 nhiệm vụ. Mọi ca trượt có ô người dừng nằm ngoài danh sách mục tiêu, và bản ghi muộn nhất
  thường là điểm khớp nhầm ở xa, vì lúc ghi của điểm nhầm rải đều tới tận lúc cất cánh.
- Bản 2 tính xác suất mỗi ô giữ bản ghi thật muộn nhất rồi loang ra các ô lân cận. Bản này tìm thấy khoảng 85 % trên 40 nhiệm vụ, vẫn trượt
  khi bản ghi thật có điểm thấp mà điểm nhầm lại cao.

Bộ lọc tiến xét cùng lúc vị trí và thời điểm, nên một chuỗi bản ghi nối nhau theo tốc độ đi bộ được tin hơn các điểm nhầm đứng rời.

## 3. Thuật toán điều khiển

BS chạy bộ điều khiển ở mỗi sự kiện: báo cáo tới, xác minh xong, hết lượt chờ, thay pin xong.

1. Tính lại trọng số mọi ô (mục 2); trọng số chỉ đổi khi có báo cáo mới hoặc ô vừa xác minh, nên được tính một lần cho mỗi tập vùng đã báo
   cáo.
2. Lập kế hoạch: lấy 12 ô trọng số lớn nhất, tìm thứ tự xác minh từ vị trí hiện tại của đội 2 sao cho tổng trọng số nhân thời điểm xác minh
   xong là nhỏ nhất (kỳ vọng thời gian tìm thấy trong 12 ô đó). Thứ tự đầu dựng theo tỉ số trọng số trên thời gian bay cộng xác minh, rồi
   cải thiện bằng Or-opt: thử chuyển từng ô sang mọi chỗ khác, nhận bước giảm nhiều nhất, lặp tới khi không giảm.
3. Đi hay chờ: so trọng số của ô đầu kế hoạch với khối sắp tới. Ô đầu nặng ít nhất bằng khối sắp tới thì đi; nhẹ hơn thì chờ báo cáo kế
   tiếp, và trong lúc chờ thì dời. Đội 2 cất cánh ngay từ báo cáo đầu để dời nếu cần.
4. Pin: nếu xác minh xong ô kế tiếp mà không kịp về BS trong 30 phút bay thì về thay pin trước; khi dời cũng kiểm như vậy.
5. Bay tới ô; báo cáo tới giữa chặng thì cắt chặng và quay lại bước 1 từ chỗ đang bay.
6. Xác minh 78 s; thấy người thì xong, không thấy thì ô đó nặng 0 từ đây.

Các chính sách so sánh dùng chung trọng số, luật pin và lượt chờ báo cáo đầu ở BS:

| Mã | Tên | Khác đề xuất ở chỗ |
|---|---|---|
| `bound` | chặn dưới | biết ô có người từ báo cáo đầu |
| `oracle` | mốc tham chiếu | biết ô có người khi vùng của nó báo cáo, chờ ở BS |
| `weight` | trọng số lớn nhất trước | chọn ô nặng nhất (bằng nhau thì ô gần), không chờ, không đổi hướng |
| `greedy` | tham lam | chọn ô có tỉ số trọng số trên thời gian lớn nhất (quy tắc `team2()` của ICC, `uav-l2/tools/l1_rank.py`), không chờ, không đổi hướng |
| `plan` | đề xuất | bước 1–6 |
| `plan-nowait` | đề xuất, không chờ | bỏ bước 3 |
| `plan-noredirect` | đề xuất, không đổi hướng | bỏ việc cắt chặng ở bước 5 |
| `plan-only` | chỉ lập kế hoạch | bỏ cả chờ lẫn đổi hướng |
| `plan-ground` | đề xuất, chờ ở BS | chờ ở BS khi chưa cất cánh, chỉ dời khi đã ở trên không |

## 4. Từng bước trên một nhiệm vụ

Nhiệm vụ 693 của seed 1 được chọn vì có đủ chờ, dời, đổi hướng và xác minh không thấy người; chênh lệch giữa đề xuất và tham lam ở nhiệm vụ
này (8,4 phút) lớn hơn chênh lệch trung vị trên 1000 nhiệm vụ.

![Kịch bản nhiệm vụ 693](figures/p2-s1-mission-kego200.png)

Hình 1. Kịch bản. Nét cam là đường đi 7 ô của người, chấm nhỏ ở điểm xuất phát; chấm cam viền đen là 4 ô có bản ghi thật; vòng đỏ là ô người
dừng, ô này không có bản ghi. Hình thoi xám là 2 ô có điểm khớp nhầm mạnh. Nét đen là ranh giới vùng của AI cell, sao trắng là AI cell, ô
vuông đen là BS ở rìa nam.

![Báo cáo đến dần](figures/p2-s2-reports-kego200.png)

Hình 2. Lúc báo cáo của từng vùng tới BS, cam đậm dần từ 6,9 tới 17,1 phút; nét đen mảnh là đường bay của đội 1. Vùng có người báo cáo lúc
12,9 phút.

![Trọng số ở ba lần quyết định](figures/p2-s3-weights-kego200.png)

Hình 3. Bước 1, trọng số ở ba lần quyết định, tím đậm dần theo trọng số (chung thang); chấm xám là vùng chưa báo cáo, dấu x là ô đã xác
minh không có người, tam giác là đội 2, vòng đỏ là ô người dừng. Trái, lúc 6,9 phút: vùng đầu không có bằng chứng, ô nặng nhất chỉ 0,006,
khối sắp tới 0,12, nên đội 2 chờ và dời. Giữa, lúc 12,9 phút: vùng có người vừa báo cáo, ô nặng nhất 0,37, khối sắp tới 0,02, nên đội 2 đi.
Phải, lúc 18,0 phút: sau 3 ô không có người, trọng số dồn về các ô cuối đường đi, ô người dừng nặng 0,12.

![Kế hoạch trước và sau Or-opt](figures/p2-s4-plan-kego200.png)

Hình 4. Bước 2 lúc 12,9 phút, 12 ô nặng nhất. Trái là thứ tự theo tỉ số, phải là sau Or-opt; nét từ tam giác qua các ô, mảnh dần về sau.
Or-opt giữ ô đầu, đổi thứ tự phần sau; tổng trọng số nhân thời điểm xong giảm từ 5,35 xuống 5,29 phút. Ô nhẹ bị dồn về cuối dù chặng tới nó
dài, vì chặng muộn nhân với trọng số nhỏ.

![Dòng thời gian](figures/p2-s5-timeline-kego200.png)

Hình 5. Bước 3–6 theo thời gian. Mỗi hàng trên là một vùng: chấm đặc là lúc báo cáo tới, chấm rỗng là lúc BS chờ, đỏ là vùng có người.
Thanh trên là đề xuất, thanh dưới là tham lam: xám nhạt mảnh là chờ ở BS, cam nhạt là chờ và dời, đen là bay, cam là xác minh, vòng đỏ là lúc
thấy người. Đề xuất dời từ 6,9 tới 12,9 phút rồi xác minh 4 ô, thấy người lúc 19,7 phút; hai báo cáo tới giữa chặng thứ hai (14,3 và 14,4
phút) cắt chặng nhưng không đổi ô đích. Tham lam bay ngay lúc 6,9 phút, xác minh 3 ô gần như ngẫu nhiên trước khi vùng có người báo cáo,
tổng cộng 11 ô, thấy người lúc 28,1 phút.

![Đường bay của đội 2](figures/p2-s6-flight-kego200.png)

Hình 6. Đường bay. Trái là đề xuất, phải là tham lam; nét đứt là chờ và dời, nét liền là bay, chấm trắng là ô xác minh không có người, vòng
đỏ là ô người dừng, nét cam nhạt là đường đi của người.

## 5. Kết quả trên 1000 nhiệm vụ

Kẻ Gỗ 200, seed 1, 1000 nhiệm vụ; phân vị tính trên mọi nhiệm vụ, nhiệm vụ không tìm thấy trong 3 giờ tính là vô cùng. Thời gian tính bằng
phút sau khi đội 1 cất cánh; cột cuối là số trung bình mỗi nhiệm vụ.

| Chính sách | Tìm thấy trong 3 giờ | Phân vị 50 | Phân vị 90 | Phân vị 95 | Ô xác minh | km bay | Lần chờ | Lần đổi hướng | Lần thay pin |
|---|---|---|---|---|---|---|---|---|---|
| chặn dưới | 100 % | 13,6 | 16,1 | 16,7 | 1 | 4,4 | 0 | 0 | 0 |
| mốc tham chiếu | 100 % | 19,4 | 25,3 | 26,2 | 1 | 4,4 | 0 | 0 | 0 |
| trọng số lớn nhất trước | 96,7 % | 23,7 | 65,8 | 113,6 | 6,5 | 16,0 | 0 | 0 | 0,45 |
| tham lam | 98,1 % | 22,5 | 58,8 | 91,2 | 7,5 | 12,1 | 0 | 0 | 0,35 |
| **đề xuất** | 98,2 % | 20,2 | 55,9 | 85,6 | 5,7 | 11,6 | 4,7 | 1,1 | 0,32 |
| đề xuất, không chờ | 98,3 % | 21,1 | 54,7 | 88,2 | 7,1 | 11,4 | 0 | 4,2 | 0,33 |
| đề xuất, không đổi hướng | 98,2 % | 20,2 | 55,9 | 85,4 | 5,8 | 11,6 | 4,7 | 0 | 0,32 |
| chỉ lập kế hoạch | 98,2 % | 22,7 | 56,8 | 89,8 | 7,7 | 12,1 | 0 | 0 | 0,35 |
| đề xuất, chờ ở BS | 98,2 % | 23,9 | 59,2 | 89,7 | 5,6 | 9,0 | 4,8 | 1,6 | 0,27 |

So từng cặp trên cùng nhiệm vụ (`p2_compare.py`): hiệu phân vị là đề xuất trừ chính sách kia, trong ngoặc là khoảng tin cậy 95 % bootstrap
2000 lần trên nhiệm vụ.

| Đề xuất so với | Nhanh hơn | Chậm hơn | Hiệu phân vị 50 | Hiệu phân vị 90 |
|---|---|---|---|---|
| chặn dưới | 0 % | 95,0 % | +6,6 [+6,2; +6,9] | +39,8 [+36,5; +44,9] |
| mốc tham chiếu | 49,2 % | 46,2 % | +0,8 [+0,2; +1,4] | +30,6 [+27,3; +35,6] |
| trọng số lớn nhất trước | 78,1 % | 14,9 % | −3,5 [−3,8; −3,1] | −9,9 [−25,8; −5,5] |
| tham lam | 71,8 % | 20,6 % | −2,3 [−2,7; −1,8] | −2,9 [−5,8; −0,6] |
| đề xuất, không chờ | 61,5 % | 27,4 % | −0,9 [−1,2; −0,6] | +1,2 [−1,9; +2,8] |
| đề xuất, không đổi hướng | 3,8 % | 1,0 % | 0,0 [−0,1; 0,0] | 0,0 [−1,0; +0,8] |
| chỉ lập kế hoạch | 72,0 % | 18,1 % | −2,5 [−2,9; −2,2] | −0,9 [−3,5; +0,9] |
| đề xuất, chờ ở BS | 76,2 % | 11,8 % | −3,7 [−4,2; −3,4] | −3,3 [−5,5; +0,7] |

Tách theo việc ô người dừng có bản ghi hay không:

| Chính sách | Có bản ghi (72 %): phân vị 50 / 90 | Không có bản ghi (28 %): phân vị 50 / 90 | Thấy ở ô xác minh đầu | Phải thay pin |
|---|---|---|---|---|
| trọng số lớn nhất trước | 22,1 / 41,6 | 47,4 / 122,7 | 6,7 % | 22,5 % |
| tham lam | 20,6 / 31,4 | 30,5 / 96,8 | 6,7 % | 19,0 % |
| đề xuất | 18,8 / 32,5 | 27,7 / 91,1 | 38,7 % | 16,4 % |
| đề xuất, không chờ | 19,4 / 29,8 | 28,7 / 90,3 | 13,0 % | 17,4 % |

Độ nhạy theo hệ số của ngưỡng chờ (đi khi ô đầu nặng ít nhất bằng hệ số nhân khối sắp tới), chỉ chạy đề xuất:

| Hệ số | 0 (không chờ) | 0,25 | 0,5 | 1 (mặc định) | 2 | 4 |
|---|---|---|---|---|---|---|
| Phân vị 50 | 21,1 | 20,05 | 20,07 | 20,2 | 20,2 | 20,25 |
| Phân vị 90 | 54,7 | 55,6 | 55,9 | 55,9 | 56,0 | 56,3 |

![Phân bố thời gian tìm thấy](figures/p2-s7-cdf-kego200.png)

Hình 7. Tỉ lệ nhiệm vụ đã tìm thấy người theo thời gian sau khi đội 1 cất cánh: xám nét đứt là mốc tham chiếu, cam là trọng số lớn nhất
trước, xanh là tham lam, đen đậm là đề xuất; vạch ngang ở 0,5 và 0,9. Đoạn gần phẳng từ khoảng 34 tới 43 phút là lượt thay pin: với đề
xuất, nhiệm vụ không phải thay pin đều xong trước 34,2 phút, nhiệm vụ phải thay pin sớm nhất xong lúc 42,6 phút.

## 6. Nhận xét

- Ở trung vị, đề xuất chỉ chậm hơn mốc tham chiếu 0,8 phút và nhanh hơn mốc này ở nửa số nhiệm vụ, nhờ dời tới gần trước khi vùng có người
  báo cáo. Trung vị của chặn dưới và của mốc tham chiếu cách nhau 5,8 phút, là thời gian chờ vùng có người báo cáo; bộ điều khiển chỉ bù
  được phần thời gian bay nhờ dời.
- Phần thắng so với tham lam đến từ chọn lúc đi, ít đến từ thứ tự. Chỉ lập kế hoạch, bỏ chờ và đổi hướng, cho trung vị 22,7 phút, ngang
  tham lam (22,5). Thêm chờ hoặc thêm đổi hướng mới hạ trung vị xuống 20,2 và 21,1. Hai cơ chế thay nhau: khi đã chờ thì 95 % nhiệm vụ
  không đổi gì nếu bỏ đổi hướng. Tỉ lệ thấy người ở ô xác minh đầu tăng từ 6,7 % (tham lam) lên 38,7 %.
- Cất cánh để dời ngay từ báo cáo đầu đáng giá: chờ ở BS làm trung vị tăng 3,7 phút. BS ở rìa nam, cách giữa miền vài km, nên mỗi lần bay
  từ BS mất vài phút.
- Ngưỡng chờ ít nhạy: hệ số từ 0,25 tới 4 cho trung vị 20,05–20,25 phút. Có chờ là được, mức ngưỡng không quan trọng.
- Đuôi phân bố do suy luận quyết định. Phân vị 90 của đề xuất là 55,9 phút, mốc tham chiếu 25,3. Khi ô người dừng không có bản ghi (28 %
  nhiệm vụ), phân vị 90 lên 90–123 phút tuỳ chính sách, vì trọng số loang ra nhiều ô quanh cuối đường đi. Bộ điều khiển chỉ rút được đuôi này
  ít (tham lam 96,8, đề xuất 91,1); cải thiện thật phải ở layer suy luận vị trí, ví dụ dùng hướng đi của chuỗi bản ghi.
- Pin tạo một khoảng trống khoảng 8 phút cho 16 % nhiệm vụ phải thay pin. Hai UAV đội 2 thay phiên hoặc thay pin chủ động trong lúc chờ báo
  cáo có thể rút đoạn này.
- Các chính sách không biết trước ô có người tìm thấy người trong 3 giờ ở 96,7–98,3 % nhiệm vụ. Ca trượt còn lại là ca bằng chứng đánh lừa: bản ghi thật có điểm thấp,
  điểm nhầm lại rất cao ở chỗ khác.

Giới hạn của các số trên:

- suy luận khớp gần đúng với bộ sinh, nên lạc quan;
- người đứng yên trong pha 2;
- xác minh luôn đúng;
- không có báo cáo bị mất;
- một bản đồ, một mật độ, một bộ AI cell;
- trễ báo cáo đều 4–8 phút thay cho lịch thật;
- đội 1 bay tour ước lượng của pha 0, chưa phải kế hoạch pha 1.

## 7. Việc tiếp theo

- Thiết kế layer suy luận vị trí thay bộ lọc tạm (ý 46–48): mô hình đi có giữ hướng, người còn di chuyển trong pha 2, điểm số thật từ mô
  hình nhận dạng.
- Lấy lịch báo cáo từ mô phỏng pha 1 thay cho trễ đều.
- Chạy các bản đồ và mật độ khác; thử hai UAV đội 2 hoặc thay pin chủ động.
- Bài toán: bản tĩnh của (P2) là bài độ trễ nhỏ nhất có trọng số (ý 70, 73); thuật toán ở đây chỉ giải gần đúng trên 12 ô mỗi lần quyết định.
