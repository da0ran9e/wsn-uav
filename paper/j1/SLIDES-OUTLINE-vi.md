---
status: current
updated: 2026-12-08
---
# Bản nội dung từng slide, J1 (mục 491–499)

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
Ngay sau mỗi slide layer là các slide bài con của layer đó (mục 498). Mỗi slide bài con đi như một lượt related works (mục 499): câu hỏi
nghiên cứu viết ở mức chung; bài toán cổ điển kèm độ khó; các hướng đã có, mỗi hướng một cụm kèm nguồn; chữ nhỏ là phát biểu bài toán của
J1 (cho gì, tìm gì, sao cho) và chỗ khác các hướng trên; câu tổng kết. Hình vẽ ý tưởng của bài cổ điển trên một ruộng node hay sơ đồ chung
(LEACH, lưới ảo, đặt trạm, bài vận tải...), không dùng lưới cell lục giác, để người chưa biết bài vẫn hiểu.

Hình và chú thích:

- Mỗi slide một hình chính. Hình nhiều ô thì cắt thành từng ô hoặc dùng hình từng bước.
- Chú thích trên hình viết bằng tiếng Anh, kèm mũi tên chỉ vào chỗ cần nhìn. Với hình kết quả, chú thích và mũi tên dựng bằng HTML đè lên
  hình, ảnh gốc vẫn không chữ.
- Sơ đồ mới (tiền tố `sl-`) có chữ tiếng Anh cỡ lớn, sinh bằng [`analysis/fig_slides_1208.py`](analysis/fig_slides_1208.py) (quy tắc
  mục 470); sửa chữ hay màu trong hàm `fig_<tên>()` rồi chạy lại. Hình cắt cũng do script này sinh.
- Hình từng bước của dựng cell, chọn CH phân tán, gán cell và chi phí lấy từ báo cáo của phiên cài đặt ([P0-DEV](P0-DEV-vi.md) mục 10).

Tổng 86 slide, bảy phần. Mỗi slide ít chữ, nói khoảng 50 giây, cả bộ khoảng 75 phút.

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
<img src="figures/draft2-density-gap-labelled.png" width="260"> <img src="figures/sl-spacing.png" width="260">

- Hình: `draft2-density-gap-labelled.png` bên trái; `sl-spacing.png` bên phải (vẽ mới): một cell có node giãn cách gần bằng tầm radio, mọi
  node nối được với nhau; cell thưa hơn vỡ thành hai mảnh và một node lẻ.
- Nội dung chính:
  - Triển khai thật thưa hơn ngưỡng lưới liền nhiều bậc
  - Bài thử bốn mức: 816, 400, 200, 100 node/km²
- Chữ nhỏ: Sáu triển khai thật (bẫy ảnh, camera cháy rừng, cảm biến Dryad) có mật độ từ khoảng 0,003 tới khoảng 120 thiết bị/km². Mesh
  802.15.4 cần khoảng 300 thiết bị/km² mới liền, còn mô hình gốc dùng 816. Khoảng cách giữa hai node gần nhau phải gần bằng tầm radio; thưa
  hơn thì trong một cell không còn đường nối mọi node, cấu trúc trong cell vỡ và CL không tới được một phần cell. Bài coi mật độ cao là giả
  định cho tương lai.
- Tổng kết: Mạng dày là giả định, nên bài xét nhiều mức mật độ.

### 5. Liên kết từ UAV xuống qua tán lá
<img src="figures/draft2-canopy-loss-labelled.png" width="240"> <img src="figures/sl-canopy.png" width="260">

- Hình: `draft2-canopy-loss-labelled.png` bên trái; `sl-canopy.png` bên phải (vẽ mới): mặt cắt rừng, UAV ở trên, thiết bị dưới tán, ba
  đường liên lạc, đoạn đi trong tán tô đỏ ngắn với thiết bị gần và dài với thiết bị xa.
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

## Phần 3. Phân tích từng pha, layer và bài con (33 slide)

Mỗi pha một slide tổng quan (câu hỏi của pha, phát biểu bài toán, cây layer), rồi mỗi layer một slide (câu hỏi nghiên cứu, bài con, bài
toán tổng quát, hình minh hoạ), tiếp theo là một slide cho mỗi bài con của layer. Miền nhiệm vụ và rải node là kịch bản (phần 4), không
tính là bài con. Nguồn có ghi chú trong repo thì gắn link tới ghi chú và chữ "repo"; các nguồn còn lại (LEACH, HEED, GAF, Orchestra, CTP,
Toregas, Hakimi, Hess, Ross và Soland, Ni, Bor, Scheirer, Stone, Brown, Sitters, Blum...) lấy từ kiến thức chung, chưa có ghi chú, cần kiểm
lại trước khi đưa vào bài báo. Bài toán cổ điển của các bài con pha 0 layer 2 và pha 1 khớp bảng lý thuyết của
[PROBLEM-TREE](PROBLEM-TREE-vi.md) mục 6.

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

### 11. Bài con: dựng cấu trúc cell
<img src="figures/sl-rw-gaf-grid.png" width="300">

- Hình: `sl-rw-gaf-grid.png`, ý tưởng lưới ảo của GAF: ruộng node ngẫu nhiên, lưới ô vuông nét đứt, mỗi ô một node đại diện (cam), các node
  đại diện nối thành xương sống định tuyến.
- Câu hỏi nghiên cứu: mạng vừa rải tự chia vùng và chọn node đại diện cho từng vùng thế nào, chỉ bằng tin trao đổi cục bộ?
- Bài toán cổ điển: phân vùng địa lý kèm bầu node đại diện, rồi định tuyến trạng thái liên kết theo đường ngắn nhất.
- Các hướng đã có: GAF (Xu, Heidemann và Estrin 2001) chia ruộng thành lưới ảo, trong mỗi ô chỉ một node thức; định tuyến trạng thái liên kết
  kiểu OSPF, mọi node giữ cùng bản đồ rồi tự tính đường; ước lượng chất lượng liên kết từ số gói nghe được ([dargie2021-lqe](../../research_notes/literature/papers/dargie2021-lqe.md), repo).
- Chữ nhỏ: J1 dùng cùng ý tưởng, ô là lục giác và gọi là cell. Cho node đã rải, mỗi node biết toạ độ và năng lực; tìm CL của mỗi cell, bảng
  định tuyến trong cell và một cặp CGW với mỗi cell kề; sao cho mọi node trong cell tính ra cùng một kết quả và vẫn đúng khi một phần khung
  bị mất. Khác GAF, đại diện (CL) chọn theo ETX trung bình và năng lực, không luân phiên.
- Tổng kết: Dựng cell là phân vùng theo lưới ảo kèm định tuyến trạng thái liên kết.

### 12. Bài con: chia cụm và chọn CH
<img src="figures/sl-rw-leach.png" width="320">

- Hình: `sl-rw-leach.png`, ý tưởng của LEACH qua hai vòng: CH (cam) chọn ngẫu nhiên, node thường nối CH gần nhất, CH gửi về BS; sang vòng
  sau CH đổi.
- Câu hỏi nghiên cứu: gom node thành cụm và chọn CH thế nào để tải chia đều và mạng sống lâu?
- Bài toán cổ điển: phân cụm mạng cảm biến; về lý thuyết là chia đồ thị thành các phần liền và cân bằng, NP-khó (Dyer và Frieze 1985).
- Các hướng đã có: LEACH (Heinzelman, Chandrakasan và Balakrishnan 2000) cho node tự làm CH theo xác suất và luân phiên mỗi vòng; HEED (Younis
  và Fahmy 2004) chọn CH theo năng lượng còn lại và chi phí trong cụm; PEGASIS và PEDAP gom dữ liệu theo chuỗi hay cây khung nhỏ nhất thay
  cho cụm ([tan2003-pedap](../../research_notes/literature/papers/tan2003-pedap.md), repo).
- Chữ nhỏ: Bài của J1: cho đồ thị cell và tập cell có node mạnh; chia cell thành cụm liền, cỡ gần đều, mỗi cụm một CH là node có LoRa, chạy
  phân tán giữa các cell. Khác LEACH và HEED, CH chỉ chọn trong số node mạnh có LoRa nên không luân phiên, và cụm phải liền để đường bay pha 1
  đi qua từng cụm.
- Tổng kết: Chọn CH là phân cụm kiểu LEACH và HEED, thêm ràng buộc CH có LoRa và cụm liền.

### 13. Bài con: phân kênh radio
<img src="figures/sl-rw-channels.png" width="300">

- Hình: `sl-rw-channels.png`, các radio với vùng phủ tròn; hai vùng chồng nhau thì nối nét đứt; màu là kênh, hai radio nối nhau không cùng
  màu.
- Câu hỏi nghiên cứu: các nhóm radio gần nhau dùng kênh nào để không phát chồng lên nhau?
- Bài toán cổ điển: gán tần số, quy về tô màu đồ thị nhiễu (Hale 1980), NP-khó trên đồ thị bất kỳ.
- Các hướng đã có: chọn kênh cho điểm truy cập Wi-Fi (ba kênh không chồng 1, 6, 11 lặp theo vùng); nhảy kênh theo lịch của TSCH trong
  802.15.4.
- Chữ nhỏ: Bài của J1: cho lưới cell và các cặp CGW; gán kênh cho mỗi cell và mỗi cặp CGW sao cho cell kề và cặp CGW gần nhau dùng kênh khác
  nhau. Trên lưới lục giác đều, 7 kênh theo mẫu lặp là đủ cho cell; phần khó còn lại là cặp CGW vì chúng rải không đều trên biên cell.
- Tổng kết: Phân kênh là bài tô màu đồ thị nhiễu.

### 14. Pha 0, layer 2: bố trí nhận dạng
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

### 15. Bài con: chọn AI cell
<img src="figures/sl-rw-facility.png" width="300">

- Hình: `sl-rw-facility.png`, bài đặt trạm: khách hàng (chấm), trạm mở (sao), vòng tròn là bán kính phục vụ, chấm đỏ là khách chưa được phục vụ.
- Câu hỏi nghiên cứu: đặt ít nhất bao nhiêu điểm xử lý, ở đâu, để mọi camera có điểm xử lý trong tầm?
- Bài toán cổ điển: phủ tập (Karp 1972) dạng đặt trạm phủ (Toregas và cộng sự 1971, đặt trạm cứu hoả); dạng cực tiểu bán kính là p-center
  (Hakimi 1964). Cả hai NP-khó.
- Các hướng đã có: quy hoạch nguyên cho bài nhỏ, nới lỏng LP cho chặn dưới, tham lam theo số khách phủ thêm cho bài lớn; trong mạng cảm biến
  và tính toán biên, cùng khung này dùng để đặt nhiều sink hay máy chủ biên.
- Chữ nhỏ: Bài của J1: cho đồ thị cell và số chặng tối đa (mặc định 5); chọn tập AI cell sao cho mọi cell cách một AI cell không quá số chặng
  đó, số AI cell ít nhất, và năng lượng của node tốn nhất không vượt ngân sách. Ràng buộc năng lượng đưa bài ra ngoài phủ tập thuần, vì tải
  của một node phụ thuộc mọi luồng đi qua nó.
- Tổng kết: Chọn AI cell là bài đặt trạm phủ có thêm ràng buộc năng lượng.

### 16. Bài con: gán cell phụ thuộc
<img src="figures/sl-rw-gap.png" width="320">

- Hình: `sl-rw-gap.png`, bài gán: các việc có kích thước khác nhau xếp vào máy, vạch cam là sức chứa của mỗi máy.
- Câu hỏi nghiên cứu: một vùng nằm trong tầm của nhiều điểm xử lý thì giao cho điểm nào?
- Bài toán cổ điển: bài gán tổng quát (GAP), NP-khó (Ross và Soland 1975), có xấp xỉ qua LP (Shmoys và Tardos 1993); thêm ràng buộc mỗi
  vùng phục vụ phải liền thì gần bài phân khu (Hess và cộng sự 1965).
- Các hướng đã có: nhánh cận và nới lỏng Lagrange cho GAP; gán người dùng cho máy chủ biên có sức chứa trong tính toán biên; phân khu bằng
  quy hoạch nguyên có ràng buộc liền.
- Chữ nhỏ: Bài của J1: cho tập AI cell, số thiết bị mỗi cell và các AI cell trong tầm của từng cell; gán mỗi cell cho đúng một AI cell trong
  tầm sao cho vùng của mỗi AI cell liền, tải lớn nhất nhỏ nhất, rồi đường về ngắn nhất. Tải thật là năng lượng của node bận nhất, không cộng
  tuyến tính như trong GAP, nên thuật toán dùng số thiết bị rồi chỉnh trọng số qua vài vòng theo năng lượng.
- Tổng kết: Gán cell là bài gán tổng quát có thêm ràng buộc liền vùng.

### 17. Bài con: ước lượng chi phí
<img src="figures/sl-rw-surrogate.png" width="320">

- Hình: `sl-rw-surrogate.png`, một cấu hình đi qua mô phỏng chi tiết (chậm) hoặc mô hình nhanh khớp từ vài lần mô phỏng; biểu đồ dự đoán so với
  mô phỏng (sơ đồ, không phải số liệu).
- Câu hỏi nghiên cứu: so hàng trăm phương án đặt điểm xử lý thế nào khi mô phỏng mỗi phương án mất hàng giờ?
- Bài toán cổ điển: mô hình thay thế (surrogate) cho mô phỏng tốn kém; với năng lượng, cộng thời gian ở từng trạng thái radio nhân công suất.
- Các hướng đã có: ước lượng năng lượng theo thời gian từng trạng thái kiểu Energest trong Contiki (Dunkels và cộng sự 2007); mô hình thay
  thế học từ ns-3 của River ở bài ICC (repo).
- Chữ nhỏ: Bài của J1: cho tập AI cell, cách gán và bảng định tuyến của layer 1; tính luồng bản ghi trên từng liên kết, năng lượng một năm của
  từng node và phần thời gian kênh bận của từng cell. Bài này chỉ đánh giá một phương án cho trước, thuật toán 1 và 2 gọi nó để so các
  phương án. Phần chi phí cho pha 1 trên bản đồ rừng chưa có.
- Tổng kết: Ước lượng chi phí là thước đo nhanh thay cho mô phỏng khi so phương án.

### 18. Pha 0, layer 3: vận hành nền
<img src="figures/sl-p0-l3.png" width="300">

- Hình: `sl-p0-l3.png`, lưới khe thời gian kiểu TSCH.
- Nội dung chính:
  - Câu hỏi nghiên cứu: luồng dữ liệu thường ngày đi và được lập lịch thế nào để mạng sống đủ lâu?
  - Bài con: định tuyến luồng nền; lịch truyền; năng lượng và tuổi thọ pin; chi phí dựng pha 0
- Chữ nhỏ: Cho cấu trúc của layer 1 và AI cell của layer 2, định tuyến luồng nền (bản ghi camera, đồng bộ, bảo trì) về AI node và lập lịch
  truyền theo khe thời gian và kênh, sao cho mỗi môi trường không bận quá một phần thời gian kênh và tuổi thọ pin của thiết bị tốn nhất đạt
  mục tiêu. Đã có mô hình năng lượng theo từng bộ phận và bản đầu của lịch kiểu TSCH; định tuyến luồng nền và chi phí dựng pha 0 còn mở.
- Tổng kết: Layer 3 nối các quyết định của pha 0 với tuổi thọ pin.

### 19. Bài con: định tuyến luồng nền
<img src="figures/sl-sp-p0-mcf.png" width="300">

- Hình: `sl-sp-p0-mcf.png`, ba luồng màu từ ba nguồn về một sink trên lưới đồ thị, liên kết bận nhất tô đỏ.
- Câu hỏi nghiên cứu: luồng dữ liệu từ nhiều nguồn về điểm xử lý đi đường nào để không liên kết nào quá tải và mạng sống lâu?
- Bài toán cổ điển: luồng nhiều hàng với nghẽn nhỏ nhất, giải LP rồi làm tròn ngẫu nhiên (Raghavan và Thompson 1987); định tuyến cho tuổi
  thọ lớn nhất (Chang và Tassiulas 2004).
- Các hướng đã có: cây thu thập theo ETX như CTP (Gnawali và cộng sự 2009) và RPL; định tuyến đi vòng quanh lỗ của mạng, như hồ trong miền
  rừng ([nguyen2021-hole](../../research_notes/literature/papers/nguyen2021-hole.md), repo).
- Chữ nhỏ: Bài của J1: cho đồ thị liên kết có ETX, các nguồn bản ghi và AI node đích của từng nguồn; chọn đường cho từng luồng sao cho tải
  của node bận nhất nhỏ nhất. Hiện luồng nền theo đường ngắn nhất của layer 1, chỉ chọn cell kế tiếp mang ít luồng nhất; bài tối ưu riêng
  còn mở.
- Tổng kết: Định tuyến luồng nền là bài luồng nhiều hàng với nghẽn nhỏ nhất.

### 20. Bài con: lịch truyền
<img src="figures/sl-sp-p0-schedule.png" width="300">

- Hình: `sl-sp-p0-schedule.png`, chuỗi liên kết, liên kết gần nhau nhiễu nhau, xếp vào lưới khe thời gian nhân kênh.
- Câu hỏi nghiên cứu: mỗi liên kết được phát ở khe nào, kênh nào để không đụng nhau mà radio ngủ được nhiều nhất?
- Bài toán cổ điển: lập lịch liên kết trên đồ thị xung đột, NP-đầy đủ (Ramanathan và Lloyd 1993), tương đương tô màu đồ thị xung đột.
- Các hướng đã có: TSCH của 802.15.4 với khung khe lặp và nhảy kênh; Orchestra (Duquennoy và cộng sự 2015) cho mỗi node tự suy lịch từ bảng
  định tuyến; LWB lập lịch tập trung trên nền quảng bá đồng bộ ([ferrari2012-lwb](../../research_notes/literature/papers/ferrari2012-lwb.md), repo).
- Chữ nhỏ: Bài của J1: cho tập liên kết cần phát, số lần phát mỗi chu kỳ và quan hệ nhiễu; gán khe và kênh sao cho hai liên kết nhiễu nhau
  không chung ô, chu kỳ ngắn nhất và mỗi môi trường không bận quá ngưỡng. Bản đầu là lịch kiểu TSCH trong mô hình năng lượng.
- Tổng kết: Lịch truyền là bài tô màu đồ thị xung đột theo khe và kênh.

### 21. Bài con: năng lượng và tuổi thọ pin
<img src="figures/sl-sp-p0-lifetime.png" width="300">

- Hình: `sl-sp-p0-lifetime.png`, pin từng node giảm theo thời gian, node bận nhất (đỏ) cạn trước.
- Câu hỏi nghiên cứu: với cấu trúc, luồng và lịch đã chọn, mạng sống được bao lâu?
- Bài toán cổ điển: tuổi thọ mạng tính tới node đầu tiên cạn pin; định tuyến cho tuổi thọ lớn nhất giải bằng LP (Chang và Tassiulas 2004).
- Các hướng đã có: cân tải theo năng lượng còn lại như PEDAP-PA ([tan2003-pedap](../../research_notes/literature/papers/tan2003-pedap.md),
  repo); luân phiên vai tốn năng lượng như CH của LEACH; mô hình năng lượng theo từng trạng thái radio.
- Chữ nhỏ: Bài của J1: cho lịch truyền, luồng trên từng node và mô hình năng lượng theo từng bộ phận; tính năng lượng một năm của từng node và
  thời điểm node đầu tiên cạn pin, đòi thời điểm đó không sớm hơn tuổi thọ mục tiêu. Mô hình mức 0 bằng Python và mức 1 trong module ns-3
  `wsn-energy` đã có; tuổi thọ mục tiêu chưa chốt.
- Tổng kết: Tuổi thọ pin là ràng buộc nối mọi quyết định của pha 0.

### 22. Bài con: chi phí dựng pha 0
<img src="figures/sl-rw-flooding.png" width="320">

- Hình: `sl-rw-flooding.png`, cùng một mạng ngẫu nhiên: bên trái quảng bá mù, mọi node phát lại (xanh); bên phải chỉ một xương sống nhỏ phát
  lại mà vẫn phủ hết.
- Câu hỏi nghiên cứu: dựng cấu trúc của mạng tốn bao nhiêu khung và năng lượng?
- Bài toán cổ điển: độ phức tạp tin nhắn của thuật toán phân tán; quảng bá với ít node phát lại nhất là tập trội liên thông nhỏ nhất, NP-khó
  (Guha và Khuller 1998).
- Các hướng đã có: bão quảng bá khi mọi node phát lại (Ni và cộng sự 1999); quảng bá qua xương sống tập trội liên thông; quảng bá đồng bộ dùng
  giao thoa cộng hưởng kiểu Glossy và LWB ([ferrari2012-lwb](../../research_notes/literature/papers/ferrari2012-lwb.md), repo).
- Chữ nhỏ: Bài của J1: cho các thuật toán dựng mạng của pha 0; đếm số khung mỗi node phát và nghe (beacon, bản tin hàng xóm, quảng bá, vá, sóng
  lan CH, dữ liệu đo gửi về BS), đổi ra năng lượng và so với năng lượng vận hành một năm. Số khung của chọn CH đã đo (3,7 khung mỗi node trên
  Kẻ Gỗ 200); phần còn lại chưa tính.
- Tổng kết: Chi phí dựng pha 0 cho biết dựng mạng tốn bao nhiêu so với vận hành.

### 23. Pha 1: phân phối dữ liệu từ nguồn di động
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

### 24. Pha 1, layer nhận dạng
<img src="figures/sl-p1-l1.png" width="320">

- Hình: `sl-p1-l1.png`, chuỗi truy vấn, gói mã hoá, đối sánh, điểm, báo cáo LoRa.
- Nội dung chính:
  - Câu hỏi nghiên cứu: truy vấn gồm gì, cỡ bao nhiêu để AI node đối sánh đủ tin cậy, và kết quả về BS thế nào?
  - Bài con: thành phần và cỡ truy vấn; đối sánh tại AI node; báo cáo về BS
- Chữ nhỏ: Chọn thành phần, cỡ và cách mã hoá truy vấn (bộ ảnh hay vector đặc trưng, mã fountain để ghép gói từ nhiều nguồn), cách AI node đối
  sánh truy vấn với bản ghi camera theo mô hình nhận dạng lại mở, và cách gửi điểm cùng lúc ghi về BS qua LoRa dưới giới hạn chu kỳ phát.
  Đối sánh và báo cáo đã có mô hình; thành phần và cỡ truy vấn còn mở.
- Tổng kết: Cỡ truy vấn quyết định lượng dữ liệu hai layer còn lại phải chở.

### 25. Bài con: thành phần và cỡ truy vấn
<img src="figures/sl-sp-p1-query.png" width="320">

- Hình: `sl-sp-p1-query.png`, ảnh truy vấn chia khối nguồn, mã thành gói, mất vài gói vẫn giải được.
- Câu hỏi nghiên cứu: truy vấn gồm gì và cỡ bao nhiêu để đối sánh đủ tin cậy mà mạng năng lượng thấp chở được?
- Bài toán cổ điển: mã xoá kiểu fountain (LT, Luby 2002), nhận đủ số gói hơi lớn hơn số khối nguồn từ bất kỳ nguồn nào là giải được; chọn
  thành phần dưới giới hạn cỡ có dạng bài cái túi.
- Các hướng đã có: phổ biến ảnh mã nguồn theo trang như Deluge ([hui2004-deluge](../../research_notes/literature/papers/hui2004-deluge.md),
  repo); Pando ghép mã fountain với quảng bá đồng bộ ([du2017-pando](../../research_notes/literature/papers/du2017-pando.md), repo); gửi
  vector đặc trưng thay cho ảnh để giảm cỡ.
- Chữ nhỏ: Bài của J1: cho các dạng truy vấn (bộ ảnh, vector đặc trưng) và độ chính xác của từng dạng; chọn thành phần, cỡ và cách mã sao cho
  độ chính xác đạt ngưỡng và cỡ nhỏ nhất. Mã fountain đã dùng ở bài ICC; ảnh hay vector còn mở.
- Tổng kết: Cỡ truy vấn là đầu vào của mọi bài còn lại trong pha 1.

### 26. Bài con: đối sánh tại AI node
<img src="figures/sl-sp-p1-match.png" width="300">

- Hình: `sl-sp-p1-match.png`, phân bố điểm của người khác và của người cần tìm, ngưỡng, vùng bỏ sót và vùng báo nhầm.
- Câu hỏi nghiên cứu: thiết bị biên quyết định một bản ghi là của người cần tìm theo ngưỡng nào?
- Bài toán cổ điển: kiểm định giả thuyết theo Neyman và Pearson; đường ROC binormal.
- Các hướng đã có: nhận dạng tập mở, mô hình phải từ chối người lạ (Scheirer và cộng sự 2013); nhận dạng lại người qua nhiều camera; mô hình
  nhỏ chạy trên chip AI tiết kiệm năng lượng.
- Chữ nhỏ: Bài của J1: cho truy vấn và các bản ghi camera đã lưu; tính điểm từng bản ghi và chọn ngưỡng báo sao cho xác suất bỏ sót nhỏ hơn mức
  cho phép và báo nhầm ít nhất. Bài ưu tiên không bỏ sót, báo nhầm được lọc ở pha 2 khi UAV bay tới xác minh.
- Tổng kết: Đối sánh là bài kiểm định giả thuyết, ưu tiên không bỏ sót.

### 27. Bài con: báo cáo về BS
<img src="figures/sl-sp-p1-report.png" width="320">

- Hình: `sl-sp-p1-report.png`, các lần phát LoRa của ba node, khoảng phải im sau mỗi lần phát, hai báo cáo chồng nhau ở bộ thu.
- Câu hỏi nghiên cứu: kết quả về trạm gốc thế nào cho nhanh khi kênh tầm xa bị giới hạn thời gian phát?
- Bài toán cổ điển: truy nhập ngẫu nhiên ALOHA (Abramson 1970) dưới giới hạn chu kỳ phát.
- Các hướng đã có: phân tích sức chứa của LoRa khi nhiều node cùng phát (Bor và cộng sự 2016); chọn SF theo khoảng cách; chuyển tiếp LoRa nhiều
  chặng.
- Chữ nhỏ: Bài của J1: cho các AI node có kết quả, chuỗi LoRa qua các CH và giới hạn chu kỳ phát; chọn lúc phát và đường chuyển tiếp sao cho báo
  cáo quan trọng nhất về BS sớm nhất và ít đụng nhau. Báo cáo nhiệm vụ nhỏ và gấp nên tách khỏi dữ liệu pha 0.
- Tổng kết: Báo cáo là bài truy nhập kênh LoRa có giới hạn thời gian phát.

### 28. Pha 1, layer đường bay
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

### 29. Bài con: bản đồ nhận
<img src="figures/sl-rw-coverage.png" width="300">

- Hình: `sl-rw-coverage.png`, UAV bay ngang một ruộng thiết bị; thiết bị càng xanh đậm càng dễ nghe được UAV.
- Câu hỏi nghiên cứu: với một đường bay, mỗi thiết bị dưới đất nhận được bao nhiêu dữ liệu?
- Bài toán cổ điển: dự báo vùng phủ từ không xuống đất; bài dựng mô hình, không có biến quyết định.
- Các hướng đã có: độ cao tối ưu cho vùng phủ của trạm trên không ([alhourani2014-lap](../../research_notes/literature/papers/alhourani2014-lap.md),
  repo); fading Rician với hệ số K theo góc ngẩng ([bensaoud2025-covopt](../../research_notes/literature/papers/bensaoud2025-covopt.md),
  repo); đo kênh không xuống đất ([matolak2017-a2g](../../research_notes/literature/papers/matolak2017-a2g.md), repo).
- Chữ nhỏ: Bài của J1: cho đường bay, độ cao, vị trí thiết bị và mô hình kênh qua tán lá; tính xác suất mỗi cell nhận một gói theo vị trí UAV,
  cộng dọc đường bay. Bài ICC có công thức khớp ns-3, sai số không quá 0,003; bản rừng cần khớp lại với suy hao qua tán.
- Tổng kết: Bản đồ nhận là mô hình mà bài chọn đường bay dựa vào.

### 30. Bài con: thứ tự cụm và hình học đường bay
<img src="figures/sl-sp-p1-dtspn.png" width="300">

- Hình: `sl-sp-p1-dtspn.png`, đường bay trơn đi qua lân cận (vòng tím) của từng cụm, xuất phát từ BS.
- Câu hỏi nghiên cứu: UAV cánh bằng đi qua các vùng theo thứ tự nào, bay đường nào?
- Bài toán cổ điển: bài người du lịch với lân cận cho xe Dubins, NP-khó ([leny2012-dtsp](../../research_notes/literature/papers/leny2012-dtsp.md),
  repo).
- Các hướng đã có: đổi bài người du lịch tổng quát sang bài bất đối xứng rồi giải bằng LKH ([noon1993-gtsp](../../research_notes/literature/papers/noon1993-gtsp.md),
  [isaacs2011-dtspn](../../research_notes/literature/papers/isaacs2011-dtspn.md), repo); UAV thu dữ liệu với bán kính nhận khác 0
  ([penicka2019-datacoll](../../research_notes/literature/papers/penicka2019-datacoll.md), repo); tối ưu quỹ đạo và lịch đánh thức cảm biến
  ([zhan2018-wsncollect](../../research_notes/literature/papers/zhan2018-wsncollect.md), repo).
- Chữ nhỏ: Bài của J1: cho tập cụm, bản đồ nhận và giới hạn của UAV (tốc độ, bán kính quay, sức bền); chọn thứ tự cụm và đường bay sao cho
  phân vị có trọng số của thời điểm các AI cell nhận đủ là sớm nhất. Khác bài cổ điển, mỗi cụm cần nhận đủ dữ liệu nên thời gian bay trong lân
  cận cũng là biến. Bài ICC có CHORD và LM-Tour.
- Tổng kết: Đường bay là bài người du lịch có lân cận cho xe Dubins.

### 31. Pha 1, layer hợp tác mặt đất
<img src="figures/sl-p1-l3.png" width="320">

- Hình: `sl-p1-l3.png`, cell gần đường bay nhận một phần, mũi tên chuyển tiếp mặt đất tới AI cell xa.
- Nội dung chính:
  - Câu hỏi nghiên cứu: phần dữ liệu còn thiếu đi trên mặt đất thế nào để mọi AI cell nhận đủ sớm mà không thiết bị nào cạn pin?
  - Bài con: gán nguồn cho đích; lịch chuyển tiếp và năng lượng; sửa trực tuyến
- Chữ nhỏ: Cho phần dữ liệu mỗi cell dự kiến nhận từ UAV, chọn cell nguồn cho mỗi AI cell, lập lịch chuyển tiếp trên các kênh dùng chung dưới
  ràng buộc năng lượng, và sửa kế hoạch khi UAV lệch quỹ đạo. Bài ICC có River (lịch chuyển tiếp tính trước tại BS) và takeover (cell kề nhận
  việc khi đường bay lệch).
- Tổng kết: Hợp tác mặt đất bù phần UAV không phát tới được.

### 32. Bài con: gán nguồn cho đích
<img src="figures/sl-rw-transport.png" width="300">

- Hình: `sl-rw-transport.png`, bài vận tải: kho có hàng (ô xanh) gửi tới nơi cần (vòng vàng), độ dày là lượng gửi.
- Câu hỏi nghiên cứu: nơi còn thiếu dữ liệu nhận phần còn lại từ những nơi nào?
- Bài toán cổ điển: bài vận tải (Hitchcock 1941), dạng tải lớn nhất; nới lỏng LP cho chặn dưới của thời gian hoàn tất.
- Các hướng đã có: chọn người gửi để tránh tranh chấp khi phổ biến dữ liệu như MNP ([kulkarni2005-mnp](../../research_notes/literature/papers/kulkarni2005-mnp.md),
  repo); phân luồng theo LP trong mạng có nhiều nguồn.
- Chữ nhỏ: Bài của J1: cho phần truy vấn mỗi cell dự kiến nhận từ UAV và phần còn thiếu của từng AI cell; chọn lượng mỗi nguồn gửi cho mỗi đích
  sao cho mọi AI cell đủ và nguồn bận nhất xong sớm nhất. Bài ICC có LP tải lớn nhất làm chặn dưới; chặn cho mục tiêu phân vị 90 % còn phải viết.
- Tổng kết: Gán nguồn cho đích là bài vận tải.

### 33. Bài con: lịch chuyển tiếp và năng lượng
<img src="figures/sl-sp-p1-mlbs.png" width="300">

- Hình: `sl-sp-p1-mlbs.png`, cây phát từ một nguồn, số trên mũi tên là khe phát.
- Câu hỏi nghiên cứu: các node chuyển tiếp theo lịch nào để dữ liệu tới đích nhanh mà không đụng nhau và không cạn pin?
- Bài toán cổ điển: lập lịch phát với thời gian nhỏ nhất (MLBS), NP-khó (Gandhi và cộng sự 2003;
  [you2013-mlbs](../../research_notes/literature/papers/you2013-mlbs.md), repo).
- Các hướng đã có: Deluge phổ biến theo trang với thương lượng ba bước ([hui2004-deluge](../../research_notes/literature/papers/hui2004-deluge.md),
  repo); Splash dùng quảng bá đồng bộ và đường ống nhiều kênh ([doddavenkatappa2013-splash](../../research_notes/literature/papers/doddavenkatappa2013-splash.md),
  repo); Pando thêm mã fountain ([du2017-pando](../../research_notes/literature/papers/du2017-pando.md), repo).
- Chữ nhỏ: Bài của J1: cho nguồn, đích, đồ thị liên kết và kênh dùng chung; chọn cây chuyển tiếp và khe phát sao cho mọi đích nhận đủ trong ít
  khe nhất, hai node gần nhau không phát cùng khe, và năng lượng mỗi node trong ngân sách. Khác các giao thức trên, J1 chỉ đưa dữ liệu tới một
  số AI cell, không tới mọi node. Bài ICC có River và chặn dưới với một radio; River cách chặn khoảng 5 lần.
- Tổng kết: Lịch chuyển tiếp là bài MLBS tới một tập đích, có ràng buộc năng lượng.

### 34. Bài con: sửa trực tuyến
<img src="figures/sl-rw-replan.png" width="300">

- Hình: `sl-rw-replan.png`, đường bay dự kiến (đứt) và đường bay thật (liền) lệch xuống; node bị hụt (đỏ), node kề chuyển tiếp thay (xanh, mũi
  tên cam).
- Câu hỏi nghiên cứu: khi thực tế lệch kế hoạch tính trước, kế hoạch được sửa thế nào mà ít tốn tin điều phối?
- Bài toán cổ điển: lập lịch trực tuyến, đo bằng tỉ số cạnh tranh so với lời giải biết trước tương lai (Borodin và El-Yaniv 1998).
- Các hướng đã có: lập lịch lại khi có nhiễu loạn trong vận trù; kế hoạch dự phòng tính trước cho các tình huống lệch hay gặp; kế hoạch theo
  đường chân trời lùi ([ma2006-receding](../../research_notes/literature/papers/ma2006-receding.md), repo).
- Chữ nhỏ: Bài của J1: cho kế hoạch tính trước và phần thực nhận của từng cell khi UAV đã bay qua; chọn cell kề nhận thay việc của cell bị hụt
  sao cho thời điểm hoàn tất tăng ít nhất. Bài ICC có takeover và mệnh đề dự đoán xác suất kích hoạt (dự đoán 2,0, 18,2 và 51,7 %, đo được 3,
  17 và 48 %).
- Tổng kết: Sửa trực tuyến bù sai lệch giữa kế hoạch và thực tế.

### 35. Pha 2: tìm kiếm theo thông tin đến dần
<img src="figures/sl-tree-p2.png" width="300">

- Hình: `sl-tree-p2.png`, cây con pha 2.
- Nội dung chính:
  - Câu hỏi: từ các báo cáo về dần, xác nhận người nhanh nhất bằng cách nào?
  - Hai layer: suy luận vị trí, đường bay xác minh
- Chữ nhỏ: Cho các báo cáo tới dần, mỗi báo cáo gồm điểm sàng lọc và lúc ghi của một cell, cùng thời gian bay và thời gian xác minh, chọn lúc
  UAV cánh quay cất cánh và quy tắc chọn cell kế tiếp sao cho phân vị 90 % của thời điểm xác nhận được người là sớm nhất. Pha 2 không có layer
  truyền tải vì báo cáo qua LoRa đã thuộc layer nhận dạng của pha 1.
- Tổng kết: Pha 2 là bài tìm mục tiêu di động với thông tin đến trễ.

### 36. Pha 2, layer suy luận vị trí
<img src="figures/sl-p2-l1.png" width="300">

- Hình: `sl-p2-l1.png`, xác suất vị trí loang theo thời gian từ vết ghi cũ, cell đã kiểm không thấy bị hạ.
- Nội dung chính:
  - Câu hỏi nghiên cứu: từ các báo cáo đã có, người đang ở đâu?
  - Bài con: vị trí hiện tại; cập nhật khi kiểm không thấy
- Chữ nhỏ: Cho các báo cáo và một mô hình di chuyển của người, tính xác suất hiện tại của từng cell. Người đi qua nhiều cell nên vết cũ cũng cho
  điểm cao, và xác suất loang dần theo thời gian ngay cả khi không có báo cáo mới. Khi UAV kiểm một cell mà không thấy, xác suất của cell đó
  giảm theo xác suất phát hiện. Cả hai bài con còn mở.
- Tổng kết: Suy luận vị trí biến báo cáo thành bản đồ xác suất cho đường bay xác minh.

### 37. Bài con: vị trí hiện tại
<img src="figures/sl-rw-moving.png" width="320">

- Hình: `sl-rw-moving.png`, xác suất vị trí người loang dần từ điểm thấy cuối qua ba mốc thời gian.
- Câu hỏi nghiên cứu: từ các báo cáo đã có, người cần tìm đang ở đâu?
- Bài toán cổ điển: lý thuyết tìm kiếm tối ưu với cập nhật Bayes (Stone 1975); tìm mục tiêu di động rời rạc (Brown 1980).
- Các hướng đã có: hồ sơ hành vi người mất tích theo nhóm, ví dụ người sa sút trí tuệ đi bao xa ([koester1998-adrd](../../research_notes/literature/papers/koester1998-adrd.md),
  repo); lọc Bayes theo lưới cho tìm kiếm cứu nạn.
- Chữ nhỏ: Bài của J1: cho các báo cáo (điểm, lúc ghi, cell) và mô hình di chuyển của người; tính xác suất người đang ở từng cell vào lúc hiện
  tại. Người đi qua nhiều cell nên vết cũ cũng cho điểm cao. Bộ suy luận hiện là bản tạm trong [P2-DEV](P2-DEV-vi.md).
- Tổng kết: Suy vị trí là bài lọc Bayes cho mục tiêu di động.

### 38. Bài con: kiểm tra không thấy
<img src="figures/sl-sp-p2-miss.png" width="300">

- Hình: `sl-sp-p2-miss.png`, xác suất sáu vùng trước và sau khi kiểm vùng 3 không thấy.
- Câu hỏi nghiên cứu: kiểm một vùng mà không thấy người thì xác suất các vùng thay đổi thế nào?
- Bài toán cổ điển: cập nhật Bayes khi phát hiện sót (Stone 1975), xác suất của vùng vừa kiểm giảm theo xác suất phát hiện, các vùng khác tăng
  theo tỉ lệ.
- Các hướng đã có: phân bổ công sức tìm kiếm theo lý thuyết tìm kiếm của Koopman; quy trình tìm kiếm cứu nạn cập nhật bản đồ xác suất sau mỗi
  lượt.
- Chữ nhỏ: Bài của J1: cho xác suất hiện tại của từng cell và xác suất phát hiện khi UAV kiểm; cập nhật sau một lần kiểm không thấy. Kiểm không
  thấy vẫn cho thông tin, vì xác suất dồn sang các cell chưa kiểm.
- Tổng kết: Kiểm không thấy cũng cập nhật bản đồ xác suất.

### 39. Pha 2, layer đường bay xác minh
<img src="../../docs/figures/proposal/nd6-phase2-score-ordered-visits.png" width="220">

- Hình: `nd6-phase2-score-ordered-visits.png`. Chú thích có mũi tên: "base station" → thoi đen; "suspect cell (darker = higher score)" → ô
  đỏ đậm; "visit order" → mũi tên xanh.
- Nội dung chính:
  - Câu hỏi nghiên cứu: UAV cánh quay xuất phát lúc nào và kiểm các cell theo thứ tự nào?
  - Bài con: đi hay chờ thêm báo cáo; thứ tự kiểm tra
- Chữ nhỏ: Chờ thêm thì có thêm báo cáo nhưng người đi xa hơn; xuất phát sớm thì có thể bay tới chỗ sai. Thứ tự kiểm tra là bài độ trễ nhỏ
  nhất có trọng số, NP-khó ngay cả khi người đứng yên. Đã có bộ điều khiển thử trên bộ suy luận tạm ([P2-DEV](P2-DEV-vi.md)), chưa nối
  với pha 1 thật.
- Tổng kết: Đường bay xác minh khép lại thời gian từ cất cánh tới khi xác nhận người.

### 40. Bài con: xuất phát hay chờ
<img src="figures/sl-sp-p2-stopping.png" width="300">

- Hình: `sl-sp-p2-stopping.png`, sơ đồ (không phải số liệu): thông tin thêm từ báo cáo mới, quãng người đã đi, thời gian kỳ vọng tới khi xác
  nhận, điểm thấp nhất là lúc xuất phát.
- Câu hỏi nghiên cứu: nên hành động ngay hay chờ thêm thông tin?
- Bài toán cổ điển: dừng tối ưu (bài thư ký là dạng quen nhất); giá trị của thông tin.
- Các hướng đã có: quy tắc dừng theo ngưỡng giá trị kỳ vọng; lập kế hoạch theo đường chân trời lùi, quyết định lại mỗi khi có thông tin mới.
- Chữ nhỏ: Bài của J1: cho các báo cáo đã có, tốc độ báo cáo mới tới và mô hình di chuyển của người; chọn lúc UAV cánh quay xuất phát sao cho
  thời gian kỳ vọng tới khi xác nhận người nhỏ nhất. Bộ điều khiển thử ở [P2-DEV](P2-DEV-vi.md) đi khi ô đầu kế hoạch nặng ít nhất bằng tổng
  trọng số các vùng sắp báo cáo, không thì chờ trên không và bay dần về phía các vùng đó.
- Tổng kết: Xuất phát hay chờ là bài dừng tối ưu.

### 41. Bài con: thứ tự kiểm tra
<img src="figures/sl-sp-p2-latency.png" width="300">

- Hình: `sl-sp-p2-latency.png`, các vùng nghi vấn (cỡ vòng là xác suất), thứ tự UAV ghé từ BS.
- Câu hỏi nghiên cứu: ghé các vùng nghi vấn theo thứ tự nào để tìm thấy sớm nhất?
- Bài toán cổ điển: bài độ trễ nhỏ nhất có trọng số (người thợ sửa chữa lưu động), NP-khó cả trên cây (Sitters 2002), có xấp xỉ hằng số (Blum
  và cộng sự 1994).
- Các hướng đã có: tìm kiếm mở rộng trên đồ thị có xác suất ở đỉnh ([hermans2019-expsearch](../../research_notes/literature/papers/hermans2019-expsearch.md),
  repo); quy tắc Smith khi không tính quãng bay (Smith 1956).
- Chữ nhỏ: Bài của J1: cho các cell nghi vấn, xác suất, thời gian bay và thời gian kiểm; chọn thứ tự ghé sao cho tổng thời gian tới mỗi cell
  nhân xác suất nhỏ nhất. Khác bài cổ điển, trọng số đổi khi báo cáo mới tới và khi kiểm không thấy. Bộ điều khiển thử ở [P2-DEV](P2-DEV-vi.md)
  lấy 12 ô nặng nhất, dựng thứ tự theo tỉ số trọng số trên thời gian rồi cải thiện bằng Or-opt.
- Tổng kết: Thứ tự kiểm tra là bài độ trễ nhỏ nhất có trọng số thay đổi.

## Phần 4. Kịch bản (2 slide)

Bản đồ và mạng thiết bị là đầu vào cố định của bài, chuẩn bị trước pha 0; ở đây không có thuật toán.

### 42. Bản đồ rừng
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

### 43. Mạng thiết bị trên bản đồ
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

### 44. Tổng quan layer 1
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

### 45. Dựng cell: cell từ toạ độ
<img src="figures/cb-s1-cell-kego200.png" width="200">

- Hình: `cb-s1-cell-kego200.png`. Chú thích có mũi tên: "one cell" → một mảng màu; "device, coloured by the cell it computed" → một chấm.
- Nội dung chính:
  - Mọi node dùng chung một lưới lục giác
  - Node tự tính cell của mình, không cần tin
- Chữ nhỏ: Lưới cell có cùng gốc và bán kính cho cả mạng, nạp sẵn vào mọi thiết bị. Mỗi node đổi toạ độ của mình sang chỉ số cell lục giác;
  hai node cùng cell tính ra cùng một chỉ số nên tự nhận ra nhau ở bước sau.
- Tổng kết: Cell có sẵn trước khi node nào phát tin.

### 46. Dựng cell: beacon và bản tin hàng xóm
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

### 47. Dựng cell: quảng bá trạng thái liên kết
<img src="figures/cb-s3-flood-kego200.png" width="180">

- Hình: `cb-s3-flood-kego200.png`. Chú thích có mũi tên: "origin" → node vòng đen; "rebroadcasts" → chấm xanh; "listens only" → chấm trắng;
  "first time heard" → nét xanh.
- Nội dung chính:
  - Mỗi node quảng bá trạng thái liên kết trong cell
  - Chỉ phát lại khi còn láng giềng chưa được phủ
- Chữ nhỏ: Trạng thái liên kết gồm năng lực, các liên kết dùng được trong cell và liên kết tốt nhất sang mỗi cell kề. Node nhận bản tin lần đầu
  thì phát lại nếu còn láng giềng cùng cell chưa nằm trong vùng phủ của người gửi; sau đó tối đa ba vòng vá cho bản tin còn thiếu.
- Tổng kết: Mọi node trong cell có cùng một bản đồ liên kết của cell.

### 48. Dựng cell: bầu CL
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

### 49. Dựng cell: cặp CGW
<img src="figures/cb-s5-cgw-kego200.png" width="200">

- Hình: `cb-s5-cgw-kego200.png`. Chú thích có mũi tên: "usable links to a neighbour cell" → nét cam; "chosen CGW pair" → nét đen đậm nối hai ô
  vuông.
- Nội dung chính:
  - Mỗi cặp cell kề có một cặp CGW
  - Hai cell tự tính ra cùng một cặp
- Chữ nhỏ: Với mỗi cell kề, cặp CGW là liên kết dùng được tốt nhất giữa hai cell, xét lần lượt chất lượng, độ dài, tổng năng lực, id. Hai cell
  dùng cùng quy tắc trên cùng dữ liệu nên tính ra cùng một cặp mà không cần thương lượng.
- Tổng kết: Cặp CGW nối các cell thành một đồ thị, dùng cho mọi bước sau.

### 50. Dựng cell: bảng định tuyến
<img src="figures/cb-s6-routes-kego200.png" width="180">

- Hình: `cb-s6-routes-kego200.png`. Chú thích có mũi tên: "next hop towards CL" → nét đen; "CL" → sao; "next hop towards a CGW" → nét đứt xanh;
  "CGW" → ô vuông đen.
- Nội dung chính:
  - Mỗi node ghi chặng kế tới CL và tới từng CGW
  - Mỗi cell ghi sẵn node sẽ làm CH nếu được chọn
- Chữ nhỏ: Bảng định tuyến lấy từ đường ít ETX nhất đã tính ở bước bầu CL. Node sẽ làm CH nếu cell được chọn làm tâm cụm là CL khi CL là node mạnh,
  không thì node mạnh gần giữa nhất trong cell.
- Tổng kết: Xong thuật toán 1, mỗi cell có CL, cặp CGW và đường đi bên trong.

### 51. Chọn CH phân tán: vùng thô và seed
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

### 52. Chọn CH phân tán: sóng lan
<img src="figures/ch-s3-wave-kego200.png" width="200">

- Hình: `ch-s3-wave-kego200.png`. Chú thích có mũi tên: "one cluster" → một vùng màu; "seed" → chấm đen.
- Nội dung chính:
  - Sóng lan từ mọi seed qua cặp CGW
  - Cell theo lời mời tới trước
- Chữ nhỏ: Mọi seed cùng phát lời mời. Mỗi cell nhận lời mời đến trước, ghi seed đó làm cụm của mình và mời tiếp các cell kề. Mỗi cell gửi
  mục của mình ngược cây về seed, nên seed giữ đồ thị cụm mình; seed báo kích thước cụm cho seed của các cụm kề.
- Tổng kết: Sau sóng lan, mỗi cell thuộc một cụm liền.

### 53. Chọn CH phân tán: giải tán cụm nhỏ
<img src="figures/ch-s4-small-kego200.png" width="200">

- Hình: `ch-s4-small-kego200.png`. Chú thích có mũi tên: "seed of a dissolved cluster" → dấu nhân đỏ; "cell reassigned" → ô gạch đỏ.
- Nội dung chính:
  - Cụm nhỏ hơn nửa cỡ đích thì giải tán
  - Cell của nó về cụm kề gần nhất
- Chữ nhỏ: Vùng sát biên miền hay sát hồ chỉ có vài cell nên sinh cụm nhỏ. Cụm nhỏ hơn nửa cỡ đích, có cụm kề và nhỏ nhất trong các cụm nhỏ
  nó kề thì giải tán; seed giao từng cell cho cụm kề gần nhất. Lặp tới khi không còn cụm nào giải tán được.
- Tổng kết: Các cụm vụn ở biên miền và ven hồ được gộp vào cụm kề.

### 54. Chọn CH phân tán: cân bằng
<img src="figures/ch-s5-balance-kego200.png" width="200">

- Hình: `ch-s5-balance-kego200.png`. Chú thích có mũi tên: "cell moved to a smaller neighbour cluster" → ô gạch đỏ.
- Nội dung chính:
  - Cụm lớn chuyển cell biên cho cụm kề nhỏ hơn
  - Lặp tới khi không cụm nào đề nghị được
- Chữ nhỏ: Cụm X có cụm kề Y nhỏ hơn từ 2 cell trở lên thì đề nghị Y nhận tối đa nửa phần chênh lệch, chỉ chuyển cell biên không làm X đứt.
  Cụm đang đề nghị thì từ chối mọi đề nghị, cụm khác nhận đề nghị của cụm lớn nhất. Mỗi lượt chuyển được nhiều cell nên số vòng ít.
- Tổng kết: Cỡ các cụm gần bằng nhau.

### 55. Chọn CH phân tán: cell tâm
<img src="figures/ch-s6-centre-kego200.png" width="200">

- Hình: `ch-s6-centre-kego200.png`. Chú thích có mũi tên: "centre cell" → sao trắng; "seed" → chấm đen; "seed moves to centre" → mũi tên xanh.
- Nội dung chính:
  - Seed tìm cell ứng viên ở giữa cụm
  - Vai CH dời tới đó
- Chữ nhỏ: Seed giữ đồ thị cụm mình nên tự tính được, trong các cell có node mạnh, cell có tổng số chặng tới mọi cell của cụm nhỏ nhất. Cell đó
  là cell tâm; seed chỉ là chỗ bắt đầu sóng lan nên thường không nằm giữa cụm sau khi cân bằng.
- Tổng kết: Cell tâm nằm giữa cụm theo số chặng.

### 56. Chọn CH phân tán: CH
<img src="figures/ch-s7-ch-kego200.png" width="200">

- Hình: `ch-s7-ch-kego200.png`. Chú thích có mũi tên: "CH is also the CL of the centre cell" → sao đen; "CH is another strong device" → sao
  trắng; "CL of that cell" → chấm xám kèm.
- Nội dung chính:
  - CH là node mạnh có LoRa của cell tâm
  - CL của cell tâm vẫn giữ vai CL
- Chữ nhỏ: Node làm CH là node đã ghi sẵn ở bước cuối của thuật toán 1: CL nếu CL là node mạnh, không thì node mạnh gần giữa nhất. Phần lớn
  cụm có CH trùng CL; ở cụm còn lại CH là một node mạnh khác trong cùng cell tâm.
- Tổng kết: Mỗi cụm liền, cỡ gần đều, có một CH có LoRa ở giữa.

### 57. Chia cụm theo trục: ý tưởng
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

### 58. Chia cụm theo trục: ứng viên CH và đồ thị LoRa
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

### 59. Chia cụm theo trục: vùng trống và độ sâu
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

### 60. Chia cụm theo trục: trục giữa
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

### 61. Chia cụm theo trục: thân chính, nhánh và làn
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

### 62. Chia cụm theo trục: tour ước lượng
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

### 63. Chia cụm theo trục: chiếu cell lên tour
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

### 64. Chia cụm theo trục: cắt tour bằng quy hoạch động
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

### 65. Chia cụm theo trục: sửa liền và cân lại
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

### 66. Chia cụm theo trục: chốt CH và chuỗi LoRa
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

### 67. Tổng quan layer 2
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

### 68. Luồng bản ghi và điểm nóng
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

### 69. Thuật toán 1: các bước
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

### 70. Thuật toán 1: tầm 5 chặng
<img src="figures/ai1-s1-ranges-kego200.png" width="200">

- Hình: `ai1-s1-ranges-kego200.png`. Chú thích có mũi tên: "range of the cell reaching the fewest cells" → viền xanh dương; "range of the cell
  reaching the most" → viền đen; "missing CGW pair" → nét cam; "darker = more cells within 5 hops" đặt ở góc.
- Nội dung chính:
  - Tầm của một cell: các cell trong 5 chặng CGW
  - Tách đồ thị thành các mảnh liền
- Chữ nhỏ: Duyệt theo chiều rộng từ mỗi cell trên đồ thị cặp CGW, dừng ở 5 chặng, được tầm của cell đó. Một AI cell phục vụ được mọi cell có nó
  trong tầm. Đồ thị bị hồ hay cặp thiếu CGW cắt thành nhiều mảnh thì bước 2 làm riêng từng mảnh.
- Tổng kết: Tầm của các cell là đầu vào của bài phủ.

### 71. Thuật toán 1: bộ phủ, bản heuristic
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

### 72. Thuật toán 1: bộ phủ, bản bộ giải
<img src="figures/sl-crop-ai1-s2-solver.png" width="200">

- Hình: `sl-crop-ai1-s2-solver.png` (ô phải của `ai1-s2-covers-kego200.png`), cùng chú thích như slide trước.
- Nội dung chính:
  - Heuristic làm lời giải đầu cho MILP
  - Ràng buộc cấm lặp sinh các bộ khác nhau
- Chữ nhỏ: Bài LP nới làm tròn lên cho cận dưới; bằng số AI cell của heuristic thì dùng luôn bộ heuristic. Không bằng thì giải MILP phủ tập, nạp
  bộ heuristic làm lời giải đầu. MILP tối ưu thì dùng lời giải đó; chạm trần thời gian thì lấy bộ tốt hơn giữa MILP và heuristic; lỗi thì dùng
  heuristic. Bộ tiếp theo có thêm ràng buộc cấm chọn lại quá số AI cell trừ 2 trong bộ vừa có, giữ đúng số AI cell, giải lại tới khi đủ 8 bộ.
- Tổng kết: Bản bộ giải cho số AI cell tối thiểu, heuristic làm phương án dự phòng.

### 73. Thuật toán 1: chấm thật và đổi chỗ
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

### 74. Thuật toán 1: thêm AI cell vào nhánh nóng
<img src="figures/ai1-s6-add-kego200.png" width="300">

- Hình: `ai1-s6-add-kego200.png`, hai ô. Nhãn dưới hai ô: "hot branch", "after adding one AI cell". Chú thích có mũi tên: "redder = more flow
  through the most loaded device" → ô đỏ đậm; "8 candidates" → viền xanh; "most loaded device" → vòng đen.
- Nội dung chính:
  - Chưa đạt ngân sách thì thêm một AI cell
  - Ứng viên lấy trên nhánh nóng
- Chữ nhỏ: Bước 5 kiểm ngân sách: node tốn nhất không quá ngân sách thì dừng. Chưa đạt thì bước 6 lấy 8 cell của nhánh nóng có nhiều luồng đi qua
  node tốn nhất nhất, thêm thử từng cell làm AI cell mới và chấm thật, giữ cell làm node tốn nhất thấp nhất. Sau đó quay lại bước 4 với bộ mới.
- Tổng kết: AI cell mới cắt bớt luồng đang dồn vào node tốn nhất.

### 75. Thuật toán 1: vòng lặp tới ngân sách
<img src="figures/ai1-s5-budget-kego200-labelled.png" width="240">

- Hình: `ai1-s5-budget-kego200-labelled.png`. Chú thích có mũi tên: "budget" → nét đứt đỏ; "solver version" → đường đen; "heuristic version" →
  đường xanh.
- Nội dung chính:
  - Mỗi vòng thêm một AI cell rồi đổi chỗ lại
  - Dừng khi đạt ngân sách hay hết số AI cell được thêm
- Chữ nhỏ: Hình theo dõi năng lượng một năm của node tốn nhất qua từng vòng ở Kẻ Gỗ 200 node/km². Ngân sách tạm đặt 10 kJ một năm, thêm tối đa 4
  AI cell. Bản bộ giải bắt đầu từ 6 AI cell và đạt ngân sách ở 9; bản heuristic bắt đầu từ 7 và đạt ở 10.
- Tổng kết: Vòng lặp tăng dần số AI cell cho tới khi năng lượng nằm trong ngân sách.

### 76. Thuật toán 1: bộ AI cell trả về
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

### 77. Thuật toán 2: ràng buộc liền vùng
<img src="figures/sl-contiguity.png" width="300">

- Hình: `sl-contiguity.png`.
- Nội dung chính:
  - Mỗi cell gửi bản ghi về một AI cell trong 5 chặng
  - Vùng của mỗi AI cell liền một mảnh
- Chữ nhỏ: Cell chỉ được gán cho một AI cell khi ít nhất một cell kề gần AI cell đó hơn một chặng cũng gán cho nó. Nhờ vậy mỗi vùng liền một
  mảnh, và từ mỗi cell có một đường ngắn nhất tới AI cell nằm trọn trong vùng, bản ghi không phải đi qua vùng khác.
- Tổng kết: Ràng buộc liền vùng giữ đường đi của bản ghi trong vùng của nó.

### 78. Thuật toán 2: lựa chọn của mỗi cell
<img src="figures/as-s1-options-kego200.png" width="200">

- Hình: `as-s1-options-kego200.png`. Chú thích có mũi tên: "only one AI cell within 5 hops" → ô đỏ nhạt; "two or more" → ô xanh lá đậm; "AI cell"
  → sao.
- Nội dung chính:
  - Lựa chọn của mỗi cell: các AI cell trong 5 chặng
  - AI cell luôn giữ chính nó
- Chữ nhỏ: Duyệt theo chiều rộng từ mỗi cell trên đồ thị cặp CGW cho các AI cell trong tầm. Cell chỉ có một lựa chọn thì gán luôn; cell có nhiều
  lựa chọn là chỗ hai bước sau được quyết định.
- Tổng kết: Phần quyết định của bài gán nằm ở vùng giáp ranh giữa các AI cell.

### 79. Thuật toán 2: cân tải
<img src="figures/as-s2-balance-kego200.png" width="200">

- Hình: `as-s2-balance-kego200.png`. Chú thích có mũi tên: "region of one AI cell" → một vùng màu; "larger star = more devices sent to it" → sao
  to.
- Nội dung chính:
  - MILP thứ nhất: AI cell nhận nhiều thiết bị nhất nhận ít nhất
  - Giữ ràng buộc liền vùng
- Chữ nhỏ: Mỗi cặp cell và AI cell lựa chọn có một biến 0 hay 1, thêm một biến là tải lớn nhất. Mỗi cell gán đúng một AI cell; tổng thiết bị gán
  cho mỗi AI cell không quá tải lớn nhất; ràng buộc liền vùng như ở slide ràng buộc liền vùng. Mục tiêu là tải lớn nhất nhỏ nhất, sai số chấp nhận 1 %.
- Tổng kết: Vùng cân về số thiết bị.

### 80. Thuật toán 2: rút ngắn đường
<img src="figures/as-s3-shortest-kego200.png" width="200">

- Hình: `as-s3-shortest-kego200.png`. Chú thích có mũi tên: "cell changed region vs. the previous step" → ô gạch đỏ.
- Nội dung chính:
  - MILP thứ hai: giữ mức tải vừa tìm
  - Tổng số chặng nhân số thiết bị nhỏ nhất
- Chữ nhỏ: Cùng biến và ràng buộc, thêm điều kiện tải lớn nhất không vượt kết quả của MILP thứ nhất. Trong các cách gán cân như nhau, chọn cách có
  đường về AI cell ngắn nhất tính theo số thiết bị. Bộ giải không ra lời giải thì giữ lời giải của MILP thứ nhất.
- Tổng kết: Trong các cách gán cân như nhau, giữ cách có đường ngắn nhất.

### 81. Thuật toán 2: vòng theo năng lượng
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

### 82. Thuật toán 3: tốc độ sinh bản ghi
<img src="figures/co-s1-rates-kego200.png" width="200">

- Hình: `co-s1-rates-kego200.png`. Chú thích: "darker orange = more frames per second"; mũi tên "AI cell" → sao.
- Nội dung chính:
  - Mỗi camera sinh bản ghi theo số người đi qua
  - Mỗi bản ghi 528 B, chia thành nhiều khung
- Chữ nhỏ: Mỗi thiết bị có camera sinh bản ghi theo tốc độ người đi qua trước nó; một phần thiết bị có camera. Bản ghi 528 B được chia thành các
  khung 99 B của 802.15.4. Cộng theo thiết bị ra số khung mỗi giây của từng cell.
- Tổng kết: Cell càng nhiều thiết bị thì sinh càng nhiều khung.

### 83. Thuật toán 3: đường đi cấp cell
<img src="figures/co-s2-cell-paths-kego200.png" width="200">

- Hình: `co-s2-cell-paths-kego200.png`. Chú thích có mũi tên: "next cell towards the AI cell, width = flow carried" → nét đen dày; "AI cell" → sao.
- Nội dung chính:
  - Luồng của mỗi vùng thành một cây về AI cell
  - Mỗi cell chọn cell kế tiếp đang mang ít luồng nhất
- Chữ nhỏ: Bản ghi của một cell đi theo đường cell ngắn nhất tới AI cell, qua các cell cùng vùng. Cây luồng dựng từ vòng xa nhất vào; trong mỗi
  vòng, cell mang nhiều luồng chọn trước, và chọn cell kế tiếp đang mang ít luồng nhất, nên luồng vào AI cell chia đều trên các cặp CGW của nó.
- Tổng kết: Luồng vào AI cell được chia qua nhiều cửa.

### 84. Thuật toán 3: đường đi cấp node
<img src="figures/co-s3-node-paths-kego200.png" width="180">

- Hình: `co-s3-node-paths-kego200.png`. Chú thích có mũi tên: "hop used, width = transmissions" → nét đen dày; "CGW" → ô vuông đen; "AI node" →
  sao.
- Nội dung chính:
  - Trong cell, bản ghi theo bảng định tuyến của layer 1
  - Giữa hai cell, bản ghi qua cặp CGW
- Chữ nhỏ: Trong một cell, luồng đi từ mỗi node tới CGW hướng về cell kế tiếp, từ CGW vào tới CGW ra; trong AI cell, luồng tới CL, tức AI node.
  Liên kết có ETX e tốn e lần truyền mỗi khung, nên đường đi tính cả phát lại.
- Tổng kết: Mỗi node biết mình phát và nhận bao nhiêu khung.

### 85. Thuật toán 3: năng lượng và thời gian bận
<img src="figures/co-s4-energy-kego200.png" width="300">

- Hình: `co-s4-energy-kego200.png`, hai ô. Chú thích ô trái: "redder and larger = more energy" → chấm đỏ to; "most loaded device" → vòng đen. Ô
  phải: "busy share of a cell" → ô tím; "busy share of a CGW pair" → nét cam.
- Nội dung chính:
  - Cộng số lần phát, nhận, nghe hỏng của từng node
  - Đổi ra jun một năm và phần thời gian kênh bận
- Chữ nhỏ: Mỗi node cộng số lần truyền, số khung nhận và số lần nghe hỏng, đổi ra năng lượng một năm theo năng lượng mỗi khe TSCH của radio
  CC2652P. Mỗi môi trường, tức một cell hay một cặp CGW, bận một khoảng cố định cho mỗi lần truyền; cộng lại ra phần thời gian kênh bận.
- Tổng kết: Thuật toán 3 trả năng lượng từng node và độ bận từng môi trường.

### 86. Luồng các thuật toán pha 0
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
