---
status: current
updated: 2026-12-07
---
# Bản nội dung từng slide, pha 0 J1 (mục 491)

Bản này dựng trước khi làm lại bộ slide tạm của mục 490. Mỗi slide một ý, một hình chính, chữ trên slide ít; phần giải thích chuyển
sang ghi chú để nói. Hình lấy từ hình có sẵn trong repo; chỗ chưa có hình thì ghi ở cuối, mục "Hình cần vẽ thêm".

Giới hạn cho mỗi slide:

- tiêu đề là một câu nêu ý chính, không quá 12 chữ;
- nhiều nhất ba dòng chữ, mỗi dòng không quá 15 chữ, hoặc một bảng không quá ba hàng;
- một hình chính, chú thích hình một câu ngắn; hình nhiều ô thì chỉ giữ hình có ít ô hoặc tách slide;
- số liệu chỉ nêu con số người xem cần nhớ, các số còn lại để trong ghi chú.

Tổng 33 slide, năm phần. Thời lượng ước khoảng 30 phút nếu mỗi slide một phút.

## Phần 1. Đặt vấn đề (5 slide)

### 1. Bìa
<img src="figures/fd-kego-domain.png" width="220">

- Hình: `fd-kego-domain.png` làm nền mờ bên phải.
- Chữ: "SigDrop J1: tìm người trong rừng bằng mạng mặt đất và UAV"; dòng phụ "Pha 0: tổ chức mạng và đặt điểm xử lý".

### 2. Tìm người trong rừng không có hạ tầng liên lạc
<img src="figures/draft2-scenario-cattien.png" width="220">

- Hình: `draft2-scenario-cattien.png`.
- Chữ: "Thiết bị mặt đất năng lượng thấp làm cảm biến"; "UAV chở bộ ảnh truy vấn tới mạng".
- Ghi chú: cell lục giác, AI cell tô đỏ, đường bay đen; giới thiệu ngắn ý tưởng SigDrop.

### 3. Một nhiệm vụ có ba pha
<img src="figures/draft2-phases.png" width="300">

- Hình: `draft2-phases.png`, phóng to gần hết chiều ngang.
- Chữ: ba nhãn ngắn đặt cạnh hình, "Pha 0: chuẩn bị trước sự cố", "Pha 1: phát truy vấn", "Pha 2: xác minh".
- Ghi chú: năm làn là BS, UAV cánh bằng, mạng mặt đất, AI node, UAV cánh quay; bộ ảnh khoảng 400 KB.

### 4. Mạng rừng thật thưa hơn giả định
<img src="figures/draft2-density-gap.png" width="220">

- Hình: `draft2-density-gap.png`.
- Chữ: "Sáu triển khai thật đều dưới ngưỡng lưới liền"; "Mật độ cao là giả định cho tương lai".
- Ghi chú: ngưỡng khoảng 300 node/km², mô hình dùng 816 node/km² (mục 409).

### 5. Tán lá làm yếu liên kết từ UAV xuống
<img src="figures/draft2-canopy-loss.png" width="220">

- Hình: `draft2-canopy-loss.png`.
- Chữ: "Không thiết bị nào nhận đủ dữ liệu trực tiếp từ UAV".
- Ghi chú: ba độ dày tán 5, 10, 20 m; UAV ở 100 m.

## Phần 2. Phát biểu bài toán (4 slide)

### 6. Phát biểu bài toán
- Không hình. Slide chữ duy nhất của bộ: đoạn đã duyệt ở mục 425, cỡ chữ lớn.
- Ghi chú: mục tiêu là phân vị 90 % thời gian từ cất cánh tới khi xác nhận người (mục 415).

### 7. Một bài toán, ba trụ cột
<img src="../../docs/figures/proposal/nd0-phase0-topology-and-plan-flow.png" width="180"> <img src="../../uav-l2/docs/figures/c4-phase1/c4-phase1-k8-s1-r200-lmtour.png" width="120"> <img src="../../docs/figures/proposal/nd6-phase2-score-ordered-visits.png" width="180">

- Hình: ba cột, mỗi cột một hình nhỏ: `nd0-phase0-topology-and-plan-flow.png` (pha 0), `c4-phase1-k8-s1-r200-lmtour.png` (pha 1, đường
  bay LM-Tour của bài ICC), `nd6-phase2-score-ordered-visits.png` (pha 2).
- Chữ: dưới mỗi hình một dòng, "Bố trí điểm xử lý", "Phân phối dữ liệu từ nguồn di động", "Tìm theo thông tin đến dần".
- Ghi chú: trụ cột giữa là trung tâm, đã có ở bài ICC; bộ slide này đi vào trụ cột 1.

### 8. Từ bài toán chung tới 13 vấn đề con
<img src="figures/problem-tree-labelled.png" width="300">

- Hình: `problem-tree-labelled.png` (sơ đồ nội bộ, có chữ).
- Chữ: không thêm; tiêu đề đủ.

### 9. Mỗi pha chia layer, ba loại layer dùng chung
<img src="figures/problem-tree-layers-labelled.png" width="300">

- Hình: `problem-tree-layers-labelled.png`.
- Chữ: "Cấu trúc, nhận dạng, truyền tải"; "Phần sau: layer 1 và layer 2 của pha 0".

## Phần 3. Pha 0, layer 1: tổ chức mạng (13 slide)

### 10. Miền nhiệm vụ theo lưu vực con
<img src="figures/rv3-units.png" width="320">

- Hình: `rv3-units.png` (ba khu cạnh nhau).
- Chữ: "Biên theo địa hình thật, hồ là lỗ"; "Khoảng 25 km² đất mỗi miền".
- Ghi chú: Kẻ Gỗ, Algonquin có hồ lớn; Bàu Sấu đối chứng ít hồ (mục 456–457).

### 11. Rải node giãn cách gần đều
<img src="figures/n5-place-levels.png" width="200">

- Hình: `n5-place-levels.png`.
- Chữ: "Rải gần đều tránh chỗ hở trong mesh"; "Thoi cam: node mạnh có LoRa, khoảng 5 %".
- Ghi chú: hàng trên rải ngẫu nhiên đều, hàng dưới rải giãn cách; bốn mức 100, 200, 400, 816 node/km².

### 12. Mỗi cell tự dựng CL, CGW và đường về CL
<img src="figures/n7-cell-build.png" width="200">

- Hình: `n7-cell-build.png`.
- Chữ: "Thuật toán phân tán, chịu mất khung"; "Vuông xanh: CGW nối sang cell kề".
- Ghi chú: bản tin hàng xóm gửi hai lần, vá tối đa ba vòng (mục 466).

### 13. CL là node gần mọi node khác nhất trong cell
<img src="figures/n3-cl.png" width="260">

- Hình: `n3-cl.png`.
- Chữ: "Chọn theo ETX trung bình, ưu tiên node mạnh".
- Ghi chú: ngưỡng 10 % so với node tốt nhất, node mạnh nới tới 30 % (mục 460, 467).

### 14. Chọn CH phân tán qua cặp CGW
<img src="figures/n13-ch-dist-steps.png" width="240">

- Hình: `n13-ch-dist-steps.png` (bốn ô; nếu thấy dày thì tách hai slide, mỗi slide hai ô).
- Chữ: "Không gom dữ liệu về BS"; "CH là node mạnh có LoRa".

### 15. Phần lớn CH ở ngoài tầm LoRa của BS
<img src="figures/rv6-lora-reach.png" width="300">

- Hình: `rv6-lora-reach.png`.
- Chữ: "Cần chuỗi LoRa qua các CH về BS".
- Ghi chú: tam giác đen là BS, vòng liền và vòng đứt là tầm LoRa trong rừng rậm (0,86 km) và rừng thưa (2,05 km); chốt đường về BS ở mục 476–477.

### 16. Hướng tập trung: chia cụm theo trục giữa của mạng
<img src="figures/axis-s2-depth-kego200.png" width="200">

- Hình: `axis-s2-depth-kego200.png`.
- Chữ: "Độ sâu: số chặng tới vùng trống gần nhất"; "Trục giữa đi qua cell sâu nhất".
- Ghi chú: BS không có bản đồ địa hình, vùng trống suy từ cell không có node.

### 17. Trục giữa sau khi làm mảnh và cắt nhánh giả
<img src="figures/axis-s3-middle-axis-kego200.png" width="300">

- Hình: `axis-s3-middle-axis-kego200.png`.
- Chữ: ba nhãn dưới ba ô, "Cực đại độ sâu", "Làm mảnh", "Cắt nhánh giả".

### 18. Thân chính và tour ước lượng
<img src="figures/axis-s5-tour-kego200.png" width="200">

- Hình: `axis-s5-tour-kego200.png`.
- Chữ: "Tour đi dọc trục, mỗi cụm một lần".
- Ghi chú: thân chính tìm bằng quét xa nhất hai lần; hình `axis-s4-trunk-kego200.png` để dự phòng nếu cần hỏi.

### 19. Cắt tour thành cụm, chọn CH theo chuỗi LoRa
<img src="figures/axis-s7-dp-cut-kego200.png" width="300">

- Hình: `axis-s7-dp-cut-kego200.png`.
- Chữ: "Quy hoạch động trên tour"; "Chuỗi LoRa không quá 5 chặng".

### 20. Kết quả ở Kẻ Gỗ 200 node/km²
<img src="figures/axis-s10-shape-kego200.png" width="200">

- Hình: `axis-s10-shape-kego200.png`.
- Chữ: "Cụm liền, dọc theo tour, mọi CH có chuỗi LoRa".

### 21. So với chọn CH phân tán trên 12 bản đồ
- Không hình; ba con số lớn xếp ngang.
- Chữ: "Tour vào mỗi cụm: 1,00 lần, phân tán 0,69–2,50"; "CH không có chuỗi LoRa: 0, phân tán tới 16"; "Đổi lại cỡ cụm lệch hơn".

### 22. Bốn chỗ hở trước khi tin kết quả
- Không hình; bốn dòng ngắn.
- Chữ: "Đo tour trên chính tour dùng để cắt"; "Chuỗi LoRa chỉ qua cụm liền trước"; "Tầm và dung lượng LoRa ở hai SF khác"; "Cỡ cụm đích
  chưa có lý do".
- Ghi chú: chi tiết và đề xuất ở REVIEW mục 4.11.

## Phần 4. Pha 0, layer 2: AI node (10 slide)

### 23. Ba thuật toán chọn và gán AI node
<img src="figures/n14-ai-l2.png" width="300">

- Hình: `n14-ai-l2.png` (trái cách cũ, phải ba thuật toán mới).
- Chữ: số lớn "0,76–0,81" kèm một dòng "năng lượng node tốn nhất so với cách cũ".
- Ghi chú: tên ba thuật toán (chọn AI cell, gán cell phụ thuộc, ước lượng chi phí) nói bằng lời.

### 24. Node tốn nhất nằm ở cửa vào AI cell
<img src="figures/ai1-s3-scored-kego200.png" width="200">

- Hình: `ai1-s3-scored-kego200.png`.
- Chữ: "Chấm đỏ: các node tốn năng lượng nhất"; "Cân số thiết bị không hạ được điểm nóng".
- Ghi chú: đây là nhận xét dẫn tới cải tiến của cả thuật toán 1 và 2 (P0-DEV mục 9.3–9.4).

### 25. Thuật toán 1, bước 1: tầm 5 chặng của mỗi cell
<img src="figures/ai1-s1-ranges-kego200.png" width="200">

- Hình: `ai1-s1-ranges-kego200.png`.
- Chữ: "Màu đậm: cell phủ được nhiều cell"; "AI cell phải phủ mọi cell trong 5 chặng".

### 26. Bước 2: nhiều bộ phủ tối thiểu khác nhau
<img src="figures/ai1-s2-covers-kego200.png" width="300">

- Hình: `ai1-s2-covers-kego200.png`.
- Chữ: "Trái: heuristic; phải: bộ giải"; "Tím đậm: cell có mặt trong nhiều bộ".
- Ghi chú: 8 bộ khác nhau ít nhất 2 AI cell; bộ giải có heuristic làm lời giải đầu và dự phòng (P0-DEV 9.9).

### 27. Bước 3–4: chấm thật rồi đổi chỗ AI cell nóng
<img src="figures/ai1-s4-swap-kego200.png" width="300">

- Hình: `ai1-s4-swap-kego200.png`.
- Chữ: "Chấm bằng thuật toán 2 và 3"; "Dời AI cell nóng sang cell kề nếu đỡ hơn".

### 28. Bước 6: thêm AI cell vào nhánh nóng
<img src="figures/ai1-s6-add-kego200.png" width="300">

- Hình: `ai1-s6-add-kego200.png`.
- Chữ: "Node tốn nhất: 16,2 xuống 14,2 kJ một năm".

### 29. Thêm 3 AI cell thì đạt ngân sách
<img src="figures/ai1-s5-budget-kego200.png" width="220">

- Hình: `ai1-s5-budget-kego200.png`.
- Chữ: "Bộ giải đạt ở 9 AI cell, heuristic ở 10"; "Ngân sách tạm 10 kJ một năm".

### 30. Bộ cuối 9 AI cell
<img src="figures/ai1-s7-final-kego200.png" width="300">

- Hình: `ai1-s7-final-kego200.png`.
- Chữ: "Hỏng một AI node: mất tối đa 18 cell, trước là 50".
- Ghi chú: trên 12 bản đồ, bộ giải ra số tối thiểu ở cả 12, lâu nhất 12,6 s; heuristic thừa 1 AI cell ở 5 bản đồ.

### 31. Thuật toán 2: gán cell phụ thuộc như hiện tại
- Hình: cần vẽ mới (hình H1 ở cuối). Tạm dùng lại `n14-ai-l2.png`, chỉ nửa phải, nếu chưa có.
- Chữ: "Cân tải, giữ vùng liền, đường ngắn nhất"; "Bốn vòng chỉnh theo năng lượng".

### 32. Thuật toán 2: chỗ hở và đề xuất
- Hình: cần vẽ mới (hình H2). Không có thì để hai cột chữ, mỗi cột ba dòng.
- Chữ, cột chỗ hở: "Cân thiết bị, không cân cửa vào"; "Vòng năng lượng không chắc hội tụ"; "Lỗi khi MILP hết giờ".
- Chữ, cột đề xuất: "Gán gần nhất làm lời giải đầu"; "Đổi cell biên quanh điểm nóng"; "Chi phí theo ETX".
- Ghi chú: AI cell dự phòng và năng lượng xử lý của AI node còn chờ quyết (P0-DEV mục 9.12).

## Phần 5. Việc tiếp theo (1 slide)

### 33. Cần quyết trước khi giao cài đặt
- Không hình; hai cột, mỗi cột ba dòng.
- Cần quyết: "Ngân sách năng lượng, số AI cell thêm tối đa"; "Cỡ cụm đích, SF và cửa sổ báo cáo"; "Năng lượng xử lý, AI cell dự phòng".
- Việc tiếp theo: "Kiểm thuật toán 3"; "Đo lại chia cụm bằng tour độc lập, 5 seed"; "Chạy pha 1 trên bản đồ rừng".

## Hình cần vẽ thêm

Bộ hiện có thiếu hình ở bốn chỗ. Bạn chọn vẽ hay giữ slide chữ.

| Mã | Cho slide | Nội dung đề xuất |
|---|---|---|
| H1 | 31 | Một cụm nhỏ ở Kẻ Gỗ 200: cell tô theo AI cell được gán, mũi tên luồng bản ghi về AI cell, vòng đỏ ở node cửa vào nóng nhất |
| H2 | 32 | Hai ô trước và sau khi đổi một cell biên quanh điểm nóng: luồng qua cửa vào chia lại, node nóng nhạt đi |
| H3 | 6 | Sơ đồ phát biểu bài toán: UAV bay ngang, dải cell nhận được tín hiệu trong thời gian ngắn, mũi tên chuyển tiếp mặt đất tới AI node |
| H4 | 21 | Hai bản đồ cạnh nhau ở cùng một miền: cụm theo trục và cụm phân tán, cùng tour, để thấy số lần tour vào một cụm |

H3 và H4 vẽ được bằng dữ liệu và script đang có; H1 và H2 cần xuất thêm luồng từ `p0_aiassign.py` và `p0_aicost.py`, việc của phiên cài đặt.
