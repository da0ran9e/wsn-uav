---
status: current
updated: 2026-12-05
---
# Công việc theo mốc thời gian

Chỗ bắt đầu đọc (chatlog mục 451). Mỗi dòng một đầu việc hay báo cáo, mới nhất ở trên, kèm kết quả ngắn và link sang báo cáo chi
tiết. Lời gốc của bạn ở [chatlog](../chatlog/INDEX.md), log chạy chương trình ở [logs/INDEX](../../logs/INDEX.md), mọi tài liệu theo
trạng thái ở [DOCS-INDEX](../DOCS-INDEX.md), mã thí nghiệm và số của paper ICC ở [EXPERIMENTS-INDEX](../EXPERIMENTS-INDEX.md), cách dựng
môi trường và bẫy đã gặp ở [HANDOFF](HANDOFF.md).

## Đang làm

J1 bản rừng, pha 0 (trước mọi sự cố): tổ chức mạng, chọn AI node và năng lượng, không dựa vào đường bay. Tài liệu chính là
[P0-DEV](../../paper/j1/P0-DEV-vi.md) (các bước phát triển), [P0-MODEL](../../paper/j1/P0-MODEL-vi.md) (mô hình từng thành phần) và
[ENERGY-MODEL](../../paper/j1/ENERGY-MODEL-vi.md) (mô hình năng lượng đầy đủ, mức 0 bằng Python và mức 1 trong ns-3). Từ 04/12 đang
kiểm lại từng phần ([REVIEW](../../paper/j1/REVIEW-vi.md)): bước 1 bản đồ đã xong trên miền theo lưu vực con; bước 2 rải mạng cảm biến
đã soát; cách rải đã chốt ở mục 459–460 và cải tiến ở mục 463 (P0-DEV mục 8), còn chờ bạn chọn camera, LoRa và trạm gốc; bước 3 chọn AI node đã kiểm (REVIEW mục 3) và chọn lại trên dữ liệu đo theo mục 464; chọn CH chạy trên đồ thị cặp CGW từ mục 465; hai thuật toán đầu pha 0 đã kiểm các trường hợp và chịu mất khung (mục 466). Từ mục 467 hai thuật toán tách riêng; chọn CH chạy phân tán giữa các cell, không qua trạm gốc. Từ mục 473 làm layer 2 (AI node): ba thuật toán riêng cho chọn AI cell, gán cell phụ thuộc, ước lượng chi phí hợp tác. Pha 1 trên bản đồ rừng chưa chạy.

## Tháng 12/2026

| Ngày | Mục | Việc | Kết quả | Chi tiết |
|---|---|---|---|---|
| 06/12 | 473 | Layer 2 của pha 0: kiểm lại chọn AI node trên cụm mới; tách ba thuật toán (chọn AI cell, gán cell phụ thuộc, ước lượng chi phí hợp tác) và cải tiến; tóm tắt các bước hai thuật toán layer 1 | cách cũ chạy đúng trên cụm mới; node tốn năng lượng nhất cho luồng bản ghi (ở cửa AI cell) giảm còn 0,76–0,81 lần, AI node tốn nhất 0,84–0,93 lần, cùng số AI cell, chặng gần như giữ nguyên, vùng luôn liền; 189/190 trường hợp kiểm đạt, ca còn lại quá giờ, đã sửa và đang chạy lại; chờ bạn chọn nghĩa của chi phí hợp tác (luồng nền hay hợp tác mặt đất ở pha 1) | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.12, 9, [log](../../logs/2026-12-06_0138-p0-l2-ai/README.md) |
| 06/12 | 469–472 | Đề xuất chia cụm tập trung theo đường bay ước lượng khi chưa biết cỡ truy vấn | 8 yêu cầu theo mức ưu tiên; thuật toán cắt theo xương sống vùng đất bằng quy hoạch động một chiều; chưa cài | [REVIEW](../../paper/j1/REVIEW-vi.md) mục 4 |
| 06/12 | 468 | Cây vấn đề theo pha và layer | 3 pha, 8 layer thuộc ba loại (cấu trúc, nhận dạng, truyền tải), 23 vấn đề con kèm trạng thái | [PROBLEM-TREE](../../paper/j1/PROBLEM-TREE-vi.md), [log](../../logs/2026-12-06_0900-problem-tree-layers/README.md) |
| 05/12 | 467 | Phần 2: tách thuật toán chọn CH; các cell chọn cụm và CH phân tán qua cặp CGW, không gom về trạm gốc; CH là node mạnh của cell tâm, không bắt buộc là CL | 3,8–4,6 khung mỗi node (dựng cell tốn 23–29); so với bản tập trung cùng K, chặng trung bình tới CH cao hơn 1–9 %, kích thước kém đều hơn chút; CH trùng CL ở 72–100 % cụm; 350/350 trường hợp kiểm đạt | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6, 8.11, [log](../../logs/2026-12-05_1610-p0-ch-dist/README.md) |
| 05/12 | 467 | Phần 1: tách thuật toán dựng cell khỏi chọn CH; ưu tiên node mạnh làm CL (cửa sổ 0,3), bản tin hàng xóm giữ 2 láng giềng mỗi cell kề | CL là node mạnh ở 75–100 % cell có node mạnh (chi phí gom +3 %); tổng khung mỗi node ở 816/km² giảm 13 %; 120 lần chạy vẫn không cell bị chia, không lệch CL hay CGW | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6, 8.10, [log](../../logs/2026-12-05_1552-p0-split/README.md) |
| 05/12 | 466 | Cải tiến tiếp và kiểm các trường hợp của hai thuật toán đầu pha 0 | dựng cell chịu mất khung (bản tin hàng xóm gửi hai lần, vá sau quảng bá): 120 lần chạy không lệch CL, CGW, không cell bị chia; chọn CH hết lỗi trên đồ thị đứt và khi ứng viên thưa, 380/396 lần thử áp lực đạt cả cân bằng kích thước; 11/11 trường hợp dựng tay đúng | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6, 8.9, [log](../../logs/2026-12-05_0312-p0-cases/README.md) |
| 05/12 | 465 | Sửa lỗi chọn CH: trạm gốc chọn cụm và CH trên đồ thị cặp CGW có thật, sau khi dựng cell; rồi chọn lại AI node | cụm đứt ở Kẻ Gỗ 100/km² từ 2 về 0, mọi cụm vẫn ⌊n/K⌋ hoặc ⌈n/K⌉ cell, 816 và 400/km² không đổi từng byte; AI cell ở H = 5 phủ đủ trên đồ thị CGW, gán theo cụm ở Kẻ Gỗ 100/km² trở lại 15 | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.8, [REVIEW](../../paper/j1/REVIEW-vi.md) mục 3.5, [log](../../logs/2026-12-05_0256-ch-cgw/README.md) |
| 04/12 | 464 | Chọn AI cell trên dữ liệu đo: đồ thị cặp CGW có thật, ETX từng cell thay hằng số tải, AI node kiêm CH khi trùng cell tâm | H = 5 phủ đủ ở cả 12 bản đồ, số AI cell chỉ đổi ở Kẻ Gỗ 100/km² (3 lên 4), bận kênh tối đa 3,1 %; phát hiện hai cụm ở Kẻ Gỗ 100/km² đứt đôi trên đồ thị CGW, chờ bạn quyết có chọn CH trên đồ thị CGW không | [REVIEW](../../paper/j1/REVIEW-vi.md) mục 3.4, [log](../../logs/2026-12-04_1611-ai-measured/README.md) |
| 04/12 | 463 | Kiểm phần chọn AI node trên cấu trúc cell mới | ở H = 5 gán cả vùng cần 15–19 AI cell ở 816/km², 3–4 ở 100/km²; trên đồ thị CGW có thật phủ hụt 1–7 cell ở hai bản đồ 100/km²; hằng số tải thấp hơn ETX đo 15–50 % ở mật độ thấp; năm điểm chờ bạn quyết | [REVIEW](../../paper/j1/REVIEW-vi.md) mục 3, [log](../../logs/2026-12-04_1558-ai-review/README.md) |
| 04/12 | 463 | Cải tiến nhẹ hai thuật toán: ETX có tiên nghiệm từ mô hình kênh, phát lại bản tin theo vùng phủ, tính bản tin hàng xóm vào chi phí chào, gộp CH với CL ở cell tâm, nâng cụm nhỏ | sai số ETX p90 giảm 13–40 %, khung mỗi node ở 816/km² từ 36–38 xuống 19–20, mọi cụm có ⌊n/K⌋ hoặc ⌈n/K⌉ cell; chọn CL gần như không đổi; CH kiêm CL làm chi phí gom ở cell tâm cao hơn node tốt nhất 7–27 % | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6, 8.7, [log](../../logs/2026-12-04_1538-algo-improve/README.md) |
| 04/12 | 462 | Sửa hai việc nhỏ: chọn CH dừng khi bộ tâm lặp lại; bảng định tuyến xuất chặng tới từng CGW | 12 bản đồ dừng sau 3–14 vòng (Bàu Sấu 200/km² từ 100 xuống 4, cùng cụm, một CH đổi); mọi node có đường tới CL và mọi CGW của cell | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.3, 8.6, [log](../../logs/2026-12-04_1523-small-fixes/README.md) |
| 04/12 | 461 | Mô tả lại hai thuật toán: dựng cấu trúc cell (phân tán) và chọn CH cân bằng tải (ở trạm gốc) | mô tả từng bước khớp mã; chọn CH không cụm nào vượt sức chứa, hội tụ 3–14 vòng trừ Bàu Sấu 200/km² dao động tới trần 100 vòng | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6, [log](../../logs/2026-12-04_1503-algo-desc/README.md) |
| 04/12 | 459–460 | Rải mạng theo thiết kế mới: rải giãn cách gần đều có vá, hai lớp năng lực, dựng cell phân tán, trạm gốc chọn CH từ node mạnh | mesh nguyên ở 816–200 node/km² với 0–9 node chuyển tiếp (100/km² cần thêm khoảng 11 %); mọi cell có CL, đủ CGW trừ cặp cách nước; 13 CH đều là node mạnh, số cell mỗi cụm gần bằng nhau | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8, [log](../../logs/2026-12-04_1105-deploy-new/README.md) |
| 04/12 | 458 | Kiểm cơ chế rải node, chia cụm, chọn CL và CH, từng bước | dựng lại trùng tệp; số thiết bị mỗi cell phân tán đúng như rút ngẫu nhiên; CL theo ETX là thiết bị ở giữa cell (mọi đường một chặng); CH là CL của cell tâm cụm, không xét LoRa | [REVIEW](../../paper/j1/REVIEW-vi.md) mục 2.4, [log](../../logs/2026-12-04_0904-node-ch/README.md) |
| 04/12 | 457 | Kiểm lại bước 2: rải mạng cảm biến trên ba bản đồ mới | rải ngẫu nhiên đều tạo cụm và khe tới 80–105 m; camera chỉ phủ khoảng 10 % đất; CH cách trạm gốc 2–7,5 km, xa hơn tầm LoRa đo trong rừng (0,86–2 km); chờ bạn chọn bốn điểm | [REVIEW](../../paper/j1/REVIEW-vi.md) mục 2, [log](../../logs/2026-12-04_0559-review-deploy/README.md) |
| 04/12 | 457 | Dựng lại ba bản đồ rừng trên miền theo lưu vực con, khoảng 25 km² đất, ưu tiên hồ rõ rệt | Kẻ Gỗ và Algonquin cần cửa sổ 20 km; miền chọn theo độ vòng trong số miền có bờ chủ yếu trên hồ lớn; độ vòng p90 2,04 / 1,42 / 1,00 (Bàu Sấu đối chứng); chưa chạy lại các bước sau | [REVIEW](../../paper/j1/REVIEW-vi.md) mục 1.5, [log](../../logs/2026-12-04_0534-forest-domain/README.md) |
| 04/12 | 455–456 | Kiểm lại từng phần, bước 1 bản đồ; quy tắc hình không chữ khi đưa bạn xem; bản thử miền theo lưu vực con | bản đồ dựng đúng mô tả nhưng miền là hộp vuông; Algonquin gần như không có đường vòng; miền theo lưu vực con 21–28 km² đất, chờ bạn chọn cách lấy miền | [REVIEW](../../paper/j1/REVIEW-vi.md) mục 1, [log](../../logs/2026-12-04_0432-review-maps/README.md) |
| 03/12 | 453 | Tóm tắt ngữ cảnh trò chuyện vào CLAUDE.md mục 9, kèm quy tắc thêm dòng khi có hướng mới | quy tắc đã chốt, các hướng theo thời gian, quyết định hiện hành của J1 | [CLAUDE.md](../../CLAUDE.md) mục 9 |
| 03/12 | 452 | Mô hình năng lượng đầy đủ: module ns-3 `wsn-energy` (MAC theo lịch kiểu TSCH trên PHY lr-wpan, năng lượng từng bộ phận qua API energy của ns-3), lịch pha 0 trên liên kết đo được | ns-3 khớp kỳ vọng mức 0 trong 2 % ở radio; camera sống khoảng 2 năm vì phần nhìn (13 kJ/năm, thông số còn ước lượng), thiết bị không camera khoảng 46 năm, AI node 4–5 năm ở ρ = 1 và 1,2 năm ở ρ = 5 | [ENERGY-MODEL](../../paper/j1/ENERGY-MODEL-vi.md), [log](../../logs/2026-12-03_1120-energy-full/README.md) |
| 02/12 | 451 | Mô hình năng lượng pha 0 | cần MAC theo lịch kiểu TSCH; thiết bị thường khoảng 200 J/năm, AI node và gateway sát AI cell 4,5–7 kJ/năm ở ρ = 1; giữ H = 5 | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 6, [log](../../logs/2026-12-02_1425-p0-energy/README.md) |
| 02/12 | 451 | Báo cáo kỹ thuật lỗi lr-wpan của ns-3, đủ để tạo issue | chưa gửi, chờ bạn đồng ý | [báo cáo](../../tools/ns3-patches/lr-wpan-phy-rx-cancel-REPORT.md) |
| 02/12 | 451 | Chốt pha 0 một chiều; quy tắc mã nguồn ns-3 gốc; file tổng hợp này | pha 0 không dựa vào đường bay, kế hoạch bay tính sau và không quay lại sửa pha 0 | [STATEMENT](../../paper/j1/STATEMENT-vi.md) III.2, V.1–V.2; CLAUDE.md mục 6 |
| 01/12 | 450 | Tách pha 0 khỏi đường bay: chọn AI cell gán cả vùng, deploy bằng Python | ít AI cell hơn khoảng một phần ba; mặc định H = 5; CH về tâm cụm; thêm cặp gateway qua biên cụm | [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 1–5, [log](../../logs/2026-12-01_1642-p0-dev/README.md) |
| 01/12 | 450 | Ghi chú bài Ding 2016 (liên kết 802.15.4 trong rừng) | nguồn chính của suy hao lắp đặt 10 dB | [ghi chú](../../research_notes/literature/papers/ding2016-forestlink.md) |
| 01/12 | 449 | Báo cáo chi tiết 30/11–01/12, AI node loại b, soát mã | 17 hình; số AI cell theo H | [REPORT-2026-12-01](../../paper/j1/REPORT-2026-12-01-vi.md), [log](../../logs/2026-12-01_0738-p0b-forest/README.md) |

## Tháng 11/2026

| Ngày | Mục | Việc | Chi tiết |
|---|---|---|---|
| 30/11 | 441–448 | Toàn văn vào repo riêng; kế hoạch giả lập bản rừng; S0 (dựng lại ns-3.46, tìm lỗi lr-wpan); kênh rừng Azevedo; radio tham chiếu; khảo sát rừng có hồ; năm cơ chế pha 0; R theo kênh và mật độ; bản đồ rừng; mô hình pha 0 | [REPORT-2026-12-01](../../paper/j1/REPORT-2026-12-01-vi.md) (tổng hợp cả ngày), [SIM-PLAN](../../paper/j1/SIM-PLAN-vi.md), [SIM-G2G-RADIO](../../paper/j1/SIM-G2G-RADIO-vi.md), [P0-INSIGHTS](../../paper/j1/P0-INSIGHTS-vi.md) |
| 27–29/11 | 414–440 | Phát biểu ba bài toán, đoạn phát biểu ngắn, cây vấn đề | [STATEMENT](../../paper/j1/STATEMENT-vi.md), [PROBLEMS](../../paper/j1/PROBLEMS-vi.md), [PROBLEM-TREE](../../paper/j1/PROBLEM-TREE-vi.md) |
| 26/11 | 405–413 | Chuyển sang kịch bản rừng, khảo sát địa hình 8 khu rừng, dàn ý và bản nháp J1 v2 | [CONTEXT](../../paper/j1/CONTEXT-vi.md), [maps-forest](../../paper/j1/maps-forest/INDEX.md), [OUTLINE](../../paper/j1/OUTLINE-vi.md), [draft-v2](../../paper/j1/draft-v2/README-vi.md) |
| 24–25/11 | 399–404 | Ba bài toán cốt lõi; mẫu phát biểu từ 7 bài tiêu biểu; repo riêng chứa toàn văn | [PROBLEMS](../../paper/j1/PROBLEMS-vi.md), [FORMULATION-EXAMPLES](../../paper/j1/FORMULATION-EXAMPLES-vi.md) |
| 17–23/11 | 326–398 | Bối cảnh J1 bản đô thị; K9: đặt AI node và dữ liệu node thường gửi; bản đồ đô thị từ OSM; bản thảo J1 v1 | [K9-REPORT](../../paper/j1/K9-REPORT-vi.md), [PLAN-K9-DATA](../../paper/j1/PLAN-K9-DATA-vi.md), [K9-PARAMS](../../paper/j1/K9-PARAMS-vi.md), [draft-v1](../../paper/j1/draft-v1/README-vi.md) |
| 14/11 | 316–325 | Quy tắc viết tiếng Việt; kế hoạch J1 chia hai nhánh lý thuyết và kỹ thuật | [docs/style](../style/patterns.md), [PLAN-TRACKS](../../paper/j1/PLAN-TRACKS-vi.md) |
| 12–13/11 | 305–315 | Tìm tài liệu cho kế hoạch sau ICC; phương pháp ghi chú bài báo; ghi chú các PDF trong Drive | [LIT-SYNTHESIS](../../research_notes/literature/LIT-SYNTHESIS-2026-11-12-vi.md), [METHOD](../../research_notes/literature/METHOD-vi.md), [ghi chú bài báo](../../research_notes/literature/papers/INDEX.md) |
| 09–10/11 | 297–304 | Luồng thực thi ns-3 của một nhiệm vụ; ND1 tuần 1 (mô hình, sổ thử nghiệm) | [PIPELINE](../../uav-l2/docs/PIPELINE-vi.md), [MODEL](../../paper/j1/MODEL-vi.md), [ND1-TRIAL](../../paper/j1/ND1-TRIAL-vi.md) |
| 06–08/11 | 276–296 | Đề cương nghiên cứu SigDrop sau ICC, kế hoạch journal | [SIGDROP-PROPOSAL](../../research_notes/proposal/SIGDROP-PROPOSAL-vi.md) |
| 04–06/11 | 265–275 | Nộp paper ICC (v5.3); tái tổ chức repo | [paper/icc-v5](../../paper/icc-v5/), [REORG-GUIDE](../REORG-GUIDE-vi.md) |
| 01/11 | 259–264 | Takeover cho River khi đường bay lệch | [SIM-REPORT takeover](../../paper/SIM-REPORT-2026-11-01-takeover-vi.md) |

## Tháng 10/2026 (paper ICC SigDrop)

| Ngày | Mục | Việc | Chi tiết |
|---|---|---|---|
| 30–31/10 | 215–258 | Vận chuyển mặt đất trên pass CHORD cố định (River, kéo trực tiếp, Deluge); sai số quỹ đạo do gió; năng lượng một nhiệm vụ | [SIM-REPORT-2026-10-31](../../paper/SIM-REPORT-2026-10-31-vi.md), [ENERGY](../../uav-l2/docs/ENERGY-vi.md) |
| 27–29/10 | 186–214 | Chiến dịch 4 (CHORD, LM-Tour, DTSP-N + River, FC + DTSP-N), technical report | [TECHREPORT](../../paper/TECHREPORT-vi.md), [EXPERIMENTS](../../paper/EXPERIMENTS-vi.md) |
| 25–26/10 | 160–185 | Chiến dịch CHORD, baseline FC và các baseline khác, LM-Tour, bản nháp ICC v5 | [LMTOUR](../../paper/LMTOUR-vi.md), [RESULTS](../../uav-l2/docs/RESULTS-vi.md) |
| 19–24/10 | 91–159 | Lớp 1 (nhận dạng tại critical cell); MEANDER, CHORD-T, chốt propose; báo cáo kỹ thuật lớp 2, lớp 3; bảng tham số | [L1-STATEMENT](../../paper/L1-STATEMENT-vi.md), [PROPOSE-ITER](../../uav-l2/docs/PROPOSE-ITER-vi.md), [L3-TECHREPORT](../../paper/L3-TECHREPORT-vi.md), [PARAMS](../../paper/PARAMS-vi.md) |
| 13–18/10 | 56–90 | Lớp 2: đường bay trong miền không lồi, chia cụm, giả lập trọn nhiệm vụ; khung paper | [MISSION](../../uav-l2/docs/MISSION-vi.md), [FLIGHTLINE](../../uav-l2/docs/FLIGHTLINE-vi.md) |
| 08–13/10 | 33–55 | River, Axe, Bank, critical cell trên một cluster; cài trong ns-3 | [L3](../../uav-coop2/docs/L3-vi.md), [RIVER-NS3](../../uav-coop2/docs/RIVER-NS3-vi.md) |
| 05–08/10 | 1–32 | A2G-RUN, A2G-SWEEP, G2G-CHAIN; lưới lục giác, CH và CL, định tuyến, Manifest | [uav-sar](../../uav-sar/README.md), [DEPLOY](../../uav-coop/docs/DEPLOY-vi.md), [MANIFEST](../../uav-coop/docs/MANIFEST-vi.md) |
