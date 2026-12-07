---
status: current
updated: 2026-12-07
---
# Bản nội dung từng slide, J1 (mục 491–492)

Bộ slide trình bày bài toán ba pha của J1: bối cảnh, phát biểu bài toán từ mức tổng quát xuống từng pha và layer, kịch bản bản đồ, rồi các
thuật toán đã làm của pha 0 (layer 1 và layer 2). Chỉ mô tả những gì đã làm; phần đánh giá, chỗ hở và cải tiến để bàn sau.

## Quy ước (mục 492)

Mỗi slide có bốn phần:

- tiêu đề: cụm danh từ tổng quát, không phải câu khẳng định;
- nội dung chính: hai ba dòng ngắn, chữ lớn;
- chữ nhỏ: một đoạn vài dòng, cỡ chữ nhỏ ở cuối vùng nội dung, mô tả đầy đủ ý để người xem đọc lại nếu muốn;
- tổng kết: một câu ở dưới cùng slide.

Hình và chú thích:

- Mỗi slide một hình chính. Hình nhiều ô thì cắt thành từng ô, mỗi ô một slide.
- Chú thích trên hình viết bằng tiếng Anh, kèm mũi tên chỉ vào chỗ cần nhìn. Chú thích và mũi tên dựng bằng HTML đè lên hình, ảnh gốc vẫn
  không chữ.
- Sơ đồ cũ quá chi tiết (cây vấn đề, cây theo layer) được tách và vẽ lại thành các sơ đồ nhỏ, chữ tiếng Anh cỡ lớn, có script hay tệp
  `.drawio` để sửa (quy tắc mục 470). Hình cần vẽ mới đánh mã F1, F2, ...; danh sách ở cuối file.
- Ba hình biểu đồ cũ (`draft2-phases`, `draft2-density-gap`, `draft2-canopy-loss`) dùng bản đầy đủ có nhãn tiếng Anh.

Tổng 51 slide, sáu phần. Mỗi slide ít chữ nên nói khoảng 50 giây, cả bộ khoảng 45 phút.

## Phần 1. Bối cảnh (5 slide)

### 1. Bìa
<img src="figures/fd-kego-domain.png" width="200">

- Hình: `fd-kego-domain.png`, làm nền mờ nửa phải.
- Tiêu đề: SigDrop J1
- Dòng phụ: Tìm người mất tích trong rừng bằng mạng thiết bị mặt đất và UAV

### 2. Bối cảnh
- Hình: F1 (vẽ mới), sơ đồ hệ thống trong rừng. Nhãn: "low-power ground devices (802.15.4)", "AI node", "base station", "fixed-wing UAV
  carries the query", "rotary-wing UAV verifies", "LoRa report".
- Nội dung chính:
  - Người mất tích trong rừng, không có hạ tầng liên lạc
  - Thiết bị mặt đất năng lượng thấp làm cảm biến
  - UAV chở bộ ảnh truy vấn tới mạng
- Chữ nhỏ: Mạng gồm nhiều thiết bị 802.15.4 chạy pin rải trong rừng, một phần có camera. Khi có người mất tích, UAV cánh bằng mang bộ ảnh
  của người đó, khoảng 400 KB, phát xuống mạng. AI node so ảnh truy vấn với ảnh camera đã ghi và báo kết quả về BS qua LoRa. UAV cánh quay
  bay tới nơi có điểm cao để xác minh.
- Tổng kết: Mạng mặt đất làm cảm biến, UAV làm phương tiện chở truy vấn.

### 3. Diễn tiến một nhiệm vụ
<img src="figures/draft2-phases-labelled.png" width="320">

- Hình: `draft2-phases-labelled.png`, bản đầy đủ có nhãn tiếng Anh. Cần sửa nhãn hộp pha 0 từ "cells, AI cells, flight and ground plan"
  thành "cells, clusters, AI cells", vì pha 0 không tính đường bay (mục 451).
- Nội dung chính:
  - Pha 0: tổ chức mạng trước sự cố
  - Pha 1: một lượt bay phát truy vấn
  - Pha 2: bay tới xác minh
- Chữ nhỏ: Pha 0 chạy một lần sau khi rải mạng, lúc chưa có sự cố: mạng tự chia cell, cụm và chọn chỗ đặt AI node. Khi có báo mất tích, BS
  đánh thức mạng qua LoRa. UAV cánh bằng bay một lượt phát truy vấn, mạng mặt đất chuyển phần còn thiếu tới AI node. AI node đối sánh rồi
  báo về BS, BS cập nhật vị trí nghi vấn, UAV cánh quay bay tới xác minh. Nhiệm vụ xong khi xác nhận được người.
- Tổng kết: Thời gian cần rút ngắn tính từ lúc cất cánh tới khi xác nhận người.

### 4. Mật độ thiết bị trong rừng
<img src="figures/draft2-density-gap-labelled.png" width="260">

- Hình: `draft2-density-gap-labelled.png`.
- Nội dung chính:
  - Triển khai thật thưa hơn ngưỡng lưới liền nhiều bậc
  - Bài thử bốn mức: 816, 400, 200, 100 node/km²
- Chữ nhỏ: Sáu triển khai thật (bẫy ảnh, camera cháy rừng, cảm biến Dryad) có mật độ từ khoảng 0,003 tới khoảng 120 thiết bị/km². Mesh
  802.15.4 cần khoảng 300 thiết bị/km² mới liền, còn mô hình gốc dùng 816. Bài coi mật độ cao là giả định cho tương lai.
- Tổng kết: Mạng dày là giả định, nên bài xét nhiều mức mật độ.

### 5. Liên kết từ UAV xuống qua tán lá
<img src="figures/draft2-canopy-loss-labelled.png" width="240">

- Hình: `draft2-canopy-loss-labelled.png`.
- Nội dung chính:
  - Tán lá làm suy hao 10–40 dB trên đường xiên
  - Thiết bị càng xa, suy hao càng lớn
- Chữ nhỏ: Theo mô hình Weissberger, suy hao tăng theo quãng đường tín hiệu đi trong tán. UAV bay ở 100 m; thiết bị càng xa theo phương
  ngang thì góc ngẩng càng thấp và đường đi trong tán càng dài. Với tán dày 10 m, suy hao vượt 20 dB khi thiết bị cách khoảng 650 m.
- Tổng kết: Mỗi thiết bị chỉ nghe được UAV trong một khoảng ngắn khi UAV bay ngang qua.

## Phần 2. Phát biểu bài toán (9 slide)

Đi từ mức tổng quát nhất xuống: bài toán chung, ba trụ cột ứng với ba pha, rồi layer và bài toán con của từng pha.

### 6. Bài toán tổng quát
- Hình: F2 (vẽ mới), gốc và ba trụ cột. Nhãn: "Find and confirm a missing person"; "Placement of processing points (phase 0)"; "Data delivery
  from a mobile source (phase 1)"; "Search with incrementally arriving information (phase 2)".
- Nội dung chính:
  - Dùng mạng mặt đất năng lượng thấp làm cảm biến, UAV chở truy vấn
  - Tìm và xác nhận vị trí người mất tích trong thời gian ngắn nhất
- Chữ nhỏ: Vùng tìm kiếm không có hạ tầng liên lạc. Gộp cả ba pha thì được một bài điều khiển tuần tự với thông tin không đầy đủ; bài
  được tách thành ba trụ cột ứng với ba pha, mỗi trụ cột một bài toán con có mục tiêu riêng.
- Tổng kết: Một bài toán chung, tách thành ba trụ cột theo ba pha.

### 7. Nối ba bài toán
- Hình: F3 (vẽ mới), ba khối P0, P1, P2 nối bằng mũi tên. Nhãn trên mũi tên P0→P1: "AI cells, CL, CH, CGW pairs, region weights"; trên mũi
  tên P1→P2: "scores, report times". Dưới P0 và P1: "before the incident"; dưới P2: "driven by reports".
- Nội dung chính:
  - Pha 0 và pha 1 tính trước sự cố, pha 2 chạy theo báo cáo
  - Giải một chiều: pha trước cố định khi giải pha sau
- Chữ nhỏ: Mục tiêu chung là phân vị 90 % của thời gian từ cất cánh tới khi xác nhận người, lấy chung qua kênh và vị trí người. Phân vị
  của một tổng không bằng tổng các phân vị, còn pha 2 chạy theo báo cáo đến dần, nên bài tách thành ba. Pha 0 giải trước, chỉ dựa trên dữ
  liệu đo được của mạng; pha 1 giải với kết quả pha 0 cố định. Phần vùng giao cho mỗi AI cell là trọng số nối pha 1 với pha 2.
- Tổng kết: Ba bài nối nhau qua những gì pha trước giao cho pha sau.

### 8. Pha 0: bố trí điểm xử lý
<img src="../../docs/figures/proposal/nd0-phase0-topology-and-plan-flow.png" width="220">

- Hình: `nd0-phase0-topology-and-plan-flow.png`. Chú thích có mũi tên: "cell leader (CL)" → chấm xám; "gateway pair (CGW)" → đoạn đen;
  "base station" → thoi đen; "cell reports" → mũi tên chấm; "roles sent back" → mũi tên đỏ.
- Nội dung chính:
  - Chọn chỗ đặt AI node và vùng phục vụ của mỗi AI node
  - Làm trước sự cố, trên dữ liệu đo được của mạng
- Chữ nhỏ: Cho mạng đã rải và dữ liệu liên kết đo được, chọn thiết bị làm AI node và giao mỗi cell cho một AI cell, sao cho số AI node ít
  nhất. Mỗi cell cách AI cell của nó không quá 5 chặng cell, và luồng bản ghi camera về AI node không làm thiết bị chuyển tiếp nào vượt
  ngân sách năng lượng. Pha 0 chưa biết đường bay nên không lấy thời gian tìm người làm mục tiêu.
- Tổng kết: Pha 0 quyết định mạng có những điểm xử lý nào và mỗi điểm phục vụ vùng nào.

### 9. Pha 0: layer và bài toán con
- Hình: F4a (vẽ mới), cây con của pha 0. Ba hộp layer: "Network organization", "Recognition placement", "Background operation"; dưới mỗi hộp
  là các bài con: "cell structure", "clusters and CH" | "open AI cells", "assign cells", "cost estimate" | "background routing", "transmission
  schedule", "energy and battery life", "setup cost". Bài con đã có thuật toán tô đậm.
- Nội dung chính:
  - Layer 1, tổ chức mạng: dựng cell, chia cụm, chọn CH
  - Layer 2, bố trí nhận dạng: chọn AI cell, gán cell, ước lượng chi phí
  - Layer 3, vận hành nền: lịch truyền, năng lượng
- Chữ nhỏ: Layer 1 dựng cấu trúc mà mọi bước sau dùng chung: cell, CL, cặp CGW, cụm và CH. Layer 2 đặt AI node lên cấu trúc đó. Layer 3 lo
  luồng dữ liệu thường ngày, gồm lịch truyền kiểu TSCH, năng lượng và tuổi thọ pin. Phần 4 và 5 của bộ slide trình bày thuật toán của layer
  1 và layer 2.
- Tổng kết: Pha 0 có ba layer; layer 1 và layer 2 đã có thuật toán.

### 10. Pha 1: phân phối dữ liệu từ nguồn di động
<img src="../../uav-l2/docs/figures/c4-phase1/c4-phase1-k8-s1-r200-lmtour.png" width="160">

- Hình: `c4-phase1-k8-s1-r200-lmtour.png` (bài ICC). Chú thích có mũi tên: "flight path" → nét cam; "cluster" → một vùng màu; "base station"
  → ô đen dưới cùng.
- Nội dung chính:
  - UAV bay một lượt, mỗi thiết bị nghe được trong thời gian ngắn
  - Phần còn thiếu do mạng mặt đất chuyển tiếp
- Chữ nhỏ: UAV cần đưa một khối dữ liệu lớn tới một số thiết bị trong mạng mặt đất năng lượng thấp. Liên kết từ UAV xuống mặt đất không ổn
  định, và mỗi thiết bị chỉ nhận được tín hiệu trong khoảng thời gian ngắn khi UAV bay ngang qua, nên không thiết bị nào nhận đủ dữ liệu
  trực tiếp từ UAV. Phần còn thiếu phải được mạng mặt đất chuyển tiếp. Khó khăn chính là phải đồng thời chọn đường bay và phương án chuyển
  tiếp dưới mặt đất, sao cho các thiết bị đích nhận đủ dữ liệu trong thời gian ngắn nhất.
- Tổng kết: Pha 1 là trụ cột trung tâm: chọn cùng lúc đường bay và kế hoạch chuyển tiếp.

### 11. Pha 1: layer và bài toán con
- Hình: F4b (vẽ mới), cây con của pha 1. Ba hộp layer: "Recognition", "Flight path", "Ground cooperation"; bài con: "query content and size",
  "matching at AI node", "LoRa report" | "reception map", "cluster order and path geometry" | "source-to-target assignment", "relay schedule
  and energy", "online repair".
- Nội dung chính:
  - Nhận dạng: truy vấn, đối sánh, báo cáo
  - Đường bay: bản đồ nhận, thứ tự cụm
  - Hợp tác mặt đất: gán nguồn, lịch chuyển tiếp, sửa trực tuyến
- Chữ nhỏ: Bài ICC đã có lời giải cho layer đường bay và layer hợp tác mặt đất: CHORD và LM-Tour chọn đường bay qua các cụm, River lập lịch
  chuyển tiếp tính trước tại BS, takeover sửa kế hoạch khi UAV lệch quỹ đạo. J1 đưa các phần này sang bản đồ rừng. Thành phần và cỡ truy vấn
  còn mở.
- Tổng kết: Pha 1 có ba layer; đường bay và hợp tác mặt đất kế thừa từ bài ICC.

### 12. Pha 2: tìm kiếm theo thông tin đến dần
<img src="../../docs/figures/proposal/nd6-phase2-score-ordered-visits.png" width="220">

- Hình: `nd6-phase2-score-ordered-visits.png`. Chú thích có mũi tên: "base station" → thoi đen; "suspect cell (darker = higher score)" → ô
  đỏ đậm; "visit order" → mũi tên xanh.
- Nội dung chính:
  - Báo cáo về dần, người có thể đã di chuyển
  - Chọn lúc UAV cánh quay xuất phát và thứ tự kiểm tra
- Chữ nhỏ: Cho các báo cáo tới dần, mỗi báo cáo gồm điểm sàng lọc và lúc ghi của một cell, cùng xác suất hiện tại của từng cell, thời gian
  bay và thời gian xác minh. Chọn lúc UAV cánh quay cất cánh và quy tắc chọn cell kế tiếp sao cho phân vị 90 % của thời điểm xác nhận được
  người là sớm nhất. Người đi qua nhiều cell nên vết cũ cũng cho điểm cao, và xác suất của mỗi cell đổi theo thời gian ngay cả khi không có
  báo cáo mới.
- Tổng kết: Pha 2 là bài tìm mục tiêu di động với thông tin đến trễ.

### 13. Pha 2: layer và bài toán con
- Hình: F4c (vẽ mới), cây con của pha 2. Hai hộp layer: "Location inference", "Verification flight"; bài con: "current location", "update
  after a miss" | "go or wait", "check order".
- Nội dung chính:
  - Suy luận vị trí: vị trí hiện tại, cập nhật khi kiểm không thấy
  - Đường bay xác minh: đi hay chờ, thứ tự kiểm tra
- Chữ nhỏ: Pha 2 không có layer truyền tải vì báo cáo qua LoRa đã thuộc layer nhận dạng của pha 1. Thứ tự kiểm tra hiện có một chính sách
  tham lam theo điểm số.
- Tổng kết: Pha 2 có hai layer.

### 14. Ba loại layer dùng chung
- Hình: F5 (vẽ mới), bảng 3 × 3: cột là ba pha, hàng là ba loại "Structure", "Recognition", "Transport"; mỗi ô ghi tên layer của pha đó
  ("Network organization", "Flight path", "Verification flight"; "Recognition placement", "Recognition", "Location inference"; "Background
  operation", "Ground cooperation", ô trống).
- Nội dung chính:
  - Cấu trúc: tổ chức mạng, đường bay
  - Nhận dạng: bố trí, đối sánh, suy luận vị trí
  - Truyền tải: vận hành nền, hợp tác mặt đất
- Chữ nhỏ: Mỗi layer thuộc một trong ba loại, dùng chung cho cả ba pha. Nhìn ngang các pha thấy ba bài toán chung lặp lại: dự báo kết quả
  của một quyết định, định tuyến tác tử di động theo độ trễ, lập lịch truyền trên kênh dùng chung.
- Tổng kết: Ba pha, tám layer, ba loại layer.

## Phần 3. Kịch bản (2 slide)

Bản đồ và mạng thiết bị là đầu vào cố định của bài, chuẩn bị trước pha 0; ở đây không có thuật toán.

### 15. Bản đồ rừng
<img src="figures/rv3-units.png" width="320">

- Hình: `rv3-units.png`. Nhãn dưới ba ô: "Ke Go", "Algonquin", "Bau Sau (control)". Chú thích có mũi tên: "lake" → mảng xanh lớn ở Kẻ Gỗ;
  "sub-watershed boundary" → nét xanh; "mission domain, about 25 km² of land" → vùng xanh ngọc.
- Nội dung chính:
  - Ba khu rừng có hồ, hai ở Việt Nam, một ở Canada
  - Miền theo địa hình thật, hồ là lỗ
- Chữ nhỏ: Miền nhiệm vụ lấy theo ranh giới địa hình thật thay cho hộp vuông: ghép các lưu vực con tính từ độ cao trong khu bảo tồn tới
  khoảng 25 km² đất. Hồ và đầm trong miền thành lỗ, nên miền không lồi. Kẻ Gỗ và Algonquin có hồ lớn rõ rệt; Bàu Sấu ít hồ, dùng làm đối
  chứng.
- Tổng kết: Bản đồ là địa hình tự nhiên, không có thuật toán ở bước này.

### 16. Mạng thiết bị trên bản đồ
<img src="figures/n5-place-levels.png" width="200">

- Hình: hàng dưới của `n5-place-levels.png` (cắt), hai ô 816 và 200 node/km². Chú thích có mũi tên: "ordinary device" → chấm xám; "strong
  device (LoRa, larger battery)" → thoi cam; "cell" → viền lục giác. Nhãn dưới hai ô: "816 per km²", "200 per km²".
- Nội dung chính:
  - Node rải ngẫu nhiên, giãn cách gần đều
  - Khoảng 5 % node mạnh có LoRa
- Chữ nhỏ: Thiết bị rải ngẫu nhiên, mỗi thiết bị giữ một khoảng cách tối thiểu với thiết bị khác để mesh không có khe. Có hai lớp thiết bị:
  thiết bị thường, và khoảng 5 % thiết bị mạnh có pin lớn, MCU mạnh hơn và radio LoRa. Mặt đất chia lưới cell lục giác chung cho cả mạng;
  bán kính cell chọn theo chất lượng kênh và mật độ, 105 m ở 816 node/km², 200 m ở 200 node/km².
- Tổng kết: Bản đồ, mạng thiết bị và lưới cell là điểm xuất phát của pha 0.

## Phần 4. Pha 0, layer 1: tổ chức mạng (18 slide)

### 17. Tổng quan layer 1
- Hình: F6 (vẽ mới), sơ đồ khối: "deployed devices" → "Algorithm 1: cell structure (distributed, all devices)" → "Algorithm 2: clusters and CH
  (distributed, between cells)"; nhánh song song từ thuật toán 1: "Centralized option at BS: axis-based clustering". Dưới mỗi khối ghi đầu ra:
  "cells, CL, CGW pairs, routing tables"; "clusters, CH".
- Nội dung chính:
  - Thuật toán 1: dựng cấu trúc cell, chạy trên mọi node
  - Thuật toán 2: chia cụm và chọn CH, phân tán giữa các cell
  - Hướng tập trung tại BS: chia cụm theo trục
- Chữ nhỏ: Hai thuật toán chạy nối tiếp ngay sau khi rải mạng. Thuật toán 1 chạy trên mọi node, tin chỉ đi trong cell và sang cell kề.
  Thuật toán 2 chạy qua CL của mỗi cell, tin đi qua cặp CGW, không gom dữ liệu về BS. Song song có một hướng tập trung: BS chia cụm theo trục
  giữa của vùng có mạng, kèm một đường bay ước lượng.
- Tổng kết: Layer 1 cho ra cell, CL, cặp CGW, cụm và CH.

### 18. Dựng cell: khám phá láng giềng
- Hình: F7 (vẽ mới), dòng thời gian bản tin trong một cell, bốn đoạn: "8 beacons", "neighbour list ×2", "link-state flood", "up to 3 patch
  rounds".
- Nội dung chính:
  - Node tự biết cell từ toạ độ
  - Phát beacon, rồi bản tin hàng xóm
  - Quảng bá trạng thái liên kết trong cell
- Chữ nhỏ: Bước 1: node đổi toạ độ sang cell lục giác theo lưới chung, không cần tin. Bước 2: node phát 8 beacon, rồi phát hai lần bản tin
  hàng xóm, liệt kê các node cùng cell và tối đa 2 node nghe rõ nhất ở mỗi cell kề, kèm số beacon đã nghe. Liên kết dùng được khi mỗi đầu
  nghe đầu kia ít nhất 2 trong 8 beacon; ETX bằng nghịch đảo chất lượng liên kết. Bước 3: các node quảng bá trạng thái liên kết trong cell,
  chỉ phát lại khi còn láng giềng chưa được phủ, rồi vá tối đa ba vòng.
- Tổng kết: Sau bước 3, mọi node trong cell có cùng một bản đồ liên kết của cell.

### 19. Dựng cell: bầu CL
<img src="figures/n3-cl.png" width="240">

- Hình: ô trái của `n3-cl.png` (cắt). Chú thích có mũi tên: "chosen CL" → vòng đen; "darker = lower mean ETX to others" → một chấm xanh đậm;
  "direct link from CL" → nét xám. Vòng cam (quy tắc cũ) xoá khi cắt hoặc bỏ qua.
- Nội dung chính:
  - Mỗi node tự tính, không cần bầu chọn qua tin
  - CL là node năng lực cao nhất trong nhóm gần giữa
- Chữ nhỏ: Từ bản đồ liên kết chung, mỗi node tính đường ít ETX nhất giữa mọi cặp node trong cell và ETX trung bình từ mỗi node tới các node
  khác. Nhóm gần giữa gồm node thường có ETX trung bình không quá 1,1 lần mức nhỏ nhất và node mạnh không quá 1,3 lần. CL là node năng lực
  cao nhất trong nhóm, nên node mạnh thường gánh vai CL, vai tốn năng lượng nhất trong cell. Mọi node tính ra cùng một CL.
- Tổng kết: CL nằm gần giữa cell và ưu tiên node mạnh.

### 20. Dựng cell: cặp CGW và bảng định tuyến
<img src="figures/n7-cell-build.png" width="200">

- Hình: `n7-cell-build.png`. Chú thích có mũi tên: "CL" → vòng đen giữa cell; "CGW" → một ô vuông xanh; "link to the neighbour cell" → nét
  xanh; "next hop towards CL" → nét đen.
- Nội dung chính:
  - Mỗi cặp cell kề có một cặp CGW
  - Mỗi node ghi chặng kế tới CL và tới từng CGW
- Chữ nhỏ: Với mỗi cell kề, cặp CGW là liên kết dùng được tốt nhất giữa hai cell, xét lần lượt chất lượng, độ dài, tổng năng lực, id; hai
  cell tính ra cùng một cặp mà không cần thương lượng. Mỗi node ghi chặng kế và ETX tới CL và tới từng CGW. Mỗi cell ghi thêm node sẽ làm CH
  nếu cell được chọn làm tâm cụm: CL nếu CL là node mạnh, không thì node mạnh gần giữa nhất.
- Tổng kết: Cặp CGW nối các cell thành một đồ thị, dùng cho mọi bước sau.

### 21. Chọn CH phân tán: vùng thô và seed
<img src="figures/n13-ch-dist-steps.png" width="200">

- Hình: ô trên trái của `n13-ch-dist-steps.png` (cắt). Chú thích có mũi tên: "coarse region" → một mảng màu; "candidate cell (has a strong
  device)" → chấm xám nhỏ; "seed" → chấm đen; "lake" → ô xám; "missing CGW pair" → nét cam.
- Nội dung chính:
  - Mỗi cell tự biết vùng thô của mình
  - Mỗi vùng bầu một seed gần tâm vùng
- Chữ nhỏ: Muốn định trước số cụm thì phải đếm cell của cả miền, tức là gom dữ liệu về một chỗ. Thay vào đó, mỗi cell tự biết vùng của mình
  trên một lưới lục giác thô, mỗi vùng cỡ một cụm đích. Trong mỗi vùng, các cell có node mạnh loang ứng viên gần tâm vùng nhất; ứng viên càng
  xa tâm càng bắt đầu loang trễ, nên ứng viên tốt thường tới trước. Ứng viên thắng làm seed; vùng bị hồ cắt thành mảnh thì mỗi mảnh có ứng
  viên được một seed.
- Tổng kết: Seed sinh ra cục bộ, không cell nào cần biết cả miền.

### 22. Chọn CH phân tán: sóng lan
- Hình: ô trên phải của `n13-ch-dist-steps.png` (cắt). Chú thích có mũi tên: "one cluster" → một vùng màu; "seed" → chấm đen.
- Nội dung chính:
  - Sóng lan từ mọi seed qua cặp CGW
  - Cell theo lời mời tới trước
- Chữ nhỏ: Mọi seed cùng phát lời mời. Mỗi cell nhận lời mời đến trước, ghi seed đó làm cụm của mình và mời tiếp các cell kề. Mỗi cell gửi
  mục của mình ngược cây về seed, nên seed giữ đồ thị cụm mình; seed báo kích thước cụm cho seed của các cụm kề.
- Tổng kết: Sau sóng lan, mỗi cell thuộc một cụm liền.

### 23. Chọn CH phân tán: giải tán cụm nhỏ
- Hình: ô dưới trái của `n13-ch-dist-steps.png` (cắt). Chú thích có mũi tên: "cell reassigned in this step" → một cell gạch chéo.
- Nội dung chính:
  - Cụm nhỏ hơn nửa cỡ đích thì giải tán
  - Cell của nó về cụm kề gần nhất
- Chữ nhỏ: Vùng sát biên miền hay sát hồ chỉ có vài cell nên sinh cụm nhỏ. Cụm nhỏ hơn nửa cỡ đích, có cụm kề và nhỏ nhất trong các cụm nhỏ
  nó kề thì giải tán; seed giao từng cell cho cụm kề gần nhất. Lặp tới khi không còn cụm nào giải tán được.
- Tổng kết: Các cụm vụn ở biên miền và ven hồ được gộp vào cụm kề.

### 24. Chọn CH phân tán: cân bằng và đặt CH
- Hình: ô dưới phải của `n13-ch-dist-steps.png` (cắt). Chú thích có mũi tên: "CH" → sao đen; "cell moved during balancing" → một cell gạch
  chéo.
- Nội dung chính:
  - Cụm lớn chuyển cell biên cho cụm kề nhỏ hơn
  - CH đặt ở cell ứng viên giữa cụm
- Chữ nhỏ: Cụm X có cụm kề Y nhỏ hơn từ 2 cell trở lên thì đề nghị Y nhận tối đa nửa phần chênh lệch, chỉ chuyển cell biên không làm X đứt.
  Cụm đang đề nghị thì từ chối mọi đề nghị, cụm khác nhận đề nghị của cụm lớn nhất; lặp tới khi không cụm nào đề nghị được. Cuối cùng seed
  chọn cell ứng viên có tổng số chặng tới các cell trong cụm nhỏ nhất làm cell tâm. CH là node mạnh có LoRa của cell tâm; CL của cell tâm vẫn
  giữ vai CL.
- Tổng kết: Cụm liền, cỡ gần đều, CH là node mạnh ở giữa cụm.

### 25. Chia cụm theo trục: ý tưởng
<img src="figures/axis-s10-shape-kego200.png" width="200">

- Hình: `axis-s10-shape-kego200.png` (kết quả cuối, xem trước). Chú thích có mũi tên: "estimated tour" → nét xám; "cluster" → một vùng màu;
  "CH" → một sao; "LoRa relay between CHs" → nét đen liền; "direct to BS" → nét đứt; "BS" → ô vuông đen.
- Nội dung chính:
  - Tìm trục giữa của vùng có mạng, dựng tour ước lượng dọc trục
  - Cắt tour thành đoạn, mỗi đoạn một cụm, chọn CH cùng lúc
- Chữ nhỏ: Hướng này chạy tập trung ở BS. BS có dữ liệu triển khai (toạ độ, node nào có LoRa, node nào đặt cao) và đồ thị cặp CGW, nhưng không
  có bản đồ địa hình; hồ và bìa miền suy ra từ cell không có mạng. Yêu cầu cứng: cụm liền trên đồ thị cặp CGW; CH là node LoRa nằm trên chuỗi
  LoRa về BS không quá 5 chặng; tải chuyển tiếp của mỗi CH vừa dung lượng LoRa. Yêu cầu ưu tiên, giảm dần: cụm không quá ngắn, không quá hẹp;
  hạn chế bay trên vùng trống; tour qua mỗi cụm một lần; cỡ cụm gần bằng nhau.
- Tổng kết: Cụm là các đoạn liên tiếp của một đường bay ước lượng.

### 26. Chia cụm theo trục: ứng viên CH và đồ thị LoRa
<img src="figures/axis-s1-lora-graph-kego200.png" width="200">

- Hình: `axis-s1-lora-graph-kego200.png`. Chú thích có mũi tên: "BS" → ô vuông đen; "ground LoRa device" → chấm tròn; "elevated LoRa device"
  → tam giác viền đen; "colour = LoRa hops to BS (1, 2, 3)" đặt ở góc.
- Nội dung chính:
  - Ứng viên CH là các node có LoRa
  - Nối hai ứng viên khi trong tầm LoRa của nhau
- Chữ nhỏ: BS lọc các node có LoRa làm ứng viên CH. Đồ thị LoRa có đỉnh là ứng viên và BS, cạnh nối hai đỉnh khi khoảng cách không vượt tầm LoRa
  của đỉnh yếu hơn; node đặt cao có tầm lớn nên thành chỗ nối của nhiều chuỗi. Một lượt duyệt theo chiều rộng cho số chặng LoRa từ mỗi ứng
  viên về BS; ứng viên quá 5 chặng thì loại.
- Tổng kết: Chỉ node LoRa trong 5 chặng về BS được làm CH.

### 27. Chia cụm theo trục: vùng trống và độ sâu
<img src="figures/axis-s2-depth-kego200.png" width="200">

- Hình: `axis-s2-depth-kego200.png`. Chú thích có mũi tên: "lake = empty area" → vùng xanh nhạt giữa; "deeper" → ô xanh đậm nhất; "small hole
  treated as covered" → ô gạch đỏ.
- Nội dung chính:
  - Vùng trống: cell không có mạng
  - Độ sâu: số chặng tới vùng trống gần nhất
- Chữ nhỏ: Cell có mạng là cell có node và có ít nhất một cặp CGW với cell kề; mọi cell khác là vùng trống, nên hồ, đầm và bìa miền hiện ra
  mà không cần bản đồ. Vùng trống liền nhau ít hơn 3 cell nằm lọt trong vùng có mạng thì coi là có mạng, vì thường do rải ngẫu nhiên. Độ sâu
  của mọi cell tính bằng một lượt duyệt theo chiều rộng xuất phát đồng thời từ mọi cell trống.
- Tổng kết: Độ sâu cho biết cell nằm giữa hay sát mép vùng có mạng.

### 28. Chia cụm theo trục: trục giữa
<img src="figures/axis-s3-middle-axis-kego200.png" width="300">

- Hình: `axis-s3-middle-axis-kego200.png`, ba ô. Nhãn dưới ba ô: "local depth maxima", "after thinning", "after pruning". Chú thích có mũi
  tên ở ô phải: "pruned spur" → nét cam.
- Nội dung chính:
  - Lấy cell sâu nhất theo bề ngang, làm mảnh thành đường một cell
  - Cắt nhánh giả, giữ vòng quanh hồ
- Chữ nhỏ: Cell trục là cell có độ sâu không nhỏ hơn hai cell kề đối diện theo ít nhất một trong ba hướng của lưới lục giác. Tập cell trục được
  làm mảnh thành đường rộng một cell mà không đứt, rồi dựng thành đồ thị trục: đỉnh là chỗ rẽ và đầu mút, cạnh là chuỗi cell giữa chúng.
  Nhánh cụt quá ngắn hay nằm trong dải đất quá hẹp là nhánh giả, bị cắt lặp lại tới khi không còn. Vòng trục quanh hồ được giữ để UAV bay
  quanh hồ thay vì bay ngang qua.
- Tổng kết: Trục giữa là bộ khung rộng một cell của vùng có mạng.

### 29. Chia cụm theo trục: thân chính, nhánh và làn
<img src="figures/axis-s4-trunk-kego200.png" width="260">

- Hình: ô trái của `axis-s4-trunk-kego200.png` (cắt). Chú thích có mũi tên: "trunk" → nét đen đậm; "tour start" → chấm xanh lá; "far end" →
  chấm đỏ; "branch" → nét xanh dương; "extra lane" → nét cam; "BS" → ô vuông đen.
- Nội dung chính:
  - Thân chính: đường dài nhất trên trục, tìm bằng quét xa nhất hai lần
  - Vùng quá rộng thì thêm làn
- Chữ nhỏ: Từ cell trục gần BS nhất tìm đầu mút A xa nhất, rồi từ A tìm đầu mút B xa nhất, khoảng cách đo dọc trục. Đường A–B là thân chính;
  có nhiều đường thì chọn đường qua nhiều cell sâu hơn; đầu gần BS là đầu bắt đầu tour. Phần trục còn lại là nhánh treo vào thân. Cell nào cách
  mọi phần trục quá khoảng lệch ngang tối đa thì quét xa nhất hai lần trong vùng đó để thêm một làn, rồi nối làn vào trục.
- Tổng kết: Thân chính bắt đầu ở đầu gần BS và chạy suốt vùng có mạng.

### 30. Chia cụm theo trục: tour ước lượng
<img src="figures/axis-s5-tour-kego200.png" width="200">

- Hình: `axis-s5-tour-kego200.png`. Chú thích có mũi tên: "tour start" → chấm xanh lá; "tour end" → chấm đỏ; "transit, not part of any
  cluster" → nét đứt xám; "BS" → ô vuông đen; "darker = later along the tour" đặt ở góc.
- Nội dung chính:
  - Đi dọc thân chính, vào nhánh rồi quay ra
  - Vòng quanh hồ một lượt, làm trơn theo bán kính quay
- Chữ nhỏ: Tour đi dọc thân chính từ đầu bắt đầu. Tới chỗ rẽ thì vào nhánh rồi quay ra, hoặc từ đầu nhánh nối sang phần kế tiếp nếu đường nối
  đi trên cell có mạng và ngắn hơn quay lại. Thứ tự vào các nhánh chọn sao cho tổng quãng đi lại ít nhất; cây trục nhỏ nên thử hết được. Chỗ
  rẽ làm trơn bằng cung tròn theo bán kính quay của UAV. Đoạn đi lại chỉ là quãng chuyển, không thuộc cụm nào.
- Tổng kết: Tour ước lượng chỉ dùng để chia cụm; pha 1 vẫn tính đường bay thật.

### 31. Chia cụm theo trục: chiếu cell lên tour
<img src="figures/axis-s6-projection-kego200.png" width="200">

- Hình: `axis-s6-projection-kego200.png`. Chú thích: "colour = position along the tour, start (yellow) to end (blue)"; mũi tên "axis cells
  in tour order" → nét đen.
- Nội dung chính:
  - Mỗi cell gắn với cell trục gần nhất theo chặng CGW
  - Mỗi cell có vị trí dọc tour và độ lệch ngang
- Chữ nhỏ: Khoảng cách đo theo số chặng trên đồ thị cặp CGW, không theo khoảng cách thẳng, để cell bên kia hồ không bị gắn sang bờ đối diện.
  Vị trí dọc tour của một cell là vị trí của cell trục nó gắn vào; độ lệch ngang là số chặng tới cell trục đó. Cell cách đều hai cell trục thì
  gắn với cell trục đứng trước trên tour.
- Tổng kết: Bài chia cụm hai chiều thành bài cắt một đường.

### 32. Chia cụm theo trục: cắt tour bằng quy hoạch động
<img src="figures/axis-s7-dp-cut-kego200.png" width="300">

- Hình: `axis-s7-dp-cut-kego200.png`, hai ô. Chú thích ô trái: "cut at a narrowing" → chấm xanh dương; "cut at a sharp turn" → chấm cam. Ô
  phải: "CH on the ground" → sao đen; "elevated CH" → sao trắng; "relays via the next CH" → nét liền; "sends straight to BS" → nét đứt.
- Nội dung chính:
  - Mỗi đoạn tour giữa hai điểm cắt là một cụm
  - Chọn điểm cắt và CH trong cùng một lượt
- Chữ nhỏ: Điểm cắt đặt được ở mọi cell trục dọc tour. Một đoạn hợp lệ khi có một ứng viên CH nghe được CH của đoạn kế tiếp về phía BS, hoặc
  nghe thẳng BS, và tải chuyển tiếp của nó còn vừa dung lượng LoRa. Tải phụ thuộc các đoạn phía sau, nên quy hoạch động chạy ngược từ cuối tour
  về đầu, nhớ CH vừa chọn và số cell đã cắt phía sau. Chi phí mỗi đoạn là tổng phạt khi cụm quá ngắn, quá hẹp, có cell lệch quá xa, bay trên
  vùng trống hay cỡ lệch trung bình; điểm cắt được thưởng khi rơi vào chỗ thắt giữa hai hồ hay chỗ tour đổi hướng gấp.
- Tổng kết: Một lượt quy hoạch động chọn cùng lúc chỗ cắt và chuỗi CH.

### 33. Chia cụm theo trục: sửa liền và cân lại
<img src="figures/axis-s8-repair-algonquin816.png" width="300">

- Hình: `axis-s8-repair-algonquin816.png`, hai ô. Nhãn dưới hai ô: "after dynamic programming", "after rebalancing". Chú thích có mũi tên:
  "cell moved" → ô gạch đỏ; "lake" → ô xanh dương.
- Nội dung chính:
  - Cell rời khỏi cụm thì chuyển sang cụm kề nối được
  - Cụm quá lớn đẩy cell biên sang cụm còn chỗ
- Chữ nhỏ: Cell thuộc một cụm mà không liền với phần còn lại của cụm trên đồ thị cặp CGW thì chuyển sang cụm kề nối được với nó. Cụm quá lớn
  đẩy cell biên theo chuỗi cụm sang cụm còn chỗ, không đẩy cell nào làm cụm cũ đứt. Mỗi lần đổi xong thì tính lại tải chuyển tiếp dọc chuỗi
  LoRa.
- Tổng kết: Sau bước này mọi cụm liền trên đồ thị cặp CGW.

### 34. Chia cụm theo trục: chốt CH và chuỗi LoRa
<img src="figures/axis-s9-final-ch-kego200.png" width="200">

- Hình: `axis-s9-final-ch-kego200.png`. Chú thích có mũi tên: "larger star = more relay load" → sao to nhất; "LoRa chain" → nét liền;
  "direct to BS" → nét đứt; "BS" → ô vuông đen.
- Nội dung chính:
  - CH là node LoRa gần giữa đoạn tour của cụm
  - Đo hình dạng, đổi cell biên nếu còn vi phạm
- Chữ nhỏ: Trong mỗi cụm, CH là node LoRa gần giữa đoạn tour nhất mà vẫn nằm trên chuỗi LoRa về BS; hoà thì ưu tiên node đặt cao, rồi node năng
  lực cao. Sau đó đo từng cụm: chiều dài dọc trục, bề ngang nhỏ nhất, độ lệch ngang lớn nhất, tỉ lệ diện tích trên hình bao lồi, tải chuyển
  tiếp, số chặng LoRa. Cụm còn hẹp hay ôm hồ thì đổi cell biên với cụm kề, chỉ nhận lần đổi giảm vi phạm mà không phá yêu cầu cứng.
- Tổng kết: Đầu ra gồm cụm, CH, chuỗi LoRa, tour ước lượng và thứ tự cụm dọc tour.

## Phần 5. Pha 0, layer 2: AI node (16 slide)

### 35. Tổng quan layer 2
- Hình: F8 (vẽ mới), ba khối: "Algorithm 1: choose AI cells", "Algorithm 2: assign cells", "Algorithm 3: estimate cost"; mũi tên 1 → 2 → 3,
  mũi tên ngược "score" từ 3 về 1 và về 2. Đầu vào bên trái: "CGW graph, devices per cell, routing tables (from layer 1)".
- Nội dung chính:
  - Thuật toán 1: chọn AI cell
  - Thuật toán 2: gán mỗi cell cho một AI cell
  - Thuật toán 3: ước lượng năng lượng, làm hàm chấm cho 1 và 2
- Chữ nhỏ: Cả ba chạy ở BS sau khi lưới cell và cụm đã dựng và mạng đã chạy một thời gian, trên dữ liệu đo được (cặp CGW, ETX). Cho một tập AI
  cell và một cách gán, thuật toán 3 tính năng lượng một năm của từng node cho luồng bản ghi camera. Thuật toán 1 và 2 gọi thuật toán 3 để so
  các phương án.
- Tổng kết: Thuật toán 3 là thước đo chung của thuật toán 1 và 2.

### 36. Luồng bản ghi và điểm nóng
<img src="figures/ai1-s3-scored-kego200.png" width="200">

- Hình: `ai1-s3-scored-kego200.png`. Chú thích có mũi tên: "AI cell" → sao trắng; "region of one AI cell" → một vùng màu; "15 most loaded
  devices" → chấm đỏ; "most loaded device" → vòng đen.
- Nội dung chính:
  - Mỗi camera gửi bản ghi về AI node của vùng mình
  - Node tốn nhất nằm ở cửa vào AI cell
- Chữ nhỏ: Bản ghi đi theo đường cell về AI cell rồi theo bảng định tuyến trong cell tới AI node, nên luồng của cả vùng dồn qua vài node ở cửa
  vào AI cell. Ba khái niệm dùng ở các slide sau: node tốn nhất là node tiêu nhiều năng lượng nhất cho luồng bản ghi; AI cell nóng là AI cell
  chứa node đó; nhánh nóng là các cell có luồng đi qua node đó. Ngân sách năng lượng là mức tối đa node tốn nhất được tiêu trong một năm.
- Tổng kết: Đỉnh năng lượng của mạng nằm ở cửa vào AI cell.

### 37. Thuật toán 1: các bước
- Hình: F9 (vẽ mới), lưu đồ tám bước: "1 ranges" → "2 minimum covers" → "3 score, keep best" → "4 swap hot AI cell" → "5 within budget?" (có:
  "stop"; không: "6 add an AI cell on the hot branch" → quay lại 4) → "7 limit reached" → "8 redundancy". Bước 2 tách hai nhánh "heuristic"
  và "solver".
- Nội dung chính:
  - Bắt đầu từ số AI cell ít nhất phủ được mọi cell
  - Chọn bộ theo năng lượng thật, đổi chỗ AI cell nóng
  - Thêm AI cell vào nhánh nóng tới khi đạt ngân sách
- Chữ nhỏ: Thuật toán có hai phiên bản, chỉ khác ở bước 2: bản heuristic không gọi bộ giải nào, bản bộ giải dùng MILP với heuristic làm lời
  giải đầu và phương án dự phòng. Các bước còn lại dùng chung. Chấm thật một bộ AI cell là chạy thuật toán 2 rồi thuật toán 3 và lấy năng lượng
  một năm của node tốn nhất.
- Tổng kết: Số AI cell bắt đầu từ mức tối thiểu và chỉ tăng khi năng lượng đòi hỏi.

### 38. Thuật toán 1: tầm 5 chặng
<img src="figures/ai1-s1-ranges-kego200.png" width="200">

- Hình: `ai1-s1-ranges-kego200.png`. Chú thích có mũi tên: "range of the cell reaching the fewest cells" → viền xanh dương; "range of the cell
  reaching the most" → viền đen; "missing CGW pair" → nét cam; "darker = more cells within 5 hops" đặt ở góc.
- Nội dung chính:
  - Tầm của một cell: các cell trong 5 chặng CGW
  - Tách đồ thị thành các mảnh liền
- Chữ nhỏ: Duyệt theo chiều rộng từ mỗi cell trên đồ thị cặp CGW, dừng ở 5 chặng, được tầm của cell đó. Một AI cell phục vụ được mọi cell có nó
  trong tầm. Đồ thị bị hồ hay cặp thiếu CGW cắt thành nhiều mảnh thì bước 2 làm riêng từng mảnh.
- Tổng kết: Tầm của các cell là đầu vào của bài phủ.

### 39. Thuật toán 1: bộ phủ, bản heuristic
<img src="figures/ai1-s2-covers-kego200.png" width="300">

- Hình: ô trái của `ai1-s2-covers-kego200.png` (cắt). Chú thích có mũi tên: "darker = AI cell in more of the 8 covers" → ô tím đậm;
  "disjoint cells for the lower bound" → chấm đen.
- Nội dung chính:
  - Tham lam, bỏ thừa, gộp hai thành một
  - Lặp ngẫu nhiên, giữ 8 bộ khác nhau
- Chữ nhỏ: Tham lam chọn lần lượt cell phủ thêm nhiều cell chưa phủ nhất. Bỏ thừa duyệt ngược, bỏ AI cell mà mọi cell nó phủ đã có AI cell khác
  phủ. Gộp hai thành một thay hai AI cell bằng một cell phủ được mọi cell chỉ hai AI cell đó phủ. Lặp lại 200 lần với lựa chọn ngẫu nhiên, giữ
  8 bộ ít AI cell nhất, từng đôi khác nhau ít nhất 2 AI cell. Cận dưới lấy từ tập cell rời: các cell từng đôi cách nhau hơn 10 chặng, mỗi cell
  cần một AI cell riêng.
- Tổng kết: Bản heuristic cho 8 bộ phủ và một cận dưới, không cần bộ giải.

### 40. Thuật toán 1: bộ phủ, bản bộ giải
- Hình: ô phải của `ai1-s2-covers-kego200.png` (cắt), cùng chú thích như slide 39.
- Nội dung chính:
  - Heuristic làm lời giải đầu cho MILP
  - Ràng buộc cấm lặp sinh các bộ khác nhau
- Chữ nhỏ: Bài LP nới làm tròn lên cho cận dưới; bằng số AI cell của heuristic thì dùng luôn bộ heuristic. Không bằng thì giải MILP phủ tập, nạp
  bộ heuristic làm lời giải đầu. MILP tối ưu thì dùng lời giải đó; chạm trần thời gian thì lấy bộ tốt hơn giữa MILP và heuristic; lỗi thì dùng
  heuristic. Bộ tiếp theo có thêm ràng buộc cấm chọn lại quá số AI cell trừ 2 trong bộ vừa có, giữ đúng số AI cell, giải lại tới khi đủ 8 bộ.
- Tổng kết: Bản bộ giải cho số AI cell tối thiểu, heuristic làm phương án dự phòng.

### 41. Thuật toán 1: chấm thật và đổi chỗ
<img src="figures/ai1-s4-swap-kego200.png" width="300">

- Hình: `ai1-s4-swap-kego200.png`, hai ô. Nhãn dưới hai ô: "before swap", "after swap". Chú thích có mũi tên: "hot AI cell" → vòng xanh ô trái;
  "swap candidates within 2 hops" → viền xanh; "new AI cell" → vòng xanh ô phải.
- Nội dung chính:
  - Chấm thật 8 bộ, giữ bộ có node tốn nhất thấp nhất
  - Dời AI cell nóng sang cell gần nếu đỡ tốn hơn
- Chữ nhỏ: Bước 3 chấm thật 8 bộ của bước 2 và giữ bộ tốt nhất. Bước 4 lấy AI cell nóng của bộ đang giữ; ứng viên là các cell trong 2 chặng
  quanh nó mà phép đổi vẫn giữ phủ, thường dưới 20 cell. Chấm thật từng ứng viên, nhận ứng viên tốt nhất nếu nó hạ node tốn nhất. Đổi xong thì
  AI cell nóng có thể sang chỗ khác; lặp tối đa 3 vòng.
- Tổng kết: Số AI cell giữ nguyên, chỉ dời chỗ để hạ điểm nóng.

### 42. Thuật toán 1: thêm AI cell vào nhánh nóng
<img src="figures/ai1-s6-add-kego200.png" width="300">

- Hình: `ai1-s6-add-kego200.png`, hai ô. Nhãn dưới hai ô: "hot branch", "after adding one AI cell". Chú thích có mũi tên: "redder = more flow
  through the most loaded device" → ô đỏ đậm; "8 candidates" → viền xanh; "most loaded device" → vòng đen.
- Nội dung chính:
  - Chưa đạt ngân sách thì thêm một AI cell
  - Ứng viên lấy trên nhánh nóng
- Chữ nhỏ: Bước 5 kiểm ngân sách: node tốn nhất không quá ngân sách thì dừng. Chưa đạt thì bước 6 lấy 8 cell của nhánh nóng có nhiều luồng đi qua
  node tốn nhất nhất, thêm thử từng cell làm AI cell mới và chấm thật, giữ cell làm node tốn nhất thấp nhất. Sau đó quay lại bước 4 với bộ mới.
- Tổng kết: AI cell mới cắt bớt luồng đang dồn vào node tốn nhất.

### 43. Thuật toán 1: vòng lặp tới ngân sách
<img src="figures/ai1-s5-budget-kego200-labelled.png" width="240">

- Hình: `ai1-s5-budget-kego200-labelled.png`. Chú thích có mũi tên: "budget" → nét đứt đỏ; "solver version" → đường đen; "heuristic version" →
  đường xanh.
- Nội dung chính:
  - Mỗi vòng thêm một AI cell rồi đổi chỗ lại
  - Dừng khi đạt ngân sách hay hết số AI cell được thêm
- Chữ nhỏ: Hình theo dõi năng lượng một năm của node tốn nhất qua từng vòng ở Kẻ Gỗ 200 node/km². Ngân sách tạm đặt 10 kJ một năm, thêm tối đa 4
  AI cell. Bản bộ giải bắt đầu từ 6 AI cell và đạt ngân sách ở 9; bản heuristic bắt đầu từ 7 và đạt ở 10.
- Tổng kết: Vòng lặp tăng dần số AI cell cho tới khi năng lượng nằm trong ngân sách.

### 44. Thuật toán 1: bộ AI cell trả về
<img src="figures/ai1-s7-final-kego200.png" width="300">

- Hình: `ai1-s7-final-kego200.png`, hai ô. Chú thích ô trái: "AI cell from the minimum cover" → sao trắng; "added or moved AI cell" → sao đen.
  Ô phải: "covered by one AI cell only" → ô đỏ nhạt; "covered by two or more" → ô xanh.
- Nội dung chính:
  - Trả bộ cuối và bảng theo từng số AI cell đã thử
  - Đếm số cell chỉ có một AI cell trong tầm
- Chữ nhỏ: Bước 7: đã thêm tới giới hạn mà chưa đạt ngân sách thì trả bộ tốt nhất đã gặp, ghi lý do. Bước 8: với bộ trả về, đếm cho từng AI cell
  số cell chỉ có đúng AI cell đó trong tầm, tức số cell mất phục vụ khi AI node đó hỏng. Đầu ra kèm cờ AI cell nào trùng cell tâm cụm, vì AI node
  ở đó kiêm CH.
- Tổng kết: Đầu ra là tập AI cell, lý do dừng và mức dự phòng của từng AI cell.

### 45. Thuật toán 2: ý tưởng
- Hình: F10 (vẽ mới), mảng lục giác nhỏ với hai AI cell; mỗi cell tô theo AI cell được gán và có mũi tên tới một cell kề gần AI cell hơn một
  chặng, cùng màu. Nhãn: "AI cell", "each cell points to a neighbour one hop closer with the same assignment", "region stays connected".
- Nội dung chính:
  - Mỗi cell gửi bản ghi về một AI cell trong 5 chặng
  - Vùng của mỗi AI cell liền một mảnh
- Chữ nhỏ: Lựa chọn của mỗi cell là các AI cell trong 5 chặng; AI cell luôn giữ chính nó. Ràng buộc liền vùng: cell chỉ được gán cho một AI cell
  khi ít nhất một cell kề gần AI cell đó hơn một chặng cũng gán cho nó. Nhờ vậy mỗi vùng liền một mảnh, và từ mỗi cell có một đường ngắn nhất tới
  AI cell nằm trọn trong vùng.
- Tổng kết: Ràng buộc liền vùng bảo đảm bản ghi không phải đi qua vùng khác.

### 46. Thuật toán 2: cân tải và rút ngắn đường
<img src="figures/n14-ai-l2.png" width="300">

- Hình: ô phải của `n14-ai-l2.png` (cắt). Chú thích có mũi tên: "region" → một vùng màu; "AI node" → sao trắng; "lake" → ô xám.
- Nội dung chính:
  - MILP thứ nhất: AI cell nhận nhiều thiết bị nhất nhận ít nhất
  - MILP thứ hai: giữ mức tải đó, tổng chặng nhỏ nhất
- Chữ nhỏ: Mỗi cặp cell và AI cell lựa chọn có một biến 0 hay 1. MILP thứ nhất gán mỗi cell đúng một AI cell, kèm ràng buộc liền vùng, với mục
  tiêu là số thiết bị lớn nhất một AI cell nhận nhỏ nhất. MILP thứ hai giữ các ràng buộc và mức tải vừa tìm, tìm cách gán có tổng số chặng nhân
  số thiết bị nhỏ nhất. Cả hai chấp nhận sai số 1 %.
- Tổng kết: Vùng cân về số thiết bị và đường về AI cell ngắn.

### 47. Thuật toán 2: vòng theo năng lượng
- Hình: F11 (vẽ mới), vòng lặp bốn khối: "assign (MILP 1 and 2)" → "Algorithm 3: energy per device" → "weight per region = max energy /
  devices" → quay lại "assign"; ghi chú "4 rounds, keep the best of 5".
- Nội dung chính:
  - Thuật toán 3 tính node tốn nhất của mỗi vùng
  - Vùng tốn nhiều thì nhận bớt cell ở vòng sau
- Chữ nhỏ: Mỗi vòng, thuật toán 3 tính năng lượng một năm của mọi node, mỗi vùng lấy node tốn nhất. Trọng số của mỗi AI cell bằng năng lượng đó
  chia số thiết bị của vùng, lấy trung bình nhân với trọng số vòng trước để đỡ dao động. Chạy lại hai MILP với số thiết bị nhân trọng số. Sau 4
  vòng giữ cách gán có node tốn nhất thấp nhất trong 5 cách, gồm cách ban đầu.
- Tổng kết: Cách gán chuyển dần từ cân thiết bị sang cân năng lượng.

### 48. Thuật toán 3: đường đi cấp cell
- Hình: F12 (vẽ mới), một vùng lục giác quanh AI cell, các vòng cell tô nhạt dần theo khoảng cách; mũi tên từ vòng ngoài vào, độ dày theo
  lượng luồng. Nhãn: "AI cell", "outer ring first", "each cell picks the least-loaded next cell", "flow splits over the entrance CGW pairs".
- Nội dung chính:
  - Luồng của mỗi vùng thành một cây về AI cell
  - Mỗi cell chọn cell kế tiếp đang mang ít luồng nhất
- Chữ nhỏ: Mỗi camera tạo bản ghi 528 B theo tốc độ người đi qua; mỗi bản ghi chiếm vài khung 802.15.4. Bản ghi của một cell đi theo đường cell
  ngắn nhất tới AI cell, qua các cell cùng vùng. Cây luồng dựng từ vòng xa nhất vào; trong mỗi vòng, cell mang nhiều luồng chọn trước, và chọn
  cell kế tiếp đang mang ít luồng nhất, nên luồng vào AI cell chia đều trên các cặp CGW của nó.
- Tổng kết: Luồng vào AI cell được chia qua nhiều cửa.

### 49. Thuật toán 3: đường đi cấp node và năng lượng
<img src="figures/n7-cell-build.png" width="200">

- Hình: `n7-cell-build.png`, dùng lại với chú thích khác. Chú thích có mũi tên: "enter via the incoming CGW" → một ô vuông xanh; "routing table
  inside the cell" → nét đen; "leave via the outgoing CGW" → ô vuông xanh phía đối diện; "in the AI cell: deliver to CL = AI node" → vòng đen.
- Nội dung chính:
  - Trong cell, bản ghi theo bảng định tuyến của layer 1
  - Cộng số lần phát, nhận của từng node, đổi ra jun một năm
- Chữ nhỏ: Trong một cell, luồng đi từ mỗi node tới CGW hướng về cell kế tiếp, từ CGW vào tới CGW ra; trong AI cell, luồng tới CL, tức AI node;
  giữa hai cell nó qua liên kết CGW. Liên kết có ETX e tốn e lần truyền mỗi khung. Mỗi node cộng số lần truyền, số khung nhận và số lần nghe hỏng,
  đổi ra năng lượng một năm theo năng lượng khe TSCH của radio CC2652P.
- Tổng kết: Thuật toán 3 trả năng lượng một năm của từng node và thời gian bận của từng môi trường.

### 50. Kết quả của pha 0
<img src="figures/n14-ai-l2.png" width="300">

- Hình: ô phải của `n14-ai-l2.png` hoặc `ai1-s7-final-kego200.png` ô trái, làm nền cho các nhãn đầu ra. Chú thích có mũi tên: "cluster
  boundary", "CH", "AI node", "region of an AI node".
- Nội dung chính:
  - Layer 1: cell, CL, cặp CGW, cụm, CH
  - Layer 2: AI cell, vùng của mỗi AI cell, năng lượng từng node
- Chữ nhỏ: Pha 0 giao cho pha 1 các AI cell, CL, CH, cặp CGW và phần vùng của mỗi AI cell. Pha 1 dùng chúng để chọn đường bay và kế hoạch chuyển
  tiếp; pha 2 dùng phần vùng làm trọng số khi suy vị trí người.
- Tổng kết: Pha 0 dựng xong cấu trúc mà pha 1 và pha 2 dùng.

### 51. Luồng các thuật toán pha 0
- Hình: F13 (vẽ mới), luồng nối tiếp: "map and deployment" → "cell structure" → "clusters and CH (distributed | axis-based)" → "choose AI cells"
  ⇄ "assign cells" ⇄ "estimate cost" → "hand-off to phase 1".
- Nội dung chính:
  - Hai thuật toán layer 1, một hướng tập trung song song
  - Ba thuật toán layer 2, nối nhau qua hàm chấm năng lượng
- Chữ nhỏ: Layer 1 chạy trên mạng ngay sau khi rải; layer 2 chạy ở BS sau khi mạng đã chạy một thời gian và có dữ liệu đo. Tất cả chạy một lần, một
  chiều, trước mọi sự cố.
- Tổng kết: Pha 0 đi từ bản đồ và mạng thiết bị tới AI node sẵn sàng cho nhiệm vụ.

## Hình cần vẽ thêm

Sơ đồ có chữ tiếng Anh cỡ lớn, dựng bằng script Python hay tệp `.drawio` để sửa được. Hình cắt từ hình cũ giữ nguyên nét, không thêm chữ.

| Mã | Slide | Nội dung |
|---|---|---|
| F1 | 2 | Sơ đồ hệ thống trong rừng: thiết bị mặt đất, AI node, BS, UAV cánh bằng, UAV cánh quay, liên kết LoRa |
| sửa | 3 | `draft2-phases-labelled.png`: đổi nhãn hộp pha 0 thành "cells, clusters, AI cells" |
| F2 | 6 | Gốc và ba trụ cột, tách từ cây vấn đề |
| F3 | 7 | Ba khối P0, P1, P2 và những gì pha trước giao pha sau |
| F4a, F4b, F4c | 9, 11, 13 | Cây con của từng pha: layer và bài con, tách từ `problem-tree-layers.drawio` |
| F5 | 14 | Bảng 3 × 3: ba pha và ba loại layer |
| F6 | 17 | Sơ đồ khối layer 1 |
| F7 | 18 | Dòng thời gian bản tin khi dựng cell |
| F8 | 35 | Ba thuật toán layer 2 và mũi tên hàm chấm |
| F9 | 37 | Lưu đồ tám bước của thuật toán 1 |
| F10 | 45 | Ràng buộc liền vùng trên mảng lục giác nhỏ |
| F11 | 47 | Vòng gán theo năng lượng |
| F12 | 48 | Cây luồng về AI cell, chia qua các cửa vào |
| F13 | 51 | Luồng các thuật toán pha 0 |
| cắt | 16, 19, 21–24, 29, 39, 40, 46 | Ô con của `n5-place-levels`, `n3-cl`, `n13-ch-dist-steps`, `axis-s4-trunk`, `ai1-s2-covers`, `n14-ai-l2` |
