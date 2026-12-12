# Chỉ mục log

Mỗi thư mục trong `logs/` một dòng. Mã là mã thí nghiệm dùng chung với `docs/EXPERIMENTS-INDEX.md`; mục là số trong
`docs/chatlog/INDEX.md`. Trạng thái: **hiện hành** (số đang dùng trong paper v5.3 hoặc mã đang chạy), **tham khảo**,
**bị thay thế**, **lịch sử** (thử nghiệm đã đóng), **tài liệu** (chỉ dựng tài liệu), **vận hành**, **dở**.
Thêm một dòng mỗi khi tạo thư mục log mới.

| Mã | Thư mục | Nội dung | Mục | Trạng thái |
|---|---|---|---|---|
| L1P | [`2026-10-19_1500-l1-propose`](2026-10-19_1500-l1-propose/) | lớp 1 (M, L, F, f, k) trong nhiệm vụ đề xuất | 92–94 | lịch sử |
| L1D | [`2026-10-19_1639-l1-device`](2026-10-19_1639-l1-device/) | thời gian đối sánh trên Pi 5 (+Hailo-8L) | 95 | lịch sử |
| CRV | [`2026-10-19_1838-curve-banks`](2026-10-19_1838-curve-banks/) | Bank theo pháp tuyến cục bộ, MEANDER đầu tiên | 103 | lịch sử |
| MND1 | [`2026-10-20_0222-meander-ns3`](2026-10-20_0222-meander-ns3/) | MEANDER cả nhiệm vụ, ns-3, 4/6/8 cụm | 104 | lịch sử |
| MND1a | [`2026-10-20_0314-meander-anim`](2026-10-20_0314-meander-anim/) | animation MEANDER | 105 | lịch sử |
| MND1b | [`2026-10-20_0331-fixes`](2026-10-20_0331-fixes/) | ba hướng sửa MEANDER (span, window, k-medoids cong) | 106 | lịch sử |
| L1V | [`2026-10-20_1614-l1-vector`](2026-10-20_1614-l1-vector/) | lớp 1 bằng điểm cosine từng ảnh | 110 | lịch sử |
| L1M | [`2026-10-20_1834-l1-mission`](2026-10-20_1834-l1-mission/) | nhiệm vụ trọn vẹn với mô hình lớp 1 mới | 113–114 | lịch sử |
| C2 | [`2026-10-20_1846-campaign2`](2026-10-20_1846-campaign2/) | chiến dịch ns-3 vòng 2: 40 bản đồ × KW/MW/SW | 114 | lịch sử |
| L2D | [`2026-10-21_0010-l2-diag`](2026-10-21_0010-l2-diag/) | chẩn đoán vì sao MEANDER chưa thắng | 115 | lịch sử |
| L2A | [`2026-10-21_0110-l2-adjust`](2026-10-21_0110-l2-adjust/) | chỉnh MEANDER, thêm động học đội 1 | 116–117 | lịch sử |
| SAT | [`2026-10-21_1738-saturation`](2026-10-21_1738-saturation/) | ngưỡng bão hoà theo hình dạng cụm | 120–121 | tham khảo |
| — | [`2026-10-22_0502-river-l3-doc`](2026-10-22_0502-river-l3-doc/) | tài liệu lớp 3 / River | 122 | tài liệu |
| — | [`2026-10-22_0518-l2-doc`](2026-10-22_0518-l2-doc/) | tài liệu nhanh lớp 2 (MEANDER) | 123 | tài liệu |
| — | [`2026-10-22_0549-docs-short`](2026-10-22_0549-docs-short/) | rút gọn hai tài liệu lớp 3, lớp 2 | 124 | tài liệu |
| — | [`2026-10-22_0928-l3-techreport`](2026-10-22_0928-l3-techreport/) | báo cáo kỹ thuật lớp 3 có hình | 125–126 | tài liệu |
| — | [`2026-10-22_1006-l2-techreport`](2026-10-22_1006-l2-techreport/) | báo cáo kỹ thuật lớp 2 kiểu IEEE | 127 | tài liệu |
| ENV | [`2026-10-22_1732-env-setup`](2026-10-22_1732-env-setup/) | dựng lại môi trường ns-3 trên container mới | — | vận hành |
| ENVr | [`2026-10-22_1745-repro`](2026-10-22_1745-repro/) | kiểm chứng môi trường mới bằng bản đồ cũ | — | vận hành |
| MNDK | [`2026-10-22_1746-meanderK-geom`](2026-10-22_1746-meanderK-geom/) | MEANDER-K: hình học trên 40 bản đồ | 118, 134 | lịch sử |
| SCHK | [`2026-10-22_1750-subchK-geom`](2026-10-22_1750-subchK-geom/) | subCH-K: hình học trên 40 bản đồ | 118, 134 | lịch sử |
| PIT | [`2026-10-22_1806-propose-iter`](2026-10-22_1806-propose-iter/) | chốt propose: lặp cải tiến trên k8-s10 | 135 | lịch sử |
| SWV | [`2026-10-22_1947-swath-validate`](2026-10-22_1947-swath-validate/) | kiểm các phương án lớp 2 trên 16 bản đồ | 136 | lịch sử |
| — | [`2026-10-23_0433-clue80-figs`](2026-10-23_0433-clue80-figs/) | hình CHORD-T, CLUE 80 % | 138 | lịch sử |
| BL1 | [`2026-10-23_0706-baselines`](2026-10-23_0706-baselines/) | baseline B5, B8, Trickle; bảng nhanh 16 bản đồ | 134, 139–140 | lịch sử |
| — | [`2026-10-23_1027-algo-maps`](2026-10-23_1027-algo-maps/) | hình các thuật toán trên cùng bản đồ | 141 | lịch sử |
| CMK | [`2026-10-23_1754-chord-meander-kin`](2026-10-23_1754-chord-meander-kin/) | CHORD-T vs MEANDER, động học, giao đủ | 144–145 | lịch sử |
| MNL | [`2026-10-23_1837-meander-lane`](2026-10-23_1837-meander-lane/) | MEANDER kiểu luống vs CHORD-T | 146 | lịch sử |
| MNW | [`2026-10-23_1855-meander-wins`](2026-10-23_1855-meander-wins/) | tìm kịch bản MEANDER thắng | 147 | lịch sử |
| FSW | [`2026-10-23_1920-factor-sweep`](2026-10-23_1920-factor-sweep/) | quét yếu tố MEANDER vs CHORD-T, ns-3 | 148–150 | lịch sử |
| MNS | [`2026-10-24_0403-meander-straight`](2026-10-24_0403-meander-straight/) | MEANDER làm thẳng dần | 151 | lịch sử |
| MNT | [`2026-10-24_0514-meander-trim`](2026-10-24_0514-meander-trim/) | MEANDER thẳng hẳn, giao vừa đủ | 153 | lịch sử |
| CHA | [`2026-10-24_0522-ch-anywhere`](2026-10-24_0522-ch-anywhere/) | CH ngẫu nhiên cho CHORD-T và MEANDER | 154 | lịch sử |
| MGC | [`2026-10-24_0541-meander-given-ch`](2026-10-24_0541-meander-given-ch/) | MEANDER theo CH có sẵn | 155 | lịch sử |
| NGC | [`2026-10-24_0714-ns3-given-ch`](2026-10-24_0714-ns3-given-ch/) | CHORD-T uốn nhẹ, pass ns-3 theo hồ sơ vận tốc | 156–157 | lịch sử |
| A2G | [`2026-10-24_1056-a2g-radius`](2026-10-24_1056-a2g-radius/) | bán kính phát hiệu quả theo môi trường | 158 | tham khảo (paper §III-B) |
| CHF | [`2026-10-24_1857-chord-fit`](2026-10-24_1857-chord-fit/) | CHORD trên cluster có sẵn, vừa đủ, thứ tự theo River | 159 | lịch sử |
| RDY | [`2026-10-25_0205-readiness`](2026-10-25_0205-readiness/) | rà soát trước chiến dịch số liệu | 160 | lịch sử |
| C3a | [`2026-10-25_0237-campaign`](2026-10-25_0237-campaign/) | script chiến dịch CHORD-T 120 bản đồ, chưa chạy | 161 | lịch sử |
| C3b | [`2026-10-25_0300-campaign`](2026-10-25_0300-campaign/) | đóng băng binary CAMP-BIN, chạy thử trên k2-s4, k8-s1 | 161 | lịch sử |
| ENVm | [`2026-10-25_0330-env-modes`](2026-10-25_0330-env-modes/) | ba chế độ kênh R50 ≈ 500/200/100 m | 163 | hiện hành (dùng trong paper) |
| — | [`2026-10-25_0500-chord-anim`](2026-10-25_0500-chord-anim/) | animation CHORD 8/12/16 cụm | 164 | tham khảo |
| FCB | [`2026-10-25_0600-fc-baseline`](2026-10-25_0600-fc-baseline/) | baseline FC và DN vs CHORD | 166–168 | bị thay thế bởi C4 |
| CHW | [`2026-10-25_0800-chord-win`](2026-10-25_0800-chord-win/) | vì sao CHORD thua, sửa cho thắng | 169 | lịch sử |
| LMT | [`2026-10-25_1500-lm-tour`](2026-10-25_1500-lm-tour/) | LM-Tour: bộ dự đoán River (A) và LM-Tour Python (C) | 171–175 | hiện hành (bộ dự đoán) |
| BL2 | [`2026-10-26_0900-baselines`](2026-10-26_0900-baselines/) | bảng chung CHORD + sáu baseline | 181–182 | bị thay thế bởi C4 |
| — | [`2026-10-26_1800-icc-v5`](2026-10-26_1800-icc-v5/) | khung Evaluation draft v5 (ước lượng) | 184 | bị thay thế |
| CVL | [`2026-10-27_1330-chord-plain-vs-lm`](2026-10-27_1330-chord-plain-vs-lm/) | CHORD thường vs LM-Tour, ns-3, k8-s1 | 186 | lịch sử |
| C4 | [`2026-10-27_1714-campaign4`](2026-10-27_1714-campaign4/) | chiến dịch 4: 4 phương án × 10 seed × 3 bản đồ × 4 kênh (dừng 290/360) | 187–210 | hiện hành (Bảng I–II, Hình 4) |
| LMD | [`2026-10-27_1800-lm-dtspn`](2026-10-27_1800-lm-dtspn/) | LM-Tour: DTSP-N qua CH rồi uốn về landmark | 187 | hiện hành (thuật toán LM-Tour) |
| DRC | [`2026-10-28_0240-dtspn-check`](2026-10-28_0240-dtspn-check/) | DTSP-N + River có zigzag không | 192 | hiện hành (paper §VI) |
| DRF | [`2026-10-28_0310-dtspn-fix`](2026-10-28_0310-dtspn-fix/) | sửa DTSP-N + River qua mọi critical cell | 193 | hiện hành |
| P1F | [`2026-10-28_0810-phase1-paths`](2026-10-28_0810-phase1-paths/) | hình đường bay pha 1, độ dài tour | 202, 204 | hiện hành (Hình 5) |
| T3S | [`2026-10-28_t3-surrogate`](2026-10-28_t3-surrogate/) | bộ dự đoán bằng cây so với công thức tuyến tính | — | hiện hành (paper §VI) |
| DLG | [`2026-10-30_1545-deluge-r100`](2026-10-30_1545-deluge-r100/) | River vs kéo trực tiếp vs Deluge trên pass CHORD, r100 | 227–249 | hiện hành (paper §VI) |
| DLL | [`2026-10-30_1730-deluge-lite`](2026-10-30_1730-deluge-lite/) | Deluge-lite trên LM-Tour, k12: River 16 lượt, dlb 2 lượt, tạm dừng | 233, 241 | dở |
| WND | [`2026-10-31_0000-wind`](2026-10-31_0000-wind/) | sai số quỹ đạo do gió, σ 50/100/200 m | 250–256 | hiện hành (paper §VI) |
| TKO | [`2026-11-01_0600-takeover`](2026-11-01_0600-takeover/) | River + takeover trên bảng sai số đường bay | 257–264 | hiện hành (paper §IV, §VI) |
| REORG | [`2026-11-06_0000-reorg`](2026-11-06_0000-reorg/) | tái tổ chức repo bước 4–8: nhãn tài liệu, archive, params.yaml, check.py | 273 | vận hành |
| `2026-11-10_1000-nd1-week1/` | ND1 tuần 1: mô hình, kiểm mô hình kênh và định lý A trên dữ liệu có sẵn |
| `2026-11-10_1400-nd1-day5/` | ND1 ngày 5 (thử nghiệm): bổ đề L1, kiểm mệnh đề B trên dữ liệu gió |
| `2026-11-12_0900-lit-search/` | 8 phiên tìm tài liệu song song cho kế hoạch sau ICC |
| `2026-11-12_1400-paper-notes/` | Ghi chú chi tiết bài báo: công cụ, phương pháp, 3 bài mẫu |
| `2026-11-12_1717-paper-notes/` | Ghi chú 46 PDF trong Drive (phiên phụ, WORKLIST), bước kết thúc do phiên chính làm |
| `2026-11-13_typhoon-note/` | Ghi chú lại Typhoon (Liang 2008) từ bản đủ 18 trang |
| `2026-11-17_1614-greenorbs-wildcam-notes/` | Ghi chú GreenOrbs (Liu 2013) và mạng camera 4G Natura 2000 (Kissling 2024) |
| `2026-11-17_1620-exscal-santander-citysee-notes/` | Ghi chú ExScal (Arora 2005), SmartSantander (Sanchez 2014), CitySee (Liu 2013) |
| `2026-11-17_1500-g2g-density/` | Mật độ node và lưới cell G2G, giãn cách tối đa (Monte Carlo) |
| `2026-11-18_1036-k9/` | K9: chọn critical cell, đánh đổi số critical cell (B2 nối `crit.csv`, ...) |
| `2026-11-19_0730-osm-probe/` | Thăm dò dữ liệu toà nhà OpenStreetMap ở sáu khu đô thị ứng viên |
| `2026-11-19_0800-osm-areas/` | So chín khu đô thị ứng viên (nhà, chiều cao, nước, đất trống, cell trống) từ OpenStreetMap |
| `2026-11-19_0900-district-map/` | Cắt bản đồ sáu quận từ OSM, đánh dấu hồ, vùng cao tầng, vùng cấm bay ước theo OSM |
| `2026-11-19_1000-urban-nodes/` | Đặt node IoT theo nhà và phố trên bốn bản đồ thật, kiểm liên thông và lỗ hổng của lưới cell |
| `2026-11-20_0900-query-size/` | Chặn dưới không hợp tác khi truy vấn nhỏ (Q = 400, 1 000 gói) |
| `2026-11-21_0230-koester-notes/` | ghi chú hai bài Koester về người mất trí đi lạc (mục 382) |
| `2026-11-23_1000-paper-notes/` | ghi chú hai bài: k-MLP quanh lỗ mạng (2021), GAMBAC nhiều UAV gom dữ liệu (2023) (mục 395) |
| `2026-11-25_0900-formulation-read/` | đọc phần phát biểu bài toán của 7 bài tiêu biểu làm mẫu cho J1 (mục 400) |
| `2026-11-25_1000-drive-fulltext/` | tải 50 PDF từ Drive, trích toàn văn và hình 51 bài (không commit toàn văn) (mục 401) |
| `2026-11-26_0900-arxiv-fulltext/` | trích 7 bài arXiv mở vào repo private; ghi chú Wu 2018, Zhan 2018, Hermans 2019, You 2013 (mục 406) |
| `2026-11-26_1500-park-maps/` | địa hình 8 khu rừng, khu bảo tồn (cửa sổ 10 × 10 km): đường mòn, suối, độ dốc, chênh cao cell (mục 410) |
| `2026-11-26_1800-draft-v2/` | bản nháp J1 v2 (rừng), mục I–V: sinh 4 hình mới, dựng PDF (mục 412) |
| `2026-11-27_1000-cluster-sizes/` | cỡ cụm bản đồ C4 k8/k12/k16 (k16 ra 15 cụm); thời gian LoRa cho truy vấn dạng vector (mục 416) |
| `2026-11-29_0900-problem-tree-drawio/` | cây vấn đề J1 v2 dạng diagrams.net và ảnh xem trước (mục 440) |
| `2026-11-30_1000-fulltext-add/` | thêm toàn văn 11 bài còn thiếu vào repo riêng sigdrop-fulltext (mục 442) |
| `2026-11-30_1039-s0-ns3/` | S0: dựng lại ns-3.46, kiểm hồi quy với CAMP-BIN5, tìm và vá lỗi segfault của lr-wpan (mục 444) |
| `2026-11-30_1225-forest-wet-scan/` | quét 15 khu rừng có hồ, đầm bằng WorldCover và OSM: lỗ, độ lồi, độ vòng, chọn bản đồ S1 (mục 445) |
| `2026-11-30_1235-p0-mech/` | thử nhanh cơ chế pha 0: đo liên kết bằng beacon, cửa sổ thức, R và số màu kênh, gateway một radio, AI node ở chỗ trống (mục 445) |
| `2026-11-30_1453-azevedo-note/` | ghi chú bài Azevedo và Santos 2011, thêm toàn văn vào sigdrop-fulltext (mục 445–446) |
| `2026-11-30_1530-forest-maps/` | bản đồ rừng cho mission.py (R theo kênh và mật độ), cờ kênh và --probe cho river-bin, kiểm hồi quy 24/24 tệp (mục 445–447) |
| `2026-11-30_1540-p0-forest/` | pha 0 trên ba bản đồ rừng: AI cell khi AI node cần trời thoáng, phủ chặng theo cụm và toàn vùng (mục 448) |
| `2026-12-01_0738-p0b-forest/` | pha 0 với AI node loại b trên ba bản đồ rừng, quét H, tải luồng nền; chọn H = 6 (mục 449) |
| `2026-12-01_0754-report-figs/` | hình của báo cáo 30/11–01/12, mỗi bước một hình, bản không chữ và bản có nhãn (mục 449) |
| `2026-12-01_1634-ding-note/` | ghi chú bài Ding 2016 (liên kết 802.15.4 trong rừng), thêm toàn văn vào sigdrop-fulltext (mục 450) |
| `2026-12-01_1642-p0-dev/` | pha 0 không dùng đường bay: --phase0 không lập tour, chọn AI cell gán cả vùng (MILP), deploy Python (CL, CH tâm cụm, cặp gateway qua biên cụm) (mục 450) |
| `2026-12-02_1425-p0-energy/` | mô hình năng lượng pha 0: năng lượng năm của từng thiết bị, ba MAC, H = 5 và 6, ρ 0,2–10 (mục 451) |
| `2026-12-02_1430-lrwpan-report/` | chương trình tái hiện tối giản lỗi lr-wpan trên ns-3.49, có và không có bản vá; báo cáo kỹ thuật cho issue (mục 451) |
| `2026-12-03_1120-energy-full/` | mô hình năng lượng đầy đủ: build module ns-3 wsn-energy, lịch pha 0 trên liên kết đo được, mức 1 một giờ cho ba bản đồ ở ρ = 1 và Kẻ Gỗ ở ρ = 5, cộng năm, hình (mục 452) |
| `2026-12-04_0432-review-maps/` | soát ba bản đồ rừng (dựng lại giống từng byte, thiết bị, cụm, độ vòng các vị trí hộp) và bản thử miền theo lưu vực con (mục 455–456) |
| `2026-12-04_0534-forest-domain/` | ba bản đồ rừng trên miền theo lưu vực con: cửa sổ 20 km cho Kẻ Gỗ và Algonquin, chọn miền theo hồ rõ rệt và độ vòng, kiểm và hình (mục 457) |
| `2026-12-04_0559-review-deploy/` | kiểm lại bước 2, rải mạng cảm biến: khoảng cách giữa thiết bị, khe, camera, suối và đường mòn, CH tới trạm gốc so với tầm LoRa trong rừng (mục 457) |
| `2026-12-04_0904-node-ch/` | cơ chế rải node, chia cụm, chọn CL và CH dựng lại từng bước trên ba bản đồ miền mới, so với tệp của deploy-bin và p0_deploy (mục 458) |
| `2026-12-04_1105-deploy-new/` | rải mạng theo mục 459–460: rải gần đều có vá ở bốn mức mật độ so với rải ngẫu nhiên, dựng cell phân tán (CL, CGW, bảng định tuyến), trạm gốc chọn CH từ node mạnh |
| `2026-12-04_1503-algo-desc/` | mô tả lại thuật toán dựng cell và thuật toán chọn CH; chạy lại chọn CH trên 12 bản đồ để kiểm số vòng và cỡ cụm (mục 461) |
| `2026-12-04_1523-small-fixes/` | sửa hai việc nhỏ: chọn CH dừng khi bộ tâm lặp lại, bảng định tuyến xuất chặng tới từng CGW; dựng lại 24 bản đồ, kiểm (mục 462) |
| `2026-12-04_1538-algo-improve/` | cải tiến nhẹ dựng cell và chọn CH: tiên nghiệm kênh cho ETX, phát lại theo vùng phủ, gộp CH với CL, nâng cụm nhỏ; dựng lại 24 bản đồ, đo trên 12 bản đồ (mục 463) |
| `2026-12-04_1558-ai-review/` | kiểm phần chọn AI node trên cấu trúc cell mới: p0_ai.py nguyên trạng trên 12 bản đồ, đồ thị CGW có thật, ETX trong cell so với hằng số tải, vai trong AI cell (mục 463) |
| `2026-12-04_1611-ai-measured/` | chọn AI cell trên dữ liệu đo theo mục 464: p0_ai.py --cells (cặp CGW có thật, ETX từng cell), so trước và sau trên 12 bản đồ, cụm đứt trên đồ thị CGW |
| `2026-12-05_0256-ch-cgw/` | chọn CH trên đồ thị cặp CGW có thật (sửa cụm đứt ở Kẻ Gỗ 100/km²), kiểm hồi quy trong container mới, chọn lại AI node trên cụm mới (mục 465) |
| `2026-12-05_0312-p0-cases/` | cải tiến tiếp và kiểm các trường hợp của dựng cell và chọn CH: mất khung có vá, seed kênh, node hỏng, đồ thị đứt, ứng viên thưa, trường hợp dựng tay (mục 466) |
| `2026-12-05_1552-p0-split/` | tách thuật toán 1 (dựng cell) khỏi chọn CH; ưu tiên node mạnh làm CL, rút gọn bản tin hàng xóm; kiểm 5 seed × 12 bản đồ (mục 467, phần 1) |
| `2026-12-05_1610-p0-ch-dist/` | thuật toán 2 tách riêng: chọn cụm và CH phân tán giữa các cell, không qua trạm gốc; so với bản tập trung, 350 trường hợp kiểm, hình các bước (mục 467, phần 2) |
| `2026-12-06_0138-p0-l2-ai/` | layer 2 của pha 0: kiểm lại chọn AI node trên cụm mới, giới hạn của cách cũ, ba thuật toán riêng (chọn AI cell, gán cell phụ thuộc, ước lượng chi phí hợp tác), so 60 bản đồ, các trường hợp, hình (mục 473) |
| `2026-12-06_0900-problem-tree-layers/` | cây vấn đề J1 theo pha và layer, dạng diagrams.net và ảnh xem trước (mục 468) |
| `2026-12-06_0411-clusters-axis/` | cài thử chia cụm tập trung theo trục của mạng (REVIEW mục 4.9, 4.10): đồ thị LoRa, độ sâu, trục giữa, thân chính, tour, quy hoạch động cắt cụm kèm chuỗi LoRa; hình từng bước (mục 480) |
| `2026-12-06_1500-l2-alg1/` | thuật toán 1 layer 2: dựng lại dữ liệu, bản cải tiến thử, so 12 bản đồ (mục 482) |
| `2026-12-06_1646-l2-alg1-910/` | cài đặt thuật toán 1 của layer 2 (chọn AI cell) theo P0-DEV mục 9.10, hai bản heuristic và bộ giải; bước 2 trên 12 bản đồ và bộ trường hợp; chạy trọn trên Kẻ Gỗ 200; hình từng bước (mục 487) |
| `2026-12-07_1620-p0-steps/` | chạy lại bốn thuật toán pha 0 (dựng cell, chọn CH phân tán, gán cell phụ thuộc, chi phí hợp tác) trên Kẻ Gỗ 200, hình từng bước (mục 493) |
| `2026-12-08_0353-p2-verify/` | pha 2: bộ điều khiển đường bay xác minh của đội 2 (suy luận vị trí tạm, chờ hay đi, dời, đổi hướng, pin), so 8 chính sách trên 1000 nhiệm vụ ở Kẻ Gỗ 200, độ nhạy ngưỡng chờ, hình từng bước (mục 495) |
| `2026-12-08_1010-ns3-port/` | đưa pha 0 vào ns-3 (N0–N6): dựng ns-3.46 với lorawan và HiGHS, dựng cell, chọn CH, bảng cell lên BS qua lưới và LoRa, bốn thuật toán tập trung bằng C++ ở BS, kết quả xuống, năng lượng trên lịch TSCH; kiểm từng byte với Python, chạy trên kênh rừng thật (mục 496–497) |
| `2026-12-09_0200-ns3-e2e-trace/` | kiểm mã wsn-p0, xác nhận đầu cuối ở bước chọn CH và trên lưới, lọc bản trùng, so ba cách dùng dải LoRa (g1, g3, ACK trên g3), trace từng sự kiện và hình từ trace (mục 502) |
| `2026-12-11_1300-axis-parallel/` | chia cụm theo trục: vì sao bản cũ rẽ nhánh, đường men biên thay thân chính có nhánh và làn (ở dải rộng trục chính ép sang một bên, trục phụ song song ở bên kia), so với bản cũ và phép tách trên 12 bản đồ, hình axis512 (mục 512) |
| `2026-12-12_0733-axis-smooth/` | chia cụm theo trục: đường bay trên ranh giới đất liền đã làm mịn (vòng quanh dải rộng, đường xương, làn), so với bản cũ và đường men biên trên 12 bản đồ, hình axis513; thay bởi mục 514 (mục 513) |
| `2026-12-12_0826-axis-main-parallel/` | chia cụm theo trục: một trục chính trên bản đồ đã làm mịn, lượt chính ép sang một bên, các lượt quay về theo dải khoảng cách ưu tiên (giảm dần trên đường về tới tầm phủ của UAV), uốn lượt bay về phía cell vượt số chặng, so trên 12 bản đồ, hình axis517 (mục 514–517) |
| `2026-12-12_0837-axis-smooth-level/` | chia cụm theo trục, `--route parallel`: quét mức làm mịn ranh giới đất liền và bỏ lượt quay về ngắn hơn quãng bay của một cụm (`--min-pass`), so trên 12 bản đồ, hình axis517-*-smooth1.5-min-pass1 (mục 518) |
