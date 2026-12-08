---
status: current
updated: 2026-12-08
---
# Bản nội dung từng slide, J1 (mục 491–494)

Bộ slide trình bày bài toán ba pha của J1: bối cảnh; phát biểu bài toán từ mức tổng quát; phân tích từng pha và từng layer, mỗi layer
có câu hỏi nghiên cứu, bài toán tổng quát và hình minh hoạ; kịch bản bản đồ; rồi các thuật toán đã làm của pha 0 (layer 1 và layer 2),
từng bước. Chỉ mô tả những gì đã làm; phần đánh giá, chỗ hở và cải tiến để bàn sau.

## Quy ước (mục 492)

Mỗi slide có bốn phần:

- tiêu đề: cụm danh từ tổng quát, không phải câu khẳng định;
- nội dung chính: hai ba dòng ngắn, chữ lớn;
- chữ nhỏ: một đoạn vài dòng, cỡ chữ nhỏ ở cuối vùng nội dung, mô tả đầy đủ ý để người xem đọc lại nếu muốn;
- tổng kết: một câu ở dưới cùng slide.

Slide phân tích một layer (phần 3) có nội dung chính là câu hỏi nghiên cứu và các bài con, chữ nhỏ là bài toán tổng quát của layer.

Hình và chú thích:

- Mỗi slide một hình chính. Hình nhiều ô thì cắt thành từng ô hoặc dùng hình từng bước.
- Chú thích trên hình viết bằng tiếng Anh, kèm mũi tên chỉ vào chỗ cần nhìn. Với hình kết quả, chú thích và mũi tên dựng bằng HTML đè lên
  hình, ảnh gốc vẫn không chữ.
- Sơ đồ mới (tiền tố `sl-`) có chữ tiếng Anh cỡ lớn, sinh bằng [`analysis/fig_slides_1208.py`](analysis/fig_slides_1208.py) (quy tắc
  mục 470); sửa chữ hay màu trong hàm `fig_<tên>()` rồi chạy lại. Hình cắt cũng do script này sinh.
- Hình từng bước của dựng cell, chọn CH phân tán, gán cell và chi phí lấy từ báo cáo của phiên cài đặt ([P0-DEV](P0-DEV-vi.md) mục 10).

Tổng 64 slide, bảy phần. Mỗi slide ít chữ, nói khoảng 50 giây, cả bộ khoảng 55 phút.

## Phần 1. Bối cảnh (5 slide)

### 1. Bìa
<img src="figures/fd-kego-domain.png" width="200">

- Hình: `fd-kego-domain.png`, làm nền mờ nửa phải.
- Tiêu đề: SigDrop J1
- Dòng phụ: Tìm người mất tích trong rừng bằng mạng thiết bị mặt đất và UAV

### 2. Bối cảnh
<img src="figures/sl-system.png" width="320">

- Hình: `sl-system.png` (vẽ mới, có sẵn nhãn tiếng Anh).
- Nội dung chính:
  - Người mất tích trong rừng, không có hạ tầng liên lạc
  - Thiết bị mặt đất năng lượng thấp làm cảm biến
  - UAV chở bộ ảnh truy vấn tới mạng
- Chữ nhỏ: Mạng gồm nhiều thiết bị 802.15.4 chạy pin rải trong rừng, một phần có camera. Khi có người mất tích, UAV cánh bằng mang bộ ảnh
  của người đó, khoảng 400 KB, phát xuống mạng. AI node so ảnh truy vấn với ảnh camera đã ghi và báo kết quả về BS qua LoRa. UAV cánh quay
  bay tới nơi có điểm cao để xác minh.
- Tổng kết: Mạng mặt đất làm cảm biến, UAV làm phương tiện chở truy vấn.

### 3. Diễn tiến một nhiệm vụ
<img src="figures/sl-phases.png" width="320">

- Hình: `sl-phases.png`, vẽ lại `draft2-phases` với nhãn pha 0 "cells, clusters, AI cells" (pha 0 không tính đường bay, mục 451).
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

## Phần 2. Phát biểu bài toán (3 slide)

### 6. Bài toán tổng quát
<img src="figures/sl-root-pillars.png" width="320">

- Hình: `sl-root-pillars.png`.
- Nội dung chính:
  - Dùng mạng mặt đất năng lượng thấp làm cảm biến, UAV chở truy vấn
  - Tìm và xác nhận vị trí người mất tích trong thời gian ngắn nhất
- Chữ nhỏ: Vùng tìm kiếm không có hạ tầng liên lạc. Gộp cả ba pha thì được một bài điều khiển tuần tự với thông tin không đầy đủ; bài
  được tách thành ba trụ cột ứng với ba pha, mỗi trụ cột một bài toán con có mục tiêu riêng.
- Tổng kết: Một bài toán chung, tách thành ba trụ cột theo ba pha.

### 7. Nối ba bài toán
<img src="figures/sl-handoff.png" width="320">

- Hình: `sl-handoff.png`.
- Nội dung chính:
  - Pha 0 và pha 1 tính trước sự cố, pha 2 chạy theo báo cáo
  - Giải một chiều: pha trước cố định khi giải pha sau
- Chữ nhỏ: Mục tiêu chung là phân vị 90 % của thời gian từ cất cánh tới khi xác nhận người, lấy chung qua kênh và vị trí người. Phân vị
  của một tổng không bằng tổng các phân vị, còn pha 2 chạy theo báo cáo đến dần, nên bài tách thành ba. Pha 0 giải trước, chỉ dựa trên dữ
  liệu đo được của mạng; pha 1 giải với kết quả pha 0 cố định. Phần vùng giao cho mỗi AI cell là trọng số nối pha 1 với pha 2.
- Tổng kết: Ba bài nối nhau qua những gì pha trước giao cho pha sau.

### 8. Ba loại layer dùng chung
<img src="figures/sl-layer-types.png" width="300">

- Hình: `sl-layer-types.png`.
- Nội dung chính:
  - Mỗi pha chia thành layer
  - Mỗi layer thuộc một trong ba loại: cấu trúc, nhận dạng, truyền tải
- Chữ nhỏ: Layer cấu trúc quyết định hình dạng của hệ (tổ chức mạng, đường bay). Layer nhận dạng quyết định việc đối sánh diễn ra ở đâu và
  suy ra được gì. Layer truyền tải đưa dữ liệu tới nơi cần. Nhìn ngang các pha thấy ba bài toán chung lặp lại: dự báo kết quả của một quyết
  định, định tuyến tác tử di động theo độ trễ, lập lịch truyền trên kênh dùng chung.
- Tổng kết: Ba pha, tám layer, ba loại layer; phần sau đi qua từng layer.

## Phần 3. Phân tích từng pha và layer (11 slide)

Mỗi pha một slide tổng quan (câu hỏi của pha, phát biểu bài toán, cây layer), rồi mỗi layer một slide (câu hỏi nghiên cứu, bài con, bài
toán tổng quát, hình minh hoạ).

### 9. Pha 0: bố trí điểm xử lý
<img src="figures/sl-tree-p0.png" width="300">

- Hình: `sl-tree-p0.png`, cây con pha 0; bài con đã có phương pháp tô đặc, còn mở viền đứt.
- Nội dung chính:
  - Câu hỏi: trước mọi sự cố, mạng cần được tổ chức thế nào và đặt điểm xử lý ở đâu?
  - Ba layer: tổ chức mạng, bố trí nhận dạng, vận hành nền
- Chữ nhỏ: Cho mạng đã rải và dữ liệu liên kết đo được, chọn thiết bị làm AI node và giao mỗi cell cho một AI cell, sao cho số AI node ít
  nhất. Mỗi cell cách AI cell của nó không quá 5 chặng cell, và luồng bản ghi camera về AI node không làm thiết bị chuyển tiếp nào vượt
  ngân sách năng lượng. Pha 0 chưa biết đường bay nên không lấy thời gian tìm người làm mục tiêu.
- Tổng kết: Pha 0 quyết định mạng có những điểm xử lý nào và mỗi điểm phục vụ vùng nào.

### 10. Pha 0, layer 1: tổ chức mạng
<img src="figures/sl-p0-l1.png" width="320">

- Hình: `sl-p0-l1.png`, ba mảng: thiết bị vừa rải, cell có CL và cặp CGW, cụm có CH.
- Nội dung chính:
  - Câu hỏi nghiên cứu: mạng vừa rải tự dựng cấu trúc nào để mọi bước sau dùng chung, với ít tin nhắn và chịu được mất khung?
  - Bài con: dựng cấu trúc cell; chia cụm và chọn CH; phân kênh radio
- Chữ nhỏ: Cho tập thiết bị đã rải, mỗi thiết bị biết toạ độ và năng lực của mình nhưng chưa biết liên kết radio. Dựng lưới cell; trong mỗi
  cell chọn CL và bảng định tuyến; giữa hai cell kề chọn một cặp CGW; rồi chia cell thành cụm liền, mỗi cụm một CH là node có LoRa. Yêu cầu:
  cụm cân bằng, CH có đường LoRa về BS, số khung mỗi thiết bị phát ít, và chạy đúng khi khung bị mất.
- Tổng kết: Layer 1 cho ra bộ khung mà mọi layer khác dựa vào.

### 11. Pha 0, layer 2: bố trí nhận dạng
<img src="figures/sl-p0-l2.png" width="300">

- Hình: `sl-p0-l2.png`, hai vùng AI cell, luồng bản ghi về AI node, node bận nhất ở cửa vào.
- Nội dung chính:
  - Câu hỏi nghiên cứu: đặt bao nhiêu AI node, ở đâu, mỗi AI node phục vụ vùng nào để mọi camera có chỗ đối sánh gần mà không thiết bị nào
    cạn pin?
  - Bài con: chọn AI cell; gán cell phụ thuộc; ước lượng chi phí hợp tác
- Chữ nhỏ: Cho đồ thị cặp CGW, số thiết bị mỗi cell và bảng định tuyến của layer 1, chọn tập AI cell và giao mỗi cell cho một AI cell trong
  5 chặng, sao cho số AI node ít nhất và năng lượng một năm của thiết bị tốn nhất cho luồng bản ghi không vượt ngân sách. Bỏ ràng buộc năng
  lượng thì bài là bài đặt kho có sức chứa với bán kính phủ; ràng buộc năng lượng làm bài khó hơn vì tải của một thiết bị phụ thuộc mọi
  luồng đi qua nó.
- Tổng kết: Layer 2 đặt điểm xử lý lên bộ khung của layer 1.

### 12. Pha 0, layer 3: vận hành nền
<img src="figures/sl-p0-l3.png" width="300">

- Hình: `sl-p0-l3.png`, lưới khe thời gian kiểu TSCH.
- Nội dung chính:
  - Câu hỏi nghiên cứu: luồng dữ liệu thường ngày đi và được lập lịch thế nào để mạng sống đủ lâu?
  - Bài con: định tuyến luồng nền; lịch truyền; năng lượng và tuổi thọ pin; chi phí dựng pha 0
- Chữ nhỏ: Cho cấu trúc của layer 1 và AI cell của layer 2, định tuyến luồng nền (bản ghi camera, đồng bộ, bảo trì) về AI node và lập lịch
  truyền theo khe thời gian và kênh, sao cho mỗi môi trường không bận quá một phần thời gian kênh và tuổi thọ pin của thiết bị tốn nhất đạt
  mục tiêu. Đã có mô hình năng lượng theo từng bộ phận và bản đầu của lịch kiểu TSCH; định tuyến luồng nền và chi phí dựng pha 0 còn mở.
- Tổng kết: Layer 3 nối các quyết định của pha 0 với tuổi thọ pin.

### 13. Pha 1: phân phối dữ liệu từ nguồn di động
<img src="figures/sl-tree-p1.png" width="300">

- Hình: `sl-tree-p1.png`, cây con pha 1.
- Nội dung chính:
  - Câu hỏi: đưa truy vấn từ một UAV bay qua tới các AI node thế nào cho nhanh nhất?
  - Ba layer: nhận dạng, đường bay, hợp tác mặt đất
- Chữ nhỏ: UAV cần đưa một khối dữ liệu lớn tới một số thiết bị trong mạng mặt đất năng lượng thấp. Liên kết từ UAV xuống mặt đất không ổn
  định, và mỗi thiết bị chỉ nhận được tín hiệu trong khoảng thời gian ngắn khi UAV bay ngang qua, nên không thiết bị nào nhận đủ dữ liệu
  trực tiếp từ UAV. Phần còn thiếu phải được mạng mặt đất chuyển tiếp. Khó khăn chính là phải đồng thời chọn đường bay và phương án chuyển
  tiếp dưới mặt đất, sao cho các thiết bị đích nhận đủ dữ liệu trong thời gian ngắn nhất.
- Tổng kết: Pha 1 là trụ cột trung tâm, đã có lời giải ở bài ICC.

### 14. Pha 1, layer nhận dạng
<img src="figures/sl-p1-l1.png" width="320">

- Hình: `sl-p1-l1.png`, chuỗi truy vấn, gói mã hoá, đối sánh, điểm, báo cáo LoRa.
- Nội dung chính:
  - Câu hỏi nghiên cứu: truy vấn gồm gì, cỡ bao nhiêu để AI node đối sánh đủ tin cậy, và kết quả về BS thế nào?
  - Bài con: thành phần và cỡ truy vấn; đối sánh tại AI node; báo cáo về BS
- Chữ nhỏ: Chọn thành phần, cỡ và cách mã hoá truy vấn (bộ ảnh hay vector đặc trưng, mã fountain để ghép gói từ nhiều nguồn), cách AI node đối
  sánh truy vấn với bản ghi camera theo mô hình nhận dạng lại mở, và cách gửi điểm cùng lúc ghi về BS qua LoRa dưới giới hạn chu kỳ phát.
  Đối sánh và báo cáo đã có mô hình; thành phần và cỡ truy vấn còn mở.
- Tổng kết: Cỡ truy vấn quyết định lượng dữ liệu hai layer còn lại phải chở.

### 15. Pha 1, layer đường bay
<img src="../../uav-l2/docs/figures/c4-phase1/c4-phase1-k8-s1-r200-lmtour.png" width="160">

- Hình: `c4-phase1-k8-s1-r200-lmtour.png` (bài ICC). Chú thích có mũi tên: "flight path (LM-Tour)" → nét cam; "cluster" → một vùng màu; "base
  station" → ô đen dưới cùng.
- Nội dung chính:
  - Câu hỏi nghiên cứu: UAV bay đường nào để các AI cell nhận được nhiều dữ liệu nhất, sớm nhất?
  - Bài con: bản đồ nhận; thứ tự cụm và hình học đường bay
- Chữ nhỏ: Cho bản đồ nhận, tức xác suất mỗi cell nhận gói theo vị trí UAV, và tập cụm, chọn thứ tự đi qua các cụm và đường bay khả thi cho UAV
  cánh bằng (tốc độ, bán kính quay, sức bền) sao cho thời điểm hoàn tất có trọng số sớm nhất. Bài thuộc họ bài người du lịch với lân cận cho
  xe Dubins, NP-khó. Bài ICC có CHORD (đường bay qua CH) và LM-Tour (đường bay theo bộ dự đoán học từ ns-3).
- Tổng kết: Đường bay quyết định mỗi cell nhận trực tiếp được bao nhiêu.

### 16. Pha 1, layer hợp tác mặt đất
<img src="figures/sl-p1-l3.png" width="320">

- Hình: `sl-p1-l3.png`, cell gần đường bay nhận một phần, mũi tên chuyển tiếp mặt đất tới AI cell xa.
- Nội dung chính:
  - Câu hỏi nghiên cứu: phần dữ liệu còn thiếu đi trên mặt đất thế nào để mọi AI cell nhận đủ sớm mà không thiết bị nào cạn pin?
  - Bài con: gán nguồn cho đích; lịch chuyển tiếp và năng lượng; sửa trực tuyến
- Chữ nhỏ: Cho phần dữ liệu mỗi cell dự kiến nhận từ UAV, chọn cell nguồn cho mỗi AI cell, lập lịch chuyển tiếp trên các kênh dùng chung dưới
  ràng buộc năng lượng, và sửa kế hoạch khi UAV lệch quỹ đạo. Bài ICC có River (lịch chuyển tiếp tính trước tại BS) và takeover (cell kề nhận
  việc khi đường bay lệch).
- Tổng kết: Hợp tác mặt đất bù phần UAV không phát tới được.

### 17. Pha 2: tìm kiếm theo thông tin đến dần
<img src="figures/sl-tree-p2.png" width="300">

- Hình: `sl-tree-p2.png`, cây con pha 2.
- Nội dung chính:
  - Câu hỏi: từ các báo cáo về dần, xác nhận người nhanh nhất bằng cách nào?
  - Hai layer: suy luận vị trí, đường bay xác minh
- Chữ nhỏ: Cho các báo cáo tới dần, mỗi báo cáo gồm điểm sàng lọc và lúc ghi của một cell, cùng thời gian bay và thời gian xác minh, chọn lúc
  UAV cánh quay cất cánh và quy tắc chọn cell kế tiếp sao cho phân vị 90 % của thời điểm xác nhận được người là sớm nhất. Pha 2 không có layer
  truyền tải vì báo cáo qua LoRa đã thuộc layer nhận dạng của pha 1.
- Tổng kết: Pha 2 là bài tìm mục tiêu di động với thông tin đến trễ.

### 18. Pha 2, layer suy luận vị trí
<img src="figures/sl-p2-l1.png" width="300">

- Hình: `sl-p2-l1.png`, xác suất vị trí loang theo thời gian từ vết ghi cũ, cell đã kiểm không thấy bị hạ.
- Nội dung chính:
  - Câu hỏi nghiên cứu: từ các báo cáo đã có, người đang ở đâu?
  - Bài con: vị trí hiện tại; cập nhật khi kiểm không thấy
- Chữ nhỏ: Cho các báo cáo và một mô hình di chuyển của người, tính xác suất hiện tại của từng cell. Người đi qua nhiều cell nên vết cũ cũng cho
  điểm cao, và xác suất loang dần theo thời gian ngay cả khi không có báo cáo mới. Khi UAV kiểm một cell mà không thấy, xác suất của cell đó
  giảm theo xác suất phát hiện. Cả hai bài con còn mở.
- Tổng kết: Suy luận vị trí biến báo cáo thành bản đồ xác suất cho đường bay xác minh.

### 19. Pha 2, layer đường bay xác minh
<img src="../../docs/figures/proposal/nd6-phase2-score-ordered-visits.png" width="220">

- Hình: `nd6-phase2-score-ordered-visits.png`. Chú thích có mũi tên: "base station" → thoi đen; "suspect cell (darker = higher score)" → ô
  đỏ đậm; "visit order" → mũi tên xanh.
- Nội dung chính:
  - Câu hỏi nghiên cứu: UAV cánh quay xuất phát lúc nào và kiểm các cell theo thứ tự nào?
  - Bài con: đi hay chờ thêm báo cáo; thứ tự kiểm tra
- Chữ nhỏ: Chờ thêm thì có thêm báo cáo nhưng người đi xa hơn; xuất phát sớm thì có thể bay tới chỗ sai. Thứ tự kiểm tra là bài độ trễ nhỏ
  nhất có trọng số, NP-khó ngay cả khi người đứng yên. Hiện có một chính sách tham lam kiểm theo điểm giảm dần.
- Tổng kết: Đường bay xác minh khép lại thời gian từ cất cánh tới khi xác nhận người.

## Phần 4. Kịch bản (2 slide)

Bản đồ và mạng thiết bị là đầu vào cố định của bài, chuẩn bị trước pha 0; ở đây không có thuật toán.

### 20. Bản đồ rừng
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

### 21. Mạng thiết bị trên bản đồ
<img src="figures/sl-crop-n5-spaced.png" width="260">

- Hình: `sl-crop-n5-spaced.png` (hàng dưới của `n5-place-levels.png`). Chú thích có mũi tên: "ordinary device" → chấm xám; "strong device
  (LoRa, larger battery)" → thoi cam; "cell" → viền lục giác. Nhãn dưới hai ô: "816 per km²", "200 per km²".
- Nội dung chính:
  - Node rải ngẫu nhiên, giãn cách gần đều
  - Khoảng 5 % node mạnh có LoRa
- Chữ nhỏ: Thiết bị rải ngẫu nhiên, mỗi thiết bị giữ một khoảng cách tối thiểu với thiết bị khác để mesh không có khe. Có hai lớp thiết bị:
  thiết bị thường, và khoảng 5 % thiết bị mạnh có pin lớn, MCU mạnh hơn và radio LoRa. Mặt đất chia lưới cell lục giác chung cho cả mạng;
  bán kính cell chọn theo chất lượng kênh và mật độ, 105 m ở 816 node/km², 200 m ở 200 node/km². Các slide thuật toán sau đều vẽ trên Kẻ Gỗ
  200 node/km².
- Tổng kết: Bản đồ, mạng thiết bị và lưới cell là điểm xuất phát của pha 0.

## Phần 5. Pha 0, layer 1: tổ chức mạng (23 slide)

### 22. Tổng quan layer 1
<img src="figures/sl-l1-overview.png" width="300">

- Hình: `sl-l1-overview.png`.
- Nội dung chính:
  - Thuật toán 1: dựng cấu trúc cell, chạy trên mọi node
  - Thuật toán 2: chia cụm và chọn CH, phân tán giữa các cell
  - Hướng tập trung tại BS: chia cụm theo trục
- Chữ nhỏ: Hai thuật toán chạy nối tiếp ngay sau khi rải mạng. Thuật toán 1 chạy trên mọi node, tin chỉ đi trong cell và sang cell kề.
  Thuật toán 2 chạy qua CL của mỗi cell, tin đi qua cặp CGW, không gom dữ liệu về BS. Song song có một hướng tập trung: BS chia cụm theo trục
  giữa của vùng có mạng, kèm một đường bay ước lượng.
- Tổng kết: Layer 1 cho ra cell, CL, cặp CGW, cụm và CH.

### 23. Dựng cell: cell từ toạ độ
<img src="figures/cb-s1-cell-kego200.png" width="200">

- Hình: `cb-s1-cell-kego200.png`. Chú thích có mũi tên: "one cell" → một mảng màu; "device, coloured by the cell it computed" → một chấm.
- Nội dung chính:
  - Mọi node dùng chung một lưới lục giác
  - Node tự tính cell của mình, không cần tin
- Chữ nhỏ: Lưới cell có cùng gốc và bán kính cho cả mạng, nạp sẵn vào mọi thiết bị. Mỗi node đổi toạ độ của mình sang chỉ số cell lục giác;
  hai node cùng cell tính ra cùng một chỉ số nên tự nhận ra nhau ở bước sau.
- Tổng kết: Cell có sẵn trước khi node nào phát tin.

### 24. Dựng cell: beacon và bản tin hàng xóm
<img src="figures/cb-s2-links-kego200.png" width="200">

- Hình: `cb-s2-links-kego200.png`. Chú thích có mũi tên: "usable link inside a cell" → nét xám; "usable link to a neighbour cell" → nét cam;
  "strong device" → tam giác.
- Nội dung chính:
  - Mỗi node phát 8 beacon, rồi hai lần bản tin hàng xóm
  - Liên kết dùng được khi hai đầu nghe nhau đủ
- Chữ nhỏ: Bản tin hàng xóm liệt kê các node cùng cell và tối đa 2 node nghe rõ nhất ở mỗi cell kề, kèm số beacon đã nghe được. Liên kết dùng
  được khi mỗi đầu nghe đầu kia ít nhất 2 trong 8 beacon. Chất lượng liên kết trộn số lần nghe với xác suất nhận mà mô hình kênh dự đoán cho
  độ dài đó; ETX bằng nghịch đảo chất lượng.
- Tổng kết: Mỗi node biết liên kết của mình, có ETX ước lượng.

### 25. Dựng cell: quảng bá trạng thái liên kết
<img src="figures/cb-s3-flood-kego200.png" width="180">

- Hình: `cb-s3-flood-kego200.png`. Chú thích có mũi tên: "origin" → node vòng đen; "rebroadcasts" → chấm xanh; "listens only" → chấm trắng;
  "first time heard" → nét xanh.
- Nội dung chính:
  - Mỗi node quảng bá trạng thái liên kết trong cell
  - Chỉ phát lại khi còn láng giềng chưa được phủ
- Chữ nhỏ: Trạng thái liên kết gồm năng lực, các liên kết dùng được trong cell và liên kết tốt nhất sang mỗi cell kề. Node nhận bản tin lần đầu
  thì phát lại nếu còn láng giềng cùng cell chưa nằm trong vùng phủ của người gửi; sau đó tối đa ba vòng vá cho bản tin còn thiếu.
- Tổng kết: Mọi node trong cell có cùng một bản đồ liên kết của cell.

### 26. Dựng cell: bầu CL
<img src="figures/cb-s4-cl-kego200.png" width="180">

- Hình: `cb-s4-cl-kego200.png`. Chú thích có mũi tên: "darker = lower mean ETX" → chấm xanh đậm; "eligible (near the middle)" → vòng xanh dương;
  "strong device" → tam giác; "CL" → sao lớn.
- Nội dung chính:
  - Mỗi node tự tính, không cần bầu chọn qua tin
  - CL là node năng lực cao nhất trong nhóm gần giữa
- Chữ nhỏ: Từ bản đồ liên kết chung, mỗi node tính đường ít ETX nhất giữa mọi cặp node trong cell và ETX trung bình từ mỗi node tới các node
  khác. Nhóm gần giữa gồm node thường có ETX trung bình không quá 1,1 lần mức nhỏ nhất và node mạnh không quá 1,3 lần. CL là node năng lực
  cao nhất trong nhóm, nên node mạnh thường gánh vai CL, vai tốn năng lượng nhất trong cell. Mọi node tính ra cùng một CL.
- Tổng kết: CL nằm gần giữa cell và ưu tiên node mạnh.

### 27. Dựng cell: cặp CGW
<img src="figures/cb-s5-cgw-kego200.png" width="200">

- Hình: `cb-s5-cgw-kego200.png`. Chú thích có mũi tên: "usable links to a neighbour cell" → nét cam; "chosen CGW pair" → nét đen đậm nối hai ô
  vuông.
- Nội dung chính:
  - Mỗi cặp cell kề có một cặp CGW
  - Hai cell tự tính ra cùng một cặp
- Chữ nhỏ: Với mỗi cell kề, cặp CGW là liên kết dùng được tốt nhất giữa hai cell, xét lần lượt chất lượng, độ dài, tổng năng lực, id. Hai cell
  dùng cùng quy tắc trên cùng dữ liệu nên tính ra cùng một cặp mà không cần thương lượng.
- Tổng kết: Cặp CGW nối các cell thành một đồ thị, dùng cho mọi bước sau.

### 28. Dựng cell: bảng định tuyến
<img src="figures/cb-s6-routes-kego200.png" width="180">

- Hình: `cb-s6-routes-kego200.png`. Chú thích có mũi tên: "next hop towards CL" → nét đen; "CL" → sao; "next hop towards a CGW" → nét đứt xanh;
  "CGW" → ô vuông đen.
- Nội dung chính:
  - Mỗi node ghi chặng kế tới CL và tới từng CGW
  - Mỗi cell ghi sẵn node sẽ làm CH nếu được chọn
- Chữ nhỏ: Bảng định tuyến lấy từ đường ít ETX nhất đã tính ở bước bầu CL. Node sẽ làm CH nếu cell được chọn làm tâm cụm là CL khi CL là node mạnh,
  không thì node mạnh gần giữa nhất trong cell.
- Tổng kết: Xong thuật toán 1, mỗi cell có CL, cặp CGW và đường đi bên trong.

### 29. Chọn CH phân tán: vùng thô và seed
<img src="figures/ch-s2-seeds-kego200.png" width="200">

- Hình: `ch-s2-seeds-kego200.png` (có thể đặt `ch-s1-zones-kego200.png` thu nhỏ bên cạnh). Chú thích có mũi tên: "coarse region" → một mảng màu;
  "candidate cell (has a strong device)" → chấm xám; "seed" → chấm đen; "lake" → ô xanh.
- Nội dung chính:
  - Mỗi cell tự biết vùng thô của mình
  - Mỗi vùng bầu một seed gần tâm vùng
- Chữ nhỏ: Muốn định trước số cụm thì phải đếm cell của cả miền, tức là gom dữ liệu về một chỗ. Thay vào đó, mỗi cell tự biết vùng của mình
  trên một lưới lục giác thô, mỗi vùng cỡ một cụm đích (khoảng 20 cell). Trong mỗi vùng, các cell có node mạnh loang ứng viên gần tâm vùng
  nhất; ứng viên càng xa tâm càng bắt đầu loang trễ, nên ứng viên tốt thường tới trước. Ứng viên thắng làm seed; vùng bị hồ cắt thành mảnh thì
  mỗi mảnh có ứng viên được một seed.
- Tổng kết: Seed sinh ra cục bộ, không cell nào cần biết cả miền.

### 30. Chọn CH phân tán: sóng lan
<img src="figures/ch-s3-wave-kego200.png" width="200">

- Hình: `ch-s3-wave-kego200.png`. Chú thích có mũi tên: "one cluster" → một vùng màu; "seed" → chấm đen.
- Nội dung chính:
  - Sóng lan từ mọi seed qua cặp CGW
  - Cell theo lời mời tới trước
- Chữ nhỏ: Mọi seed cùng phát lời mời. Mỗi cell nhận lời mời đến trước, ghi seed đó làm cụm của mình và mời tiếp các cell kề. Mỗi cell gửi
  mục của mình ngược cây về seed, nên seed giữ đồ thị cụm mình; seed báo kích thước cụm cho seed của các cụm kề.
- Tổng kết: Sau sóng lan, mỗi cell thuộc một cụm liền.

### 31. Chọn CH phân tán: giải tán cụm nhỏ
<img src="figures/ch-s4-small-kego200.png" width="200">

- Hình: `ch-s4-small-kego200.png`. Chú thích có mũi tên: "seed of a dissolved cluster" → dấu nhân đỏ; "cell reassigned" → ô gạch đỏ.
- Nội dung chính:
  - Cụm nhỏ hơn nửa cỡ đích thì giải tán
  - Cell của nó về cụm kề gần nhất
- Chữ nhỏ: Vùng sát biên miền hay sát hồ chỉ có vài cell nên sinh cụm nhỏ. Cụm nhỏ hơn nửa cỡ đích, có cụm kề và nhỏ nhất trong các cụm nhỏ
  nó kề thì giải tán; seed giao từng cell cho cụm kề gần nhất. Lặp tới khi không còn cụm nào giải tán được.
- Tổng kết: Các cụm vụn ở biên miền và ven hồ được gộp vào cụm kề.

### 32. Chọn CH phân tán: cân bằng
<img src="figures/ch-s5-balance-kego200.png" width="200">

- Hình: `ch-s5-balance-kego200.png`. Chú thích có mũi tên: "cell moved to a smaller neighbour cluster" → ô gạch đỏ.
- Nội dung chính:
  - Cụm lớn chuyển cell biên cho cụm kề nhỏ hơn
  - Lặp tới khi không cụm nào đề nghị được
- Chữ nhỏ: Cụm X có cụm kề Y nhỏ hơn từ 2 cell trở lên thì đề nghị Y nhận tối đa nửa phần chênh lệch, chỉ chuyển cell biên không làm X đứt.
  Cụm đang đề nghị thì từ chối mọi đề nghị, cụm khác nhận đề nghị của cụm lớn nhất. Mỗi lượt chuyển được nhiều cell nên số vòng ít.
- Tổng kết: Cỡ các cụm gần bằng nhau.

### 33. Chọn CH phân tán: cell tâm
<img src="figures/ch-s6-centre-kego200.png" width="200">

- Hình: `ch-s6-centre-kego200.png`. Chú thích có mũi tên: "centre cell" → sao trắng; "seed" → chấm đen; "seed moves to centre" → mũi tên xanh.
- Nội dung chính:
  - Seed tìm cell ứng viên ở giữa cụm
  - Vai CH dời tới đó
- Chữ nhỏ: Seed giữ đồ thị cụm mình nên tự tính được, trong các cell có node mạnh, cell có tổng số chặng tới mọi cell của cụm nhỏ nhất. Cell đó
  là cell tâm; seed chỉ là chỗ bắt đầu sóng lan nên thường không nằm giữa cụm sau khi cân bằng.
- Tổng kết: Cell tâm nằm giữa cụm theo số chặng.

### 34. Chọn CH phân tán: CH
<img src="figures/ch-s7-ch-kego200.png" width="200">

- Hình: `ch-s7-ch-kego200.png`. Chú thích có mũi tên: "CH is also the CL of the centre cell" → sao đen; "CH is another strong device" → sao
  trắng; "CL of that cell" → chấm xám kèm.
- Nội dung chính:
  - CH là node mạnh có LoRa của cell tâm
  - CL của cell tâm vẫn giữ vai CL
- Chữ nhỏ: Node làm CH là node đã ghi sẵn ở bước cuối của thuật toán 1: CL nếu CL là node mạnh, không thì node mạnh gần giữa nhất. Phần lớn
  cụm có CH trùng CL; ở cụm còn lại CH là một node mạnh khác trong cùng cell tâm.
- Tổng kết: Mỗi cụm liền, cỡ gần đều, có một CH có LoRa ở giữa.

### 35. Chia cụm theo trục: ý tưởng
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

### 36. Chia cụm theo trục: ứng viên CH và đồ thị LoRa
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

### 37. Chia cụm theo trục: vùng trống và độ sâu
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

### 38. Chia cụm theo trục: trục giữa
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

### 39. Chia cụm theo trục: thân chính, nhánh và làn
<img src="figures/sl-crop-axis-s4-trunk.png" width="200">

- Hình: `sl-crop-axis-s4-trunk.png` (ô trái của `axis-s4-trunk-kego200.png`). Chú thích có mũi tên: "trunk" → nét đen đậm; "tour start" → chấm xanh lá; "far end" →
  chấm đỏ; "branch" → nét xanh dương; "extra lane" → nét cam; "BS" → ô vuông đen.
- Nội dung chính:
  - Thân chính: đường dài nhất trên trục, tìm bằng quét xa nhất hai lần
  - Vùng quá rộng thì thêm làn
- Chữ nhỏ: Từ cell trục gần BS nhất tìm đầu mút A xa nhất, rồi từ A tìm đầu mút B xa nhất, khoảng cách đo dọc trục. Đường A–B là thân chính;
  có nhiều đường thì chọn đường qua nhiều cell sâu hơn; đầu gần BS là đầu bắt đầu tour. Phần trục còn lại là nhánh treo vào thân. Cell nào cách
  mọi phần trục quá khoảng lệch ngang tối đa thì quét xa nhất hai lần trong vùng đó để thêm một làn, rồi nối làn vào trục.
- Tổng kết: Thân chính bắt đầu ở đầu gần BS và chạy suốt vùng có mạng.

### 40. Chia cụm theo trục: tour ước lượng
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

### 41. Chia cụm theo trục: chiếu cell lên tour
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

### 42. Chia cụm theo trục: cắt tour bằng quy hoạch động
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

### 43. Chia cụm theo trục: sửa liền và cân lại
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

### 44. Chia cụm theo trục: chốt CH và chuỗi LoRa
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

## Phần 6. Pha 0, layer 2: AI node (19 slide)

### 45. Tổng quan layer 2
<img src="figures/sl-l2-overview.png" width="300">

- Hình: `sl-l2-overview.png`.
- Nội dung chính:
  - Thuật toán 1: chọn AI cell
  - Thuật toán 2: gán mỗi cell cho một AI cell
  - Thuật toán 3: ước lượng năng lượng, làm hàm chấm cho 1 và 2
- Chữ nhỏ: Cả ba chạy ở BS sau khi lưới cell và cụm đã dựng và mạng đã chạy một thời gian, trên dữ liệu đo được (cặp CGW, ETX). Cho một tập AI
  cell và một cách gán, thuật toán 3 tính năng lượng một năm của từng node cho luồng bản ghi camera. Thuật toán 1 và 2 gọi thuật toán 3 để so
  các phương án.
- Tổng kết: Thuật toán 3 là thước đo chung của thuật toán 1 và 2.

### 46. Luồng bản ghi và điểm nóng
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

### 47. Thuật toán 1: các bước
<img src="figures/sl-alg1-flow.png" width="300">

- Hình: `sl-alg1-flow.png`.
- Nội dung chính:
  - Bắt đầu từ số AI cell ít nhất phủ được mọi cell
  - Chọn bộ theo năng lượng thật, đổi chỗ AI cell nóng
  - Thêm AI cell vào nhánh nóng tới khi đạt ngân sách
- Chữ nhỏ: Thuật toán có hai phiên bản, chỉ khác ở bước 2: bản heuristic không gọi bộ giải nào, bản bộ giải dùng MILP với heuristic làm lời
  giải đầu và phương án dự phòng. Các bước còn lại dùng chung. Chấm thật một bộ AI cell là chạy thuật toán 2 rồi thuật toán 3 và lấy năng lượng
  một năm của node tốn nhất.
- Tổng kết: Số AI cell bắt đầu từ mức tối thiểu và chỉ tăng khi năng lượng đòi hỏi.

### 48. Thuật toán 1: tầm 5 chặng
<img src="figures/ai1-s1-ranges-kego200.png" width="200">

- Hình: `ai1-s1-ranges-kego200.png`. Chú thích có mũi tên: "range of the cell reaching the fewest cells" → viền xanh dương; "range of the cell
  reaching the most" → viền đen; "missing CGW pair" → nét cam; "darker = more cells within 5 hops" đặt ở góc.
- Nội dung chính:
  - Tầm của một cell: các cell trong 5 chặng CGW
  - Tách đồ thị thành các mảnh liền
- Chữ nhỏ: Duyệt theo chiều rộng từ mỗi cell trên đồ thị cặp CGW, dừng ở 5 chặng, được tầm của cell đó. Một AI cell phục vụ được mọi cell có nó
  trong tầm. Đồ thị bị hồ hay cặp thiếu CGW cắt thành nhiều mảnh thì bước 2 làm riêng từng mảnh.
- Tổng kết: Tầm của các cell là đầu vào của bài phủ.

### 49. Thuật toán 1: bộ phủ, bản heuristic
<img src="figures/sl-crop-ai1-s2-heuristic.png" width="200">

- Hình: `sl-crop-ai1-s2-heuristic.png` (ô trái của `ai1-s2-covers-kego200.png`). Chú thích có mũi tên: "darker = AI cell in more of the 8 covers" → ô tím đậm;
  "disjoint cells for the lower bound" → chấm đen.
- Nội dung chính:
  - Tham lam, bỏ thừa, gộp hai thành một
  - Lặp ngẫu nhiên, giữ 8 bộ khác nhau
- Chữ nhỏ: Tham lam chọn lần lượt cell phủ thêm nhiều cell chưa phủ nhất. Bỏ thừa duyệt ngược, bỏ AI cell mà mọi cell nó phủ đã có AI cell khác
  phủ. Gộp hai thành một thay hai AI cell bằng một cell phủ được mọi cell chỉ hai AI cell đó phủ. Lặp lại 200 lần với lựa chọn ngẫu nhiên, giữ
  8 bộ ít AI cell nhất, từng đôi khác nhau ít nhất 2 AI cell. Cận dưới lấy từ tập cell rời: các cell từng đôi cách nhau hơn 10 chặng, mỗi cell
  cần một AI cell riêng.
- Tổng kết: Bản heuristic cho 8 bộ phủ và một cận dưới, không cần bộ giải.

### 50. Thuật toán 1: bộ phủ, bản bộ giải
<img src="figures/sl-crop-ai1-s2-solver.png" width="200">

- Hình: `sl-crop-ai1-s2-solver.png` (ô phải của `ai1-s2-covers-kego200.png`), cùng chú thích như slide trước.
- Nội dung chính:
  - Heuristic làm lời giải đầu cho MILP
  - Ràng buộc cấm lặp sinh các bộ khác nhau
- Chữ nhỏ: Bài LP nới làm tròn lên cho cận dưới; bằng số AI cell của heuristic thì dùng luôn bộ heuristic. Không bằng thì giải MILP phủ tập, nạp
  bộ heuristic làm lời giải đầu. MILP tối ưu thì dùng lời giải đó; chạm trần thời gian thì lấy bộ tốt hơn giữa MILP và heuristic; lỗi thì dùng
  heuristic. Bộ tiếp theo có thêm ràng buộc cấm chọn lại quá số AI cell trừ 2 trong bộ vừa có, giữ đúng số AI cell, giải lại tới khi đủ 8 bộ.
- Tổng kết: Bản bộ giải cho số AI cell tối thiểu, heuristic làm phương án dự phòng.

### 51. Thuật toán 1: chấm thật và đổi chỗ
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

### 52. Thuật toán 1: thêm AI cell vào nhánh nóng
<img src="figures/ai1-s6-add-kego200.png" width="300">

- Hình: `ai1-s6-add-kego200.png`, hai ô. Nhãn dưới hai ô: "hot branch", "after adding one AI cell". Chú thích có mũi tên: "redder = more flow
  through the most loaded device" → ô đỏ đậm; "8 candidates" → viền xanh; "most loaded device" → vòng đen.
- Nội dung chính:
  - Chưa đạt ngân sách thì thêm một AI cell
  - Ứng viên lấy trên nhánh nóng
- Chữ nhỏ: Bước 5 kiểm ngân sách: node tốn nhất không quá ngân sách thì dừng. Chưa đạt thì bước 6 lấy 8 cell của nhánh nóng có nhiều luồng đi qua
  node tốn nhất nhất, thêm thử từng cell làm AI cell mới và chấm thật, giữ cell làm node tốn nhất thấp nhất. Sau đó quay lại bước 4 với bộ mới.
- Tổng kết: AI cell mới cắt bớt luồng đang dồn vào node tốn nhất.

### 53. Thuật toán 1: vòng lặp tới ngân sách
<img src="figures/ai1-s5-budget-kego200-labelled.png" width="240">

- Hình: `ai1-s5-budget-kego200-labelled.png`. Chú thích có mũi tên: "budget" → nét đứt đỏ; "solver version" → đường đen; "heuristic version" →
  đường xanh.
- Nội dung chính:
  - Mỗi vòng thêm một AI cell rồi đổi chỗ lại
  - Dừng khi đạt ngân sách hay hết số AI cell được thêm
- Chữ nhỏ: Hình theo dõi năng lượng một năm của node tốn nhất qua từng vòng ở Kẻ Gỗ 200 node/km². Ngân sách tạm đặt 10 kJ một năm, thêm tối đa 4
  AI cell. Bản bộ giải bắt đầu từ 6 AI cell và đạt ngân sách ở 9; bản heuristic bắt đầu từ 7 và đạt ở 10.
- Tổng kết: Vòng lặp tăng dần số AI cell cho tới khi năng lượng nằm trong ngân sách.

### 54. Thuật toán 1: bộ AI cell trả về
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

### 55. Thuật toán 2: ràng buộc liền vùng
<img src="figures/sl-contiguity.png" width="300">

- Hình: `sl-contiguity.png`.
- Nội dung chính:
  - Mỗi cell gửi bản ghi về một AI cell trong 5 chặng
  - Vùng của mỗi AI cell liền một mảnh
- Chữ nhỏ: Cell chỉ được gán cho một AI cell khi ít nhất một cell kề gần AI cell đó hơn một chặng cũng gán cho nó. Nhờ vậy mỗi vùng liền một
  mảnh, và từ mỗi cell có một đường ngắn nhất tới AI cell nằm trọn trong vùng, bản ghi không phải đi qua vùng khác.
- Tổng kết: Ràng buộc liền vùng giữ đường đi của bản ghi trong vùng của nó.

### 56. Thuật toán 2: lựa chọn của mỗi cell
<img src="figures/as-s1-options-kego200.png" width="200">

- Hình: `as-s1-options-kego200.png`. Chú thích có mũi tên: "only one AI cell within 5 hops" → ô đỏ nhạt; "two or more" → ô xanh lá đậm; "AI cell"
  → sao.
- Nội dung chính:
  - Lựa chọn của mỗi cell: các AI cell trong 5 chặng
  - AI cell luôn giữ chính nó
- Chữ nhỏ: Duyệt theo chiều rộng từ mỗi cell trên đồ thị cặp CGW cho các AI cell trong tầm. Cell chỉ có một lựa chọn thì gán luôn; cell có nhiều
  lựa chọn là chỗ hai bước sau được quyết định.
- Tổng kết: Phần quyết định của bài gán nằm ở vùng giáp ranh giữa các AI cell.

### 57. Thuật toán 2: cân tải
<img src="figures/as-s2-balance-kego200.png" width="200">

- Hình: `as-s2-balance-kego200.png`. Chú thích có mũi tên: "region of one AI cell" → một vùng màu; "larger star = more devices sent to it" → sao
  to.
- Nội dung chính:
  - MILP thứ nhất: AI cell nhận nhiều thiết bị nhất nhận ít nhất
  - Giữ ràng buộc liền vùng
- Chữ nhỏ: Mỗi cặp cell và AI cell lựa chọn có một biến 0 hay 1, thêm một biến là tải lớn nhất. Mỗi cell gán đúng một AI cell; tổng thiết bị gán
  cho mỗi AI cell không quá tải lớn nhất; ràng buộc liền vùng như slide trước. Mục tiêu là tải lớn nhất nhỏ nhất, sai số chấp nhận 1 %.
- Tổng kết: Vùng cân về số thiết bị.

### 58. Thuật toán 2: rút ngắn đường
<img src="figures/as-s3-shortest-kego200.png" width="200">

- Hình: `as-s3-shortest-kego200.png`. Chú thích có mũi tên: "cell changed region vs. the previous step" → ô gạch đỏ.
- Nội dung chính:
  - MILP thứ hai: giữ mức tải vừa tìm
  - Tổng số chặng nhân số thiết bị nhỏ nhất
- Chữ nhỏ: Cùng biến và ràng buộc, thêm điều kiện tải lớn nhất không vượt kết quả của MILP thứ nhất. Trong các cách gán cân như nhau, chọn cách có
  đường về AI cell ngắn nhất tính theo số thiết bị. Bộ giải không ra lời giải thì giữ lời giải của MILP thứ nhất.
- Tổng kết: Trong các cách gán cân như nhau, giữ cách có đường ngắn nhất.

### 59. Thuật toán 2: vòng theo năng lượng
<img src="figures/as-s4-rounds-kego200-labelled.png" width="300">

- Hình: `as-s4-rounds-kego200.png`, bản không chữ cho ô phải; ô trái (đường năng lượng qua các vòng) dùng bản có nhãn hoặc thêm nhãn trục bằng
  HTML. Chú thích có mũi tên: "round kept" → vòng xanh; "most loaded device" → vòng đen; "cell changed region" → ô gạch đỏ.
- Nội dung chính:
  - Thuật toán 3 tính node tốn nhất của mỗi vùng
  - Vùng tốn nhiều thì nhận bớt cell ở vòng sau
- Chữ nhỏ: Mỗi vòng, thuật toán 3 tính năng lượng một năm của mọi node, mỗi vùng lấy node tốn nhất. Trọng số của mỗi AI cell bằng năng lượng đó
  chia số thiết bị của vùng, lấy trung bình nhân với trọng số vòng trước để đỡ dao động. Chạy lại hai MILP với số thiết bị nhân trọng số. Sau 4
  vòng giữ cách gán có node tốn nhất thấp nhất trong 5 cách, gồm cách ban đầu.
- Tổng kết: Cách gán chuyển dần từ cân thiết bị sang cân năng lượng.

### 60. Thuật toán 3: tốc độ sinh bản ghi
<img src="figures/co-s1-rates-kego200.png" width="200">

- Hình: `co-s1-rates-kego200.png`. Chú thích: "darker orange = more frames per second"; mũi tên "AI cell" → sao.
- Nội dung chính:
  - Mỗi camera sinh bản ghi theo số người đi qua
  - Mỗi bản ghi 528 B, chia thành nhiều khung
- Chữ nhỏ: Mỗi thiết bị có camera sinh bản ghi theo tốc độ người đi qua trước nó; một phần thiết bị có camera. Bản ghi 528 B được chia thành các
  khung 99 B của 802.15.4. Cộng theo thiết bị ra số khung mỗi giây của từng cell.
- Tổng kết: Cell càng nhiều thiết bị thì sinh càng nhiều khung.

### 61. Thuật toán 3: đường đi cấp cell
<img src="figures/co-s2-cell-paths-kego200.png" width="200">

- Hình: `co-s2-cell-paths-kego200.png`. Chú thích có mũi tên: "next cell towards the AI cell, width = flow carried" → nét đen dày; "AI cell" → sao.
- Nội dung chính:
  - Luồng của mỗi vùng thành một cây về AI cell
  - Mỗi cell chọn cell kế tiếp đang mang ít luồng nhất
- Chữ nhỏ: Bản ghi của một cell đi theo đường cell ngắn nhất tới AI cell, qua các cell cùng vùng. Cây luồng dựng từ vòng xa nhất vào; trong mỗi
  vòng, cell mang nhiều luồng chọn trước, và chọn cell kế tiếp đang mang ít luồng nhất, nên luồng vào AI cell chia đều trên các cặp CGW của nó.
- Tổng kết: Luồng vào AI cell được chia qua nhiều cửa.

### 62. Thuật toán 3: đường đi cấp node
<img src="figures/co-s3-node-paths-kego200.png" width="180">

- Hình: `co-s3-node-paths-kego200.png`. Chú thích có mũi tên: "hop used, width = transmissions" → nét đen dày; "CGW" → ô vuông đen; "AI node" →
  sao.
- Nội dung chính:
  - Trong cell, bản ghi theo bảng định tuyến của layer 1
  - Giữa hai cell, bản ghi qua cặp CGW
- Chữ nhỏ: Trong một cell, luồng đi từ mỗi node tới CGW hướng về cell kế tiếp, từ CGW vào tới CGW ra; trong AI cell, luồng tới CL, tức AI node.
  Liên kết có ETX e tốn e lần truyền mỗi khung, nên đường đi tính cả phát lại.
- Tổng kết: Mỗi node biết mình phát và nhận bao nhiêu khung.

### 63. Thuật toán 3: năng lượng và thời gian bận
<img src="figures/co-s4-energy-kego200.png" width="300">

- Hình: `co-s4-energy-kego200.png`, hai ô. Chú thích ô trái: "redder and larger = more energy" → chấm đỏ to; "most loaded device" → vòng đen. Ô
  phải: "busy share of a cell" → ô tím; "busy share of a CGW pair" → nét cam.
- Nội dung chính:
  - Cộng số lần phát, nhận, nghe hỏng của từng node
  - Đổi ra jun một năm và phần thời gian kênh bận
- Chữ nhỏ: Mỗi node cộng số lần truyền, số khung nhận và số lần nghe hỏng, đổi ra năng lượng một năm theo năng lượng mỗi khe TSCH của radio
  CC2652P. Mỗi môi trường, tức một cell hay một cặp CGW, bận một khoảng cố định cho mỗi lần truyền; cộng lại ra phần thời gian kênh bận.
- Tổng kết: Thuật toán 3 trả năng lượng từng node và độ bận từng môi trường.

### 64. Luồng các thuật toán pha 0
<img src="figures/sl-p0-pipeline.png" width="320">

- Hình: `sl-p0-pipeline.png`.
- Nội dung chính:
  - Layer 1: cell, CL, cặp CGW, cụm, CH
  - Layer 2: AI cell, vùng của mỗi AI cell, năng lượng từng node
- Chữ nhỏ: Layer 1 chạy trên mạng ngay sau khi rải; layer 2 chạy ở BS sau khi mạng đã chạy một thời gian và có dữ liệu đo. Tất cả chạy một lần,
  một chiều, trước mọi sự cố. Pha 0 giao cho pha 1 các AI cell, CL, CH, cặp CGW và phần vùng của mỗi AI cell; pha 2 dùng phần vùng làm trọng
  số khi suy vị trí người.
- Tổng kết: Pha 0 đi từ bản đồ và mạng thiết bị tới AI node sẵn sàng cho nhiệm vụ.

## Hình

Mọi sơ đồ `sl-*` đã vẽ, sinh bằng `python3 paper/j1/analysis/fig_slides_1208.py`; mô tả từng hình ở [figures/INDEX.md](figures/INDEX.md).
Hình cắt `sl-crop-*` cũng do script này sinh từ hình gốc. Chú thích tiếng Anh và mũi tên trên hình kết quả sẽ dựng bằng HTML khi làm slide.
