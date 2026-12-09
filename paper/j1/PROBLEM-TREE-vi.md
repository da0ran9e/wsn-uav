---
status: current
updated: 2026-12-09
---
# J1 · Cây vấn đề và lý thuyết bám cho từng vấn đề

Ghi lại cây vấn đề đã bàn ở chatlog mục 427–437 và gắn mỗi nút với một định lý hay lý thuyết để bám vào (mục 438). Ba vấn đề chính tương
ứng với (P0), (P1), (P2) ở [PROBLEMS-vi.md](PROBLEMS-vi.md) và [STATEMENT-vi.md](STATEMENT-vi.md).

Nhãn nguồn:
- [repo] kết quả đã có trong repo hoặc bài đã ghi chú;
- [chung] kết quả quen biết trong lý thuyết, chưa đối chiếu nguồn, cần tra trước khi trích;
- [cần viết] chưa có, phải tự chứng minh.

## Cây theo pha và layer, bản mục 504

Mỗi pha chia ba layer theo dàn ý của người dùng (mục 503, sửa cây ở mục 504). Pha 0, triển khai và vận hành mạng: triển khai (dựng lưới
cell), phân cụm (chọn CH, chia cụm theo địa hình thuận cho pha 1), định tuyến (định tuyến, lập lịch truyền tránh nhiễu, gán các cây legacy
node cho AI node). Pha 1, sàng lọc điểm nghi vấn: nhận dạng (khối truy vấn), phát truy vấn (đường bay UAV), hợp tác mặt đất. Pha 2, xác
minh: xác minh (một điểm nghi vấn tốn bao lâu, kết quả kiểm cập nhật xác suất ra sao), thứ tự thăm ưu tiên (pha 2 xuất phát khi pha 1 còn
chạy, thăm điểm nào trước), đường bay xác minh (bay dưới ràng buộc động học tới các điểm có trọng số đổi dần). Legacy node là node thường
chỉ có camera, không có chip AI; bản ghi của nó đi theo một cây có gốc là AI node.

So với bản trước: hai layer bố trí nhận dạng và vận hành nền của pha 0 gộp thành layer định tuyến, chọn và gán AI cell nằm ở đây; chọn CH
tách khỏi tổ chức mạng thành layer phân cụm; pha 2 có thêm layer xác minh, vị trí hiện tại chuyển sang thứ tự thăm ưu tiên. Ba loại layer
cấu trúc, nhận dạng, truyền tải của bản trước không dùng trong cây này. Số thuật toán mới: thuật toán 1 chia cụm theo trục, thuật toán 2
chọn AI cell làm landmark (AI cell mà đường bay pha 1 phục vụ), thuật toán 3 gán cell thường cho AI cell; bước ước lượng chi phí gọi là
khảo sát năng lượng.

![Cây vấn đề theo layer mới](figures/problem-tree-504.png)

Hình sinh bằng hàm `fig_problem_tree_504` trong [`analysis/fig_slides_1208.py`](analysis/fig_slides_1208.py). Ô tô đặc là vấn đề đã có
phương pháp (kể cả bản thử), viền đứt là còn mở, viền cam là bài NP-khó mà thuật toán của bài phải giải.

| Pha | Layer | Vấn đề con | Bám vào | Trạng thái | Nút ở bản trước |
|---|---|---|---|---|---|
| 0 | Triển khai | 0.1a miền nhiệm vụ, rải node | lưu vực con khoảng 25 km², hai lớp năng lực (mục 457–460) | có | 0.1a |
| 0 | | 0.1b dựng cấu trúc cell | thuật toán phân tán: CL, cặp CGW, bảng định tuyến; phân vùng kiểu GAF | có, Python và ns-3 | 0.1b |
| 0 | | 0.1c kênh radio | tô màu đồ thị nhiễu, 7 kênh, giãn cách cặp CGW | có | 0.1d |
| 0 | Phân cụm | 0.2a chia cụm theo trục, chọn CH (thuật toán 1) | trục giữa theo độ sâu, quy hoạch động cắt tour, chuỗi LoRa; chia đồ thị liền cân bằng NP-khó (Dyer và Frieze 1985) | có, Python và ns-3 | 0.1c |
| 0 | | 0.2b chọn CH phân tán | sóng lan qua cặp CGW, kiểu LEACH và HEED với CH có LoRa (mục 467) | có, hướng song song | 0.1c |
| 0 | Định tuyến | 0.3a định tuyến luồng nền | luồng nhiều hàng, nghẽn nhỏ nhất (Raghavan và Thompson 1987) | chưa có | 0.3a |
| 0 | | 0.3b lịch truyền tránh nhiễu | lập lịch trên đồ thị xung đột; MAC theo lịch kiểu TSCH (ENERGY-MODEL) | có bản đầu | 0.3b |
| 0 | | 0.3c chọn AI cell làm landmark (thuật toán 2) | phủ tập, đặt trạm phủ: NP-khó; MILP và heuristic (P0-DEV mục 9.10) | có, Python và ns-3 | 0.2a |
| 0 | | 0.3d gán cell cho AI cell (thuật toán 3) | GAP, NP-khó; ràng buộc liền vùng; giới hạn bộ nhớ hay năng lượng của AI node | có, Python và ns-3 | 0.2b |
| 0 | | 0.3e khảo sát năng lượng, tuổi thọ pin | cộng năng lượng từng khe TSCH; module `wsn-energy` | có bản đầu | 0.2c, 0.3c |
| 0 | | 0.3f chi phí dựng pha 0 | độ phức tạp tin nhắn, tập trội liên thông | chưa có | 0.3d |
| 1 | Nhận dạng | 1.1a truy vấn: 12 ảnh, khoảng 400 KB, mã fountain | ảnh hay vector còn mở (CONTEXT mục 8) | còn mở | 1.1a |
| 1 | | 1.1b đối sánh tại AI node | re-ID mở, mô hình điểm binormal | có | 1.1b |
| 1 | | 1.1c báo cáo về BS | LoRa, giới hạn chu kỳ phát | có | 1.1c |
| 1 | Phát truy vấn | 1.2a dự báo vùng nhận theo đường bay | Rician, $P_c$ khớp ns-3; bài dựng mô hình | có | 1.2a |
| 1 | | 1.2b chọn đường bay có ràng buộc động học | Định lý 1 (NP-khó, quy từ Exact Cover theo Le Ny 2012); Dubins TSP-N; CHORD, LM-Tour | có | 1.2b |
| 1 | Hợp tác mặt đất | 1.3a gán nguồn cho đích | bài vận tải, LP tải lớn nhất | có | 1.3a |
| 1 | | 1.3b lịch chuyển tiếp, năng lượng | MLBS NP-khó, Mệnh đề 2; River | có | 1.3b |
| 1 | | 1.3c sửa lỗi trực tiếp khi đường bay lệch | takeover, Mệnh đề 3; vá còn thiếu | có | 1.3c |
| 2 | Xác minh | 2.1a thời gian xác minh một điểm | bay tới, hạ độ cao, quan sát; xác suất phát hiện | chưa có | — |
| 2 | | 2.1b cập nhật khi kiểm không thấy | cập nhật Bayes khi phát hiện sót (Stone 1975) | chưa có | 2.1b |
| 2 | Thứ tự thăm ưu tiên | 2.2a vị trí hiện tại | lọc Bayes, tìm mục tiêu di động (Brown 1980) | bản tạm trong P2-DEV | 2.1a |
| 2 | | 2.2b thứ tự thăm | độ trễ nhỏ nhất có trọng số, NP-khó (Sitters 2002); đường đi tìm kiếm tối ưu NP-khó (Trummel và Weisinger 1986) | có bộ điều khiển thử | 2.2b |
| 2 | Đường bay xác minh | 2.3a xuất phát hay dừng chờ | dừng tối ưu, giá trị của thông tin | có quy tắc thử | 2.2a |
| 2 | | 2.3b bay tới các điểm có trọng số đổi dần | chân trời lùi; UAV cánh quay | có bộ điều khiển thử (P2-DEV) | — |

Pha trước giao cho pha sau: pha 0 giao AI cell, CL, CH, cặp CGW, hình dạng cụm và trọng số $w_a$; pha 1 giao điểm số và thời điểm báo
cáo. Bộ slide theo cây này: [SLIDES-OUTLINE](SLIDES-OUTLINE-vi.md).

## Cây theo pha và layer, bản trước (mục 454, 468)

Thay bởi bản mục 504 ở trên; giữ để đối chiếu.

Mỗi pha chia thành layer; mỗi layer thuộc một trong ba loại dùng chung cho cả ba pha: cấu trúc (tổ chức mạng, đường bay), nhận dạng (bố
trí nhận dạng, nhận dạng, suy luận vị trí) và truyền tải (vận hành nền, hợp tác mặt đất). Pha 2 không có layer truyền tải; báo cáo qua
LoRa nằm ở layer nhận dạng của pha 1. Sơ đồ đầy đủ: `figures/problem-tree-layers.drawio`, ảnh xem trước bên dưới.

![Cây vấn đề theo pha và layer](figures/problem-tree-layers-labelled.png)

| Pha | Layer (loại) | Vấn đề con | Bám vào | Trạng thái | Nút ở cây cũ |
|---|---|---|---|---|---|
| 0 | Tổ chức mạng (cấu trúc) | 0.1a miền nhiệm vụ, rải node | lưu vực con khoảng 25 km², hai lớp năng lực (mục 457–460) | có | — |
| 0 | | 0.1b dựng cấu trúc cell | thuật toán phân tán: CL, cặp CGW, bảng định tuyến (mục 459, 466–467) | đang làm | — |
| 0 | | 0.1c chọn CH, chia cụm | phân tán giữa các cell, cân theo số cell (mục 460, 467) | đang làm | — |
| 0 | | 0.1d kênh radio | tô màu 7 kênh, giãn cách cặp CGW | có | — |
| 0 | Bố trí nhận dạng (nhận dạng) | 0.2a mở AI cell | phủ tối thiểu bằng MILP, H chặng cell (mục 464) | đang làm | 1a |
| 0 | | 0.2b gán cell có sức chứa | GAP; bộ nhớ, tải theo ETX từng cell (mục 464) | đang làm | 1b |
| 0 | | 0.2c ước lượng chi phí về sau | surrogate; chưa có cho rừng | chưa có | 1d |
| 0 | Vận hành nền (truyền tải) | 0.3a định tuyến luồng nền | luồng nhiều hàng, nghẽn nhỏ nhất | chưa có | 1c |
| 0 | | 0.3b lịch truyền | MAC theo lịch kiểu TSCH (ENERGY-MODEL) | có bản đầu | — |
| 0 | | 0.3c năng lượng, tuổi thọ pin | máy trạng thái theo bộ phận, module `wsn-energy` | có bản đầu | — |
| 0 | | 0.3d chi phí dựng pha 0 | beacon đo liên kết, báo bảng liên kết, phát vai | chưa có | — |
| 1 | Nhận dạng (nhận dạng) | 1.1a truy vấn: thành phần, cỡ, mã | fountain code; ảnh hay vector còn mở (CONTEXT mục 8) | còn mở | — |
| 1 | | 1.1b đối sánh tại AI node | re-ID mở, mô hình điểm binormal | có | — |
| 1 | | 1.1c báo cáo về trạm | LoRa, giới hạn chu kỳ phát | có | — |
| 1 | Đường bay (cấu trúc) | 1.2a bản đồ nhận | Rician, $P_c$ khớp ns-3 | có | 2a |
| 1 | | 1.2b thứ tự cụm, hình học đường bay | Dubins TSP-N, Định lý 1; CHORD, LM-Tour | có | 2b |
| 1 | Hợp tác mặt đất (truyền tải) | 1.3a gán nguồn cho đích | LP tải lớn nhất | có | 2c |
| 1 | | 1.3b lịch chuyển tiếp, năng lượng | MLBS, Mệnh đề 2; River | có | 2d |
| 1 | | 1.3c sửa trực tuyến | takeover, Mệnh đề 3; vá còn thiếu | có | 2e |
| 2 | Suy luận vị trí (nhận dạng) | 2.1a vị trí hiện tại | lọc Bayes, tìm mục tiêu di động | chưa có | 3a |
| 2 | | 2.1b kiểm tra không thấy | cập nhật khi phát hiện sót | chưa có | 3d |
| 2 | Đường bay xác minh (cấu trúc) | 2.2a xuất phát hay chờ | dừng tối ưu | chưa có | 3b |
| 2 | | 2.2b thứ tự kiểm tra | độ trễ nhỏ nhất có trọng số (Sitters 2002) | có chính sách tham lam | 3c |

Pha trước giao cho pha sau: pha 0 giao AI cell, CL, CH, cặp CGW và trọng số $w_a$; pha 1 giao điểm số và thời điểm báo cáo. Các mục bên
dưới là bản cây trước (theo vấn đề V1–V3, mục 438–440), giữ để đối chiếu.

## Phát biểu tổng quát (mục 437)

Dùng mạng thiết bị mặt đất năng lượng thấp làm cảm biến và UAV làm phương tiện chở truy vấn, để tìm và xác nhận vị trí một người mất
tích trong vùng không có hạ tầng liên lạc trong thời gian ngắn nhất.

## Cây vấn đề

```mermaid
graph TD
  R["Tìm và xác nhận người mất tích<br/>mạng là cảm biến, UAV chở truy vấn"]
  R --> V1["V1 Bố trí điểm xử lý<br/>(P0), trước sự cố"]
  R --> V2["V2 Phân phối dữ liệu từ nguồn di động<br/>(P1), trung tâm"]
  R --> V3["V3 Tìm kiếm theo thông tin đến dần<br/>(P2), sau báo cáo"]
  V1 --> M1["Thiết kế cấu trúc phục vụ"]
  V1 --> M2["Đánh giá cấu trúc"]
  M1 --> V1a["1a Mở điểm xử lý"]
  M1 --> V1b["1b Gán nút có sức chứa"]
  M1 --> V1c["1c Định tuyến luồng nền"]
  M2 --> V1d["1d Ước lượng chi phí về sau"]
  V2 --> M3["Dự báo tiếp xúc"]
  V2 --> M4["Lập kế hoạch ngoại tuyến"]
  V2 --> M5["Thích nghi trực tuyến"]
  M3 --> V2a["2a Bản đồ nhận"]
  M4 --> V2b["2b Đường bay"]
  M4 --> V2c["2c Gán nguồn cho đích"]
  M4 --> V2d["2d Lịch chuyển tiếp"]
  M5 --> V2e["2e Sửa trực tuyến"]
  V3 --> M6["Suy luận vị trí"]
  V3 --> M7["Ra quyết định"]
  M6 --> V3a["3a Suy ra vị trí hiện tại"]
  M6 --> V3d["3d Kiểm tra không thấy"]
  M7 --> V3b["3b Xuất phát hay chờ"]
  M7 --> V3c["3c Thứ tự kiểm tra"]
```

## Tầng trung gian (mục 439)

Giữa ba vấn đề trụ cột và các vấn đề con có một tầng chung hơn. Mỗi vấn đề trụ cột gồm một phần mô hình hoặc suy luận (biết được gì) và
một phần quyết định (chọn gì); riêng V2 có thêm phần thích nghi vì kế hoạch lập trước còn thực tế diễn ra sau.

| Trụ cột | Vấn đề trung gian | Câu hỏi | Vấn đề con |
|---|---|---|---|
| V1 | Thiết kế cấu trúc phục vụ | mạng được tổ chức thế nào để phục vụ nhận dạng | 1a, 1b, 1c |
| V1 | Đánh giá cấu trúc | một cách tổ chức cho thời gian tìm người bao lâu | 1d |
| V2 | Dự báo tiếp xúc | với một đường bay, mỗi vùng nhận được gì | 2a |
| V2 | Lập kế hoạch ngoại tuyến | bay thế nào và chuyển tiếp thế nào trước khi cất cánh | 2b, 2c, 2d |
| V2 | Thích nghi trực tuyến | sửa kế hoạch khi thực tế lệch dự báo | 2e |
| V3 | Suy luận vị trí | người đang ở đâu, theo thông tin hiện có | 3a, 3d |
| V3 | Ra quyết định | khi nào đi và đi đâu | 3b, 3c |

Nhìn ngang qua ba trụ cột còn có ba vấn đề chung lặp lại, có thể dùng để viết phần phương pháp gọn hơn:
- dự báo kết quả của một quyết định: 1d, 2a, 3a;
- định tuyến tác tử di động theo độ trễ: 2b, 3c;
- lập lịch truyền trên các kênh dùng chung: 1c, 2d.

## Lý thuyết bám cho từng nút

### Gốc

| Nội dung | Lý thuyết, định lý | Nguồn | Dùng để |
|---|---|---|---|
| Bài gộp cả ba pha là bài điều khiển tuần tự có thông tin không đầy đủ (POMDP) | lập kế hoạch POMDP hữu hạn bước là PSPACE-đầy đủ (Papadimitriou và Tsitsiklis 1987) | [chung] | lý do tách thành ba vấn đề |
| Mục tiêu phân vị 90 % | phân vị của tổng không bằng tổng phân vị; dạng ràng buộc xác suất | [chung]; dạng mục tiêu như Zeng 2018 multicast [repo] | lý do mỗi vấn đề có mục tiêu riêng |

### V1 Bố trí điểm xử lý

| Nút | Lý thuyết, định lý | Nguồn | Trạng thái |
|---|---|---|---|
| V1 chung | SSCFLP là NP-khó | Bakker và cộng sự 2025 [repo, FORMULATION-EXAMPLES] | **[cần viết]** mệnh đề NP-khó cho (P0) giữ đúng mục tiêu |
| 1a Mở điểm | phủ tập, p-center: NP-khó; chặn LP của bài phủ | [chung] | dùng làm chặn dưới số AI cell |
| 1b Gán có sức chứa | bài gán tổng quát (GAP): NP-khó, có xấp xỉ qua LP (Shmoys và Tardos 1993) | [chung] | thuật toán gán và chặn |
| 1c Luồng nền | định tuyến luồng nhiều hàng với nghẽn nhỏ nhất: LP rồi làm tròn ngẫu nhiên (Raghavan và Thompson 1987) | [chung] | kiểm ràng buộc nghẽn |
| 1d Chi phí về sau | mô hình thay thế học từ ns-3 | surrogate River, K9 [repo] | chưa có lý thuyết; chỉ có sai số khớp |

### V2 Phân phối dữ liệu từ nguồn di động (trung tâm)

| Nút | Lý thuyết, định lý | Nguồn | Trạng thái |
|---|---|---|---|
| V2 chung | Định lý 1: (P1) NP-khó, quy từ Exact Cover theo Le Ny 2012 | draft-v1 [repo] | **có** |
| V2 chung | Định lý 2: chặn phủ cho mọi cách không hợp tác, qua một LP phủ phân số; Mệnh đề 1 tính thêm quãng bay | draft-v1 [repo] | **có**; vẽ lại cho bản đồ rừng |
| 2a Bản đồ nhận | mô hình Rician và công thức xác suất cell nhận; khớp ns-3 sai số ≤ 0,003 | draft-v1 [repo] | **có** |
| 2b Đường bay | Dubins TSP NP-khó (Le Ny 2012); chặn theo mật độ điểm (Savla 2008); biến đổi GTSP sang ATSP (Noon và Bean 1993, Isaacs 2011) | [repo] | **có** (CHORD, LM-Tour) |
| 2c Gán nguồn cho đích | bài vận tải; nới lỏng LP tải lớn nhất cho chặn dưới của makespan | `river_lb.py --lp` [repo] | **có** số; **[cần viết]** phát biểu thành mệnh đề, và chặn cho mục tiêu $C_{90}$ |
| 2d Lịch chuyển tiếp | lập lịch phát thời gian nhỏ nhất (MLBS) NP-khó (Gandhi và cộng sự 2003 [chung]; You 2013 [repo]); Mệnh đề 2: chặn một radio | draft-v1 [repo] | **có** chặn; khoảng cách River so với chặn khoảng 5 lần |
| 2d Năng lượng | chặn năng lượng tối thiểu: mỗi AI cell cần ít nhất một số khung, quy ra năng lượng của các cell trên đường | — | **[cần viết]**, đề xuất ở OUTLINE VI.5 |
| 2e Sửa trực tuyến | Mệnh đề 3: xác suất kích hoạt takeover (dự đoán 2,0 / 18,2 / 51,7 %, đo 3 / 17 / 48 %) | draft-v1 [repo] | **có** |

### V3 Tìm kiếm theo thông tin đến dần

| Nút | Lý thuyết, định lý | Nguồn | Trạng thái |
|---|---|---|---|
| V3 chung | đường đi tìm kiếm tối ưu NP-khó (Trummel và Weisinger 1986) | [repo, đã trích ở draft-v2] | **[cần viết]** mệnh đề NP-khó cho bản tĩnh của (P2) |
| 3a Vị trí hiện tại | lý thuyết tìm kiếm tối ưu, cập nhật Bayes (Stone 1975); tìm mục tiêu di động rời rạc (Brown 1980) | [chung] | cần chọn mô hình di chuyển trước |
| 3b Xuất phát hay chờ | dừng tối ưu; giá trị của thông tin | [chung] | **[cần viết]**: điều kiện để chờ thêm một báo cáo có lợi |
| 3c Thứ tự kiểm tra | độ trễ nhỏ nhất có trọng số NP-khó trên cây (Sitters 2002) [repo]; xấp xỉ hằng số (Blum và cộng sự 1994) [chung]; quy tắc Smith khi không có quãng bay (Smith 1956) [chung]; tìm kiếm mở rộng (Hermans 2019) [repo] | | có chính sách tham lam; **[cần viết]** so với nghiệm đúng ở bài nhỏ |
| 3d Kiểm tra không thấy | cập nhật Bayes khi phát hiện sót: xác suất của nơi vừa kiểm giảm theo xác suất phát hiện (Stone 1975) | [chung] | chưa có |

## Nhận xét

- V2 có đủ định lý ở mọi nút; chỗ còn phải viết là chặn LP cho mục tiêu $C_{90}$ và chặn năng lượng.
- V1 và V3 bám được vào lý thuyết có sẵn (facility location, GAP, lý thuyết tìm kiếm), nhưng các mệnh đề cho đúng bài của mình đều phải
  tự viết: NP-khó của (P0), NP-khó của bản tĩnh (P2), điều kiện chờ ở 3b.
- Các nguồn [chung] cần tra và ghi chú trước khi trích. Nguồn nên ghi chú trước: Stone 1975, Brown 1980 (cho 3a, 3d), Gandhi 2003 (cho
  2d), Blum 1994 (cho 3c).
