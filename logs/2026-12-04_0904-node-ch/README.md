---
status: current
updated: 2026-12-04
---
# Cơ chế rải node và chọn CH, từng bước (chatlog mục 458)

Mục đích: mô tả lại từng bước rải node, chia cụm, chọn CL và CH đang dùng, dựng lại từng bước từ đầu vào và so với tệp các công cụ đã ghi,
trên ba bản đồ miền theo lưu vực con. Báo cáo: [REVIEW](../../paper/j1/REVIEW-vi.md) mục 2.4.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `phase0.sh`, `phase0.md` | `mission.py --forest ... --domain --phase0` (bước bản đồ bỏ qua vì đã có, chạy `deploy-bin` cho 13 cụm) rồi `p0_deploy.py` trên ba bản đồ | 37 s | vai của `deploy-bin` và của quy tắc mới; CL đổi ở 845–860 cell, ETX gom 1,10 xuống 1,04 |
| `review.md` | `review_nodech_1204.py`: dựng lại từng bước, so với tệp, hình n1–n4 | 9 s | thiết bị và cụm dựng lại trùng; lần này đo khoảng cách tới biên cụm tính cả bờ hồ lọt trong cụm nên lệch tệp `deploy-bin` ở Algonquin |
| `review2.md` | chạy lại, khoảng cách tới biên đo như `deploy-bin` (hồ lọt trong cụm tính là trong cụm) | 7 s | khớp tệp ở cả ba bản đồ; CH cũ đều cách biên từ 300 m |
| `review3.md` | chạy lại, chỉ chỉnh hình: ô của hình n1 chọn chỗ có hồ, cell ngoài miền trắng; màu cụm cố định ở hình n2 | 7 s | số không đổi |
| `shore_land.py`, `shore_land.md` | đất của miền theo lưu vực con rơi ngoài cell miền, nước trong cell miền | 1 s | 2,4–4,5 % đất (0,6–1,1 km²) không có thiết bị |

Mã mới: `paper/j1/analysis/review_nodech_1204.py`. Hình: `paper/j1/figures/n1-placement`, `n2-clusters`, `n3-cl`, `n4-ch`, mỗi hình bản
không chữ và bản `-labelled`. Kết quả số: `nodech.json`. Dữ liệu không commit (dựng lại được): tệp của `deploy-bin` trong
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/dom-<khu>/`, đầu ra `p0_deploy.py` trong
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/domdep/`.

Kết quả chính: rải node đúng như mô tả, độ phân tán số thiết bị mỗi cell là của rút ngẫu nhiên độc lập; CL theo ETX thực chất là thiết bị
ở giữa cell vì mọi đường ít ETX nhất trong cell đều một chặng; CH là CL của cell có độ lệch tâm nhỏ nhất, không xét LoRa. Còn dở: chọn CL
trên liên kết đo được, quy tắc CH theo hướng LoRa bạn chọn, ghi vai mới vào tệp deploy cho pha 1.
